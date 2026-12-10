"""
MLAA v0.2 -- verification walk (assembled)
==========================================

v0.2 is an ASSEMBLY. The v0.1 walk is kept; around it are mounted the blocks
the v0.1 synthesis left out, each taken from the existing corpus:

  witness quorum, commit ledger      Reykjavik v0.7 s3.2 (four participants, quorum three)
  checkpoint, identity-pinned chain  Humble Seed v0.7.1 (Checkpoint, OwnerWitness)
  privilege reduction                Reykjavik v0.7 s3.3 (revoke, freeze: reduce only)
  succession without self-vouching   Reykjavik v0.7 s3.5 (designate before silence)
  trust-root and witness changes     Reykjavik v0.7 s3.1 (protected operations)

One thing here is NOT from the corpus and is marked PROPOSAL where it
appears: the verifier's own `retired` list of carriers, and the rule that a
quorum on the tip seals what came before it.

Rules this file keeps (unchanged from v0.1):
  * VERIFIER-ONLY. No path to a private key.
  * One named check per rule, so the mutation lane can switch each off.
  * Every refusal carries a reason code; the battery asserts the exact code.

This file does not import the Humble Seed kernel. It recomputes the kernel's
checkpoint hash from the format alone; the battery proves the two agree on
every commit. The witness nodes in mlaa2_live.py DO run the kernel's own
OwnerWitness class.
"""
from __future__ import annotations

import hashlib
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

FORMAT = "MLAA-0.2"
HASH_CARRIER = "sha256"
ZERO = "0" * 64
WITNESSES = 4          # Reykjavik v0.7 s3.2: four independently controlled participants
QUORUM = 3             # ... and quorum size three, for one Byzantine fault

DEVELOPMENT = ("mutation", "transfer_out", "transfer_in", "forgiveness")
GOVERNANCE = ("succession_constitution", "succession", "witness_change", "revoke", "freeze", "unfreeze")
EMERGENCY = ("revoke", "freeze")           # s3.3: may only reduce or suspend privilege
KINDS = DEVELOPMENT + GOVERNANCE
ALLOWED_WHILE_FROZEN = ("unfreeze", "revoke", "succession")

CARRIERS = {
    "ed25519": Ed25519PublicKey.from_public_bytes,
    "ed448": Ed448PublicKey.from_public_bytes,
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey

    CARRIERS["ml-dsa-65"] = MLDSA65PublicKey.from_public_bytes
except Exception:
    pass


# --------------------------------------------------------------------------
# Bytes
# --------------------------------------------------------------------------
def canon(obj) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def H(tag: str, *parts: bytes) -> str:
    h = hashlib.sha256()
    h.update(tag.encode("ascii") + b"\x00")
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.hexdigest()


CONSTITUTION_ROOT = H("constitution", FORMAT.encode("ascii"))


def key_id(carrier: str, pub_hex: str) -> str:
    return H("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


def kid(principal) -> str:
    return key_id(principal["carrier"], principal["pub"])


def genesis_hash(genesis: dict) -> str:
    return H("genesis", canon(genesis))


def proposal_hash(kind: str, proposal: dict, sdkp: list) -> str:
    return H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))


def binding_for(prior_hash: str, kind: str, proposal: dict, sdkp: list) -> str:
    return H("bind", bytes.fromhex(prior_hash), bytes.fromhex(proposal_hash(kind, proposal, sdkp)))


def biography_hash(prior_hash: str, entry: dict) -> str:
    event = {k: entry[k] for k in ("kind", "proposal", "sdkp", "token")}
    return H("bio", bytes.fromhex(prior_hash), canon(event))


def genesis_message(genesis: dict) -> bytes:
    return b"MLAA-0.2/genesis\x00" + bytes.fromhex(genesis_hash(genesis))


def token_message(binding: str) -> bytes:
    return b"MLAA-0.2/token\x00" + bytes.fromhex(binding)


def accept_message(binding: str) -> bytes:
    """What an incoming authority signs to take up a succession."""
    return b"MLAA-0.2/accept\x00" + bytes.fromhex(binding)


def handoff_message(binding: str) -> bytes:
    """What an outgoing authority signs to hand over in person."""
    return b"MLAA-0.2/handoff\x00" + bytes.fromhex(binding)


def silence_message(lineage_id: str, prior_hash: str) -> bytes:
    """What a witness signs to attest that the authority is unavailable at this tip."""
    digest = H("silence", bytes.fromhex(lineage_id), bytes.fromhex(prior_hash))
    return b"MLAA-0.2/silence\x00" + bytes.fromhex(digest)


def commit_message(checkpoint_hash_: str) -> bytes:
    return b"MLAA-0.2/commit\x00" + bytes.fromhex(checkpoint_hash_)


def carrier_verify(carrier: str, pub_hex: str, message: bytes, sig_hex: str) -> bool:
    load = CARRIERS.get(carrier)
    if load is None:
        return False
    try:
        load(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False


# --------------------------------------------------------------------------
# Governance state and the checkpoint (Humble Seed v0.7.1 format)
# --------------------------------------------------------------------------
def governance(state: dict) -> dict:
    """What is open and what is closed. Its hash is the checkpoint's gates_root."""
    return {
        "principal": kid(state["principal"]) if state["principal"] else None,
        "revoked": sorted(state["revoked"]),
        "frozen": state["frozen"],
        "successors": [kid(s) for s in state["successors"]],
        "witnesses": [{"id": w["id"], "key_id": kid(w)} for w in state["witnesses"]],
    }


def gates_root(state: dict) -> str:
    return H("gates", canon(governance(state)))


def checkpoint_fields(lineage_id, sequence, prev_checkpoint_hash, birth_root, gates_root_, trace_head) -> dict:
    """The twelve fields of a Humble Seed v0.7.1 Checkpoint, as MLAA fills them.
    Fields with no MLAA counterpart are fixed at 64 zeros. MLAA has no clock."""
    return {
        "organism_id": lineage_id,
        "sequence": sequence,
        "prev_checkpoint_hash": prev_checkpoint_hash,
        "birth_root": birth_root,
        "constitution_root": CONSTITUTION_ROOT,
        "gates_root": gates_root_,
        "character_root": ZERO,
        "consumed_root": ZERO,
        "trace_head": trace_head,
        "attested_trace_len": sequence,
        "mutation_sequence": sequence,
        "timestamp": 0.0,
    }


def checkpoint_hash(fields: dict) -> str:
    """sha256 of the kernel's checkpoint payload, recomputed without the kernel:
    canonical JSON of the fields plus schema_version "0.7" and kind "checkpoint",
    with the timestamp written as the string "0.000000"."""
    payload = dict(fields)
    payload["timestamp"] = "%.6f" % fields["timestamp"]
    payload["schema_version"] = "0.7"
    payload["kind"] = "checkpoint"
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Terrain (policy input; form only; carries no weight in the security model)
# --------------------------------------------------------------------------
class TerrainRules:
    def __init__(self, min_axes: int = 2):
        self.min_axes = min_axes

    def accepts_multi_coordinate(self, previous, current) -> bool:
        if not (_is_coords(previous) and _is_coords(current)) or len(previous) != len(current):
            return False
        return sum(1 for a, b in zip(previous, current) if a != b) >= self.min_axes


# --------------------------------------------------------------------------
# Shapes (parsing; not in the mutation lane)
# --------------------------------------------------------------------------
def _is_hash(x) -> bool:
    return isinstance(x, str) and len(x) == 64 and all(c in "0123456789abcdef" for c in x)


def _is_hex(x) -> bool:
    return isinstance(x, str) and len(x) > 0 and len(x) % 2 == 0 and all(c in "0123456789abcdef" for c in x)


def _is_coords(x) -> bool:
    return isinstance(x, list) and len(x) >= 2 and all(isinstance(v, int) and not isinstance(v, bool) for v in x)


def _shape_principal(p) -> bool:
    return isinstance(p, dict) and set(p) == {"carrier", "pub"} and isinstance(p["carrier"], str) and _is_hex(p["pub"])


def _shape_witness(w) -> bool:
    return (
        isinstance(w, dict) and set(w) == {"id", "carrier", "pub"}
        and isinstance(w["id"], str) and len(w["id"]) > 0
        and isinstance(w["carrier"], str) and _is_hex(w["pub"])
    )


def _shape_witness_set(ws) -> bool:
    return isinstance(ws, list) and len(ws) == WITNESSES and all(_shape_witness(w) for w in ws)


def _shape_successors(ss) -> bool:
    return isinstance(ss, list) and all(_shape_principal(s) for s in ss)


def _shape_genesis(g) -> bool:
    return (
        isinstance(g, dict)
        and g.get("format") == FORMAT
        and g.get("hash_carrier") == HASH_CARRIER
        and _is_hex(g.get("lineage_id"))
        and _is_hash(g.get("organism_key_id"))
        and _is_coords(g.get("sdkp"))
        and _shape_witness_set(g.get("witnesses"))
        and _shape_successors(g.get("successors"))
    )


def _shape_authorization(a) -> bool:
    return isinstance(a, dict) and set(a) == {"carrier", "pub", "sig"} and isinstance(a["carrier"], str) \
        and _is_hex(a["pub"]) and _is_hex(a["sig"])


def _shape_receipts(rs) -> bool:
    return isinstance(rs, list) and all(
        isinstance(r, dict) and set(r) == {"node", "sig"} and isinstance(r["node"], str) and _is_hex(r["sig"])
        for r in rs
    )


def _shape_token(t) -> bool:
    if not isinstance(t, dict):
        return False
    if t.get("type") == "emergency":
        return set(t) == {"type"}
    signed = isinstance(t.get("carrier"), str) and _is_hash(t.get("key_id")) and _is_hash(t.get("binding")) and _is_hex(t.get("sig"))
    if t.get("type") == "authority":
        return set(t) == {"type", "carrier", "key_id", "binding", "sig"} and signed
    if t.get("type") == "successor":
        basis = t.get("basis")
        if not (set(t) == {"type", "carrier", "key_id", "binding", "sig", "basis"} and signed and isinstance(basis, dict)):
            return False
        if basis.get("kind") == "handoff":
            return set(basis) == {"kind", "sig"} and _is_hex(basis["sig"])
        if basis.get("kind") == "silence":
            return set(basis) == {"kind", "receipts"} and _shape_receipts(basis["receipts"])
    return False


def _shape_entry(e, need_commit: bool) -> bool:
    if not (isinstance(e, dict) and set(e) == {"kind", "proposal", "sdkp", "token", "commit", "biography_hash"}):
        return False
    if not (e["kind"] in KINDS and isinstance(e["proposal"], dict) and _is_coords(e["sdkp"]) and _is_hash(e["biography_hash"])):
        return False
    if not (e["token"] is None or isinstance(e["token"], dict)):
        return False
    if e["commit"] is None:
        return not need_commit
    return isinstance(e["commit"], dict) and set(e["commit"]) == {"receipts"} and _shape_receipts(e["commit"]["receipts"])


def _shape_lineage(lineage) -> bool:
    return isinstance(lineage, dict) and set(lineage) == {"genesis", "entries"} and isinstance(lineage["entries"], list)


# --------------------------------------------------------------------------
# The named checks
# --------------------------------------------------------------------------
def _genesis_signature_verifies(genesis_authorization, genesis) -> bool:
    return carrier_verify(genesis_authorization["carrier"], genesis_authorization["pub"],
                          genesis_message(genesis), genesis_authorization["sig"])


def _roles_are_distinct(organism_key_id, principal, witnesses, successors) -> bool:
    """No key holds two seats. The organism is not a witness and not the
    authority; the authority is not a witness; a successor is neither the
    organism nor a witness. (Reykjavik s3.1: family and controlled
    institutions cannot form an approval coalition.)"""
    witness_keys = [kid(w) for w in witnesses]
    witness_ids = [w["id"] for w in witnesses]
    if len(set(witness_keys)) != len(witness_keys) or len(set(witness_ids)) != len(witness_ids):
        return False
    if organism_key_id in witness_keys:
        return False
    if principal is not None and (kid(principal) == organism_key_id or kid(principal) in witness_keys):
        return False
    for s in successors:
        if kid(s) == organism_key_id or kid(s) in witness_keys:
            return False
    return True


def _carriers_are_known(*groups) -> bool:
    """A key on a carrier this verifier cannot check may hold no seat."""
    return all(member["carrier"] in CARRIERS for group in groups for member in group)


def _kind_matches_token(kind, token) -> bool:
    """s3.3: the emergency path may only reduce privilege. s3.5: a successor
    takes up authority itself. Everything else needs the authority in force."""
    if kind in EMERGENCY:
        return token["type"] == "emergency"
    if kind == "succession":
        return token["type"] == "successor"
    return token["type"] == "authority"


def _token_is_external(state, token) -> bool:
    in_force = kid(state["principal"]) if state["principal"] else None
    return token["key_id"] != state["organism_key_id"] and in_force != state["organism_key_id"]


def _token_binds(token, prior_hash, entry) -> bool:
    return token["binding"] == binding_for(prior_hash, entry["kind"], entry["proposal"], entry["sdkp"])


def _token_names_key_in_force(state, token) -> bool:
    principal = state["principal"]
    return token["carrier"] == principal["carrier"] and token["key_id"] == kid(principal)


def _token_signature_verifies(state, token) -> bool:
    principal = state["principal"]
    return carrier_verify(principal["carrier"], principal["pub"], token_message(token["binding"]), token["sig"])


def _successor_is_designated(state, new_principal) -> bool:
    """s3.5: designated before silence, by the authority, in a witnessed entry."""
    return kid(new_principal) in [kid(s) for s in state["successors"]]


def _successor_key_was_revoked(state, new_principal) -> bool:
    """s3.3: restoration needs the ordinary path. A revoked key does not come
    back by being someone's heir."""
    return kid(new_principal) in state["revoked"]


def _successor_accepts(token, new_principal) -> bool:
    """The incoming authority proves it holds the key it is taking up."""
    return (
        token["carrier"] == new_principal["carrier"]
        and token["key_id"] == kid(new_principal)
        and carrier_verify(new_principal["carrier"], new_principal["pub"], accept_message(token["binding"]), token["sig"])
    )


def _count_receipts(state, receipts, message):
    """(all_valid, carriers). Every listed receipt must be from a distinct
    witness in force and must verify. Returns the carrier of each."""
    in_force = {w["id"]: w for w in state["witnesses"]}
    seen, carriers = set(), []
    for receipt in receipts:
        witness = in_force.get(receipt["node"])
        if witness is None or receipt["node"] in seen:
            return False, []
        seen.add(receipt["node"])
        if not carrier_verify(witness["carrier"], witness["pub"], message, receipt["sig"]):
            return False, []
        carriers.append(witness["carrier"])
    return True, carriers


def _succession_basis_holds(state, token, prior_hash) -> bool:
    """s3.5: activation needs the previously authorized conditions AND
    independent evidence. Either the outgoing authority hands over in person,
    or a witness quorum attests that it is unavailable."""
    basis = token["basis"]
    if basis["kind"] == "handoff":
        outgoing = state["principal"]
        return outgoing is not None and carrier_verify(
            outgoing["carrier"], outgoing["pub"], handoff_message(token["binding"]), basis["sig"])
    valid, carriers = _count_receipts(state, basis["receipts"], silence_message(state["lineage_id"], prior_hash))
    return valid and len(carriers) >= QUORUM


def _commit_proof_holds(state, entry, checkpoint_hash_) -> bool:
    """s3.2 / s4.3 witness_commit_proof: a quorum of the witnesses in force
    recorded exactly this commit as the exact successor of the last one."""
    valid, carriers = _count_receipts(state, entry["commit"]["receipts"], commit_message(checkpoint_hash_))
    return valid and len(carriers) >= QUORUM


def _tip_is_sealed(state, retired) -> bool:
    """PROPOSAL (not from the corpus). A checkpoint names its parent, so a
    quorum of receipts on the tip seals every entry before it. The verifier
    asks one question of a lineage that has outlived a carrier: is the TIP
    recorded by a quorum of witnesses on carriers I still trust? Receipts on a
    retired carrier are valid; they do not count here."""
    if state["index"] == 0:
        return True
    return sum(1 for carrier in state["tip_receipt_carriers"] if carrier not in retired) >= QUORUM


def _walk_into_donor(state, entry, terrain_rules, peers, guard):
    proposal = entry["proposal"]
    donor_id, donor_hash, segment = proposal.get("from"), proposal.get("donor_biography_hash"), proposal.get("segment_hash")
    if not (isinstance(donor_id, str) and _is_hash(donor_hash) and _is_hash(segment)):
        return "malformed"
    peer = (peers or {}).get(donor_id)
    if not (isinstance(peer, dict) and "lineage" in peer and "genesis_authorization" in peer):
        return "transfer-donor-missing"
    marker = (donor_id, donor_hash)
    if marker in guard:
        return "transfer-cycle"
    ok, _reason, _index, hit = _walk(peer["lineage"], peer["genesis_authorization"], terrain_rules, peers,
                                     guard | {marker}, upto=donor_hash)
    if not ok:
        return "transfer-donor-invalid"
    if peer["lineage"]["genesis"]["lineage_id"] != donor_id or hit["kind"] != "transfer_out":
        return "transfer-cross-hash"
    if hit["proposal"].get("to") != state["lineage_id"] or hit["proposal"].get("segment_hash") != segment:
        return "transfer-cross-hash"
    return None


# --------------------------------------------------------------------------
# The walk
# --------------------------------------------------------------------------
def verify_external(genesis_authorization, genesis):
    if not (_shape_authorization(genesis_authorization) and _shape_genesis(genesis)):
        return False, "malformed"
    founder = {"carrier": genesis_authorization["carrier"], "pub": genesis_authorization["pub"]}
    if not _carriers_are_known(genesis["witnesses"], genesis["successors"]):
        return False, "carrier-unknown"
    if not _roles_are_distinct(genesis["organism_key_id"], founder, genesis["witnesses"], genesis["successors"]):
        return False, "role-overlap"
    if not _genesis_signature_verifies(genesis_authorization, genesis):
        return False, "genesis-authorization"
    return True, "ok"


def initial_state(genesis: dict, genesis_authorization: dict) -> dict:
    state = {
        "lineage_id": genesis["lineage_id"],
        "organism_key_id": genesis["organism_key_id"],
        "genesis_hash": genesis_hash(genesis),
        "principal": {"carrier": genesis_authorization["carrier"], "pub": genesis_authorization["pub"]},
        "revoked": [],
        "frozen": False,
        "successors": [dict(s) for s in genesis["successors"]],
        "witnesses": [dict(w) for w in genesis["witnesses"]],
        "prior_hash": genesis_hash(genesis),
        "sdkp": list(genesis["sdkp"]),
        "index": 0,
    }
    # Enrollment checkpoint: sequence 0, parentless (Humble Seed M4).
    state["cp"] = checkpoint_fields(
        state["lineage_id"], 0, ZERO, state["genesis_hash"], gates_root(state), state["genesis_hash"])
    state["cp_hash"] = checkpoint_hash(state["cp"])
    state["tip_receipt_carriers"] = []
    return state


def next_checkpoint(state_before: dict, state_after: dict, entry: dict) -> dict:
    """The checkpoint a witness records for this entry: exact successor of the last."""
    return checkpoint_fields(
        state_before["lineage_id"], state_before["index"] + 1, state_before["cp_hash"],
        state_before["genesis_hash"], gates_root(state_after), entry["biography_hash"])


def step(state, entry, terrain_rules, peers=None, guard=frozenset(), check_commit=True):
    """The constitution applied to ONE entry. Returns (ok, reason, new_state).
    A witness node calls this with check_commit=False before it records and
    signs; the walk calls it with check_commit=True."""
    if not _shape_entry(entry, need_commit=check_commit):
        return False, "malformed", state
    kind, token, prior_hash = entry["kind"], entry["token"], state["prior_hash"]

    if token is None:
        return False, "token-missing", state
    if not _shape_token(token):
        return False, "malformed", state

    # -- s3.3: a frozen lineage accepts only what lifts or reduces ----------
    if state["frozen"] and kind not in ALLOWED_WHILE_FROZEN:
        return False, "frozen", state
    # -- who may authorize what -----------------------------------------------
    if not _kind_matches_token(kind, token):
        return False, "token-type", state

    if token["type"] == "authority":
        if state["principal"] is None:
            return False, "authority-vacant", state
        if not _token_is_external(state, token):                      # v0.1 s4 line 1
            return False, "token-not-external", state
        if not _token_binds(token, prior_hash, entry):                # v0.1 s4 line 2
            return False, "token-unbound", state
        if not _token_names_key_in_force(state, token):               # v0.1 s4 line 3
            return False, "token-key", state
        if not _token_signature_verifies(state, token):
            return False, "token-signature", state
    elif token["type"] == "successor":
        new_principal = entry["proposal"].get("new_principal")
        if not _shape_principal(new_principal):
            return False, "malformed", state
        if not _carriers_are_known([new_principal]):
            return False, "carrier-unknown", state
        if not _successor_is_designated(state, new_principal):
            return False, "succession-undesignated", state
        if _successor_key_was_revoked(state, new_principal):
            return False, "succession-revoked", state
        if not _roles_are_distinct(state["organism_key_id"], new_principal, state["witnesses"], []):
            return False, "role-overlap", state
        if not _token_binds(token, prior_hash, entry):
            return False, "token-unbound", state
        if not _successor_accepts(token, new_principal):
            return False, "token-signature", state
        if not _succession_basis_holds(state, token, prior_hash):
            return False, "succession-basis", state

    # -- position: development moves, governance does not ----------------------
    if kind in GOVERNANCE:
        if entry["sdkp"] != state["sdkp"]:
            return False, "governance-moved", state
    elif terrain_rules is not None:
        if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):   # v0.1 s4 line 4
            return False, "terrain", state

    if entry["biography_hash"] != biography_hash(prior_hash, entry):  # v0.1 s4 line 5
        return False, "biography-hash", state

    new_state = dict(state)
    proposal = entry["proposal"]
    if kind == "succession":
        new_state["principal"] = dict(proposal["new_principal"])
        new_state["successors"] = []
    elif kind == "succession_constitution":
        successors = proposal.get("successors")
        if not _shape_successors(successors):
            return False, "malformed", state
        if not _carriers_are_known(successors):
            return False, "carrier-unknown", state
        if not _roles_are_distinct(state["organism_key_id"], state["principal"], state["witnesses"], successors):
            return False, "role-overlap", state
        new_state["successors"] = [dict(s) for s in successors]
    elif kind == "witness_change":
        witnesses = proposal.get("witnesses")
        if not _shape_witness_set(witnesses):
            return False, "malformed", state
        if not _carriers_are_known(witnesses):
            return False, "carrier-unknown", state
        if not _roles_are_distinct(state["organism_key_id"], state["principal"], witnesses, state["successors"]):
            return False, "role-overlap", state
        new_state["witnesses"] = [dict(w) for w in witnesses]
    elif kind == "revoke":
        if state["principal"] is None or proposal.get("key_id") != kid(state["principal"]):
            return False, "revoke-target", state
        new_state["revoked"] = state["revoked"] + [proposal["key_id"]]
        new_state["principal"] = None
    elif kind == "freeze":
        if state["frozen"]:
            return False, "freeze-state", state
        new_state["frozen"] = True
    elif kind == "unfreeze":
        if not state["frozen"]:
            return False, "freeze-state", state
        new_state["frozen"] = False
    elif kind == "transfer_in":
        refusal = _walk_into_donor(state, entry, terrain_rules, peers, guard)
        if refusal is not None:
            return False, refusal, state

    cp = next_checkpoint(state, new_state, entry)
    cp_hash = checkpoint_hash(cp)
    tip_receipt_carriers = []
    if check_commit:
        if not _commit_proof_holds(state, entry, cp_hash):
            return False, "commit-proof", state
        in_force = {w["id"]: w["carrier"] for w in state["witnesses"]}
        tip_receipt_carriers = [in_force[receipt["node"]] for receipt in entry["commit"]["receipts"]]

    new_state["prior_hash"] = entry["biography_hash"]
    new_state["sdkp"] = list(entry["sdkp"])
    new_state["index"] = state["index"] + 1
    new_state["cp"] = cp
    new_state["cp_hash"] = cp_hash
    new_state["tip_receipt_carriers"] = tip_receipt_carriers
    return True, "ok", new_state


def _walk(lineage, genesis_authorization, terrain_rules, peers, guard, upto=None):
    """Returns (ok, reason, index, hit-or-final-state)."""
    if not _shape_lineage(lineage):
        return False, "malformed", None, None
    genesis = lineage["genesis"]
    ok, reason = verify_external(genesis_authorization, genesis)
    if not ok:
        return False, reason, None, None
    state = initial_state(genesis, genesis_authorization)
    for index, entry in enumerate(lineage["entries"]):
        ok, reason, state = step(state, entry, terrain_rules, peers, guard)
        if not ok:
            return False, reason, index, None
        if upto is not None and state["prior_hash"] == upto:
            return True, "ok", index, entry
    if upto is not None:
        return False, "prefix-not-found", None, None
    return True, "ok", None, state


def walk(lineage, genesis_authorization, terrain_rules, peers=None, retired=frozenset()):
    """(ok, reason, index_of_refusal). Fail-closed.

    `retired` is the VERIFIER'S OWN list of carriers it no longer trusts. It
    never comes from the lineage."""
    try:
        ok, reason, index, state = _walk(lineage, genesis_authorization, terrain_rules, peers, frozenset())
        if ok and retired and not _tip_is_sealed(state, frozenset(retired)):
            return False, "tip-not-sealed", state["index"] - 1
        return ok, reason, index
    except Exception as exc:
        return False, "malformed:" + type(exc).__name__, None


def final_state(lineage, genesis_authorization, terrain_rules, peers=None):
    """The state at the tip of a lineage that walks, else None."""
    try:
        ok, _reason, _index, state = _walk(lineage, genesis_authorization, terrain_rules, peers, frozenset())
        return state if ok else None
    except Exception:
        return None


def valid(lineage, genesis_authorization, terrain_rules, peers=None, retired=frozenset()) -> bool:
    """Offline verdict. True means: well-formed under the constitution AND every
    entry was recorded by a witness quorum. It does not mean 'latest'; only a
    consulted witness can say that (see audit in mlaa2_live.py)."""
    return walk(lineage, genesis_authorization, terrain_rules, peers, retired)[0]
