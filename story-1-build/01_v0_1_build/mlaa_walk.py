"""
MLAA v0.1 -- reference verification walk (CANON side of the build)
===================================================================

Executable reading of section 4 of

    "Millennial Lineage Authorization System -- The Constitution as
     Executable Algorithm", Architecture Document v0.1, 8 December 2026.

Rules this file keeps:

  * It is VERIFIER-ONLY. There is no code path here to a private key: no key
    generation, no signing. (The battery checks the source for that.)
  * It implements the five lines of the section 4 walk in the order the
    document gives them, each as ONE named check, so each can be switched off
    by the mutation lane and shown to matter.
  * Where the document is silent, the choice made is recorded in
    BUILD_REPORT.md under "Builder's choices". Those are proposals, not
    rulings.
  * No repair lives here. Candidate repairs are in mlaa_candidates.py and are
    not canon.

Every refusal carries a reason code. The battery asserts on the exact reason,
so a lineage refused for the wrong reason counts as a harness failure.
"""
from __future__ import annotations

import hashlib
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

FORMAT = "MLAA-0.1"
HASH_CARRIER = "sha256"
KINDS = ("mutation", "transfer_out", "transfer_in", "forgiveness", "succession")

# --------------------------------------------------------------------------
# Substrate adapters, verification half only.
# A carrier is: a name, and a way to load a raw public key that can verify.
# --------------------------------------------------------------------------
CARRIERS = {
    "ed25519": Ed25519PublicKey.from_public_bytes,
    "ed448": Ed448PublicKey.from_public_bytes,
}
try:  # post-quantum carrier (FIPS 204), present in recent `cryptography`
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey

    CARRIERS["ml-dsa-65"] = MLDSA65PublicKey.from_public_bytes
except Exception:  # library without ML-DSA: the carrier is simply unknown
    pass


# --------------------------------------------------------------------------
# Canonical bytes and hashing
# --------------------------------------------------------------------------
def canon(obj) -> bytes:
    """Canonical JSON: sorted keys, no whitespace, ASCII only, no NaN."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def H(tag: str, *parts: bytes) -> str:
    """Domain-separated SHA-256. Each part is prefixed by its 8-byte length."""
    h = hashlib.sha256()
    h.update(tag.encode("ascii") + b"\x00")
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.hexdigest()


def key_id(carrier: str, pub_hex: str) -> str:
    return H("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


def genesis_hash(genesis: dict) -> str:
    return H("genesis", canon(genesis))


def proposal_hash(kind: str, proposal: dict, sdkp: list) -> str:
    return H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))


def binding_for(prior_hash: str, kind: str, proposal: dict, sdkp: list) -> str:
    """What a token must be bound to: the exact proposal AND the prior hash."""
    return H(
        "bind",
        bytes.fromhex(prior_hash),
        bytes.fromhex(proposal_hash(kind, proposal, sdkp)),
    )


def biography_hash(prior_hash: str, entry: dict) -> str:
    """hash(prior_hash, entry.authorized_event) -- section 4, line 5."""
    authorized_event = {
        "kind": entry["kind"],
        "proposal": entry["proposal"],
        "sdkp": entry["sdkp"],
        "token": entry["token"],
    }
    return H("bio", bytes.fromhex(prior_hash), canon(authorized_event))


def genesis_message(genesis: dict) -> bytes:
    return b"MLAA-0.1/genesis\x00" + bytes.fromhex(genesis_hash(genesis))


def token_message(binding: str) -> bytes:
    return b"MLAA-0.1/token\x00" + bytes.fromhex(binding)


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
# Terrain rules
# --------------------------------------------------------------------------
class TerrainRules:
    """Invariant 4, read literally: a change must register on more than one
    coordinate. Coordinates are opaque numbers here. This reader counts the
    axes that moved; it does not know what the axes mean, and it does not
    test whether they are independent of one another."""

    def __init__(self, min_axes: int = 2):
        self.min_axes = min_axes

    def accepts_multi_coordinate(self, previous, current) -> bool:
        if not (_is_coords(previous) and _is_coords(current)):
            return False
        if len(previous) != len(current):
            return False
        moved = sum(1 for a, b in zip(previous, current) if a != b)
        return moved >= self.min_axes


# --------------------------------------------------------------------------
# Shape checks (parsing, not constitution; not in the mutation lane)
# --------------------------------------------------------------------------
def _is_hash(x) -> bool:
    if not (isinstance(x, str) and len(x) == 64):
        return False
    return all(c in "0123456789abcdef" for c in x)


def _is_hex(x) -> bool:
    if not (isinstance(x, str) and len(x) % 2 == 0 and len(x) > 0):
        return False
    return all(c in "0123456789abcdef" for c in x)


def _is_coords(x) -> bool:
    if not (isinstance(x, list) and len(x) >= 2):
        return False
    return all(isinstance(v, int) and not isinstance(v, bool) for v in x)


def _shape_principal(p) -> bool:
    return (
        isinstance(p, dict)
        and isinstance(p.get("carrier"), str)
        and _is_hex(p.get("pub"))
    )


def _shape_genesis(g) -> bool:
    # Required keys must be present. Extra keys are allowed: the whole object
    # is hashed and that hash is what the held authorization signs.
    return (
        isinstance(g, dict)
        and g.get("format") == FORMAT
        and g.get("hash_carrier") == HASH_CARRIER
        and _is_hex(g.get("lineage_id"))
        and _is_hash(g.get("organism_key_id"))
        and _is_coords(g.get("sdkp"))
    )


def _shape_authorization(a) -> bool:
    return (
        isinstance(a, dict)
        and set(a) == {"carrier", "pub", "sig"}
        and _shape_principal(a)
        and _is_hex(a.get("sig"))
    )


def _shape_token(t) -> bool:
    # Exact key set: a field outside this set would be covered by nothing.
    return (
        isinstance(t, dict)
        and set(t) == {"carrier", "key_id", "binding", "sig"}
        and isinstance(t["carrier"], str)
        and _is_hash(t["key_id"])
        and _is_hash(t["binding"])
        and _is_hex(t["sig"])
    )


def _shape_entry(e) -> bool:
    return (
        isinstance(e, dict)
        and set(e) == {"kind", "proposal", "sdkp", "token", "biography_hash"}
        and e["kind"] in KINDS
        and isinstance(e["proposal"], dict)
        and _is_coords(e["sdkp"])
        and (e["token"] is None or isinstance(e["token"], dict))
        and _is_hash(e["biography_hash"])
    )


def _shape_lineage(lineage) -> bool:
    return (
        isinstance(lineage, dict)
        and set(lineage) == {"genesis", "entries"}
        and isinstance(lineage["entries"], list)
    )


# --------------------------------------------------------------------------
# The named checks. One function per line of the constitution.
# --------------------------------------------------------------------------
def _genesis_authority_is_proposer(genesis_authorization: dict, genesis: dict) -> bool:
    """Invariant 2 at the root: the founding authority may not be the organism."""
    founder = key_id(genesis_authorization["carrier"], genesis_authorization["pub"])
    return founder == genesis["organism_key_id"]


def _genesis_signature_verifies(genesis_authorization: dict, genesis: dict) -> bool:
    return carrier_verify(
        genesis_authorization["carrier"],
        genesis_authorization["pub"],
        genesis_message(genesis),
        genesis_authorization["sig"],
    )


def _token_is_external(state: dict, token: dict) -> bool:
    """Section 4 line 1. What a walk can see of externality is a RELATION:
    the key that issued the token is not the proposer's key, and the key in
    force is not the proposer's key. It cannot see custody."""
    in_force = key_id(state["principal"]["carrier"], state["principal"]["pub"])
    return (
        token["key_id"] != state["organism_key_id"]
        and in_force != state["organism_key_id"]
    )


def _token_binds(token: dict, prior_hash: str, entry: dict) -> bool:
    """Section 4 line 2. Bound to the exact proposal and to the prior hash."""
    expected = binding_for(prior_hash, entry["kind"], entry["proposal"], entry["sdkp"])
    return token["binding"] == expected


def _token_names_key_in_force(state: dict, token: dict) -> bool:
    """Section 4 line 3, first half: the token must name the key that was in
    force at this generation -- not a later key, not an earlier one."""
    principal = state["principal"]
    return (
        token["carrier"] == principal["carrier"]
        and token["key_id"] == key_id(principal["carrier"], principal["pub"])
    )


def _token_signature_verifies(state: dict, token: dict) -> bool:
    """Section 4 line 3, second half: and it must verify under that key."""
    principal = state["principal"]
    return carrier_verify(
        principal["carrier"], principal["pub"], token_message(token["binding"]), token["sig"]
    )


def _succession_hands_authority_to_proposer(state: dict, new_principal: dict) -> bool:
    """Invariants 1 and 2 at succession: not even the sitting authority may
    make the organism its own authority."""
    return key_id(new_principal["carrier"], new_principal["pub"]) == state["organism_key_id"]


def _walk_into_donor(state, entry, terrain_rules, peers, guard):
    """Section 5, transfer step 5: 'Later verification of recipient walks into
    donor lineage or fails.' Returns None if satisfied, else a reason code."""
    proposal = entry["proposal"]
    donor_id = proposal.get("from")
    donor_hash = proposal.get("donor_biography_hash")
    segment = proposal.get("segment_hash")
    if not (isinstance(donor_id, str) and _is_hash(donor_hash) and _is_hash(segment)):
        return "malformed"
    peer = (peers or {}).get(donor_id)
    if not (isinstance(peer, dict) and "lineage" in peer and "genesis_authorization" in peer):
        return "transfer-donor-missing"
    marker = (donor_id, donor_hash)
    if marker in guard:
        return "transfer-cycle"
    ok, _reason, _index, hit = _walk(
        peer["lineage"],
        peer["genesis_authorization"],
        terrain_rules,
        peers,
        guard | {marker},
        upto=donor_hash,
    )
    if not ok:
        return "transfer-donor-invalid"
    if peer["lineage"]["genesis"]["lineage_id"] != donor_id:
        return "transfer-cross-hash"
    if hit["kind"] != "transfer_out":
        return "transfer-cross-hash"
    if hit["proposal"].get("to") != state["lineage_id"]:
        return "transfer-cross-hash"
    if hit["proposal"].get("segment_hash") != segment:
        return "transfer-cross-hash"
    return None


# --------------------------------------------------------------------------
# The walk
# --------------------------------------------------------------------------
def verify_external(genesis_authorization, genesis):
    """Section 4: verify_external(genesis_authorization, lineage.genesis)."""
    if not (_shape_authorization(genesis_authorization) and _shape_genesis(genesis)):
        return False, "malformed"
    if _genesis_authority_is_proposer(genesis_authorization, genesis):
        return False, "genesis-not-external"
    if not _genesis_signature_verifies(genesis_authorization, genesis):
        return False, "genesis-authorization"
    return True, "ok"


def initial_state(genesis: dict, genesis_authorization: dict) -> dict:
    return {
        "lineage_id": genesis["lineage_id"],
        "organism_key_id": genesis["organism_key_id"],
        "principal": {
            "carrier": genesis_authorization["carrier"],
            "pub": genesis_authorization["pub"],
        },
        "prior_hash": genesis_hash(genesis),
        "sdkp": list(genesis["sdkp"]),
        "index": 0,
    }


def step(state, entry, terrain_rules, peers=None, guard=frozenset()):
    """The constitution applied to ONE entry. The live gate calls this same
    function at the tip; the walk folds it over the whole lineage.
    Returns (ok, reason, new_state). On refusal the state is unchanged."""
    if not _shape_entry(entry):
        return False, "malformed", state
    token = entry["token"]
    prior_hash = state["prior_hash"]

    if token is None:
        return False, "token-missing", state
    if not _shape_token(token):
        return False, "malformed", state

    # -- section 4, line 1 --------------------------------------------------
    if not _token_is_external(state, token):
        return False, "token-not-external", state
    # -- section 4, line 2 --------------------------------------------------
    if not _token_binds(token, prior_hash, entry):
        return False, "token-unbound", state
    # -- section 4, line 3 --------------------------------------------------
    if not _token_names_key_in_force(state, token):
        return False, "token-key", state
    if not _token_signature_verifies(state, token):
        return False, "token-signature", state
    # -- section 4, line 4 --------------------------------------------------
    if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):
        return False, "terrain", state
    # -- section 4, line 5 --------------------------------------------------
    if entry["biography_hash"] != biography_hash(prior_hash, entry):
        return False, "biography-hash", state

    new_state = dict(state)

    # -- section 7, key rotation / succession --------------------------------
    if entry["kind"] == "succession":
        new_principal = entry["proposal"].get("new_principal")
        if not _shape_principal(new_principal):
            return False, "malformed", state
        if new_principal["carrier"] not in CARRIERS:
            return False, "succession-carrier", state
        if _succession_hands_authority_to_proposer(state, new_principal):
            return False, "succession-not-external", state
        new_state["principal"] = {
            "carrier": new_principal["carrier"],
            "pub": new_principal["pub"],
        }

    # -- section 5, transfer / recombination --------------------------------
    if entry["kind"] == "transfer_in":
        refusal = _walk_into_donor(state, entry, terrain_rules, peers, guard)
        if refusal is not None:
            return False, refusal, state

    new_state["prior_hash"] = entry["biography_hash"]
    new_state["sdkp"] = list(entry["sdkp"])
    new_state["index"] = state["index"] + 1
    return True, "ok", new_state


def _walk(lineage, genesis_authorization, terrain_rules, peers, guard, upto=None):
    """Returns (ok, reason, index, hit). `upto` walks a prefix and returns the
    entry whose biography hash equals it."""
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
    return True, "ok", None, None


def walk(lineage, genesis_authorization, terrain_rules, peers=None):
    """(ok, reason, index_of_refusal). Fail-closed: an input that makes the
    walk raise is refused, with a reason that says so."""
    try:
        ok, reason, index, _hit = _walk(
            lineage, genesis_authorization, terrain_rules, peers, frozenset()
        )
        return ok, reason, index
    except Exception as exc:  # fail-closed; the battery asserts exact reasons
        return False, "malformed:" + type(exc).__name__, None


def valid(lineage, genesis_authorization, terrain_rules, peers=None) -> bool:
    """function valid(lineage, genesis_authorization, terrain_rules) -> boolean

    `peers` is the one addition to the document's signature: once a lineage
    holds a transfer, section 5 requires walking into the donor, so the donor
    lineages and their genesis authorizations must reach the walk somehow."""
    return walk(lineage, genesis_authorization, terrain_rules, peers)[0]
