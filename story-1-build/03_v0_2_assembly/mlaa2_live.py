"""
MLAA v0.2 -- live components (assembled)
========================================

    ExternalPrincipal      holds private authorizing material; never inside
    Organism               the proposer
    DwellingMedium         unresolved state, held apart from the record
    WitnessNode            an independent verifier that walks each entry as it is
                           committed, records it in Humble Seed v0.7.1's own
                           OwnerWitness chain, and signs a receipt
    ProtectedCommitLedger  four witness nodes, quorum three (Reykjavik v0.7 s3.2)
    AuthorizationGate      window + the walk's step() + the commit ledger
    audit()                Humble Seed v0.7.1's audit order: identity pinned from
                           outside, then the walk, then the witness

The witness nodes run the kernel's OwnerWitness class as shipped. The kernel
file is loaded by path and refused unless its SHA-256 matches the pin below.

Honest limits of this file, stated once:
  * Four nodes in one process with four ledger files are not four
    independently administered institutions. Independence is simulated.
  * The two-phase commit here is a quorum rule, not a consensus protocol.
    Atomicity under partial failure is not addressed. Reykjavik v0.7 s3.2:
    if consensus safety is not implemented and verified, the claim is BLOCKED.
  * "Operator approval" stands in for an institution's own decision.
"""
from __future__ import annotations

import atexit
import collections
import copy
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PrivateKey

import mlaa2_walk as W

SIGNERS = {"ed25519": Ed25519PrivateKey, "ed448": Ed448PrivateKey}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey

    SIGNERS["ml-dsa-65"] = MLDSA65PrivateKey
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
KERNEL_PATH = os.path.join(HERE, "kernel", "humble_seed_v0_7_1.py")
KERNEL_SHA256 = "8b849cd0710c8c33a0657f09b65da71ff7bf933d9ed3e947ec27f91e297d367b"


def load_kernel(path: str = KERNEL_PATH):
    """Humble Seed v0.7.1, byte for byte, or nothing."""
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != KERNEL_SHA256:
        raise RuntimeError(f"kernel hash mismatch: {digest}")
    spec = importlib.util.spec_from_file_location("humble_seed_v0_7_1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["humble_seed_v0_7_1"] = module
    spec.loader.exec_module(module)
    return module


KERNEL = load_kernel()


def public_of(carrier: str, private_key) -> dict:
    return {"carrier": carrier, "pub": private_key.public_key().public_bytes_raw().hex()}


def make_token(private_key, carrier, prior_hash, kind, proposal, sdkp) -> dict:
    """An authority-type token signed by whoever holds `private_key`."""
    binding = W.binding_for(prior_hash, kind, proposal, sdkp)
    return {
        "type": "authority",
        "carrier": carrier,
        "key_id": W.kid(public_of(carrier, private_key)),
        "binding": binding,
        "sig": private_key.sign(W.token_message(binding)).hex(),
    }


def make_successor_token(private_key, carrier, prior_hash, proposal, sdkp, basis) -> dict:
    binding = W.binding_for(prior_hash, "succession", proposal, sdkp)
    return {
        "type": "successor",
        "carrier": carrier,
        "key_id": W.kid(public_of(carrier, private_key)),
        "binding": binding,
        "sig": private_key.sign(W.accept_message(binding)).hex(),
        "basis": basis,
    }


def window_message(lineage_id: str, tip_hash: str) -> bytes:
    digest = W.H("window", bytes.fromhex(lineage_id), bytes.fromhex(tip_hash))
    return b"MLAA-0.2/window\x00" + bytes.fromhex(digest)


class ExternalPrincipal:
    def __init__(self, carrier: str):
        self.carrier = carrier
        self._private = SIGNERS[carrier].generate()

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.kid(self.public)

    def authorize_genesis(self, genesis: dict) -> dict:
        auth = self.public
        auth["sig"] = self._private.sign(W.genesis_message(genesis)).hex()
        return auth

    def open_window(self, lineage_id: str, tip_hash: str) -> dict:
        return {
            "carrier": self.carrier, "key_id": self.key_id, "lineage_id": lineage_id, "tip": tip_hash,
            "sig": self._private.sign(window_message(lineage_id, tip_hash)).hex(),
        }

    def authorize(self, prior_hash, kind, proposal, sdkp) -> dict:
        return make_token(self._private, self.carrier, prior_hash, kind, proposal, sdkp)

    def hand_over(self, prior_hash, proposal, sdkp) -> dict:
        """Outgoing authority: an in-person handoff basis for a succession."""
        binding = W.binding_for(prior_hash, "succession", proposal, sdkp)
        return {"kind": "handoff", "sig": self._private.sign(W.handoff_message(binding)).hex()}

    def take_up(self, prior_hash, proposal, sdkp, basis) -> dict:
        """Incoming authority: accept a succession, proving possession of the key."""
        return make_successor_token(self._private, self.carrier, prior_hash, proposal, sdkp, basis)


class DwellingMedium:
    def __init__(self):
        self._held = {}
        self._counter = 0

    def hold(self, kind, proposal, sdkp) -> int:
        self._counter += 1
        self._held[self._counter] = {"kind": kind, "proposal": copy.deepcopy(proposal), "sdkp": list(sdkp)}
        return self._counter

    def peek(self, pid):
        held = self._held.get(pid)
        return copy.deepcopy(held) if held is not None else None

    def release(self, pid) -> None:
        self._held.pop(pid, None)

    def __len__(self) -> int:
        return len(self._held)


class Organism:
    def __init__(self):
        self._private = Ed25519PrivateKey.generate()
        self.carrier = "ed25519"

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.kid(self.public)

    def propose(self, dwelling, kind, proposal, sdkp) -> int:
        return dwelling.hold(kind, proposal, sdkp)


# --------------------------------------------------------------------------
# The witness
# --------------------------------------------------------------------------
_CLASSIFY = (
    ("Unknown organism", "unknown"),
    ("Identity fork", "identity"),
    ("Rollback", "behind"),
    ("Unwitnessed advance", "ahead"),
    ("Fork", "fork"),
)


class WitnessNode:
    """One participant of the commit ledger.

    It keeps its own copy of the walk state for every lineage it follows, runs
    the constitution on each entry BEFORE recording it, records the checkpoint
    in the kernel's OwnerWitness (exact successor, identity-pinned, validate
    before write), and only then signs a receipt."""

    def __init__(self, node_id: str, carrier: str, ledger_dir: str, terrain_rules, peers=None):
        self.id, self.carrier = node_id, carrier
        self._private = SIGNERS[carrier].generate()
        self.kernel_witness = KERNEL.OwnerWitness(Path(ledger_dir) / f"{node_id}.json")
        self.terrain_rules = terrain_rules
        self.peers = peers if peers is not None else {}
        self.states = {}
        self.recorded = {}      # lineage_id -> every checkpoint hash this node recorded, by sequence.
        #                         An addition to the kernel, which keeps only the head: it lets a
        #                         node tell an old snapshot from a fork.
        self.down = False
        self._approved = set()
        self.kernel_hash_agreements = 0

    @property
    def public(self) -> dict:
        return {"id": self.id, **public_of(self.carrier, self._private)}

    # -- kernel bridge -------------------------------------------------------
    def _kernel_checkpoint(self, fields: dict):
        cp = KERNEL.Checkpoint(**fields)
        kernel_hash = KERNEL._sha256(KERNEL.HumbleSeed.checkpoint_payload(cp))
        if kernel_hash != W.checkpoint_hash(fields):
            raise RuntimeError("walk and kernel disagree on a checkpoint hash")
        self.kernel_hash_agreements += 1
        return cp

    # -- enrollment ----------------------------------------------------------
    def enroll(self, genesis: dict, genesis_authorization: dict):
        ok, reason = W.verify_external(genesis_authorization, genesis)
        if not ok:
            return False, reason
        state = W.initial_state(genesis, genesis_authorization)
        try:
            self.kernel_witness.record(self._kernel_checkpoint(state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0]
        self.states[state["lineage_id"]] = state
        self.recorded[state["lineage_id"]] = [state["cp_hash"]]
        return True, "ok"

    def follow(self, lineage_id: str, entry: dict):
        """Take one already-committed entry: verify it WITH its commit proof,
        then record it. How a witness that was not asked catches up."""
        state = self.states.get(lineage_id)
        if state is None:
            return False, "not-enrolled"
        ok, reason, new_state = W.step(state, entry, self.terrain_rules, self.peers)
        if not ok:
            return False, reason
        try:
            self.kernel_witness.record(self._kernel_checkpoint(new_state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0]
        self.states[lineage_id] = new_state
        self.recorded[lineage_id].append(new_state["cp_hash"])
        return True, "ok"

    def catch_up(self, lineage: dict, genesis_authorization: dict):
        """A witness joining later replays the whole lineage from sequence 0,
        verifying every entry and every earlier commit proof itself."""
        ok, reason = self.enroll(lineage["genesis"], genesis_authorization)
        if not ok:
            return False, reason
        lineage_id = lineage["genesis"]["lineage_id"]
        for entry in lineage["entries"]:
            ok, reason = self.follow(lineage_id, entry)
            if not ok:
                return False, reason
        return True, "ok"

    def sync(self, lineage: dict) -> None:
        """A witness that was away follows what it missed, verifying each entry
        with its commit proof, before it is asked anything new."""
        lineage_id = lineage["genesis"]["lineage_id"]
        state = self.states.get(lineage_id)
        if state is None or self.down:
            return
        for entry in lineage["entries"][state["index"]:]:
            ok, _reason = self.follow(lineage_id, entry)
            if not ok:
                return

    # -- operator (the institution behind the node) --------------------------
    def operator_approve(self, what: str, lineage_id: str, prior_hash: str, proposal: dict) -> None:
        self._approved.add((what, lineage_id, prior_hash, W.canon(proposal)))

    # -- commit ----------------------------------------------------------------
    def _judge(self, lineage_id: str, entry: dict):
        if self.down:
            return False, "down", None
        state = self.states.get(lineage_id)
        if state is None:
            return False, "not-enrolled", None
        ok, reason, new_state = W.step(state, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return False, reason, None
        if entry["kind"] in W.EMERGENCY:
            key = (entry["kind"], lineage_id, state["prior_hash"], W.canon(entry["proposal"]))
            if key not in self._approved:
                return False, "no-operator-approval", None
        try:
            self.kernel_witness.check_successor(self._kernel_checkpoint(new_state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0], None
        return True, "ok", new_state

    def would_accept(self, lineage_id: str, entry: dict):
        ok, reason, _state = self._judge(lineage_id, entry)
        return ok, reason

    def commit(self, lineage_id: str, entry: dict):
        ok, reason, new_state = self._judge(lineage_id, entry)
        if not ok:
            return None, reason
        self.kernel_witness.record(self._kernel_checkpoint(new_state["cp"]))   # validates again, then writes
        self.states[lineage_id] = new_state
        self.recorded[lineage_id].append(new_state["cp_hash"])
        signature = self._private.sign(W.commit_message(new_state["cp_hash"])).hex()
        return {"node": self.id, "sig": signature}, "ok"

    def attest_silence(self, lineage_id: str, tip_hash: str):
        """Sign that the authority is unavailable at this tip. Only at the tip
        this node itself holds, and only if its operator has decided so."""
        state = self.states.get(lineage_id)
        if self.down or state is None or state["prior_hash"] != tip_hash:
            return None
        if ("silence", lineage_id, tip_hash, W.canon({})) not in self._approved:
            return None
        return {"node": self.id, "sig": self._private.sign(W.silence_message(lineage_id, tip_hash)).hex()}

    # -- audit -------------------------------------------------------------------
    def check_current(self, checkpoint_fields: dict) -> str:
        """The kernel's own check_current, classified by its refusal."""
        try:
            self.kernel_witness.check_current(self._kernel_checkpoint(checkpoint_fields))
            return "current"
        except KERNEL.RollbackDetected as refusal:
            text = str(refusal)
            label = next((name for prefix, name in _CLASSIFY if text.startswith(prefix)), "fork")
            if label == "behind":
                # The kernel keeps only the head, so it calls anything shorter a
                # rollback. This node also kept what it recorded at each sequence.
                history = self.recorded.get(checkpoint_fields["organism_id"], [])
                sequence = checkpoint_fields["sequence"]
                if not (sequence < len(history) and history[sequence] == W.checkpoint_hash(checkpoint_fields)):
                    return "fork"
            return label


class ByzantineNode(WitnessNode):
    """A witness that signs whatever it is handed and vouches for any tip."""

    def would_accept(self, lineage_id, entry):
        return True, "ok"

    def sign_checkpoint(self, checkpoint_hash_: str) -> dict:
        return {"node": self.id, "sig": self._private.sign(W.commit_message(checkpoint_hash_)).hex()}

    def check_current(self, checkpoint_fields) -> str:
        return "current"


class ProtectedCommitLedger:
    """Reykjavik v0.7 s3.2: single-intent commit and monotonic sequence, by a
    quorum of independently controlled participants."""

    def __init__(self, nodes):
        self.nodes = {node.id: node for node in nodes}
        self.last_refusals = {}

    def enroll(self, genesis: dict, genesis_authorization: dict) -> bool:
        results = [self.nodes[w["id"]].enroll(genesis, genesis_authorization)
                   for w in genesis["witnesses"] if w["id"] in self.nodes]
        return sum(1 for ok, _reason in results if ok) >= W.QUORUM

    def commit(self, witness_ids, lineage: dict, entry: dict):
        """Phase 1: who would record this as the exact successor? Phase 2: only
        if a quorum would, they record and sign. Returns (receipts, reason)."""
        lineage_id = lineage["genesis"]["lineage_id"]
        willing, self.last_refusals = [], {}
        for node_id in witness_ids:
            node = self.nodes.get(node_id)
            if node is None:
                continue
            node.sync(lineage)
            ok, reason = node.would_accept(lineage_id, entry)
            if ok:
                willing.append(node)
            else:
                self.last_refusals[node_id] = reason
        if len(willing) < W.QUORUM:
            reasons = sorted(set(self.last_refusals.values()))
            return None, "quorum:" + ",".join(reasons) if reasons else "quorum"
        receipts = []
        for node in willing:
            receipt, _reason = node.commit(lineage_id, entry)
            if receipt is not None:
                receipts.append(receipt)
        if len(receipts) < W.QUORUM:
            return None, "quorum"
        return receipts, "ok"

    def silence_evidence(self, witness_ids, lineage: dict, tip_hash: str) -> list:
        lineage_id = lineage["genesis"]["lineage_id"]
        receipts = []
        for node_id in witness_ids:
            node = self.nodes.get(node_id)
            if node is not None:
                node.sync(lineage)
            receipt = node.attest_silence(lineage_id, tip_hash) if node is not None else None
            if receipt is not None:
                receipts.append(receipt)
        return receipts


# --------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------
class AuthorizationGate:
    """Fail-closed. Verdicts: ACCEPT, DWELL, REJECT."""

    def __init__(self, lineage, genesis_authorization, terrain_rules, pcl, peers=None):
        state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
        if state is None:
            raise ValueError("gate refuses to stand on a lineage that does not walk")
        self.lineage, self.terrain_rules, self.pcl, self.peers = lineage, terrain_rules, pcl, peers
        self.state = state
        self._window_tip = None

    @property
    def tip(self) -> str:
        return self.state["prior_hash"]

    @property
    def lineage_id(self) -> str:
        return self.state["lineage_id"]

    @property
    def position(self) -> list:
        return list(self.state["sdkp"])

    def witness_ids(self) -> list:
        return [w["id"] for w in self.state["witnesses"]]

    def open_window(self, window) -> bool:
        principal = self.state["principal"]
        if principal is None or not (isinstance(window, dict) and set(window) == {"carrier", "key_id", "lineage_id", "tip", "sig"}):
            return False
        if window["lineage_id"] != self.lineage_id or window["tip"] != self.tip:
            return False
        if window["carrier"] != principal["carrier"] or window["key_id"] != W.kid(principal):
            return False
        if window["key_id"] == self.state["organism_key_id"]:
            return False
        if not W.carrier_verify(principal["carrier"], principal["pub"],
                                window_message(window["lineage_id"], window["tip"]), window["sig"]):
            return False
        self._window_tip = window["tip"]
        return True

    def _commit(self, kind, proposal, sdkp, token):
        entry = {"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token,
                 "commit": None, "biography_hash": W.ZERO}
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        ok, reason, _state = W.step(self.state, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return "REJECT", reason
        receipts, reason = self.pcl.commit(self.witness_ids(), self.lineage, entry)
        if receipts is None:
            return "REJECT", reason
        entry["commit"] = {"receipts": receipts}
        ok, reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers)
        if not ok:
            return "REJECT", reason
        seated_before = {w["id"] for w in self.state["witnesses"]}
        self.lineage["entries"].append(entry)
        self.state = new_state
        self._window_tip = None
        for witness in new_state["witnesses"]:          # an incoming witness follows the entry that seats it
            if witness["id"] not in seated_before and witness["id"] in self.pcl.nodes:
                self.pcl.nodes[witness["id"]].follow(self.lineage_id, entry)
        return "ACCEPT", "ok"

    def submit(self, dwelling, pid, token):
        """Development: the organism proposed, the proposal dwelt, a window is open."""
        held = dwelling.peek(pid)
        if held is None:
            return "REJECT", "not-dwelt"
        if held["kind"] not in W.DEVELOPMENT:
            return "REJECT", "not-development"
        if token is None:
            return "DWELL", "token-missing"
        if self._window_tip != self.tip:
            return "REJECT", "window"
        verdict = self._commit(held["kind"], held["proposal"], held["sdkp"], token)
        if verdict[0] == "ACCEPT":
            dwelling.release(pid)
        return verdict

    def submit_governance(self, kind, proposal, token):
        """Governance: an act of the authority, a successor, or the emergency
        path. No organism proposal, so no dwelling and no window. Position
        does not move."""
        if kind not in W.GOVERNANCE:
            return "REJECT", "not-governance"
        return self._commit(kind, proposal, self.position, token)


def found_lineage(principal, organism, sdkp0, witnesses, successors=()):
    genesis = {
        "format": W.FORMAT,
        "hash_carrier": W.HASH_CARRIER,
        "lineage_id": os.urandom(16).hex(),
        "organism_key_id": organism.key_id,
        "sdkp": list(sdkp0),
        "witnesses": [dict(w) for w in witnesses],
        "successors": [dict(s) for s in successors],
    }
    return {"genesis": genesis, "entries": []}, principal.authorize_genesis(genesis)


def generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp):
    """v0.1 section 5, 'normal generational step', plus the witness commit."""
    pid = organism.propose(dwelling, kind, proposal, sdkp)
    gate.open_window(principal.open_window(gate.lineage_id, gate.tip))
    token = principal.authorize(gate.tip, kind, proposal, sdkp)
    return gate.submit(dwelling, pid, token)


_LEDGER_DIRS = []


def new_ledger_dir() -> str:
    """A scratch directory for witness ledger files, removed when the process ends."""
    path = tempfile.mkdtemp(prefix="mlaa2_witness_")
    _LEDGER_DIRS.append(path)
    return path


def _remove_ledger_dirs() -> None:
    for path in _LEDGER_DIRS:
        shutil.rmtree(path, ignore_errors=True)


atexit.register(_remove_ledger_dirs)


# --------------------------------------------------------------------------
# Audit
# --------------------------------------------------------------------------
def audit(lineage, genesis_authorization, terrain_rules, peers, registry, retired=frozenset()):
    """Humble Seed v0.7.1 audit order, at lineage scale.

    1. Identity is pinned from OUTSIDE: the genesis authorization is the
       verifier's own, and `registry` is the verifier's own list of witnesses.
       A witness the lineage names but the verifier does not know, by key, is
       not asked.
    2. The walk.
    3. The witness: each known node in the set in force is asked whether this
       tip is the branch it recorded (the kernel's check_current).

    Verdicts
      VALID       a quorum of witnesses holds exactly this tip
      BEHIND      a quorum holds a later state: this is an old snapshot
      INVALID     the walk refuses it, or a quorum says this is not their branch
      GENUINE     no quorum could be asked, but every entry carries a quorum of
                  receipts and the tip is sealed by a quorum on carriers the
                  verifier still trusts. Real history; freshness unknown.
      UNRESOLVED  none of the above can be established. Held, not accepted.
    """
    ok, reason, index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
    if not ok:
        return "INVALID", reason if index is None else f"{reason}@{index}"
    state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
    answers = {}
    for witness in state["witnesses"]:
        node = registry.get(witness["id"])
        if node is None or node.down or node.public != witness:
            continue
        answers[witness["id"]] = node.check_current(state["cp"])
    tally = collections.Counter(answers.values())
    if tally["current"] >= W.QUORUM:
        return "VALID", "witness quorum holds this tip"
    if tally["behind"] >= W.QUORUM:
        return "BEHIND", "witness quorum holds a later state"
    if sum(n for label, n in tally.items() if label not in ("current", "behind")) >= W.QUORUM:
        return "INVALID", "off-witness"
    if W.valid(lineage, genesis_authorization, terrain_rules, peers, retired):
        return "GENUINE", "tip sealed by a quorum on trusted carriers; freshness not confirmed"
    return "UNRESOLVED", "no witness quorum reachable and the tip is not sealed on trusted carriers"


def governance_status(state: dict, silence_attested: bool = False) -> str:
    """Reykjavik v0.7 s3.5: report unavailability rather than claim autonomy."""
    absent = state["principal"] is None or silence_attested
    if not absent:
        return "AUTHORITY PRESENT"
    if state["successors"]:
        return "AUTHORITY ABSENT: a designated successor may take up"
    return "GOVERNANCE UNAVAILABLE: no authority and no designated successor. New protected operations wait."
