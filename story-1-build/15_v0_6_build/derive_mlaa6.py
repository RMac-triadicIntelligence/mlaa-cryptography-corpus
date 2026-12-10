#!/usr/bin/env python3
"""Derive mlaa6.py from the frozen mlaa5.py by replacing named sections. usage: derive_mlaa6.py <mlaa5.py> <out mlaa6.py>"""
import sys

src = open(sys.argv[1], encoding="utf-8").read().split("\n")


def at(prefix, start=0):
    hits = [i for i in range(start, len(src)) if src[i].startswith(prefix)]
    assert hits, prefix
    return hits[0]


def replace(first, last, block):
    """Replace src[first:last] (last exclusive) with block."""
    src[first:last] = block.strip("\n").split("\n") + [""]


def one(old, new):
    hits = [i for i, line in enumerate(src) if old in line]
    assert len(hits) == 1, (old, hits)
    src[hits[0]] = src[hits[0]].replace(old, new)


# ---- 16 Reader.read: the top, and the journal record --------------------------------------------------
a = at("    def read(self, lineage, genesis_authorization, terrain_rules, peers=None, keep=True):")
b = at("        seated = {seat[\"pub\"] for seat in state[\"witnesses\"]}", a)
replace(a, b, '''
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
''')
src.pop(at("        seated = {seat[\"pub\"] for seat in state[\"witnesses\"]}", a) - 1)      # the blank line replace() added inside the method
one('        trace = {name: [] for name in ("corresponds", "ahead", "absent", "conflicts", "rewrote", "less", "stopped", "silent")}',
    '        trace = {name: [] for name in TRACE}')

# ---- 15 The gate ----------------------------------------------------------------------------------------
a = at("class Gate(L.AuthorizationGate):")
b = at("# The reader: asks, and keeps its own readings") - 1
replace(a, b, '''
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
''')
src.pop(at("# The reader: asks, and keeps its own readings") - 1)

# ---- 14 Ledger.pass_ ------------------------------------------------------------------------------------
a = at("    def pass_(self, seat_ids, lid, entry, claimed=()):")
b = at("# The gate [GATE][V02]") - 1
replace(a, b, '''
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
''')
src.pop(at("# The gate [GATE][V02]") - 1)

# ---- 13 The Keeper ---------------------------------------------------------------------------------------
a = at("class Keeper:")
b = at("class Ledger:")
replace(a, b, '''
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

''')

# ---- 12 topography, volume ---------------------------------------------------------------------------------
a = at("def topography(holder, lid) -> collections.Counter:")
b = at("# The Keeper: one pass") - 1
replace(a, b, '''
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


''')

# ---- 11 snapshot / restore ----------------------------------------------------------------------------------
one("        state = (self.founding, self.journal, self.heads, self.dust, self.mode, self.how, self.states, self.recorded)",
    "        state = (self.founding, self.journal, self.heads, self.turned, self.mode, self.how, self.states, self.recorded)")
one("        (self.founding, self.journal, self.heads, self.dust, self.mode, self.how, self.states,",
    "        (self.founding, self.journal, self.heads, self.turned, self.mode, self.how, self.states,")

# ---- 10 check -------------------------------------------------------------------------------------------------
a = at("    def check(self, lid) -> bool:")
b = at("    # -- being asked")
replace(a, b, '''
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

''')

# ---- 9 follow ---------------------------------------------------------------------------------------------------
a = at("    def follow(self, lid, entry):")
b = at("    def tip(self, lid):")
replace(a, b, '''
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

''')

# ---- 8 _append .. record -------------------------------------------------------------------------------------------
a = at("    def _append(self, lid, before, after, entry, how):")
b = at("    def commit(self, lineage_id, entry):")
replace(a, b, '''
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

''')

# ---- 7 holder init / enroll -------------------------------------------------------------------------------------------
one("        self.founding, self.journal, self.heads, self.dust, self.mode, self.how = {}, {}, {}, {}, {}, {}",
    "        self.founding, self.journal, self.heads, self.turned, self.mode, self.how = {}, {}, {}, {}, {}, {}")
one("            self.journal[lid], self.heads[lid], self.dust[lid], self.how[lid] = [], [head0(genesis)], [], []",
    "            self.journal[lid], self.heads[lid], self.turned[lid], self.how[lid] = [], [head0(genesis)], [], []")

# ---- 5 retrace ------------------------------------------------------------------------------------------------------------
a = at("def retrace(lineage, genesis_authorization, terrain_rules, peers=None):")
b = at("def walk5(lineage, genesis_authorization, terrain_rules, peers=None):")
replace(a, b, '''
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


''')

# ---- 3 trail_of --------------------------------------------------------------------------------------------------------------
a = at("def trail_of(lineage_id, index, parent, entry, checkpoint, tilt, sdkp) -> dict:")
b = at("def head_of(parent: str, trail: dict) -> str:")
replace(a, b, '''
def trail_of(lineage_id, index, parent, entry, checkpoint, tilt, sdkp, decision="ALLOW", reason="ok") -> dict:
    """[GATE] the canonical body carries decision/reason. A crossing and a refusal are records of one chain."""
    return {"format": FORMAT, "lineage": lineage_id, "index": index, "parent": parent, "entry": entry["biography_hash"],
            "checkpoint": checkpoint, "terrain": terrain_id(tilt), "sdkp": list(sdkp), "decision": decision, "reason": reason}

''')

one('FORMAT = "MLAA-0.5/trail"', 'FORMAT = "MLAA-0.6/trail"')

# ---- 1 docstring ----------------------------------------------------------------------------------------------------------------
a = at('"""')
b = at("from __future__ import annotations")
replace(a, b, '''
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
''')
src.pop(at("from __future__ import annotations") - 1)

text = "\n".join(src)
text = text.replace("def walk5(lineage, genesis_authorization, terrain_rules, peers=None):\n    \"\"\"WELL-FORMED or not.",
                    "def walk5(lineage, genesis_authorization, terrain_rules, peers=None):\n    \"\"\"WELL-FORMED or not.")
for name in ("def head_of(parent: str, trail: dict) -> str:", "def walk5(lineage, genesis_authorization, terrain_rules, peers=None):", "class Ledger:"):
    head, tail = text.split("\n" + name, 1)
    text = head.rstrip("\n") + "\n\n\n" + name + tail
assert text.count("self.dust") == 0, text.count("self.dust")
open(sys.argv[2], "w", encoding="utf-8").write(text)
print("wrote", sys.argv[2], len(text.split("\n")), "lines")
