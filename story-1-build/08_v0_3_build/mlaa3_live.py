#!/usr/bin/env python3
"""
MLAA v0.3 -- living Keepers, a scout round, and the audit that asks them.

A KeeperNode IS a v0.2 WitnessNode (it still runs the Humble Seed v0.7.1
exact-successor witness, unmodified) that also has a line of its own.
The v0.2 gate, commit ledger and walk are imported unmodified.
"""
from __future__ import annotations

import copy
import itertools

import mlaa2_live as L            # frozen v0.2
import mlaa2_walk as W            # frozen v0.2
import mlaa3_keeper as K


class _WitnessHand:
    """Stands where a witness node's private key stood. Every message the
    Keeper signs as a witness is noted, to be sealed at its next crossing."""

    def __init__(self, node):
        self.node = node

    def sign(self, message: bytes) -> bytes:
        return self.node.sign_as_witness(message)


class KeeperNode(L.WitnessNode):
    """A Keeper: an organism whose only function is to witness (K1, K2)."""

    def __init__(self, node_id, first_carrier, next_carrier, ledger_dir, terrain_rules, peers=None):
        super().__init__(node_id, first_carrier, ledger_dir, terrain_rules, peers)
        self._keys, self._carriers = [self._private], [first_carrier]
        self._next, self._next_carrier = L.SIGNERS[next_carrier].generate(), next_carrier   # hidden until it crosses
        self.line, self.signed_since, self.keeper_id, self.dead = [], [], None, False
        self._private, self.carrier = _WitnessHand(self), "keeper"

    @property
    def public(self) -> dict:
        return {"id": self.id, "carrier": "keeper", "pub": self.keeper_id}

    @property
    def substrate(self) -> str:
        return self._carriers[-1]

    # -- its own line ----------------------------------------------------------
    def found(self, beside=()):
        key = L.public_of(self._carriers[0], self._keys[0])
        event = {"format": K.FORMAT, "kind": "found", "seq": 0, "prev": W.ZERO, "key": key,
                 "next": K.commitment(L.public_of(self._next_carrier, self._next))}
        h = K.event_hash(event)
        event["sig"] = self._keys[0].sign(K.found_message(h)).hex()
        event["beside"] = [fellow.witness_fellow(h) for fellow in beside]
        self.keeper_id = K.keeper_id(event)
        self.line.append(event)
        return self

    def build_crossing(self, following_carrier, fellows, new_private=None, new_carrier=None, sealed=None, old_private=None):
        """The crossing event, not yet applied. Defaults are the honest ones."""
        new_private = new_private if new_private is not None else self._next
        new_carrier = new_carrier if new_carrier is not None else self._next_carrier
        following = L.SIGNERS[following_carrier].generate()
        event = {"format": K.FORMAT, "kind": "cross", "seq": len(self.line), "prev": K.event_hash(self.line[-1]),
                 "key": L.public_of(new_carrier, new_private),
                 "next": K.commitment(L.public_of(following_carrier, following)),
                 "sealed": sorted(set(self.signed_since if sealed is None else sealed))}
        h = K.event_hash(event)
        event["sig_old"] = (old_private if old_private is not None else self._keys[-1]).sign(K.leave_message(h)).hex()
        event["sig_new"] = new_private.sign(K.arrive_message(h)).hex()
        event["witnessed"] = [fellow.witness_fellow(h) for fellow in fellows]
        return event, new_private, new_carrier, following, following_carrier

    def cross(self, following_carrier, fellows):
        """Move to the key committed earlier; seal what was witnessed under the old one (K8, K9)."""
        event, new_private, new_carrier, following, following_carrier = self.build_crossing(following_carrier, fellows)
        self.line.append(event)
        self._keys.append(new_private)
        self._carriers.append(new_carrier)
        self._next, self._next_carrier, self.signed_since = following, following_carrier, []
        return event

    # -- witnessing ---------------------------------------------------------------
    def sign_as_witness(self, message: bytes) -> bytes:
        seq = len(self.line) - 1
        self.signed_since.append(K.digest(message))
        return K.blob(seq, self._keys[seq].sign(message).hex())

    def witness_fellow(self, event_hash_: str) -> dict:
        message, seq = K.kwitness_message(event_hash_), len(self.line) - 1
        self.signed_since.append(K.digest(message))
        return {"keeper": self.keeper_id, "seq": seq, "sig": self._keys[seq].sign(message).hex()}


class World:
    """A small community: first Keepers, the ground they share, one commit ledger."""

    def __init__(self, first_carriers, next_carrier):
        self.terrain, self.peers = W.TerrainRules(min_axes=2), {}
        self.ledger_dir, self.next_carrier = L.new_ledger_dir(), next_carrier
        self.keepers = []
        for n, carrier in enumerate(first_carriers, start=1):
            self.keepers.append(KeeperNode(f"k{n}", carrier, next_carrier, self.ledger_dir, self.terrain, self.peers).found())
        # OPEN (picture, section 8, question 1): who keeps the first Keepers.
        # Here they are the reader's own list, pinned from outside.
        self.view = K.View([k.keeper_id for k in self.keepers], {k.keeper_id: k.line for k in self.keepers})
        K.set_view(self.view)
        self.pcl = L.ProtectedCommitLedger(self.keepers)
        self.registry = {k.keeper_id: k for k in self.keepers}

    def cross(self, keeper, following_carrier=None):
        fellows = [f for f in self.keepers if f is not keeper and not f.dead]
        return keeper.cross(following_carrier or self.next_carrier, fellows)

    def cross_all(self, following_carrier=None):
        for keeper in self.keepers:
            if not keeper.dead:
                self.cross(keeper, following_carrier)

    def copy_of_lines(self) -> dict:
        return copy.deepcopy(self.view.lines)

    def view_from(self, lines, extra=None):
        merged = dict(lines)
        merged.update(extra or {})
        return K.View(self.view.anchors, merged)


class Kept:
    """One lineage kept by a world's Keepers. Built with the v0.2 gate, unmodified."""

    def __init__(self, world, auth_carrier="ed25519", heir_carrier=None):
        self.world = world
        self.P, self.O, self.D = L.ExternalPrincipal(auth_carrier), L.Organism(), L.DwellingMedium()
        self.heir = L.ExternalPrincipal(heir_carrier) if heir_carrier else None
        self.lineage, self.auth = L.found_lineage(self.P, self.O, [1, 1, 0, 0], [k.public for k in world.keepers],
                                                  [self.heir.public] if self.heir else [])
        self.id = self.lineage["genesis"]["lineage_id"]
        if not world.pcl.enroll(self.lineage["genesis"], self.auth):
            raise RuntimeError("Keepers did not enroll the lineage")
        self.gate = L.AuthorizationGate(self.lineage, self.auth, world.terrain, world.pcl, world.peers)
        self.n = 1

    def grow(self):
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, [self.n, self.n, 0, 0])


# --------------------------------------------------------------------------
# Scouts (PROPOSAL for their job; the picture, section 8, question 3)
# --------------------------------------------------------------------------
def scout_round(keepers, lineage_id: str) -> list:
    """Carry what each Keeper holds to the others. Report every slot where
    two living Keepers hold different steps."""
    reports = []
    living = [k for k in keepers if not k.dead]
    for a, b in itertools.combinations(living, 2):
        held_a, held_b = a.recorded.get(lineage_id, []), b.recorded.get(lineage_id, [])
        for slot in range(min(len(held_a), len(held_b))):
            if held_a[slot] != held_b[slot]:
                reports.append((slot, a.id, b.id))
                break
    return reports


# --------------------------------------------------------------------------
# The audit: ask the Keepers the reader knows
# --------------------------------------------------------------------------
def ask(node, lineage, genesis_authorization, terrain_rules, peers, view) -> str:
    """One living Keeper compares the history shown with what it holds itself,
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


def audit3(lineage, genesis_authorization, terrain_rules, peers, view, reachable: dict):
    """Verdicts
      WELL-FORMED  the walk accepts it and no Keeper could be asked. Never more than that.
      VALID        a quorum of the Keepers now seated hold exactly this tip, and none holds another history
      BEHIND       a quorum hold a later state of this same history
      DISPUTED     a quorum hold this tip, and a Keeper named in this lineage holds another history
      INVALID      the walk refuses it, or a Keeper named in it holds another history
      UNRESOLVED   Keepers answered, and not enough of them to say
    The Keepers asked are every Keeper this lineage has ever seated, starting
    with the ones its GENESIS names. The genesis is the reader's own anchor,
    so a forged change of seats cannot remove them from the list."""
    ok, reason, index = K.walk3(lineage, genesis_authorization, terrain_rules, peers, view)
    if not ok:
        return "INVALID", reason if index is None else f"{reason}@{index}"
    with K.using(view):
        state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
    ever = [seat["pub"] for seat in lineage["genesis"]["witnesses"]]
    for entry in lineage["entries"]:
        if entry["kind"] == "witness_change":
            ever += [seat["pub"] for seat in entry["proposal"]["witnesses"] if seat["pub"] not in ever]
    answers = {}
    for kid in ever:
        node = reachable.get(kid)
        if node is None or node.down or node.dead:
            continue
        answers[kid] = ask(node, lineage, genesis_authorization, terrain_rules, peers, view)
    if not answers:
        return "WELL-FORMED", "no Keeper could be asked"
    seated = {seat["pub"] for seat in state["witnesses"]}
    current = sum(1 for kid, a in answers.items() if a == "current" and kid in seated)
    behind = sum(1 for kid, a in answers.items() if a == "behind" and kid in seated)
    forks = sorted(kid[:8] for kid, a in answers.items() if a == "fork")
    if forks and current >= W.QUORUM:
        return "DISPUTED", f"{current} seated Keepers hold this tip; {len(forks)} named Keeper(s) hold another history"
    if forks:
        return "INVALID", f"{len(forks)} Keeper(s) named in this lineage hold another history"
    if current >= W.QUORUM:
        return "VALID", f"{current} seated Keepers hold exactly this tip"
    if behind >= W.QUORUM:
        return "BEHIND", f"{behind} seated Keepers hold a later state of this history"
    return "UNRESOLVED", "Keepers answered, and not enough of them to say"
