#!/usr/bin/env python3
"""
MLAA v0.4 -- living Keeper lines, the outside that fixes their Keepers,
a scout round, and the audit that asks.

A KeeperLine IS a v0.2 WitnessNode (it still runs the Humble Seed v0.7.1
exact-successor witness, unmodified). What changed is its hand: every time it
would have signed, it spends one Keeper instead, and the Keeper is gone.
The v0.2 gate, commit ledger and walk are imported unmodified.
"""
from __future__ import annotations

import copy
import itertools
import json

import mlaa2_live as L            # frozen v0.2
import mlaa2_walk as W            # frozen v0.2
import mlaa4_keeper as K


def signed(event: dict, private) -> dict:
    event["sig"] = private.sign(K.event_message(K.event_hash(event))).hex()
    return event


def testimony(seq: int, prev: str, carrier: str, private, message: bytes) -> dict:
    """One Keeper's one testimony, as an event."""
    return signed({"format": K.FORMAT, "kind": "witness", "seq": seq, "prev": prev,
                   "key": L.public_of(carrier, private), "digest": K.digest(message)}, private)


class Outside:
    """Whoever stands outside ONE Keeper line and fixes its next Keepers.
    OPEN: who this is. Here it is a separate holder of its own keys, each of
    which signs once; the next is published only as a hash."""

    def __init__(self, carrier: str, next_carrier: str):
        self._now = (carrier, L.SIGNERS[carrier].generate())
        self._next = (next_carrier, L.SIGNERS[next_carrier].generate())
        self.next_carrier, self.silent, self._revealed = next_carrier, False, []

    def _event(self, kind, seq, prev, batch, key, following) -> dict:
        return signed({"format": K.FORMAT, "kind": kind, "seq": seq, "prev": prev, "authority": L.public_of(*key),
                       "next_authority": K.commitment(L.public_of(*following)), "batch": list(batch)}, key[1])

    def found(self, batch) -> dict:
        event = self._event("found", 0, W.ZERO, batch, self._now, self._next)
        event["beside"] = []
        self._revealed.append(self._now)
        return event

    def grant(self, seq, prev, batch):
        """Fix the next batch. Returns None when the outside is silent."""
        if self.silent:
            return None
        key, following = self._next, (self.next_carrier, L.SIGNERS[self.next_carrier].generate())
        event = self._event("grant", seq, prev, batch, key, following)
        self._now, self._next = key, following
        self._revealed.append(key)
        return event


class _Hand:
    """Stands where a witness node's private key stood."""

    def __init__(self, node):
        self.node = node

    def sign(self, message: bytes) -> bytes:
        return self.node.testify(message)


class KeeperLine(L.WitnessNode):
    """A line of one-use Keepers. Its only function is to witness."""

    def __init__(self, node_id, first_carrier, next_carrier, ledger_dir, terrain_rules, peers=None, batch=8):
        super().__init__(node_id, first_carrier, ledger_dir, terrain_rules, peers)
        self.outside = Outside(first_carrier, next_carrier)
        self.first_carrier, self.next_carrier, self.batch = first_carrier, next_carrier, batch
        self._store = []          # Keepers fixed and not yet used, in the order the batch fixed them
        self._spent = []          # (position, carrier, key) of Keepers used. Kept ONLY for the dead-carrier model.
        self.line, self.line_id, self.dead = [], None, False
        self._may_stand, self._stood = set(), set()
        self._private, self.carrier = _Hand(self), K.SEAT

    @property
    def public(self) -> dict:
        return {"id": self.id, "carrier": K.SEAT, "pub": self.line_id}

    @property
    def supply(self) -> int:
        return len(self._store)

    # -- the outside fixes its Keepers ---------------------------------------
    def _make(self, count, carrier):
        keys = [(carrier, L.SIGNERS[carrier].generate()) for _ in range(count)]
        return keys, [K.commitment(L.public_of(c, p)) for c, p in keys]

    def found(self, count=None):
        keys, hashes = self._make(count or self.batch, self.first_carrier)
        self.line.append(self.outside.found(hashes))
        self.line_id, self._store = K.line_id(self.line[0]), keys
        return self

    def grant(self, count=None, carrier=None):
        """Ask the outside for the next batch. Unused Keepers of the old batch are retired."""
        keys, hashes = self._make(count or self.batch, carrier or self.next_carrier)
        event = self.outside.grant(len(self.line), K.event_hash(self.line[-1]), hashes)
        if event is None:
            return None
        self.line.append(event)
        self._store = keys
        return event

    # -- witnessing ------------------------------------------------------------
    def testify(self, message: bytes) -> bytes:
        """Spend the next Keeper on one message. Returns the pointer to it."""
        if not self._store:
            raise RuntimeError("no Keeper left")
        carrier, private = self._store.pop(0)
        seq = len(self.line)
        self.line.append(testimony(seq, K.event_hash(self.line[-1]), carrier, private, message))
        self._spent.append((seq, carrier, private))
        return K.blob(seq)

    def _judge(self, lineage_id, entry):
        if not self.down and not self._store:
            return False, "no-keeper-left", None
        if not self.down and isinstance(entry, dict) and entry.get("kind") == "transfer_in":
            reason = K.donor_reason(entry, self.peers, K.VIEW)
            if reason is not None:
                return False, reason, None
        return super()._judge(lineage_id, entry)

    def follow(self, lineage_id, entry):
        if isinstance(entry, dict) and entry.get("kind") == "transfer_in":
            reason = K.donor_reason(entry, self.peers, K.VIEW)
            if reason is not None:
                return False, reason
        return super().follow(lineage_id, entry)

    def attest_silence(self, lineage_id, tip_hash):
        return super().attest_silence(lineage_id, tip_hash) if self._store else None

    def late_witness(self, lineage, index):
        """The witness comes later. A line that was away follows what it missed,
        checking each entry with its commit proof, and then testifies to the
        step it has now recorded itself."""
        lineage_id = lineage["genesis"]["lineage_id"]
        self.sync(lineage)
        held = self.recorded.get(lineage_id, [])
        if self.down or self.dead or not self._store or index + 1 >= len(held):
            return None
        return {"node": self.id, "sig": self.testify(W.commit_message(held[index + 1])).hex()}

    # -- standing beside a new line ----------------------------------------------
    def operator_decides(self, line_id: str) -> None:
        """The institution behind this line decides a new line may stand."""
        self._may_stand.add(line_id)

    def stand_beside(self, found_event):
        """A fellow LOOKS at a founding, and its operator must have decided,
        before it spends a Keeper on it. (pointer or None, reason)"""
        if self.down or self.dead:
            return None, "away"
        lid = K.founding_holds(found_event)
        if lid is None:
            return None, "founding-does-not-hold"
        if lid == self.line_id:
            return None, "itself"
        if lid not in self._may_stand:
            return None, "no-operator-decision"
        if lid in self._stood:
            return None, "already-stood"
        if not self._store:
            return None, "no-keeper-left"
        self._stood.add(lid)
        pointer = json.loads(self.testify(K.beside_message(K.event_hash(found_event))))
        return {"line": self.line_id, "seq": pointer["seq"]}, "ok"

    def ask_beside(self, fellows) -> list:
        """Ask fellows to stand beside this line's founding. Returns their answers."""
        answers = []
        for fellow in fellows:
            pointer, reason = fellow.stand_beside(self.line[0])
            if pointer is not None:
                self.line[0]["beside"].append(pointer)
            answers.append(reason)
        return answers

    # -- the dead-carrier model -----------------------------------------------------
    def revealed(self, carrier: str) -> list:
        """Every Keeper key of this line on `carrier` that was ever REVEALED, in
        the order the batch fixed them. Unused keys are not here: they were
        published only as hashes."""
        return [(c, p) for _seq, c, p in self._spent if c == carrier]


class World:
    """A small community: first lines, the ground they share, one commit ledger."""

    def __init__(self, first_carriers, next_carrier, batch=8):
        self.terrain, self.peers = W.TerrainRules(min_axes=2), {}
        self.ledger_dir, self.next_carrier, self.batch = L.new_ledger_dir(), next_carrier, batch
        self.keepers = [KeeperLine(f"k{n}", carrier, next_carrier, self.ledger_dir, self.terrain, self.peers, batch).found()
                        for n, carrier in enumerate(first_carriers, start=1)]
        # OPEN: who keeps the first lines. Here they are the reader's own list, pinned from outside.
        self.view = K.View([k.line_id for k in self.keepers], {k.line_id: k.line for k in self.keepers})
        K.set_view(self.view)
        self.pcl = L.ProtectedCommitLedger(self.keepers)
        self.registry = {k.line_id: k for k in self.keepers}

    def line(self, node_id, carrier=None, batch=None) -> KeeperLine:
        """A new line, founded and not yet beside anyone."""
        return KeeperLine(node_id, carrier or self.next_carrier, self.next_carrier, self.ledger_dir, self.terrain,
                          self.peers, batch or self.batch).found()

    def grant_all(self, count=None, carrier=None) -> list:
        return [k.grant(count, carrier) for k in self.keepers if not k.dead]

    def copy_of_lines(self) -> dict:
        return copy.deepcopy(self.view.lines)

    def view_from(self, lines, extra=None):
        merged = dict(lines)
        merged.update(extra or {})
        return K.View(self.view.anchors, merged)


class Kept:
    """One lineage kept by a world's lines. Built with the v0.2 gate, unmodified."""

    def __init__(self, world, auth_carrier="ed25519", heir_carrier=None):
        self.world = world
        self.P, self.O, self.D = L.ExternalPrincipal(auth_carrier), L.Organism(), L.DwellingMedium()
        self.heir = L.ExternalPrincipal(heir_carrier) if heir_carrier else None
        self.lineage, self.auth = L.found_lineage(self.P, self.O, [1, 1, 0, 0], [k.public for k in world.keepers],
                                                  [self.heir.public] if self.heir else [])
        self.id = self.lineage["genesis"]["lineage_id"]
        if not world.pcl.enroll(self.lineage["genesis"], self.auth):
            raise RuntimeError("the lines did not enroll the lineage")
        self.gate = L.AuthorizationGate(self.lineage, self.auth, world.terrain, world.pcl, world.peers)
        self.n = 1

    def grow(self):
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, [self.n, self.n, 0, 0])


# --------------------------------------------------------------------------
# Scouts (PROPOSAL for their job; still an open question)
# --------------------------------------------------------------------------
def scout_round(keepers, lineage_id: str) -> list:
    """Carry what each line holds of a lineage to the others. Report every
    slot where two living lines hold different steps."""
    reports = []
    living = [k for k in keepers if not k.dead]
    for a, b in itertools.combinations(living, 2):
        held_a, held_b = a.recorded.get(lineage_id, []), b.recorded.get(lineage_id, [])
        for slot in range(min(len(held_a), len(held_b))):
            if held_a[slot] != held_b[slot]:
                reports.append((slot, a.id, b.id))
                break
    return reports


def scout_lines(copies_a: dict, copies_b: dict) -> list:
    """Carry two readers' copies of the lines to each other. Report every line
    of which they hold two different versions."""
    found = (K.duplicity(lid, copies_a[lid], copies_b[lid]) for lid in sorted(set(copies_a) & set(copies_b)))
    return [evidence for evidence in found if evidence is not None]


# --------------------------------------------------------------------------
# The audit: ask the lines the reader knows
# --------------------------------------------------------------------------
def ask(node, lineage, genesis_authorization, terrain_rules, peers, view) -> str:
    """One living line compares the history shown with what it holds itself,
    at the furthest point both reach."""
    lineage_id = lineage["genesis"]["lineage_id"]
    held = node.recorded.get(lineage_id)
    if not held:
        return "unknown"
    n, m = len(held) - 1, len(lineage["entries"])
    upto = min(n, m)
    prefix = {"genesis": lineage["genesis"], "entries": lineage["entries"][:upto]}
    with K.using(view):
        state = W.final_state(prefix, genesis_authorization, terrain_rules, peers)
    if state is None or state["cp_hash"] != held[upto]:
        return "fork"
    return "current" if n == m else ("behind" if m < n else "ahead")


def audit4(lineage, genesis_authorization, terrain_rules, peers, view, reachable: dict):
    """Verdicts
      WELL-FORMED  the walk accepts it and no line could be asked. Never more than that.
      VALID        a quorum of the lines now seated hold exactly this tip, and none holds another history
      BEHIND       a quorum hold a later state of this same history
      DISPUTED     a quorum hold this tip, and a line named in this lineage holds another history
      INVALID      the walk refuses it, or a line named in it holds another history
      UNRESOLVED   lines answered, and not enough of them to say
    The lines asked are every line this lineage has ever seated, starting
    with the ones its GENESIS names. The genesis is the reader's own anchor,
    so a forged change of seats cannot remove them from the list."""
    ok, reason, index = K.walk4(lineage, genesis_authorization, terrain_rules, peers, view)
    if not ok:
        return "INVALID", reason if index is None else f"{reason}@{index}"
    with K.using(view):
        state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
    ever = [seat["pub"] for seat in lineage["genesis"]["witnesses"]]
    for entry in lineage["entries"]:
        if entry["kind"] == "witness_change":
            ever += [seat["pub"] for seat in entry["proposal"]["witnesses"] if seat["pub"] not in ever]
    answers = {}
    for lid in ever:
        node = reachable.get(lid)
        if node is None or node.down or node.dead:
            continue
        answers[lid] = ask(node, lineage, genesis_authorization, terrain_rules, peers, view)
    if not answers:
        return "WELL-FORMED", "no line could be asked"
    seated = {seat["pub"] for seat in state["witnesses"]}
    current = sum(1 for lid, a in answers.items() if a == "current" and lid in seated)
    behind = sum(1 for lid, a in answers.items() if a == "behind" and lid in seated)
    forks = sorted(lid[:8] for lid, a in answers.items() if a == "fork")
    if forks and current >= W.QUORUM:
        return "DISPUTED", f"{current} seated lines hold this tip; {len(forks)} named line(s) hold another history"
    if forks:
        return "INVALID", f"{len(forks)} line(s) named in this lineage hold another history"
    if current >= W.QUORUM:
        return "VALID", f"{current} seated lines hold exactly this tip"
    if behind >= W.QUORUM:
        return "BEHIND", f"{behind} seated lines hold a later state of this history"
    return "UNRESOLVED", "lines answered, and not enough of them to say"
