#!/usr/bin/env python3
"""
MLAA v0.4 -- the one-use Keeper.

v0.3 made a seat name a Keeper, and then trusted each Keeper about itself:
it sealed its own past, it chose its own next key, and its fellows signed
what they were handed. Five holes, one cause.

v0.4 applies the project's own rule to the Keeper: nothing may vouch for
itself. A seat now names a LINE of Keepers.

  A Keeper   witnesses ONE thing and is spent. Its key is used once.
  A line     lasts. It is a chain of events that anyone can hold a copy of.
  The outside of a line fixes the next Keepers BY HASH, in a counted batch,
             before any of them is seen. The Keepers never choose their
             successors. When the count is spent and the outside is silent,
             the line can witness nothing more.

Events on a line:

  found     seq 0. Signed by the line's outside authority. Fixes the first
            batch of Keepers by hash, and the HASH of the authority's own
            next key. The line's id is the hash of this event.
  grant     Signed by the authority key that was fixed by hash earlier (each
            authority key signs once). Fixes the next batch, and the hash of
            the authority key after that. Keepers of the old batch that were
            never used are retired by it.   [PROPOSAL: builder's choice]
  witness   One Keeper's one testimony: its key, now revealed, and the digest
            of the one message it witnessed. The key must be the NEXT unused
            one the batch fixed.

A receipt in a lineage is no longer a signature. It is a POINTER: line L,
position s. It holds when the reader's copy of L holds together through s,
L is in force, and the event at s is a testimony about exactly this message.

There is no seal, so there is nothing for a Keeper to leave out. A testimony
is a position on a line; later events on that line cannot cancel it.

A line is IN FORCE when it is one of the reader's own first lines (anchors),
or when its founding is testified by three lines that are in force.

The v0.2 walk (mlaa2_walk.py) is imported UNMODIFIED. This file adds one
carrier to its table, named "keeper-line". VERIFIER-ONLY: no path to a key.

OPEN, and not decided here: who the outside of a Keeper line is; how large a
batch is; who keeps the first lines (here: the reader's own list).
"""
from __future__ import annotations

import contextlib
import copy
import functools
import hashlib
import json

import mlaa2_walk as W          # frozen v0.2, imported unmodified

FORMAT = "MLAA-0.4/line"
SEAT = "keeper-line"            # the carrier name a seat uses when it names a line
QUORUM = 3                      # lines needed beside a founding
CORE = {
    "found": ("format", "kind", "seq", "prev", "authority", "next_authority", "batch"),
    "grant": ("format", "kind", "seq", "prev", "authority", "next_authority", "batch"),
    "witness": ("format", "kind", "seq", "prev", "key", "digest"),
}
OUTSIDE_CORE = {"found": ("sig", "beside"), "grant": ("sig",), "witness": ("sig",)}
VIEW = None                     # the reader's view in force while a walk runs


# --------------------------------------------------------------------------
# Bytes
# --------------------------------------------------------------------------
def commitment(key: dict) -> str:
    """What is published of a key before it is revealed."""
    return W.H("next", key["carrier"].encode("ascii"), bytes.fromhex(key["pub"]))


def core_of(event: dict) -> dict:
    return {name: event[name] for name in CORE[event["kind"]]}


def event_hash(event: dict) -> str:
    return W.H("line-event", W.canon(core_of(event)))


def line_id(found_event: dict) -> str:
    return W.H("line", W.canon(core_of(found_event)))


def digest(message: bytes) -> str:
    return hashlib.sha256(message).hexdigest()


def event_message(h: str) -> bytes:
    return b"MLAA-0.4/event\x00" + bytes.fromhex(h)


def beside_message(h: str) -> bytes:
    """What a fellow line testifies to when it stands beside a founding."""
    return b"MLAA-0.4/beside\x00" + bytes.fromhex(h)


def blob(seq: int) -> bytes:
    """How a pointer is spelled inside a v0.2 receipt's `sig`."""
    return W.canon({"seq": seq})


def _is_raw_key(key) -> bool:
    return (isinstance(key, dict) and set(key) == {"carrier", "pub"} and key["carrier"] in W.CARRIERS
            and key["carrier"] != SEAT and W._is_hex(key["pub"]))


def _is_batch(batch) -> bool:
    return isinstance(batch, list) and len(batch) >= 1 and all(W._is_hash(c) for c in batch) and len(set(batch)) == len(batch)


@functools.lru_cache(maxsize=None)
def _verifies(carrier: str, pub: str, message: bytes, sig: str) -> bool:
    return W.carrier_verify(carrier, pub, message, sig)


# --------------------------------------------------------------------------
# One line, on its own
# --------------------------------------------------------------------------
def _start() -> dict:
    return {"n": 0, "prev": W.ZERO, "pool": [], "used": 0, "keepers": set(), "authorities": set(), "next_authority": None,
            "revealed": []}


def _advance(lid: str, state: dict, event) -> bool:
    """One more event of line `lid`. True and `state` moves on, or False."""
    kind = event.get("kind") if isinstance(event, dict) else None
    if kind not in CORE or set(event) != set(CORE[kind]) | set(OUTSIDE_CORE[kind]):
        return False
    if event["format"] != FORMAT or type(event["seq"]) is not int or event["seq"] != state["n"] or event["prev"] != state["prev"]:
        return False
    if (kind == "found") != (state["n"] == 0):
        return False
    h = event_hash(event)
    if kind == "witness":
        if not (_is_raw_key(event["key"]) and W._is_hash(event["digest"])):
            return False
        if state["used"] >= len(state["pool"]) or commitment(event["key"]) != state["pool"][state["used"]]:   # RULE batch
            return False
        if not _verifies(event["key"]["carrier"], event["key"]["pub"], event_message(h), event["sig"]):
            return False
        state["used"] += 1
        state["revealed"].append(dict(event["key"]))
    else:
        if not (_is_raw_key(event["authority"]) and W._is_hash(event["next_authority"]) and _is_batch(event["batch"])):
            return False
        if kind == "found":
            if line_id(event) != lid:
                return False
        else:
            if commitment(event["authority"]) != state["next_authority"]:                                      # RULE grant-commitment
                return False
        fixed, outside = set(event["batch"]), {commitment(event["authority"]), event["next_authority"]}
        if event["next_authority"] in state["authorities"] | {commitment(event["authority"])}:   # an authority key signs once
            return False
        if fixed & state["keepers"]:                                             # no Keeper is fixed twice
            return False
        if (fixed | state["keepers"]) & (outside | state["authorities"]):       # RULE outside
            return False
        if not _verifies(event["authority"]["carrier"], event["authority"]["pub"], event_message(h), event["sig"]):
            return False
        state["pool"] = state["pool"][:state["used"]] + list(event["batch"])    # RULE retire
        state["keepers"] |= fixed
        state["authorities"] |= outside
        state["next_authority"] = event["next_authority"]
        state["revealed"].append(dict(event["authority"]))
    state["n"] += 1
    state["prev"] = h
    return True


def read_line(lid: str, line) -> dict:
    """Read one copy of a line from its founding, as far as it holds together."""
    state = _start()
    for event in line if isinstance(line, list) else []:
        try:
            ok = _advance(lid, state, event)
        except Exception:
            ok = False
        if not ok:
            break
    return state


def holds_through(lid: str, line) -> int:
    """How many events of this copy hold together, from the founding on."""
    return read_line(lid, line)["n"]


def founding_holds(found_event):
    """What a fellow LOOKS at before it stands beside a new line. The line's
    id if the founding holds together on its own, else None."""
    try:
        lid = line_id(found_event)
        return lid if holds_through(lid, [found_event]) == 1 else None
    except Exception:
        return None


def _same(a, b) -> bool:
    try:
        return event_hash(a) == event_hash(b)
    except Exception:
        return False


def duplicity(lid: str, copy_a, copy_b):
    """Evidence anyone can hold and check: the first position where two copies
    of one line, each holding together on its own, carry different events.
    `one_key` says both events are signed by the same one-use key."""
    upto = min(holds_through(lid, copy_a), holds_through(lid, copy_b))
    for i in range(upto):
        if not _same(copy_a[i], copy_b[i]):
            signer = lambda e: e["key"] if e["kind"] == "witness" else e["authority"]    # noqa: E731
            return {"line": lid, "seq": i, "events": [copy_a[i], copy_b[i]], "one_key": signer(copy_a[i]) == signer(copy_b[i])}
    return None


# --------------------------------------------------------------------------
# The reader's view of the lines
# --------------------------------------------------------------------------
class View:
    """What ONE reader holds: its own list of first lines, and its own copies
    of lines. Nothing here is taken from the lineage it reads."""

    def __init__(self, anchors, lines: dict):
        self.anchors = frozenset(anchors)
        self.lines = lines                    # line id -> list of events
        self._print = None
        self.read, self.length, self.in_force = {}, {}, frozenset()

    def _testifies(self, lid, seq, message: bytes, in_force) -> bool:
        line = self.lines.get(lid)
        if line is None or type(seq) is not int or seq < 0:
            return False
        if lid not in in_force:                                                  # RULE in-force
            return False
        if seq >= self.length[lid]:             # beyond the copy held, or beyond where it holds together
            return False
        event = line[seq]
        if event["kind"] != "witness":
            return False
        if event["digest"] != digest(message):                                   # RULE digest
            return False
        return True

    def _stands(self, lid, found_event, in_force) -> bool:
        """Every fellow the founding lists must be in force and must have
        testified to exactly this founding; and there must be three."""
        message, seen = beside_message(event_hash(found_event)), set()
        for pointer in found_event["beside"]:
            if not (isinstance(pointer, dict) and set(pointer) == {"line", "seq"} and isinstance(pointer["line"], str)):
                return False
            who = pointer["line"]
            if who == lid or who in seen:       # never itself, never one fellow twice
                return False
            if not self._testifies(who, pointer["seq"], message, in_force):
                return False
            seen.add(who)
        return len(seen) >= QUORUM   # RULE quorum

    def settle(self):
        fingerprint = hashlib.sha256(W.canon([sorted(self.anchors), self.lines])).hexdigest()
        if fingerprint == self._print:
            return self
        self.read = {lid: read_line(lid, line) for lid, line in self.lines.items()}
        self.length = {lid: state["n"] for lid, state in self.read.items()}
        in_force, moved = set(), True
        while moved:
            moved = False
            for lid, line in self.lines.items():
                if lid in in_force or self.length[lid] < 1:
                    continue
                if lid in self.anchors:                                          # RULE anchor
                    ok = True
                else:
                    try:
                        ok = self._stands(lid, line[0], in_force)
                    except Exception:
                        ok = False
                if ok:
                    in_force.add(lid)
                    moved = True
        self.in_force = frozenset(in_force)
        self._print = fingerprint
        return self

    def verify_receipt(self, lid, seq, message: bytes) -> bool:
        self.settle()
        return self._testifies(lid, seq, message, self.in_force)

    def knows(self, lid) -> bool:
        self.settle()
        return lid in self.in_force

    def take(self, lid, shown):
        """The reader is shown a copy of a line. It takes only what CONTINUES
        the copy it holds. ("taken" | "same" | "behind" | "conflict" | "refused", position)"""
        held = self.lines.get(lid, [])
        for i in range(min(len(held), len(shown))):
            if not _same(held[i], shown[i]):
                return "conflict", i
        if len(shown) <= len(held):
            return ("same" if len(shown) == len(held) else "behind"), len(shown)
        trial = list(held) + copy.deepcopy(list(shown[len(held):]))
        good = holds_through(lid, trial)
        if good != len(trial):
            return "refused", good
        self.lines[lid] = trial
        return "taken", len(held)

    def take_beside(self, lid, pointers) -> bool:
        """The reader is shown fellows standing beside a founding it already
        holds. It takes the list only if the line then stands."""
        held = self.lines.get(lid)
        if not held or self.knows(lid):
            return False
        trial = [dict(held[0], beside=copy.deepcopy(pointers))] + list(held[1:])
        if not View(self.anchors, {**self.lines, lid: trial}).knows(lid):
            return False
        self.lines[lid] = trial
        return True


# --------------------------------------------------------------------------
# The line as a carrier of the v0.2 walk
# --------------------------------------------------------------------------
class _Seat:
    """Stands where a public key stood. `pub` is the line's id."""

    def __init__(self, pub_bytes: bytes):
        self.lid = pub_bytes.hex()

    def verify(self, sig_bytes: bytes, message: bytes) -> None:
        if VIEW is None:
            raise ValueError("no reader's view in force")
        pointer = json.loads(sig_bytes.decode("ascii"))
        if not (isinstance(pointer, dict) and set(pointer) == {"seq"} and W.canon(pointer) == sig_bytes):
            raise ValueError("pointer is not in its one spelling")
        if not VIEW.verify_receipt(self.lid, pointer["seq"], message):
            raise ValueError("no such testimony")


W.CARRIERS[SEAT] = _Seat


def set_view(view) -> None:
    global VIEW
    VIEW = view


@contextlib.contextmanager
def using(view):
    global VIEW
    saved = VIEW
    if view is not None:
        VIEW = view
    try:
        yield
    finally:
        VIEW = saved


# --------------------------------------------------------------------------
# The v0.4 walk: the v0.2 walk, with seats that name lines
# --------------------------------------------------------------------------
def _roles(lineage, genesis_authorization, view):
    """A Keeper witnesses and does nothing else. Every seat names a line the
    reader has in force; no line is ever an authority or an heir; and no key
    of the lineage's authority, heirs or organism is a key of a line that
    witnesses it (v0.2: no key holds two seats)."""
    try:
        if genesis_authorization["carrier"] == SEAT:
            return "keeper-may-not-authorize"
        genesis = lineage["genesis"]
        seatings = [genesis["witnesses"]]
        heirs = list(genesis["successors"])
        for entry in lineage["entries"]:
            proposal = entry["proposal"]
            if entry["kind"] == "witness_change":
                seatings.append(proposal["witnesses"])
            elif entry["kind"] == "succession_constitution":
                heirs += list(proposal["successors"])
            elif entry["kind"] == "succession":
                heirs.append(proposal["new_principal"])
        if any(key["carrier"] == SEAT for key in heirs):
            return "keeper-may-not-authorize"
        principals = [{"carrier": genesis_authorization["carrier"], "pub": genesis_authorization["pub"]}] + heirs
        for seats in seatings:
            for seat in seats:
                if seat["carrier"] != SEAT:
                    return "seat-not-a-line"
                if view is None or not view.knows(seat["pub"]):
                    return "line-not-in-force"
                line = view.read[seat["pub"]]
                if any(commitment(key) in line["keepers"] | line["authorities"] for key in principals):   # RULE roles
                    return "role-overlap"
                if any(W.kid(key) == genesis["organism_key_id"] for key in line["revealed"]):
                    return "role-overlap"
    except Exception:
        return "malformed"
    return None


def _donors(lineage, peers, view, seen):
    """The same role rule, for every lineage this one takes a delivery from,
    and theirs. (reason, index of the delivery) or None."""
    try:
        for index, entry in enumerate(lineage["entries"]):
            if entry["kind"] != "transfer_in":
                continue
            donor_id = entry["proposal"].get("from")
            peer = (peers or {}).get(donor_id) if isinstance(donor_id, str) else None
            if not isinstance(peer, dict) or donor_id in seen:
                continue                        # a missing donor is the v0.2 walk's to refuse
            reason = _roles(peer["lineage"], peer["genesis_authorization"], view)
            if reason is None:
                inner = _donors(peer["lineage"], peers, view, seen | {donor_id})
                reason = inner[0] if inner is not None else None
            if reason is not None:
                return "donor:" + reason.replace("donor:", ""), index
    except Exception:
        return "malformed", None
    return None


def donor_reason(entry, peers, view):
    """For a living line about to witness one entry: why it must not, or None."""
    found = _donors({"entries": [entry]}, peers, view, frozenset())
    return found[0] if found is not None else None


def walk4(lineage, genesis_authorization, terrain_rules, peers=None, view=None):
    """Is this lineage WELL-FORMED, to a reader holding `view`? (ok, reason, index).
    Well-formed is all a walk can say. Whether it is THE lineage is for asking."""
    view = view if view is not None else VIEW
    reason = _roles(lineage, genesis_authorization, view)
    if reason is not None:
        return False, reason, None
    donor = _donors(lineage, peers, view, frozenset())
    if donor is not None:
        return False, donor[0], donor[1]
    with using(view):
        return W.walk(lineage, genesis_authorization, terrain_rules, peers)
