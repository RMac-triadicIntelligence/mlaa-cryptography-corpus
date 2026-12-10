"""
MLAA v0.1 -- live components (the side that makes a lineage)
============================================================

The component map of section 3, made as small as it can be:

    ExternalPrincipal   holds private authorizing material; never inside
    Organism            the proposer; can propose, cannot authorize
    DwellingMedium      unresolved state, held apart from the record
    AuthorizationGate   window + the walk's own step(), applied at the tip

The gate does not have constitutional checks of its own. It calls
mlaa_walk.step() -- the same function the verification walk folds over the
whole lineage. So "the algorithm is the walk" holds in the build: there is
one implementation of the constitution, used live and in re-enactment.

Everything that can sign lives in this file. mlaa_walk.py cannot.
"""
from __future__ import annotations

import copy
import os

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PrivateKey

import mlaa_walk as W

SIGNERS = {
    "ed25519": Ed25519PrivateKey,
    "ed448": Ed448PrivateKey,
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey

    SIGNERS["ml-dsa-65"] = MLDSA65PrivateKey
except Exception:
    pass


def public_of(carrier: str, private_key) -> dict:
    return {"carrier": carrier, "pub": private_key.public_key().public_bytes_raw().hex()}


def make_token(private_key, carrier: str, prior_hash: str, kind: str, proposal: dict, sdkp: list) -> dict:
    """A token bound to the exact proposal and the prior hash, signed by
    whoever holds `private_key`. Used by the principal -- and by the battery's
    adversaries, which is the point of keeping it a plain function."""
    pub = public_of(carrier, private_key)
    binding = W.binding_for(prior_hash, kind, proposal, sdkp)
    return {
        "carrier": carrier,
        "key_id": W.key_id(carrier, pub["pub"]),
        "binding": binding,
        "sig": private_key.sign(W.token_message(binding)).hex(),
    }


def window_message(lineage_id: str, tip_hash: str) -> bytes:
    digest = W.H("window", bytes.fromhex(lineage_id), bytes.fromhex(tip_hash))
    return b"MLAA-0.1/window\x00" + bytes.fromhex(digest)


class ExternalPrincipal:
    """Holds the private authorizing material. Nothing in Organism,
    DwellingMedium or AuthorizationGate holds a reference to one of these."""

    def __init__(self, carrier: str):
        self.carrier = carrier
        self._private = SIGNERS[carrier].generate()

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.key_id(self.carrier, self.public["pub"])

    def authorize_genesis(self, genesis: dict) -> dict:
        auth = self.public
        auth["sig"] = self._private.sign(W.genesis_message(genesis)).hex()
        return auth

    def open_window(self, lineage_id: str, tip_hash: str) -> dict:
        """A permission window. Bound to a POSITION (lineage + tip) and to
        nothing else: it names no proposal, so it carries no destination."""
        return {
            "carrier": self.carrier,
            "key_id": self.key_id,
            "lineage_id": lineage_id,
            "tip": tip_hash,
            "sig": self._private.sign(window_message(lineage_id, tip_hash)).hex(),
        }

    def authorize(self, prior_hash: str, kind: str, proposal: dict, sdkp: list) -> dict:
        """The authorization token: bound to the exact proposal + prior hash."""
        return make_token(self._private, self.carrier, prior_hash, kind, proposal, sdkp)


class DwellingMedium:
    """Unresolved state. Holds no reference to any lineage and has no method
    that writes to one."""

    def __init__(self):
        self._held = {}
        self._counter = 0

    def hold(self, kind: str, proposal: dict, sdkp: list) -> int:
        self._counter += 1
        self._held[self._counter] = {
            "kind": kind,
            "proposal": copy.deepcopy(proposal),
            "sdkp": list(sdkp),
        }
        return self._counter

    def peek(self, pid: int):
        held = self._held.get(pid)
        return copy.deepcopy(held) if held is not None else None

    def release(self, pid: int) -> None:
        self._held.pop(pid, None)

    def __len__(self) -> int:
        return len(self._held)


class Organism:
    """The proposer. It has an identity key of its own -- and that key is
    exactly the one that must never authorize."""

    def __init__(self):
        self._private = Ed25519PrivateKey.generate()
        self.carrier = "ed25519"

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.key_id(self.carrier, self.public["pub"])

    def propose(self, dwelling: DwellingMedium, kind: str, proposal: dict, sdkp: list) -> int:
        """Section 5 step 1: propose next state and enter dwelling."""
        return dwelling.hold(kind, proposal, sdkp)


class AuthorizationGate:
    """Reference-monitor style, fail-closed. Verdicts: ACCEPT, DWELL, REJECT."""

    def __init__(self, lineage: dict, genesis_authorization: dict, terrain_rules, peers=None):
        ok, reason, index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            raise ValueError(f"gate refuses to stand on an invalid lineage: {reason}@{index}")
        self.lineage = lineage
        self.terrain_rules = terrain_rules
        self.peers = peers
        state = W.initial_state(lineage["genesis"], genesis_authorization)
        for entry in lineage["entries"]:
            _ok, _reason, state = W.step(state, entry, terrain_rules, peers)
        self.state = state
        self._window_tip = None

    @property
    def tip(self) -> str:
        return self.state["prior_hash"]

    @property
    def lineage_id(self) -> str:
        return self.state["lineage_id"]

    def open_window(self, window) -> bool:
        principal = self.state["principal"]
        well_formed = (
            isinstance(window, dict)
            and set(window) == {"carrier", "key_id", "lineage_id", "tip", "sig"}
        )
        if not well_formed:
            return False
        if window["lineage_id"] != self.lineage_id or window["tip"] != self.tip:
            return False
        if window["carrier"] != principal["carrier"]:
            return False
        if window["key_id"] != W.key_id(principal["carrier"], principal["pub"]):
            return False
        if window["key_id"] == self.state["organism_key_id"]:
            return False
        if not W.carrier_verify(
            principal["carrier"],
            principal["pub"],
            window_message(window["lineage_id"], window["tip"]),
            window["sig"],
        ):
            return False
        self._window_tip = window["tip"]
        return True

    def submit(self, dwelling: DwellingMedium, pid: int, token):
        held = dwelling.peek(pid)
        if held is None:
            return "REJECT", "not-dwelt"
        if token is None:
            return "DWELL", "token-missing"
        if self._window_tip != self.tip:
            return "REJECT", "window"
        entry = {
            "kind": held["kind"],
            "proposal": held["proposal"],
            "sdkp": held["sdkp"],
            "token": token,
            "biography_hash": "0" * 64,
        }
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        ok, reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers)
        if not ok:
            return "REJECT", reason
        self.lineage["entries"].append(entry)
        self.state = new_state
        dwelling.release(pid)
        self._window_tip = None
        return "ACCEPT", "ok"


def found_lineage(principal: ExternalPrincipal, organism: Organism, sdkp0: list, extra=None):
    """Genesis seed: a minimal initial object, authorized from outside."""
    genesis = {
        "format": W.FORMAT,
        "hash_carrier": W.HASH_CARRIER,
        "lineage_id": os.urandom(16).hex(),
        "organism_key_id": organism.key_id,
        "sdkp": list(sdkp0),
    }
    genesis.update(extra or {})
    return {"genesis": genesis, "entries": []}, principal.authorize_genesis(genesis)


def generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp):
    """Section 5, 'normal generational step', in the document's order."""
    pid = organism.propose(dwelling, kind, proposal, sdkp)              # 1
    gate.open_window(principal.open_window(gate.lineage_id, gate.tip))  # 2 window
    token = principal.authorize(gate.tip, kind, proposal, sdkp)         # 2 token
    return gate.submit(dwelling, pid, token)                            # 3-6
