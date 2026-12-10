#!/usr/bin/env python3
"""
MLAA v0.6 -- the story keeps its refusals.

v0.5 with four rulings applied, and nothing else changed. v0.5 stays as it
was, in its own files. Each change below is marked R1..R4 in the code.

Rusty McMurray, 9 December 2026, on the four questions the second seat's
check left open: "You rule on 1-4 and make note. You know where we need to
be." So these four are the BUILDER'S rulings, made by his leave. They are his
to replace.

  R1  His ruling of 22 November governs MLAA: "Proposals not accepted, shut
      off at that moment and become a part of the terrain. Nothing to clear."
      A refused proposal leaves dwelling when its refusal is jointly
      recorded, and the refusal lies in the topography at its coordinates.
  R2  A refusal is journaled, a DENY, when the outside authority in force
      really granted exactly this entry at exactly this tip and the
      constitution refuses it. Any other refused thing is a malformed
      proposal: turned away, journaled nowhere. [GATE] "Invalid grants can be
      recorded as policy DENYs; a claimed ALLOW with invalid evidence is
      refused as a malformed proposal."
  R3  A DENY reaches the holders as a pass like any other. Each holder
      re-derives it [GATE: "Both witnesses rederive ALLOW/DENY"], it is one
      record in the one chain [GATE: the canonical body carries
      "decision/reason"], and the gate says REJECT only after the joint record.
  R4  A reader keeps every reading, a refused one too. [BRIEF] "Preserve
      errors as well as successful crossings."

What follows from them, with no further choice in it:
  * The carried copy is the story in order: every entry the outside granted,
    crossed or refused. Nothing in the copy says which is which. Whoever
    walks it works that out, as with everything else in a copy.
  * A refusal moves nothing: position, tip and checkpoint stay where they were.
  * The uncommitted note a holder or the gate may keep about something it
    turned away is [GATE] "written separately" and "marked uncommitted".

READINGS by the builder that ARE choices (see the report):
  * Age (volume) counts crossings. A refusal is in the topography, not the age.
  * Only an authority grant can make a DENY. A refused succession or
    emergency act is turned away.
  * A turned-away submission leaves the proposal in dwelling: it was never judged.
  * The two readings carried from v0.5: the Keeper is the one pass; the two
    encodings are the builder's.

Carried from v0.5, unchanged: holders have no keys and sign nothing; a reader
has to ask; nothing a witness says is carried; joint record before hand-back;
one use; peer-driven rejoin; QUARANTINE on a differing prefix; the declared
limits. NOT BUILT, as before: deliveries between lineages; succession when
the authority is silent; sessions, fences, durability and boot; record
against effect. Each fails closed.

Pieces: [GATE] Soulshine Consent Gate v0.1.5. [TOPO] Topographic memory v0.4.
[CHIP] GRACE chip record. [TERR] Terrain line v1.4. [BRIEF] "The Story Stays
the Same". [V02] MLAA v0.2, frozen and imported unmodified.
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

FORMAT = "MLAA-0.6/trail"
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


def trail_of(lineage_id, index, parent, entry, checkpoint, tilt, sdkp, decision="ALLOW", reason="ok") -> dict:
    """[GATE] the canonical body carries decision/reason. A crossing and a refusal are records of one chain."""
    return {"format": FORMAT, "lineage": lineage_id, "index": index, "parent": parent, "entry": entry["biography_hash"],
            "checkpoint": checkpoint, "terrain": terrain_id(tilt), "sdkp": list(sdkp), "decision": decision, "reason": reason}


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


def granted(state, entry) -> bool:
    """R2. Did the outside authority in force grant exactly this entry, at
    exactly this tip? The frozen v0.2 checks (v0.1 s4 lines 1-3 and 5), asked
    on their own. Only an authority grant counts: an emergency token is
    unsigned and a successor's token is the successor's own word."""
    try:
        if not W._shape_entry(entry, need_commit=False):
            return False
        token = entry["token"]
        if token is None or not W._shape_token(token) or token["type"] != "authority" or state["principal"] is None:
            return False
        return bool(W._kind_matches_token(entry["kind"], token) and W._token_is_external(state, token)
                    and W._token_binds(token, state["prior_hash"], entry) and W._token_names_key_in_force(state, token)
                    and W._token_signature_verifies(state, token)
                    and entry["biography_hash"] == W.biography_hash(state["prior_hash"], entry))
    except Exception:
        return False


def judge(state, entry, terrain_rules, peers=None):
    """ALLOW, DENY, or neither. Anyone holding the state can work this out
    alone, and every party does [GATE]. Returns (decision, reason, new_state).

      ALLOW   the v0.2 constitution accepts it (and the v0.5 role rule).
      DENY    R2: the outside really granted it, here, and the constitution refuses it.
      None    a malformed proposal. It is turned away and journaled nowhere."""
    try:
        ok, reason, after = W.step(state, entry, terrain_rules, peers, check_commit=False)
        if ok:
            reason = _roles(entry)
            if reason is None:
                return "ALLOW", "ok", after
        if granted(state, entry):       # RULE deny-needs-grant
            return "DENY", reason, state
        return None, reason, state
    except Exception as exc:
        return None, "malformed:" + type(exc).__name__, state


TRACE = ("corresponds", "ahead", "absent", "conflicts", "rewrote", "less", "stopped", "silent")


def _lineage_id_of(lineage):
    try:
        lid = lineage["genesis"]["lineage_id"]
        return lid if isinstance(lid, str) else None
    except Exception:
        return None


def _fingerprint(thing):
    """What was handed over, named by its bytes. None if it has no canonical bytes."""
    try:
        return W.H("offered", W.canon(thing))
    except Exception:
        return None


def _retrace(lineage, genesis_authorization, terrain_rules, peers=None):
    """Walk a carried copy under the v0.2 constitution, with nothing from a
    witness in it, and work out where every record must lie. The copy carries
    the story in order: every entry the outside granted, the ones that crossed
    and the ones that were refused. Which is which is not written in the copy.
    The walk works it out.
    Returns (ok, reason, index, state, heads, coordinates, decisions)."""
    bad = lambda reason, index=None: (False, reason, index, None, [], [], [])      # noqa: E731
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
        heads, coordinates, decisions = [head0(genesis)], [], []
        for index, entry in enumerate(lineage["entries"]):
            if not isinstance(entry, dict) or entry.get("commit") is not None:   # RULING: nothing a witness says is carried
                return bad("witness-statement-carried", index)
            decision, reason, after = judge(state, entry, terrain_rules, peers)
            if decision is None:
                return bad(reason, index)
            sdkp = ENCODINGS[tilt][0](state["sdkp"], entry)
            checkpoint = (after if decision == "ALLOW" else state)["cp_hash"]
            heads.append(head_of(heads[-1], trail_of(state["lineage_id"], index + 1, heads[-1], entry, checkpoint, tilt, sdkp, decision, reason)))
            coordinates.append(sdkp)
            decisions.append((decision, reason))
            if decision == "ALLOW":
                state = after
        return True, "ok", None, state, heads, coordinates, decisions
    except Exception as exc:
        return bad("malformed:" + type(exc).__name__)


def retrace(lineage, genesis_authorization, terrain_rules, peers=None):
    """As v0.5: (ok, reason, index, state, heads, coordinates)."""
    return _retrace(lineage, genesis_authorization, terrain_rules, peers)[:6]


def story(lineage, genesis_authorization, terrain_rules, peers=None):
    """The decisions, in order: [(ALLOW|DENY, reason), ...]. Empty if the copy does not walk."""
    return _retrace(lineage, genesis_authorization, terrain_rules, peers)[6]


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
        self.founding, self.journal, self.heads, self.turned, self.mode, self.how = {}, {}, {}, {}, {}, {}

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
            self.journal[lid], self.heads[lid], self.turned[lid], self.how[lid] = [], [head0(genesis)], [], []
            self.mode[lid] = "SERVING"
        return ok, reason

    # -- one pass ------------------------------------------------------------------
    def _coordinates(self, lid, previous, entry):
        return ENCODINGS[tilt_of(self.founding[lid][0])][0](previous, entry)

    def _append(self, lid, before, after, entry, how, decision="ALLOW", reason="ok"):
        sdkp = self._coordinates(lid, before["sdkp"], entry)
        parent = self.heads[lid][-1]
        checkpoint = (after if decision == "ALLOW" else before)["cp_hash"]          # a refusal moves nothing: it lies at the state it met
        trail = trail_of(lid, len(self.journal[lid]) + 1, parent, entry, checkpoint, tilt_of(self.founding[lid][0]), sdkp, decision, reason)
        head = head_of(parent, trail)
        self.journal[lid].append({"trail": trail, "head": head, "entry": copy.deepcopy(entry)})   # [GATE] full entry bodies; [TERR] never decay
        self.heads[lid].append(head)
        self.how[lid].append(how)
        if decision == "ALLOW":
            self.states[lid] = after
            self.recorded[lid].append(after["cp_hash"])

    def _turn_away(self, lid, claim, reason):
        """R2 [GATE] A malformed proposal is turned away. The note is written
        apart and marked uncommitted: it is not in the journal, not in the
        topography, not told to a reader, and no rule reads it."""
        self.turned[lid].append({"uncommitted": True, "claim": list(claim), "reason": reason})
        return None, reason

    @property
    def dust(self) -> dict:
        """Every deposit, read off the journal: crossings and refusals. There
        is no second list to keep in step with it."""
        return {lid: [{"sdkp": list(row["trail"]["sdkp"]), "crossed": row["trail"]["decision"] == "ALLOW", "reason": row["trail"]["reason"]}
                      for row in rows] for lid, rows in self.journal.items()}

    def _stored(self, lid, entry):
        for index, row in enumerate(self.journal.get(lid, []), start=1):
            if row["entry"] == entry:
                return index
        return None

    def _reply(self, lid, index):
        return {"node": self.id, "index": index, "head": self.heads[lid][index]}

    def _derive(self, lid, entry):
        """ALLOW, DENY or neither, worked out by this holder alone [GATE: both witnesses rederive ALLOW/DENY]."""
        decision, reason, _after = judge(self.states[lid], entry, self.terrain_rules, self.peers)
        if decision != "ALLOW":
            return decision, reason, None
        ok, reason, after = self._judge(lid, entry)                 # frozen v0.2: adds the operator's approval and the exact-successor witness
        return ("ALLOW", "ok", after) if ok else (None, reason, None)

    def record(self, lid, entry, claim=("ALLOW", "ok"), slot=None):
        """Record one pass. Returns (reply, reason). The reply is a live answer
        about this holder's own state, not a certificate [GATE]. `slot` is the
        index and parent head the carrier says this record takes."""
        if self.down or lid not in self.journal:
            return None, "down" if self.down else "not-enrolled"
        if self.mode[lid] != "SERVING":
            return None, "mode:" + self.mode[lid]
        claim = tuple(claim)
        index = self._stored(lid, entry)
        if index is not None:
            kept = self.journal[lid][index - 1]["trail"]
            if (kept["decision"], kept["reason"]) != claim:
                return self._turn_away(lid, claim, "stored-otherwise")          # a refusal cannot be carried again as a crossing, nor the reverse
            if slot is not None and slot[0] != index:
                return self._turn_away(lid, claim, "stored-at-another-slot")
            return self._reply(lid, index), "already-stored"                    # [GATE] duplicate storage, never a new use
        if slot is None and claim[0] == "DENY":
            return self._turn_away(lid, claim, "refusal-names-no-slot")         # a grant pins a crossing to its slot. Nothing pins a refusal but its slot.
        if slot is not None and (len(self.journal[lid]) + 1, self.heads[lid][-1]) != tuple(slot):   # RULE slot
            return self._turn_away(lid, claim, "not-at-this-slot")              # [GATE] "checks its parent/index"
        before = self.states[lid]
        decision, reason, after = self._derive(lid, entry)
        if decision is None:
            return self._turn_away(lid, claim, reason)                          # R2: no grant in force for exactly this, here
        if (decision, reason) != claim:                                         # RULE rederive
            return self._turn_away(lid, claim, reason if decision == "DENY" else "claimed-deny-derives-allow")
        if decision == "ALLOW":
            self.kernel_witness.record(self._kernel_checkpoint(after["cp"]))
        self._append(lid, before, after, entry, "live", decision, reason)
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
        grant it carries, crossing or refusal, then keep it. [GATE] Copying
        establishes that it is held in common now. It is not proof of anything earlier."""
        before = self.states.get(lid)
        if before is None:
            return False, "not-enrolled"
        decision, reason, after = judge(before, entry, self.terrain_rules, self.peers)
        if decision is None:
            return False, reason
        if decision == "ALLOW":
            try:
                self.kernel_witness.record(self._kernel_checkpoint(after["cp"]))
            except L.KERNEL.RollbackDetected as refusal:
                return False, "witness: " + str(refusal).split(":")[0]
        self._append(lid, before, after, entry, "repair", decision, reason)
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
        the outside grant it carries, every decision, every record, every head."""
        try:
            genesis, authorization = self.founding[lid]
            state, parent, tilt = W.initial_state(genesis, authorization), head0(genesis), tilt_of(genesis)
            if self.heads[lid][0] != parent or len(self.heads[lid]) != len(self.journal[lid]) + 1:
                return False
            for index, row in enumerate(self.journal[lid], start=1):
                if set(row) != {"trail", "head", "entry"}:
                    return False
                decision, reason, after = judge(state, row["entry"], self.terrain_rules, self.peers)
                if decision is None:
                    return False
                trail = trail_of(lid, index, parent, row["entry"], (after if decision == "ALLOW" else state)["cp_hash"], tilt,
                                 ENCODINGS[tilt][0](state["sdkp"], row["entry"]), decision, reason)
                parent = head_of(parent, trail)
                if row["trail"] != trail or row["head"] != parent or self.heads[lid][index] != parent:
                    return False
                if decision == "ALLOW":
                    state = after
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
        state = (self.founding, self.journal, self.heads, self.turned, self.mode, self.how, self.states, self.recorded)
        return copy.deepcopy(state), self._path.read_text(encoding="utf-8")

    def restore(self, snapshot) -> None:
        """Put back to an older, valid state: journal and kernel witness file
        together. The holder cannot know this happened."""
        (self.founding, self.journal, self.heads, self.turned, self.mode, self.how, self.states,
         self.recorded) = copy.deepcopy(snapshot[0])
        self._path.write_text(snapshot[1], encoding="utf-8")
        self.kernel_witness = L.KERNEL.OwnerWitness(self._path)


def topography(holder, lid) -> collections.Counter:
    """All the records added together, as one holder holds them: how much lies
    at each set of four coordinates. Crossings and refusals both (R1). It is
    worked out from the journal, so it is exactly as sound as the journal."""
    return collections.Counter(tuple(row["trail"]["sdkp"]) for row in holder.journal.get(lid, []))


def volume(holder, lid) -> int:
    """[CHIP] Age is biographical volume: how many crossings have been made. No clock.
    READING: a refusal is in the topography and is not counted in the age."""
    return sum(1 for row in holder.journal.get(lid, []) if row["trail"]["decision"] == "ALLOW")


def refusals(holder, lid) -> int:
    return sum(1 for row in holder.journal.get(lid, []) if row["trail"]["decision"] == "DENY")

# --------------------------------------------------------------------------
# The Keeper: one pass  [READING: see the module docstring]
# --------------------------------------------------------------------------
class Keeper:
    """It carries one outside grant through the terrain, leaves a record at
    each holder that keeps it, and is spent. It has no key. It passes once.
    What it leaves is a crossing (ALLOW) or a refusal (DENY): each holder works
    out which for itself [GATE]. States: AVAILABLE, then REFUSED, or RESERVED
    and then SPENT (or LOST, if every holder that recorded it was put back
    before it became joint)."""

    def __init__(self, lid, entry, claim=("ALLOW", "ok"), slot=None):
        self.lid, self.entry, self.claim, self.state = lid, entry, tuple(claim), "AVAILABLE"
        self.slot = None if slot is None else tuple(slot)     # [GATE] the entry names its index and its parent
        self.index, self.laid, self.refused = None, [], {}

    def travel(self, holders):
        if self.state != "AVAILABLE":
            raise RuntimeError("a Keeper passes once")
        for holder in holders:
            reply, reason = holder.record(self.lid, self.entry, self.claim, self.slot)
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

    def pass_(self, seat_ids, lid, entry, claimed=(), claim=("ALLOW", "ok"), slot=None):
        """One Keeper's one pass. Returns the Keeper. `claim` is what the
        carrier says the pass is, and `slot` where it says it goes; each
        holder checks both for itself."""
        self.reconcile(seat_ids, lid)
        key, claim = (lid, entry.get("biography_hash")), tuple(claim)
        keeper = self.keepers.get(key)
        if keeper is not None and keeper.claim != claim and keeper.state in ("RESERVED", "SPENT"):
            other = Keeper(lid, entry, claim, slot)                    # the same grant, carried as something else:
            return other.travel([h for h in self.present(seat_ids, lid) if h.mode.get(lid) == "SERVING"])   # each holder answers for itself
        if keeper is not None and keeper.state == "RESERVED":
            laid = [self.nodes[i] for i in keeper.laid]
            if all(not h.down for h in laid) and not any(h._stored(lid, entry) for h in laid):
                keeper.state = "LOST"                                  # [GATE] the only copies are gone; it never authorized anything
        if keeper is None or keeper.state in ("REFUSED", "LOST"):
            keeper = self.keepers[key] = Keeper(lid, entry, claim, slot)
            keeper.travel([h for h in self.present(seat_ids, lid) if h.mode.get(lid) == "SERVING"])
        if keeper.state == "RESERVED" and self.joint(seat_ids, lid, keeper.index, claimed) >= QUORUM:
            keeper.state = "SPENT"                                     # [GATE] jointly recorded: the one use is used
        return keeper


# --------------------------------------------------------------------------

# The gate [GATE][V02]
# --------------------------------------------------------------------------
class Gate(L.AuthorizationGate):
    """Fail-closed. ACCEPT, HOLD, DWELL, REJECT. Nothing is handed back before
    the joint record [GATE I3]. In v0.6 that holds for a refusal too (R3)."""

    def __init__(self, lineage, genesis_authorization, terrain_rules, ledger, peers=None):
        ok, reason, _index, state, _heads, _coordinates = retrace(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            raise ValueError("gate refuses to stand on a lineage that does not walk: " + reason)
        self.lineage, self.authorization, self.terrain_rules, self.pcl, self.peers = lineage, genesis_authorization, terrain_rules, ledger, peers
        self.state, self._window_tip, self.last, self.pending = state, None, None, None
        self.turned = []                           # [GATE] diagnostics, written apart and marked uncommitted. No rule reads them.
        self._shut, self._waiting = False, {}

    def submit(self, dwelling, pid, token):
        self._shut, before = False, self.pending
        verdict = super().submit(dwelling, pid, token)      # frozen v0.2: lets the proposal out of dwelling on ACCEPT
        if verdict[0] == "HOLD" and self.pending is not None and self.pending is not before:
            self._waiting[self.pending.entry["biography_hash"]] = (dwelling, pid)
        if verdict[0] == "REJECT" and self._shut:           # RULE shut-off
            dwelling.release(pid)                           # R1: not accepted, shut off at that moment
        self._settle()
        return verdict

    def _settle(self) -> None:
        """R1 'Nothing to clear': a proposal that waited, and whose pass has
        since been jointly recorded either way, leaves dwelling."""
        if self._waiting:
            kept = {entry["biography_hash"] for entry in self.lineage["entries"]}
            for told in [b for b in self._waiting if b in kept]:
                dwelling, pid = self._waiting.pop(told)
                dwelling.release(pid)

    def _commit(self, kind, proposal, sdkp, token):
        if self.pending is not None:                                   # [GATE] a slot is reserved: new proposals wait
            waiting = self.pcl.pass_(self.witness_ids(), self.lineage_id, self.pending.entry, claim=self.pending.claim, slot=self.pending.slot)
            if waiting.state == "RESERVED":
                return "HOLD", "a pass is pending for this slot"
            self.pending = None
        self.recover()                                                 # RULE prefix-first [GATE] a fresh proposal extends only the common tip
        entry = {"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token, "commit": None, "biography_hash": W.ZERO}
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        decision, reason, _state = judge(self.state, entry, self.terrain_rules, self.peers)
        if decision is None:                                           # R2 [GATE] a malformed proposal is turned away
            self.turned.append({"uncommitted": True, "kind": kind, "reason": reason})
            return "REJECT", reason                                    # nothing reaches a holder; nothing is journaled
        claim = (decision, reason)
        heads = retrace(self.lineage, self.authorization, self.terrain_rules, self.peers)[4]
        slot = (len(self.lineage["entries"]) + 1, heads[-1])           # [GATE] the entry names its index and its parent
        keeper = self.last = self.pcl.pass_(self.witness_ids(), self.lineage_id, entry, claim=claim, slot=slot)   # R3: a DENY travels too
        if keeper.state != "SPENT":   # RULE record-before-hand-back
            if keeper.state == "RESERVED":
                self.pending = keeper
                return "HOLD", f"{len(keeper.laid)} of {W.WITNESSES} hold it"
            if set(keeper.refused.values()) <= {"not-at-this-slot"}:   # [GATE] no holder at this tip could be asked: HOLD, "not falsely labeled a committed DENY"
                return "HOLD", "no holder could be reached" if not keeper.refused else "the holders reached are not at the gate's tip"
            return "REJECT", "refused:" + ",".join(sorted(set(keeper.refused.values())))
        if keeper.index != len(self.lineage["entries"]) + 1:           # the holders hold something this gate's copy does not
            return "HOLD", "the gate's copy is not at the holders' tip"
        decision, reason, new_state = judge(self.state, entry, self.terrain_rules, self.peers)          # the final live check
        if (decision, reason) != claim:
            return "REJECT", reason
        self.lineage["entries"].append(entry)                          # the story keeps its refusals, in order
        if decision == "DENY":
            self._shut = True
            return "REJECT", reason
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
            decision, _reason, new_state = judge(self.state, entry, self.terrain_rules, self.peers)   # re-derived, never taken on a holder's word
            if decision is None:
                return added
            self.lineage["entries"].append(copy.deepcopy(entry))
            if decision == "ALLOW":
                self.state, self._window_tip = new_state, None
            added += 1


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
        ok, reason, index, state, heads, _coordinates, decisions = _retrace(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            detail = reason if index is None else f"{reason}@{index}"
            if keep:                               # R4 [BRIEF] preserve errors as well: a reading the walk refuses is a reading
                self.journal.append({"lineage": _lineage_id_of(lineage), "story": _fingerprint(lineage), "n": None,
                                     "stood": {"could_ask": [], "readings_before": len(self.journal)},
                                     "saw": {}, "trace": {name: [] for name in TRACE}, "question": "what was I handed",
                                     "verdict": "INVALID", "reason": detail})
            return "INVALID", detail
        lid, n = lineage["genesis"]["lineage_id"], len(lineage["entries"])
        ever = [seat["pub"] for seat in lineage["genesis"]["witnesses"]]
        for entry, (decision, _why) in zip(lineage["entries"], decisions):
            if decision == "ALLOW" and entry["kind"] == "witness_change":      # a refused change of holders seats no one
                ever += [seat["pub"] for seat in entry["proposal"]["witnesses"] if seat["pub"] not in ever]
        seated = {seat["pub"] for seat in state["witnesses"]}
        before = self._seen(lid)
        trace = {name: [] for name in TRACE}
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
