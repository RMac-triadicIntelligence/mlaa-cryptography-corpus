#!/usr/bin/env python3
"""
MLAA v0.5 -- the Keeper that does not sign.

AN ASSEMBLY, not a design. Rusty McMurray, 9 December 2026: "You're not
designing. You're solving a puzzle that I've built." Each part below names
the piece of his workbench it was taken from. Where no piece was found the
hole is marked and left.

  RULING   "Gate witnesses don't sign, so a reader has to ask them, and
           nothing they say can be carried to a third party."
  RULING   The kaleidoscope (terrain) replaces the signer; the light stays a
           one-use Keeper. Terrain is the tilt of the prism at specific
           coordinates. Topography is all the trails added together.

  [GATE]   Soulshine Consent Gate v0.1.5 (design pack, 4 Nov 2026): no
           self-issued authority; hash-chained journals; a one-sided record is
           pending; joint record before anything is handed back; single use;
           holders compare directly; exact-prefix catch-up; a differing prefix
           is QUARANTINE; no device authorizes its own replacement; pinned
           channels; declared limits.
  [TOPO]   Topographic memory v0.4 (12 Sep 2026): the parent selects the SDKP
           encoding; one outside approval before experience binds it; deposits
           accumulate at coordinates and none is removed.
  [CHIP]   GRACE chip record, origami SDKP code: an event is recorded after it
           happens as four coordinates; age is biographical volume, not a clock.
  [TERR]   Terrain line v1.4: readings deposit onto position and never decay.
  [BRIEF]  "The Story Stays the Same" (4 Oct 2026; proposed, not validated): a
           trail is an immutable witness to one encounter; a record of past
           authority is not current authority; a reading is a new event tied
           to the unchanged story, with where the reader stood.
  [V02]    MLAA v0.2, frozen and imported unmodified: the constitution and the
           outside authority's grant on every entry; four seats, quorum three
           (Reykjavik v0.7 s3.2). Used through its own check_commit=False path.

READINGS by the builder, NOT rulings (see the report):
  * A Keeper is built as ONE PASS. The places that keep the trails are called
    holders here, and they are what a reader asks. If the Keeper is the
    holder instead, only the names change.
  * The two encodings (alpha, beta) are the builder's operational definitions
    of the four coordinates, as the brief assigns to the builder. They carry
    no weight in what is accepted.

NOT BUILT: deliveries between lineages; succession when the authority is
silent; the gate's sessions, fences, durability and boot rules; record
against effect. Each fails closed.
"""
from __future__ import annotations

import collections
import copy
import hashlib
import hmac
import os
from pathlib import Path

import mlaa2_live as L            # frozen v0.2
import mlaa2_walk as W            # frozen v0.2

FORMAT = "MLAA-0.5/trail"
HOLDER = "holder"                 # what a seat's `carrier` says when the seat is a holder
QUORUM = W.QUORUM                 # [V02] three of four


def _no_key(_pin_bytes):
    """[GATE] A holder has no key. Nothing can ever verify as signed by one."""
    raise ValueError("a holder has no key")


W.CARRIERS[HOLDER] = _no_key


# --------------------------------------------------------------------------
# The terrain: a tilt of the prism, fixed from outside before experience [TOPO]
# --------------------------------------------------------------------------
def _alpha(previous, entry):
    moves = [b - a for a, b in zip(previous, entry["sdkp"])]
    sizes = [abs(m) for m in moves]
    total = sum(sizes)
    size = sum(1 for s in sizes if s)                                   # how much it touched: axes moved
    density = 0 if total == 0 else (2 if max(sizes) * 2 > total else 1)  # how concentrated: one axis carries more than half
    kinetics = 0 if total == 0 else (1 if total <= 2 else 2)             # how fast: the size of the step (no clock)
    position = W.KINDS.index(entry["kind"])                              # where: which gate. A label; compared for equality only
    return [size, density, kinetics, position]


def _beta(previous, entry):
    moves = [b - a for a, b in zip(previous, entry["sdkp"])]
    sizes = [abs(m) for m in moves]
    signs = {1 if m > 0 else -1 for m in moves if m}
    size = min(max(sizes), 3) if sizes else 0                            # the largest single move
    density = 0 if not signs else (2 if len(signs) == 1 else 1)          # do the moves agree in direction
    kinetics = 1 if sum(moves) == 0 else (2 if sum(moves) > 0 else 0)    # the direction of the step
    position = sizes.index(max(sizes)) if sum(sizes) else len(sizes)     # where: which axis moved most. A label
    return [size, density, kinetics, position]


ENCODINGS = {
    "alpha": (_alpha, "S axes moved | D one axis carries more than half | K size of the step | P which gate"),
    "beta": (_beta, "S largest single move | D moves agree in direction | K direction of the step | P which axis moved most"),
}


def terrain_id(name: str) -> str:
    return W.H("terrain", name.encode("ascii"), ENCODINGS[name][1].encode("ascii"))


def tilt_of(genesis):
    """The encoding the outside fixed for this lineage, or None."""
    terrain = genesis.get("terrain") if isinstance(genesis, dict) else None
    if not (isinstance(terrain, dict) and set(terrain) == {"encoding", "id"} and terrain["encoding"] in ENCODINGS):
        return None
    return terrain["encoding"] if terrain["id"] == terrain_id(terrain["encoding"]) else None


def found(principal, organism, sdkp0, holders, successors=(), tilt="alpha", lineage_id=None):
    """A genesis that carries the tilt. The outside authority signs it once,
    before anything is experienced [TOPO]."""
    genesis = {
        "format": W.FORMAT, "hash_carrier": W.HASH_CARRIER, "lineage_id": lineage_id or os.urandom(16).hex(),
        "organism_key_id": organism.key_id, "sdkp": list(sdkp0),
        "witnesses": [dict(h) for h in holders], "successors": [dict(s) for s in successors],
        "terrain": {"encoding": tilt, "id": terrain_id(tilt)},
    }
    return {"genesis": genesis, "entries": []}, principal.authorize_genesis(genesis)


# --------------------------------------------------------------------------
# A trail: the witness to one pass, laid at its coordinates [BRIEF][GATE]
# --------------------------------------------------------------------------
def head0(genesis) -> str:
    return W.H("trail0", bytes.fromhex(W.genesis_hash(genesis)))


def trail_of(lineage_id, index, parent, entry, checkpoint, tilt, sdkp) -> dict:
    return {"format": FORMAT, "lineage": lineage_id, "index": index, "parent": parent, "entry": entry["biography_hash"],
            "checkpoint": checkpoint, "terrain": terrain_id(tilt), "sdkp": list(sdkp), "decision": "ALLOW"}


def head_of(parent: str, trail: dict) -> str:
    """[GATE] h_i = H(h_(i-1), canonical(entry_i)). A hash identifies bytes. It approves nothing."""
    return W.H("trail", bytes.fromhex(parent), W.canon(trail))


# --------------------------------------------------------------------------
# The walk and the retrace: what anyone can work out alone
# --------------------------------------------------------------------------
def _roles(entry):
    proposal = entry["proposal"]
    if entry["kind"] == "witness_change" and any(seat["carrier"] != HOLDER for seat in proposal["witnesses"]):
        return "seat-not-a-holder"
    if entry["kind"] == "succession_constitution" and any(heir["carrier"] == HOLDER for heir in proposal["successors"]):
        return "holder-may-not-authorize"
    if entry["kind"] == "succession" and proposal["new_principal"]["carrier"] == HOLDER:
        return "holder-may-not-authorize"
    return None


def retrace(lineage, genesis_authorization, terrain_rules, peers=None):
    """Walk a carried copy under the v0.2 constitution, with nothing from a
    witness in it, and work out where every trail must lie.
    Returns (ok, reason, index, state, heads, coordinates)."""
    bad = lambda reason, index=None: (False, reason, index, None, [], [])      # noqa: E731
    try:
        if not W._shape_lineage(lineage):
            return bad("malformed")
        genesis = lineage["genesis"]
        ok, reason = W.verify_external(genesis_authorization, genesis)
        if not ok:
            return bad(reason)
        tilt = tilt_of(genesis)
        if tilt is None:
            return bad("terrain-unknown")
        if genesis_authorization["carrier"] == HOLDER or any(heir["carrier"] == HOLDER for heir in genesis["successors"]):
            return bad("holder-may-not-authorize")
        if any(seat["carrier"] != HOLDER for seat in genesis["witnesses"]):
            return bad("seat-not-a-holder")
        state = W.initial_state(genesis, genesis_authorization)
        heads, coordinates = [head0(genesis)], []
        for index, entry in enumerate(lineage["entries"]):
            if not isinstance(entry, dict) or entry.get("commit") is not None:   # RULING: nothing a witness says is carried
                return bad("witness-statement-carried", index)
            previous = state["sdkp"]
            ok, reason, state = W.step(state, entry, terrain_rules, peers, check_commit=False)
            if not ok:
                return bad(reason, index)
            reason = _roles(entry)
            if reason is not None:
                return bad(reason, index)
            sdkp = ENCODINGS[tilt][0](previous, entry)
            heads.append(head_of(heads[-1], trail_of(state["lineage_id"], index + 1, heads[-1], entry, state["cp_hash"], tilt, sdkp)))
            coordinates.append(sdkp)
        return True, "ok", None, state, heads, coordinates
    except Exception as exc:
        return bad("malformed:" + type(exc).__name__)


def walk5(lineage, genesis_authorization, terrain_rules, peers=None):
    """WELL-FORMED or not. It says the outside grants are in order. It says
    nothing about whether anything was witnessed."""
    ok, reason, index, _state, _heads, _coordinates = retrace(lineage, genesis_authorization, terrain_rules, peers)
    return ok, reason, index


# --------------------------------------------------------------------------
# A holder: where trails lie [GATE]
# --------------------------------------------------------------------------
class Channel:
    """[GATE] A reader's pinned way of asking one holder. The secret is shared
    by the two ends, so an answer shows something to this reader and can show
    nothing to anyone else: either end could have made it."""

    def __init__(self, pin, secret, wire):
        self.pin, self._secret, self._wire = pin, secret, wire

    def tag(self, reply) -> str:
        return hmac.new(self._secret, W.canon(reply), hashlib.sha256).hexdigest()

    def ask(self, lineage_id, at):
        challenge = os.urandom(16).hex()
        got = self._wire(lineage_id, challenge, sorted(at))
        if not (isinstance(got, tuple) and len(got) == 2 and isinstance(got[0], dict)):
            return None
        reply, tag = got
        if not (isinstance(tag, str) and hmac.compare_digest(tag, self.tag(reply))):   # RULE channel
            return None
        if reply.get("challenge") != challenge or reply.get("lineage") != lineage_id:  # a fresh answer to this question
            return None
        return reply


class Holder(L.WitnessNode):
    """A place where trails lie. It checks every pass for itself against the
    outside grant, keeps the record, answers when asked, and signs nothing.
    It still runs the Humble Seed v0.7.1 exact-successor witness, unmodified."""

    def __init__(self, node_id, ledger_dir, terrain_rules, peers=None):
        super().__init__(node_id, "ed25519", ledger_dir, terrain_rules, peers)
        self._private = None                      # the v0.2 node made a key. A holder keeps none.
        self.carrier = HOLDER
        self.pin = os.urandom(16).hex()           # its identity, provisioned from outside [GATE]
        self._path = Path(ledger_dir) / f"{node_id}.json"
        self.founding, self.journal, self.heads, self.dust, self.mode, self.how = {}, {}, {}, {}, {}, {}

    @property
    def public(self) -> dict:
        return {"id": self.id, "carrier": HOLDER, "pub": self.pin}

    # -- founding ----------------------------------------------------------------
    def enroll(self, genesis, genesis_authorization):
        if tilt_of(genesis) is None:
            return False, "terrain-unknown"
        ok, reason = super().enroll(genesis, genesis_authorization)
        if ok:
            lid = genesis["lineage_id"]
            self.founding[lid] = (copy.deepcopy(genesis), dict(genesis_authorization))
            self.journal[lid], self.heads[lid], self.dust[lid], self.how[lid] = [], [head0(genesis)], [], []
            self.mode[lid] = "SERVING"
        return ok, reason

    # -- one pass ------------------------------------------------------------------
    def _coordinates(self, lid, previous, entry):
        return ENCODINGS[tilt_of(self.founding[lid][0])][0](previous, entry)

    def _append(self, lid, before, after, entry, how):
        sdkp = self._coordinates(lid, before["sdkp"], entry)
        parent = self.heads[lid][-1]
        trail = trail_of(lid, len(self.journal[lid]) + 1, parent, entry, after["cp_hash"], tilt_of(self.founding[lid][0]), sdkp)
        head = head_of(parent, trail)
        self.journal[lid].append({"trail": trail, "head": head, "entry": copy.deepcopy(entry)})   # [GATE] full entry bodies
        self.heads[lid].append(head)
        self.dust[lid].append({"sdkp": sdkp, "crossed": True, "reason": "ok"})                    # [TERR] deposits never decay
        self.how[lid].append(how)
        self.states[lid] = after
        self.recorded[lid].append(after["cp_hash"])

    def _refuse(self, lid, entry, reason):
        """[BRIEF] preserve errors as well. Rusty, 22 Nov: proposals not accepted
        become part of the terrain. A refused pass leaves dust and no trail."""
        try:
            sdkp = self._coordinates(lid, self.states[lid]["sdkp"], entry)
        except Exception:
            return
        self.dust[lid].append({"sdkp": sdkp, "crossed": False, "reason": reason})

    def _stored(self, lid, entry):
        for index, row in enumerate(self.journal.get(lid, []), start=1):
            if row["entry"] == entry:
                return index
        return None

    def _reply(self, lid, index):
        return {"node": self.id, "index": index, "head": self.heads[lid][index]}

    def record(self, lid, entry):
        """Record one pass. Returns (reply, reason). The reply is a live answer
        about this holder's own state, not a certificate [GATE]."""
        if self.down or lid not in self.journal:
            return None, "down" if self.down else "not-enrolled"
        if self.mode[lid] != "SERVING":
            return None, "mode:" + self.mode[lid]
        index = self._stored(lid, entry)
        if index is not None:
            return self._reply(lid, index), "already-stored"                    # [GATE] duplicate storage, never a new use
        before = self.states[lid]
        ok, reason, after = self._judge(lid, entry)                             # the v0.2 constitution, and the exact successor
        if not ok:
            self._refuse(lid, entry, reason)
            return None, reason
        self.kernel_witness.record(self._kernel_checkpoint(after["cp"]))
        self._append(lid, before, after, entry, "live")
        return self._reply(lid, len(self.journal[lid])), "ok"

    def commit(self, lineage_id, entry):
        raise RuntimeError("a holder does not sign")

    def attest_silence(self, lineage_id, tip_hash):
        return None                               # NOT BUILT: a statement of silence cannot be carried

    def sync(self, lineage) -> None:
        return None                               # [GATE] never catch up from a history the gate supplies

    def catch_up(self, lineage, genesis_authorization):
        return False, "gate-supplied-history"

    # -- catching up from a peer -------------------------------------------------------
    def follow(self, lid, entry):
        """Take one entry from a peer's journal: re-derive it from the outside
        grant it carries, then keep it. [GATE] Copying establishes that it is
        held in common now. It is not proof of anything earlier."""
        before = self.states.get(lid)
        if before is None:
            return False, "not-enrolled"
        ok, reason, after = W.step(before, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return False, reason
        try:
            self.kernel_witness.record(self._kernel_checkpoint(after["cp"]))
        except L.KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0]
        self._append(lid, before, after, entry, "repair")
        return True, "ok"

    def tip(self, lid):
        return len(self.journal[lid]), self.heads[lid][-1]

    def head_at(self, lid, index):
        heads = self.heads.get(lid, [])
        return heads[index] if type(index) is int and 0 <= index < len(heads) else None

    def rejoin(self, lid, peers) -> str:
        """[GATE] Compare with every reachable peer directly, then catch up
        from the one furthest ahead. Returns this holder's mode."""
        if self.down or lid not in self.journal:
            return "down"
        ahead = None
        for peer in peers:
            if peer is self or peer.down or lid not in peer.journal:
                continue
            low = min(self.tip(lid)[0], peer.tip(lid)[0])
            if self.head_at(lid, low) != peer.head_at(lid, low):   # RULE prefix
                self.mode[lid] = "QUARANTINE"                      # two versions: stop, and wait for an outside decision
                return self.mode[lid]
            if peer.mode[lid] == "SERVING" and (ahead is None or peer.tip(lid)[0] > ahead.tip(lid)[0]):
                ahead = peer
        if self.mode[lid] == "QUARANTINE":
            return self.mode[lid]
        if ahead is not None and ahead.tip(lid)[0] > self.tip(lid)[0]:   # RULE catch-up
            self.mode[lid] = "RECOVERING"
            for row in ahead.journal[lid][self.tip(lid)[0]:]:
                ok, _reason = self.follow(lid, row["entry"])
                if not ok:
                    return self.mode[lid]
            if self.tip(lid) != ahead.tip(lid):
                return self.mode[lid]
        self.mode[lid] = "SERVING"
        return self.mode[lid]

    # -- its own link check ----------------------------------------------------------------
    def check(self, lid) -> bool:
        """Rebuild this journal from its founding: every entry re-derived from
        the outside grant it carries, every trail and every head."""
        try:
            genesis, authorization = self.founding[lid]
            state, parent, tilt = W.initial_state(genesis, authorization), head0(genesis), tilt_of(genesis)
            if self.heads[lid][0] != parent or len(self.heads[lid]) != len(self.journal[lid]) + 1:
                return False
            for index, row in enumerate(self.journal[lid], start=1):
                if set(row) != {"trail", "head", "entry"}:
                    return False
                previous = state["sdkp"]
                ok, _reason, state = W.step(state, row["entry"], self.terrain_rules, self.peers, check_commit=False)
                if not ok:
                    return False
                trail = trail_of(lid, index, parent, row["entry"], state["cp_hash"], tilt, ENCODINGS[tilt][0](previous, row["entry"]))
                parent = head_of(parent, trail)
                if row["trail"] != trail or row["head"] != parent or self.heads[lid][index] != parent:
                    return False
            return True
        except Exception:
            return False

    # -- being asked -----------------------------------------------------------------------
    def answer(self, lid, challenge, at):
        """What this holder holds, now [GATE: a live state observation]."""
        if self.down or lid not in self.journal:
            return None
        n, head = self.tip(lid)
        return {"challenge": challenge, "lineage": lid, "n": n, "head": head, "mode": self.mode[lid],
                "at": {str(index): self.head_at(lid, index) for index in at}}

    def open_channel(self) -> Channel:
        secret = os.urandom(32)

        def wire(lid, challenge, at):
            reply = self.answer(lid, challenge, at)
            return None if reply is None else (reply, hmac.new(secret, W.canon(reply), hashlib.sha256).hexdigest())

        return Channel(self.pin, secret, wire)

    # -- the rollback model ---------------------------------------------------------------------
    def snapshot(self):
        state = (self.founding, self.journal, self.heads, self.dust, self.mode, self.how, self.states, self.recorded)
        return copy.deepcopy(state), self._path.read_text(encoding="utf-8")

    def restore(self, snapshot) -> None:
        """Put back to an older, valid state: journal and kernel witness file
        together. The holder cannot know this happened."""
        (self.founding, self.journal, self.heads, self.dust, self.mode, self.how, self.states,
         self.recorded) = copy.deepcopy(snapshot[0])
        self._path.write_text(snapshot[1], encoding="utf-8")
        self.kernel_witness = L.KERNEL.OwnerWitness(self._path)


def topography(holder, lid) -> collections.Counter:
    """All the trails added together, as one holder holds them: how much lies
    at each set of four coordinates. Refused passes are in it too."""
    return collections.Counter(tuple(row["sdkp"]) for row in holder.dust.get(lid, []))


def volume(holder, lid) -> int:
    """[CHIP] Age is biographical volume: how many trails have been laid. No clock."""
    return len(holder.journal.get(lid, []))


# --------------------------------------------------------------------------
# The Keeper: one pass  [READING: see the module docstring]
# --------------------------------------------------------------------------
class Keeper:
    """It carries one outside grant through the terrain, leaves a trail at
    each holder that records it, and is spent. It has no key. It passes once.
    States [GATE]: AVAILABLE, then REFUSED, or RESERVED and then SPENT (or LOST,
    if every holder that recorded it was put back before it became joint)."""

    def __init__(self, lid, entry):
        self.lid, self.entry, self.state = lid, entry, "AVAILABLE"
        self.index, self.laid, self.refused = None, [], {}

    def travel(self, holders):
        if self.state != "AVAILABLE":
            raise RuntimeError("a Keeper passes once")
        for holder in holders:
            reply, reason = holder.record(self.lid, self.entry)
            if reply is None:
                self.refused[holder.id] = reason
            else:
                self.laid.append(holder.id)
                self.index = reply["index"]
        self.state = "RESERVED" if self.laid else "REFUSED"
        return self


class Ledger:
    """The holders of one community."""

    def __init__(self, holders):
        self.nodes = {holder.id: holder for holder in holders}
        self.keepers = {}

    def enroll(self, genesis, genesis_authorization) -> bool:
        results = [self.nodes[seat["id"]].enroll(genesis, genesis_authorization)
                   for seat in genesis["witnesses"] if seat["id"] in self.nodes]
        return sum(1 for ok, _reason in results if ok) >= QUORUM

    def present(self, seat_ids, lid):
        return [self.nodes[i] for i in seat_ids if i in self.nodes and not self.nodes[i].down]

    def reconcile(self, seat_ids, lid) -> None:
        """[GATE] peer-driven: holders compare with each other, never through the gate."""
        present = self.present(seat_ids, lid)
        founded = next((h for h in present if lid in h.journal), None)
        for holder in present:
            if lid not in holder.journal and founded is not None:      # a holder the outside has newly seated
                holder.enroll(*founded.founding[lid])
        for holder in present:
            holder.rejoin(lid, present)

    def joint(self, seat_ids, lid, index, claimed=()) -> int:
        """How many seated holders hold the same trail at this index, found by
        looking at each one. `claimed` is what a gate says it was told."""
        heads = [holder.head_at(lid, index) for holder in self.present(seat_ids, lid)]
        best = max((heads.count(head) for head in set(heads) if head is not None), default=0)
        return best   # RULE direct

    def pass_(self, seat_ids, lid, entry, claimed=()):
        """One Keeper's one pass. Returns the Keeper."""
        self.reconcile(seat_ids, lid)
        key = (lid, entry.get("biography_hash"))
        keeper = self.keepers.get(key)
        if keeper is not None and keeper.state == "RESERVED":
            laid = [self.nodes[i] for i in keeper.laid]
            if all(not h.down for h in laid) and not any(h._stored(lid, entry) for h in laid):
                keeper.state = "LOST"                                  # [GATE] the only copies are gone; it never authorized anything
        if keeper is None or keeper.state in ("REFUSED", "LOST"):
            keeper = self.keepers[key] = Keeper(lid, entry)
            keeper.travel([h for h in self.present(seat_ids, lid) if h.mode.get(lid) == "SERVING"])
        if keeper.state == "RESERVED" and self.joint(seat_ids, lid, keeper.index, claimed) >= QUORUM:
            keeper.state = "SPENT"                                     # [GATE] jointly recorded: the one use is used
        return keeper


# --------------------------------------------------------------------------
# The gate [GATE][V02]
# --------------------------------------------------------------------------
class Gate(L.AuthorizationGate):
    """Fail-closed. ACCEPT, HOLD, DWELL, REJECT. Nothing is handed back before
    the joint record [GATE I3]."""

    def __init__(self, lineage, genesis_authorization, terrain_rules, ledger, peers=None):
        ok, reason, _index, state, _heads, _coordinates = retrace(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            raise ValueError("gate refuses to stand on a lineage that does not walk: " + reason)
        self.lineage, self.authorization, self.terrain_rules, self.pcl, self.peers = lineage, genesis_authorization, terrain_rules, ledger, peers
        self.state, self._window_tip, self.last, self.pending = state, None, None, None

    def _commit(self, kind, proposal, sdkp, token):
        if self.pending is not None:                                   # [GATE] a slot is reserved: new proposals wait
            waiting = self.pcl.pass_(self.witness_ids(), self.lineage_id, self.pending.entry)
            if waiting.state == "RESERVED":
                return "HOLD", "a pass is pending for this slot"
            self.pending = None
            self.recover()
        entry = {"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token, "commit": None, "biography_hash": W.ZERO}
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        ok, reason, _state = W.step(self.state, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return "REJECT", reason
        keeper = self.last = self.pcl.pass_(self.witness_ids(), self.lineage_id, entry)
        if keeper.state != "SPENT":   # RULE record-before-hand-back
            if keeper.state == "RESERVED":
                self.pending = keeper
                return "HOLD", f"{len(keeper.laid)} of {W.WITNESSES} hold it"
            return "REJECT", "refused:" + ",".join(sorted(set(keeper.refused.values())) or ["no-holder"])
        ok, reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers, check_commit=False)   # the final live check
        if not ok:
            return "REJECT", reason
        self.lineage["entries"].append(entry)
        self.state, self._window_tip = new_state, None
        return "ACCEPT", "ok"

    def recover(self) -> int:
        """The gate's own copy catches up from the holders. [GATE] Recovery
        hands nothing back; the gate's own backup is never the authority."""
        seats, lid, added = self.witness_ids(), self.lineage_id, 0
        self.pcl.reconcile(seats, lid)
        while True:
            _ok, _reason, _index, _state, heads, _coordinates = retrace(self.lineage, self.authorization, self.terrain_rules, self.peers)
            n = len(self.lineage["entries"])
            rows = [h.journal[lid][n] for h in self.pcl.present(seats, lid) if h.head_at(lid, n) == heads[n] and len(h.journal[lid]) > n]
            counts = collections.Counter(row["head"] for row in rows)
            if not counts or counts.most_common(1)[0][1] < QUORUM:
                return added
            entry = next(row["entry"] for row in rows if row["head"] == counts.most_common(1)[0][0])
            ok, _reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers, check_commit=False)
            if not ok:
                return added
            self.lineage["entries"].append(copy.deepcopy(entry))
            self.state, self._window_tip, added = new_state, None, added + 1


# --------------------------------------------------------------------------
# The reader: asks, and keeps its own readings [RULING][BRIEF]
# --------------------------------------------------------------------------
class Reader:
    """It can walk a copy alone. Whether the copy was witnessed it can learn
    only by asking the holders it has a pinned channel to. Every reading is
    kept as an event of the reader's own, tied to the unchanged story."""

    def __init__(self, channels):
        self.channels = dict(channels)            # pin -> Channel, provisioned from outside
        self.journal = []

    def _seen(self, lid) -> dict:
        """For each holder, the longest run of heads this reader has itself
        found it holding, in its own earlier readings."""
        most = {}
        for reading in self.journal:
            if reading["lineage"] == lid:
                for pin, heads in reading["saw"].items():
                    if len(heads) > len(most.get(pin, [])):
                        most[pin] = heads
        return most

    def read(self, lineage, genesis_authorization, terrain_rules, peers=None, keep=True):
        ok, reason, index, state, heads, _coordinates = retrace(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            return "INVALID", reason if index is None else f"{reason}@{index}"
        lid, n = lineage["genesis"]["lineage_id"], len(lineage["entries"])
        ever = [seat["pub"] for seat in lineage["genesis"]["witnesses"]]
        for entry in lineage["entries"]:
            if entry["kind"] == "witness_change":
                ever += [seat["pub"] for seat in entry["proposal"]["witnesses"] if seat["pub"] not in ever]
        seated = {seat["pub"] for seat in state["witnesses"]}
        before = self._seen(lid)
        trace = {name: [] for name in ("corresponds", "ahead", "absent", "conflicts", "rewrote", "less", "stopped", "silent")}
        saw = {}
        for pin in ever:                           # the genesis is the reader's own anchor, so its holders are always asked
            channel = self.channels.get(pin)
            if channel is None:
                continue
            known = before.get(pin, [])
            reply = channel.ask(lid, {n} | ({len(known) - 1} if known else set()))
            if reply is None:
                trace["silent"].append(pin)
                continue
            held = reply["n"]
            at = lambda i: reply["head"] if i == held else reply["at"].get(str(i))    # noqa: E731
            if known:                              # [GATE] against what this reader saw it hold before
                low = min(held, len(known) - 1)
                if at(low) != known[low]:
                    trace["rewrote"].append(pin)   # it holds another trail where this reader once found one
                elif held < len(known) - 1:
                    trace["less"].append(pin)      # shorter than before, and a prefix of it: put back, not rewritten
            low = min(held, n)
            if at(low) != heads[low]:
                trace["conflicts"].append(pin)     # another trail lies where this story's trail should be
            else:
                saw[pin] = heads[:low + 1]
                trace["corresponds" if held == n else ("ahead" if held > n else "absent")].append(pin)
            if reply["mode"] == "QUARANTINE":
                trace["stopped"].append(pin)
        count = lambda name: sum(1 for pin in trace[name] if pin in seated)      # noqa: E731
        answered = len(ever) and any(trace[name] for name in trace if name != "silent")
        if trace["conflicts"] or trace["rewrote"] or trace["stopped"]:   # RULE two-versions
            verdict, question = "QUARANTINE", "which history is the lineage: that needs a decision from outside"
        elif count("corresponds") >= QUORUM:
            verdict, question = "WITNESSED", ""
        elif count("ahead") >= QUORUM:
            verdict, question = "BEHIND", "what was laid after this copy"
        elif not answered:
            verdict, question = "WELL-FORMED", "whom can I ask"
        else:
            verdict, question = "HOLD", "who else holds this"
        if keep:                                   # [BRIEF] the reading is a new event, tied to the unchanged story
            self.journal.append({"lineage": lid, "story": heads[-1], "n": n,
                                 "stood": {"could_ask": [p for p in ever if p in self.channels], "readings_before": len(self.journal)},
                                 "saw": saw, "trace": trace, "question": question, "verdict": verdict})
        detail = ", ".join(f"{name} {len(pins)}" for name, pins in trace.items() if pins) or "no holder could be asked"
        return verdict, detail


# --------------------------------------------------------------------------
# A small community, and one lineage it keeps
# --------------------------------------------------------------------------
class World:
    def __init__(self):
        self.terrain_rules, self.peers = W.TerrainRules(min_axes=2), {}
        self.ledger_dir = L.new_ledger_dir()
        self.holders = [Holder(f"k{n}", self.ledger_dir, self.terrain_rules, self.peers) for n in range(1, 5)]
        self.ledger = Ledger(self.holders)

    def reader(self, reach=None) -> Reader:
        """OPEN: who gives a reader its channels. Here: provisioned from outside."""
        return Reader({holder.pin: holder.open_channel() for holder in (self.holders if reach is None else reach)})


class Kept:
    def __init__(self, world, auth_carrier="ed25519", heir_carrier=None, tilt="alpha", sdkp0=(1, 1, 0, 0), lineage_id=None,
                 principal=None, organism=None):
        self.world = world
        self.P, self.O, self.D = principal or L.ExternalPrincipal(auth_carrier), organism or L.Organism(), L.DwellingMedium()
        self.heir = L.ExternalPrincipal(heir_carrier) if heir_carrier else None
        self.lineage, self.auth = found(self.P, self.O, sdkp0, [h.public for h in world.holders],
                                        [self.heir.public] if self.heir else [], tilt, lineage_id)
        self.id = self.lineage["genesis"]["lineage_id"]
        if not world.ledger.enroll(self.lineage["genesis"], self.auth):
            raise RuntimeError("the holders did not enroll the lineage")
        self.gate = Gate(self.lineage, self.auth, world.terrain_rules, world.ledger, world.peers)
        self.n = 1

    def grow(self, sdkp=None):
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, list(sdkp) if sdkp else [self.n, self.n, 0, 0])
