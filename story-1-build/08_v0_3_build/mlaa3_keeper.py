#!/usr/bin/env python3
"""
MLAA v0.3 -- the Keeper.

v0.2 made a witness a key on a seat. Everything four seats broke on
9 December 2026 broke there. v0.3 changes one thing: a seat names a KEEPER.

The v0.2 walk (mlaa2_walk.py) is imported UNMODIFIED. v0.1 said the carriers
are replaceable substrate; this file adds one more carrier to the v0.2 table.
Its name is "keeper". A receipt on that carrier is checked against the
Keeper's own line, as the reader holds it.

A Keeper's line (its own lineage of crossings; the picture, section 3):

  found   seq 0. Its first key, and the HASH of its next key (K9).
          Its id is the hash of this event, so the id never depends on a key
          it will later leave (K8).
  cross   It moves to the key it committed to earlier. The event is signed by
          the key it leaves and the key it arrives at, commits to the key
          after that, SEALS the digest of everything it witnessed under the
          key it is leaving, and is witnessed by fellow Keepers (K7), never
          by itself (K3).

Two questions are asked of every event, in this order.

  key-valid   Does the line hold together on its own? Hash chain, the arriving
              key matches the earlier commitment, both signatures verify.
              Depends on that one line and nothing else.
  in force    Is it also witnessed by Keepers who are themselves in force?
              The reader's first Keepers (`anchors`) are in force at founding;
              every other Keeper must be founded beside Keepers in force (K10).

A receipt from Keeper k, citing point s on k's line, holds when:
  k is in force through s; the signature verifies under k's key at s; and
  either s is the last point the reader holds of k's line, or k's next
  crossing is key-valid and its seal lists this very message.

The seal is what stops a dead carrier. Whoever later holds a key the Keeper
has left can sign anything with it, but cannot put it in the seal: the seal
is inside an event signed by a key that was only ever published as a hash.

OPEN, and not decided here (the picture, section 8): who keeps the first
Keepers. This build pins them from outside, as the reader's own list.
NOT BUILT: a Keeper's own authority over its crossings; a Keeper passing.
"""
from __future__ import annotations

import contextlib
import hashlib
import json

import mlaa2_walk as W          # frozen v0.2, imported unmodified

FORMAT = "MLAA-0.3/keeper"
QUORUM = 3                      # fellows needed beside a founding or a crossing
CORE = {
    "found": ("format", "kind", "seq", "prev", "key", "next"),
    "cross": ("format", "kind", "seq", "prev", "key", "next", "sealed"),
}
VIEW = None                     # the reader's view in force while a walk runs


# --------------------------------------------------------------------------
# Bytes
# --------------------------------------------------------------------------
def commitment(key: dict) -> str:
    """What a Keeper publishes of its next key before it is revealed."""
    return W.H("next", key["carrier"].encode("ascii"), bytes.fromhex(key["pub"]))


def core_of(event: dict) -> dict:
    return {name: event[name] for name in CORE[event["kind"]]}


def event_hash(event: dict) -> str:
    return W.H("kevent", W.canon(core_of(event)))


def keeper_id(found_event: dict) -> str:
    return W.H("keeper", W.canon(core_of(found_event)))


def digest(message: bytes) -> str:
    return hashlib.sha256(message).hexdigest()


def found_message(h: str) -> bytes:
    return b"MLAA-0.3/found\x00" + bytes.fromhex(h)


def leave_message(h: str) -> bytes:
    return b"MLAA-0.3/leave\x00" + bytes.fromhex(h)


def arrive_message(h: str) -> bytes:
    return b"MLAA-0.3/arrive\x00" + bytes.fromhex(h)


def kwitness_message(h: str) -> bytes:
    return b"MLAA-0.3/kwitness\x00" + bytes.fromhex(h)


def _is_raw_key(key) -> bool:
    return (isinstance(key, dict) and set(key) == {"carrier", "pub"} and key["carrier"] in W.CARRIERS
            and key["carrier"] != "keeper" and W._is_hex(key["pub"]))


# --------------------------------------------------------------------------
# The reader's view of the Keepers
# --------------------------------------------------------------------------
class View:
    """What ONE reader holds: its own list of first Keepers, and its own
    copies of Keeper lines. Nothing here is taken from the lineage it reads."""

    def __init__(self, anchors, lines: dict):
        self.anchors = frozenset(anchors)
        self.lines = lines                    # keeper id -> list of events
        self._print = None
        self.key_valid, self.keys, self.in_force = {}, {}, {}

    # -- one line, on its own ------------------------------------------------
    def _event_key_valid(self, kid, i, event, line, keys, prev) -> bool:
        if not isinstance(event, dict) or event.get("kind") not in CORE:
            return False
        if event.get("format") != FORMAT or type(event.get("seq")) is not int or event["seq"] != i:
            return False
        if event.get("prev") != prev or not _is_raw_key(event.get("key")) or not W._is_hash(event.get("next")):
            return False
        h = event_hash(event)
        if i == 0:
            if event["kind"] != "found" or keeper_id(event) != kid:
                return False
            return W.carrier_verify(event["key"]["carrier"], event["key"]["pub"], found_message(h), event.get("sig"))
        if event["kind"] != "cross":
            return False
        sealed = event.get("sealed")
        if not (isinstance(sealed, list) and all(W._is_hash(d) for d in sealed) and sealed == sorted(set(sealed))):
            return False
        if commitment(event["key"]) != line[i - 1]["next"]:                     # RULE commitment
            return False
        if not W.carrier_verify(keys[i - 1]["carrier"], keys[i - 1]["pub"], leave_message(h), event.get("sig_old")):  # RULE leave
            return False
        return W.carrier_verify(event["key"]["carrier"], event["key"]["pub"], arrive_message(h), event.get("sig_new"))

    def _line_key_valid(self, kid, line):
        n, keys, prev = 0, [], W.ZERO
        for i, event in enumerate(line if isinstance(line, list) else []):
            try:
                ok = self._event_key_valid(kid, i, event, line, keys, prev)
            except Exception:
                ok = False
            if not ok:
                break
            keys.append(dict(event["key"]))
            prev = event_hash(event)
            n += 1
        return n, keys

    # -- a receipt -------------------------------------------------------------
    def _receipt_holds(self, kid, seq, sig_hex, message: bytes, in_force) -> bool:
        line = self.lines.get(kid)
        if line is None or type(seq) is not int or seq < 0 or not isinstance(sig_hex, str):
            return False
        if seq >= in_force.get(kid, 0):                                         # RULE in-force
            return False
        key = self.keys[kid][seq]
        if not W.carrier_verify(key["carrier"], key["pub"], message, sig_hex):
            return False
        if len(line) > seq + 1:                 # the reader holds a later point: the Keeper has moved on
            if self.key_valid[kid] <= seq + 1 or digest(message) not in line[seq + 1]["sealed"]:   # RULE seal
                return False
        return True

    def _fellows(self, kid, receipts, message, in_force) -> int:
        seen = set()
        for receipt in receipts if isinstance(receipts, list) else []:
            if not (isinstance(receipt, dict) and set(receipt) == {"keeper", "seq", "sig"}):
                continue
            who = receipt["keeper"]
            if who in seen:
                continue
            if who == kid:                                                       # RULE not-self
                continue
            if self._receipt_holds(who, receipt["seq"], receipt["sig"], message, in_force):
                seen.add(who)
        return len(seen)

    # -- everything the reader holds ----------------------------------------------
    def settle(self):
        fingerprint = hashlib.sha256(W.canon([sorted(self.anchors), self.lines])).hexdigest()
        if fingerprint == self._print:
            return self
        self.key_valid, self.keys = {}, {}
        for kid, line in self.lines.items():
            self.key_valid[kid], self.keys[kid] = self._line_key_valid(kid, line)
        in_force = {kid: 0 for kid in self.lines}
        moved = True
        while moved:
            moved = False
            for kid, line in self.lines.items():
                i = in_force[kid]
                if i >= self.key_valid[kid]:
                    continue
                event = line[i]
                if i == 0 and kid in self.anchors:                               # RULE anchor
                    ok = True
                else:
                    beside = event.get("beside") if i == 0 else event.get("witnessed")
                    ok = self._fellows(kid, beside, kwitness_message(event_hash(event)), in_force) >= QUORUM   # RULE quorum
                if ok:
                    in_force[kid] += 1
                    moved = True
        self.in_force = in_force
        self._print = fingerprint
        return self

    def verify_receipt(self, kid, seq, sig_hex, message: bytes) -> bool:
        self.settle()
        return self._receipt_holds(kid, seq, sig_hex, message, self.in_force)

    def knows(self, kid) -> bool:
        self.settle()
        return self.in_force.get(kid, 0) >= 1


# --------------------------------------------------------------------------
# The Keeper as a carrier of the v0.2 walk
# --------------------------------------------------------------------------
class _Seat:
    """Stands where a public key stood. `pub` is the Keeper's id."""

    def __init__(self, pub_bytes: bytes):
        self.kid = pub_bytes.hex()

    def verify(self, sig_bytes: bytes, message: bytes) -> None:
        if VIEW is None:
            raise ValueError("no reader's view in force")
        blob = json.loads(sig_bytes.decode("ascii"))
        if not (isinstance(blob, dict) and set(blob) == {"seq", "sig"} and W.canon(blob) == sig_bytes):
            raise ValueError("receipt is not in its one spelling")
        if not VIEW.verify_receipt(self.kid, blob["seq"], blob["sig"], message):
            raise ValueError("receipt does not hold")


W.CARRIERS["keeper"] = _Seat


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


def blob(seq: int, sig_hex: str) -> bytes:
    """How a Keeper's receipt is spelled inside a v0.2 receipt's `sig`."""
    return W.canon({"seq": seq, "sig": sig_hex})


# --------------------------------------------------------------------------
# The v0.3 walk: the v0.2 walk, with seats that name Keepers
# --------------------------------------------------------------------------
def _seats_and_roles(lineage, genesis_authorization, view):
    """K2: a Keeper witnesses and does nothing else. Every seat names a Keeper
    the reader has settled; no Keeper is ever an authority or an heir."""
    try:
        if genesis_authorization["carrier"] == "keeper":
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
        if any(key["carrier"] == "keeper" for key in heirs):
            return "keeper-may-not-authorize"
        for seats in seatings:
            for seat in seats:
                if seat["carrier"] != "keeper":
                    return "seat-not-a-keeper"
                if view is None or not view.knows(seat["pub"]):
                    return "keeper-not-settled"
    except Exception:
        return "malformed"
    return None


def walk3(lineage, genesis_authorization, terrain_rules, peers=None, view=None):
    """Is this lineage WELL-FORMED, to a reader holding `view`? (ok, reason, index).
    Well-formed is all a walk can say. Whether it is THE lineage is for Keepers."""
    view = view if view is not None else VIEW
    reason = _seats_and_roles(lineage, genesis_authorization, view)
    if reason is not None:
        return False, reason, None
    with using(view):
        return W.walk(lineage, genesis_authorization, terrain_rules, peers)
