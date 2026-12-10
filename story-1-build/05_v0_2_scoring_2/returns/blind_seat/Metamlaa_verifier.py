#!/usr/bin/env python3
"""
MLAA-0.2 blind verifier, written from MLAA_v0_2_Wire_Spec.md alone.

What this file does:
  - Implements canon, H, key_id, checkpoint, gates_root, signed-message
    construction exactly as the wire spec defines them.
  - Walks each lineage entry by entry, in spec order, refusing at the
    first entry that fails any check. A refusal at genesis has no index.
  - Uses cryptography for Ed25519 / Ed448 and OpenSSL (openssl pkeyutl)
    for ML-DSA-65, because the Python cryptography build in this
    container has no ML-DSA primitive. The crypto primitive is the only
    part delegated to a library; the MLAA walk, checkpoint, gates, and
    receipts logic are all implemented here.
  - ML-DSA-65 public keys are converted from raw bytes to DER
    SubjectPublicKeyInfo (OID 2.16.840.1.101.3.4.3.18) for the OpenSSL
    call. No MLAA logic is delegated.

Interpretation choices where the spec is silent or ambiguous (all
documented here so a reader can disagree precisely):
  1. Proposal shapes: the spec says token / commit / receipt / key / seat
     shapes are "exactly", but it never says proposal shapes are exact.
     So this verifier requires only the fields the walk actually uses
     for each kind (e.g. succession needs new_principal, revoke needs
     key_id, transfer_in needs from / donor_biography_hash /
     segment_hash, succession_constitution needs successors,
     witness_change needs witnesses) and allows extra proposal keys.
     Biography still binds the full proposal, so extra keys cannot be
     smuggled past the hash.
  2. Witness change timing: commit receipts for the witness_change
     entry are judged against the witnesses in force BEFORE the entry
     (spec step 9), but the checkpoint gates_root for that entry uses
     the NEW witnesses (spec section 4: gates of state AFTER effects).
     This is the only reading under which the clean witness_change
     vectors verify (c12, c30). The alternative (gates also old) makes
     every witness_change commit fail.
  3. Retired-carrier check (spec section 6) is applied once, at the end
     of the outermost walk only, counting receipts on the last entry
     against the witnesses in force BEFORE that last entry (the set
     that actually signed the commit). Donor sub-walks stop early at a
     transfer_out entry, so they have no "last entry of the lineage"
     in the section-6 sense; applying section 6 to them would be a
     different rule from the one stated.
  4. Donor cycle detection: a walk is identified by
     (lineage_id, sought_hash), where sought_hash is None for the
     outermost walk and donor_biography_hash for a donor walk.
     Re-entering the same pair is refused. This lets A -> B -> A with
     a different sought hash proceed, while still refusing a true
     re-entry. No vector in this set exercises a cycle.
  5. Hex means lowercase hex, even length, non-zero length, per the
     spec's "lowercase hex strings of even, non-zero length". Uppercase
     hex is refused as a shape failure.
  6. Genesis: "at least" the listed keys, so extra genesis keys are
     allowed and are included in canon(genesis) / genesis_hash.
  7. Receipts hold: every receipt in the list must be good (right
     seat, no duplicate, signature verifies). One bad receipt spoils
     the list, even if three other good receipts remain. This follows
     the spec's "every receipt ... every sig verifies" wording.
  8. Unknown carrier in a witness / successor / new_principal /
     genesis_authorization is a refusal (cannot verify), not a skip.
  9. Emergency tokens carry no signature and no binding. This verifier
     therefore checks nothing about them beyond exact shape
     {"type": "emergency"}; the authorisation for revoke / freeze
     comes entirely from the commit receipts (which do bind the entry
     via the checkpoint). See ANALYSIS.md for why this is weak.

Self-checks run on every invocation:
  - constitution_root == H("constitution", "MLAA-0.2") == the constant
    in the spec.
  - checkpoint self-check vector from the spec (organism 00ff, n=1,
    prev 11*32, birth 22*32, gates 33*32, trace 44*32) hashes to
    d4d3fae42ce5f302910cb19a5d629b7c88e1477e24fff28ae6d6516db08b87a7.

Freshness / receipts:
  - A fresh nonce is drawn from the OS CSPRNG (secrets) on each run
    and printed with its source. It is not copied from any sealed
    artifact.
  - SHA-256 of the input vectors file, of the spec file (when given),
    and of this verifier source are printed, so a later reader can
    tell exactly what was verified, by what code, in which run.
  - Verdicts in this run are freshly reproduced by executing this
    verifier. Nothing is copied from a sealed or prior verdict list.

Usage:
  python3 mlaa_verifier.py <vectors.json> [--spec MLAA_v0_2_Wire_Spec.md]
                           [--verdicts verdicts.txt] [--raw raw_output.txt]
"""

import argparse
import hashlib
import json
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------- crypto

try:
    from cryptography.hazmat.primitives.asymmetric import ed25519 as _ed25519
    from cryptography.hazmat.primitives.asymmetric import ed448 as _ed448
    from cryptography.exceptions import InvalidSignature as _InvalidSignature
except Exception as _e:  # pragma: no cover
    print(f"cryptography import failed: {_e}", file=sys.stderr)
    raise

PUB_LEN = {"ed25519": 32, "ed448": 57, "ml-dsa-65": 1952}
SIG_LEN = {"ed25519": 64, "ed448": 114, "ml-dsa-65": 3309}
SUPPORTED = set(PUB_LEN.keys())
CONSTITUTION_ROOT = "04ca9851aafb2dfaf5efa2fbe91b62318d5d91fb618df1fb432a2df415ee7fd6"

_sig_cache = {}
_openssl_calls = [0]


def canon(x):
    return json.dumps(
        x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def H(tag, *parts):
    h = hashlib.sha256()
    h.update(tag.encode("ascii"))
    h.update(b"\x00")
    for p in parts:
        h.update(len(p).to_bytes(8, "big"))
        h.update(p)
    return h.hexdigest()


def raw_hex(s):
    return bytes.fromhex(s)


def is_hex(s):
    return (
        isinstance(s, str)
        and len(s) > 0
        and len(s) % 2 == 0
        and all(c in "0123456789abcdef" for c in s)
    )


def is_hash64(s):
    return is_hex(s) and len(s) == 64


def is_int(v):
    return type(v) is int


def is_sdkp(v):
    return isinstance(v, list) and len(v) >= 2 and all(type(x) is int for x in v)


def key_id_of(carrier, pub_hex):
    return H("key", carrier.encode("ascii"), raw_hex(pub_hex))


def is_key(k):
    if not isinstance(k, dict) or set(k.keys()) != {"carrier", "pub"}:
        return False
    if k["carrier"] not in SUPPORTED:
        return False
    return is_hex(k["pub"]) and len(k["pub"]) == 2 * PUB_LEN[k["carrier"]]


def is_seat(w):
    if not isinstance(w, dict) or set(w.keys()) != {"id", "carrier", "pub"}:
        return False
    if not isinstance(w["id"], str) or w["id"] == "":
        return False
    if w["carrier"] not in SUPPORTED:
        return False
    return is_hex(w["pub"]) and len(w["pub"]) == 2 * PUB_LEN[w["carrier"]]


def _der_len(n):
    if n < 128:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def _der_tlv(tag, content):
    return bytes([tag]) + _der_len(len(content)) + content


def _mldsa65_spki_der(pub_hex):
    pub = raw_hex(pub_hex)
    oid_content = bytes.fromhex("608648016503040312")  # 2.16.840.1.101.3.4.3.18
    oid_tlv = _der_tlv(0x06, oid_content)
    alg_id = _der_tlv(0x30, oid_tlv)
    bitstring = _der_tlv(0x03, b"\x00" + pub)
    return _der_tlv(0x30, alg_id + bitstring)


def _verify_mldsa65(pub_hex, sig_hex, msg):
    _openssl_calls[0] += 1
    spki = _mldsa65_spki_der(pub_hex)
    sig = raw_hex(sig_hex)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        pub_path = td / "pub.der"
        msg_path = td / "msg.bin"
        sig_path = td / "sig.bin"
        pub_path.write_bytes(spki)
        msg_path.write_bytes(msg)
        sig_path.write_bytes(sig)
        try:
            r = subprocess.run(
                [
                    "openssl", "pkeyutl", "-verify",
                    "-pubin", "-inkey", str(pub_path), "-keyform", "DER",
                    "-rawin", "-in", str(msg_path), "-sigfile", str(sig_path),
                ],
                capture_output=True,
                timeout=15,
            )
        except Exception:
            return False
        return r.returncode == 0


def verify_sig(carrier, pub_hex, sig_hex, msg):
    """True = verifies, False = does not verify, None = cannot verify."""
    if carrier not in SUPPORTED:
        return None
    if not is_hex(pub_hex) or len(pub_hex) != 2 * PUB_LEN[carrier]:
        return False
    if not is_hex(sig_hex) or len(sig_hex) != 2 * SIG_LEN[carrier]:
        return False
    cache_key = (carrier, pub_hex, sig_hex, bytes(msg))
    if cache_key in _sig_cache:
        return _sig_cache[cache_key]
    result = False
    if carrier == "ed25519":
        try:
            pub = _ed25519.Ed25519PublicKey.from_public_bytes(raw_hex(pub_hex))
            pub.verify(raw_hex(sig_hex), msg)
            result = True
        except Exception:
            result = False
    elif carrier == "ed448":
        try:
            pub = _ed448.Ed448PublicKey.from_public_bytes(raw_hex(pub_hex))
            pub.verify(raw_hex(sig_hex), msg)
            result = True
        except Exception:
            result = False
    elif carrier == "ml-dsa-65":
        result = _verify_mldsa65(pub_hex, sig_hex, msg)
    _sig_cache[cache_key] = result
    return result


# ---------------------------------------------------------------- gates / checkpoint

def gates_root(authority, revoked, frozen, successors, witnesses):
    G = {
        "principal": key_id_of(authority["carrier"], authority["pub"]) if authority else None,
        "revoked": sorted(revoked),
        "frozen": bool(frozen),
        "successors": [key_id_of(s["carrier"], s["pub"]) for s in successors],
        "witnesses": [
            {"id": w["id"], "key_id": key_id_of(w["carrier"], w["pub"])}
            for w in witnesses
        ],
    }
    return H("gates", canon(G))


def checkpoint_hash(n, genesis_hash, gates, trace_head, prev_checkpoint, lineage_id):
    payload = {
        "attested_trace_len": n,
        "birth_root": genesis_hash,
        "character_root": "00" * 32,
        "consumed_root": "00" * 32,
        "constitution_root": CONSTITUTION_ROOT,
        "gates_root": gates,
        "kind": "checkpoint",
        "mutation_sequence": n,
        "organism_id": lineage_id,
        "prev_checkpoint_hash": prev_checkpoint,
        "schema_version": "0.7",
        "sequence": n,
        "timestamp": "0.000000",
        "trace_head": trace_head,
    }
    return hashlib.sha256(canon(payload)).hexdigest()


def seats_apart(organism_key_id, authority, witnesses, successors):
    """Literal seats-apart from the spec. No extra distinctness invented."""
    if len(witnesses) != 4:
        return False
    ids = [w["id"] for w in witnesses]
    if len(set(ids)) != 4:
        return False
    wkids = [key_id_of(w["carrier"], w["pub"]) for w in witnesses]
    if len(set(wkids)) != 4:
        return False
    if organism_key_id in wkids:
        return False
    if authority is not None:
        akid = key_id_of(authority["carrier"], authority["pub"])
        if akid == organism_key_id or akid in wkids:
            return False
    for s in successors:
        skid = key_id_of(s["carrier"], s["pub"])
        if skid == organism_key_id or skid in wkids:
            return False
    return True


def receipts_hold(receipts, message, witnesses):
    if not isinstance(receipts, list):
        return False
    if len(receipts) < 3:
        return False
    by_id = {w["id"]: w for w in witnesses}
    seen = set()
    for r in receipts:
        if not isinstance(r, dict) or set(r.keys()) != {"node", "sig"}:
            return False
        node = r["node"]
        sig = r["sig"]
        if not isinstance(node, str) or node == "":
            return False
        if node in seen:
            return False
        seen.add(node)
        if node not in by_id:
            return False
        if not is_hex(sig):
            return False
        w = by_id[node]
        v = verify_sig(w["carrier"], w["pub"], sig, message)
        if v is not True:
            return False
    return True


def signed_msg(prefix, hash_hex):
    return prefix.encode("ascii") + b"\x00" + raw_hex(hash_hex)


# ---------------------------------------------------------------- walk

GOVERNANCE = {
    "succession", "succession_constitution", "witness_change",
    "revoke", "freeze", "unfreeze",
}
ALL_KINDS = GOVERNANCE | {"mutation", "transfer_out", "transfer_in", "forgiveness"}


def _fail(idx, reason):
    return (False, idx, reason, None)


def walk(lineage, genesis_auth, peers, min_axes, active, retired, stop_at):
    """
    Walk one lineage.
    active: set of (lineage_id, sought_hash) pairs already being walked.
    stop_at: None for a full walk, or a donor_biography_hash to stop at.
    Returns (ok, fail_index_or_None, reason, stopped_entry_or_None).
    fail_index None means a genesis refusal (no entry index).
    """
    # --- lineage shape
    if not isinstance(lineage, dict) or set(lineage.keys()) != {"genesis", "entries"}:
        return _fail(None, "lineage must have exactly genesis and entries")
    genesis = lineage["genesis"]
    entries = lineage["entries"]
    if not isinstance(genesis, dict):
        return _fail(None, "genesis is not an object")
    if not isinstance(entries, list):
        return _fail(None, "entries is not a list")

    # --- genesis shape (at least the listed keys)
    for k in ("format", "hash_carrier", "lineage_id", "organism_key_id",
              "sdkp", "successors", "witnesses"):
        if k not in genesis:
            return _fail(None, f"genesis missing {k}")
    if genesis["format"] != "MLAA-0.2":
        return _fail(None, "genesis format is not MLAA-0.2")
    if genesis["hash_carrier"] != "sha256":
        return _fail(None, "genesis hash_carrier is not sha256")
    lineage_id = genesis["lineage_id"]
    organism_key_id = genesis["organism_key_id"]
    if not is_hex(lineage_id):
        return _fail(None, "genesis lineage_id is not lowercase even hex")
    if not is_hash64(organism_key_id):
        return _fail(None, "genesis organism_key_id is not 64 hex")
    if not is_sdkp(genesis["sdkp"]):
        return _fail(None, "genesis sdkp is not a list of 2+ integers")
    witnesses0 = genesis["witnesses"]
    successors0 = genesis["successors"]
    if not isinstance(witnesses0, list) or len(witnesses0) != 4:
        return _fail(None, "genesis witnesses is not four seats")
    for w in witnesses0:
        if not is_seat(w):
            return _fail(None, "genesis witness seat shape or carrier is wrong")
    if not isinstance(successors0, list):
        return _fail(None, "genesis successors is not a list")
    for s in successors0:
        if not is_key(s):
            return _fail(None, "genesis successor key shape or carrier is wrong")

    # --- genesis authorization shape
    if not isinstance(genesis_auth, dict) or set(genesis_auth.keys()) != {"carrier", "pub", "sig"}:
        return _fail(None, "genesis_authorization must be exactly carrier, pub, sig")
    if genesis_auth["carrier"] not in SUPPORTED:
        return _fail(None, "genesis_authorization carrier cannot be verified")
    if not is_hex(genesis_auth["pub"]) or len(genesis_auth["pub"]) != 2 * PUB_LEN[genesis_auth["carrier"]]:
        return _fail(None, "genesis_authorization pub length is wrong")
    if not is_hex(genesis_auth["sig"]) or len(genesis_auth["sig"]) != 2 * SIG_LEN[genesis_auth["carrier"]]:
        return _fail(None, "genesis_authorization sig length is wrong")

    # --- genesis hash + signature + seats apart
    try:
        genesis_hash = H("genesis", canon(genesis))
    except Exception:
        return _fail(None, "genesis does not canon")
    authority = {"carrier": genesis_auth["carrier"], "pub": genesis_auth["pub"]}
    if not seats_apart(organism_key_id, authority, witnesses0, successors0):
        return _fail(None, "genesis seats are not apart")
    gv = verify_sig(
        genesis_auth["carrier"], genesis_auth["pub"], genesis_auth["sig"],
        signed_msg("MLAA-0.2/genesis", genesis_hash),
    )
    if gv is not True:
        return _fail(None, "genesis_authorization signature does not verify over genesis hash")

    # --- state after genesis
    revoked = []
    frozen = False
    successors = [dict(s) for s in successors0]
    witnesses = [dict(w) for w in witnesses0]
    prior_hash = genesis_hash
    position = list(genesis["sdkp"])
    last_checkpoint = checkpoint_hash(
        0, genesis_hash,
        gates_root(authority, revoked, frozen, successors, witnesses),
        genesis_hash, "00" * 32, lineage_id,
    )
    if stop_at is not None and prior_hash == stop_at:
        return _fail(None, "donor target is the genesis hash, so there is no donor entry")

    witnesses_before_last = None
    last_receipts = None

    for idx, entry in enumerate(entries):
        # --- entry shape
        if not isinstance(entry, dict) or set(entry.keys()) != {
            "biography_hash", "commit", "kind", "proposal", "sdkp", "token"
        }:
            return _fail(idx, "entry must have exactly biography_hash, commit, kind, proposal, sdkp, token")
        kind = entry["kind"]
        proposal = entry["proposal"]
        entry_sdkp = entry["sdkp"]
        token = entry["token"]
        commit = entry["commit"]
        bio_claim = entry["biography_hash"]
        if kind not in ALL_KINDS:
            return _fail(idx, f"unknown kind {kind!r}")
        if not isinstance(proposal, dict):
            return _fail(idx, "proposal is not an object")
        if not is_sdkp(entry_sdkp):
            return _fail(idx, "entry sdkp is not a list of 2+ integers")
        if not is_hash64(bio_claim):
            return _fail(idx, "biography_hash is not 64 hex")
        if not isinstance(commit, dict) or set(commit.keys()) != {"receipts"}:
            return _fail(idx, "commit must be exactly receipts")
        if not isinstance(commit["receipts"], list):
            return _fail(idx, "commit receipts is not a list")
        if token is None:
            return _fail(idx, "token is null")
        if not isinstance(token, dict) or "type" not in token:
            return _fail(idx, "token shape is wrong")
        ttype = token["type"]
        if ttype == "authority":
            if set(token.keys()) != {"type", "carrier", "key_id", "binding", "sig"}:
                return _fail(idx, "authority token must be exactly type, carrier, key_id, binding, sig")
            if not is_hash64(token["key_id"]) or not is_hash64(token["binding"]) or not is_hex(token["sig"]):
                return _fail(idx, "authority token key_id, binding, or sig hex is wrong")
        elif ttype == "successor":
            if set(token.keys()) != {"type", "carrier", "key_id", "binding", "sig", "basis"}:
                return _fail(idx, "successor token must be exactly type, carrier, key_id, binding, sig, basis")
            if not is_hash64(token["key_id"]) or not is_hash64(token["binding"]) or not is_hex(token["sig"]):
                return _fail(idx, "successor token key_id, binding, or sig hex is wrong")
            basis = token["basis"]
            if not isinstance(basis, dict) or "kind" not in basis:
                return _fail(idx, "successor basis shape is wrong")
            if basis["kind"] == "handoff":
                if set(basis.keys()) != {"kind", "sig"} or not is_hex(basis["sig"]):
                    return _fail(idx, "handoff basis must be exactly kind and hex sig")
            elif basis["kind"] == "silence":
                if set(basis.keys()) != {"kind", "receipts"} or not isinstance(basis["receipts"], list):
                    return _fail(idx, "silence basis must be exactly kind and receipts list")
            else:
                return _fail(idx, "successor basis kind is not handoff or silence")
        elif ttype == "emergency":
            if set(token.keys()) != {"type"}:
                return _fail(idx, "emergency token must be exactly type")
        else:
            return _fail(idx, f"unknown token type {ttype!r}")

        # --- frozen gate
        if frozen and kind not in {"unfreeze", "revoke", "succession"}:
            return _fail(idx, "lineage is frozen and this kind is not unfreeze, revoke, or succession")

        # --- token type must match kind
        if kind in {"revoke", "freeze"}:
            if ttype != "emergency":
                return _fail(idx, "revoke and freeze take an emergency token")
        elif kind == "succession":
            if ttype != "successor":
                return _fail(idx, "succession takes a successor token")
        else:
            if ttype != "authority":
                return _fail(idx, "this kind takes an authority token")

        # --- hashes for this entry
        try:
            proposal_hash = H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": entry_sdkp}))
            binding = H("bind", raw_hex(prior_hash), raw_hex(proposal_hash))
            biography = H("bio", raw_hex(prior_hash), canon({
                "kind": kind, "proposal": proposal, "sdkp": entry_sdkp, "token": token,
            }))
        except Exception:
            return _fail(idx, "entry does not canon")

        # --- token checks
        new_principal = None
        if ttype == "authority":
            if authority is None:
                return _fail(idx, "there is no authority in force for an authority token")
            akid = key_id_of(authority["carrier"], authority["pub"])
            if akid == organism_key_id:
                return _fail(idx, "authority is the organism")
            if token["key_id"] != akid:
                return _fail(idx, "authority token key_id is not the authority in force")
            if token["carrier"] != authority["carrier"]:
                return _fail(idx, "authority token carrier is not the authority in force")
            if token["binding"] != binding:
                return _fail(idx, "authority token binding does not match recomputed binding")
            tv = verify_sig(authority["carrier"], authority["pub"], token["sig"],
                            signed_msg("MLAA-0.2/token", binding))
            if tv is not True:
                return _fail(idx, "authority token signature does not verify over binding")
        elif ttype == "successor":
            # proposal.new_principal is required by the walk
            if "new_principal" not in proposal or not is_key(proposal["new_principal"]):
                return _fail(idx, "succession proposal.new_principal is not a key")
            new_principal = proposal["new_principal"]
            nkid = key_id_of(new_principal["carrier"], new_principal["pub"])
            succ_kids = [key_id_of(s["carrier"], s["pub"]) for s in successors]
            if nkid not in succ_kids:
                return _fail(idx, "succession new_principal is not among the successors in force")
            if nkid in revoked:
                return _fail(idx, "succession new_principal is revoked")
            if nkid == organism_key_id:
                return _fail(idx, "succession new_principal is the organism")
            wit_kids = [key_id_of(w["carrier"], w["pub"]) for w in witnesses]
            if nkid in wit_kids:
                return _fail(idx, "succession new_principal is a witness")
            if token["binding"] != binding:
                return _fail(idx, "successor token binding does not match recomputed binding")
            if token["carrier"] != new_principal["carrier"] or token["key_id"] != nkid:
                return _fail(idx, "successor token carrier or key_id is not the new principal")
            av = verify_sig(new_principal["carrier"], new_principal["pub"], token["sig"],
                            signed_msg("MLAA-0.2/accept", binding))
            if av is not True:
                return _fail(idx, "successor accept signature does not verify over binding")
            basis = token["basis"]
            if basis["kind"] == "handoff":
                if authority is None:
                    return _fail(idx, "handoff needs an authority in force")
                hv = verify_sig(authority["carrier"], authority["pub"], basis["sig"],
                                signed_msg("MLAA-0.2/handoff", binding))
                if hv is not True:
                    return _fail(idx, "handoff signature does not verify over binding")
            else:  # silence
                inner = H("silence", raw_hex(lineage_id), raw_hex(prior_hash))
                silence_msg = signed_msg("MLAA-0.2/silence", inner)
                if not receipts_hold(basis["receipts"], silence_msg, witnesses):
                    return _fail(idx, "silence receipts do not hold over the silence message")

        # --- position
        if kind in GOVERNANCE:
            if entry_sdkp != position:
                return _fail(idx, "governance sdkp must equal the current position")
        else:
            if len(entry_sdkp) != len(position):
                return _fail(idx, "development sdkp length differs from the current position")
            diff = sum(1 for a, b in zip(entry_sdkp, position) if a != b)
            if diff < min_axes:
                return _fail(idx, f"development sdkp differs in {diff} axes, fewer than min_axes {min_axes}")

        # --- biography
        if biography != bio_claim:
            return _fail(idx, "recomputed biography hash does not match the entry biography_hash")

        # --- effects (after_* is the state after this entry)
        after_authority = authority
        after_successors = successors
        after_witnesses = witnesses
        after_revoked = revoked
        after_frozen = frozen
        before_witnesses = witnesses

        if kind == "succession":
            after_authority = dict(new_principal)
            after_successors = []
        elif kind == "succession_constitution":
            if "successors" not in proposal or not isinstance(proposal["successors"], list):
                return _fail(idx, "succession_constitution proposal.successors is not a list")
            for s in proposal["successors"]:
                if not is_key(s):
                    return _fail(idx, "succession_constitution successor key shape or carrier is wrong")
            if not seats_apart(organism_key_id, authority, witnesses, proposal["successors"]):
                return _fail(idx, "succession_constitution successors break seats apart")
            after_successors = [dict(s) for s in proposal["successors"]]
        elif kind == "witness_change":
            if "witnesses" not in proposal or not isinstance(proposal["witnesses"], list) or len(proposal["witnesses"]) != 4:
                return _fail(idx, "witness_change proposal.witnesses is not four seats")
            for w in proposal["witnesses"]:
                if not is_seat(w):
                    return _fail(idx, "witness_change witness seat shape or carrier is wrong")
            if not seats_apart(organism_key_id, authority, proposal["witnesses"], successors):
                return _fail(idx, "witness_change witnesses break seats apart")
            after_witnesses = [dict(w) for w in proposal["witnesses"]]
        elif kind == "revoke":
            if authority is None:
                return _fail(idx, "revoke needs an authority in force")
            if "key_id" not in proposal or not is_hash64(proposal["key_id"]):
                return _fail(idx, "revoke proposal.key_id is not 64 hex")
            akid = key_id_of(authority["carrier"], authority["pub"])
            if proposal["key_id"] != akid:
                return _fail(idx, "revoke proposal.key_id is not the authority in force")
            after_revoked = list(revoked) + [akid]
            after_authority = None
        elif kind == "freeze":
            if frozen:
                return _fail(idx, "freeze when already frozen")
            after_frozen = True
        elif kind == "unfreeze":
            if not frozen:
                return _fail(idx, "unfreeze when not frozen")
            after_frozen = False
        elif kind == "transfer_in":
            if "from" not in proposal or not is_hex(proposal["from"]):
                return _fail(idx, "transfer_in proposal.from is not hex")
            if "donor_biography_hash" not in proposal or not is_hash64(proposal["donor_biography_hash"]):
                return _fail(idx, "transfer_in donor_biography_hash is not 64 hex")
            if "segment_hash" not in proposal or not is_hash64(proposal["segment_hash"]):
                return _fail(idx, "transfer_in segment_hash is not 64 hex")
            donor_id = proposal["from"]
            donor_hash = proposal["donor_biography_hash"]
            if (donor_id, donor_hash) in active:
                return _fail(idx, "donor walk would re-enter a lineage and hash already being walked")
            if not isinstance(peers, dict) or donor_id not in peers:
                return _fail(idx, "transfer_in donor is not in peers")
            donor_case = peers[donor_id]
            if not isinstance(donor_case, dict) or "lineage" not in donor_case or "genesis_authorization" not in donor_case:
                return _fail(idx, "transfer_in donor peer shape is wrong")
            donor_lineage = donor_case["lineage"]
            if not isinstance(donor_lineage, dict) or not isinstance(donor_lineage.get("genesis"), dict):
                return _fail(idx, "transfer_in donor lineage shape is wrong")
            if donor_lineage["genesis"].get("lineage_id") != donor_id:
                return _fail(idx, "donor lineage_id does not equal transfer_in from")
            new_active = set(active) | {(donor_id, donor_hash)}
            dok, d_idx, d_reason, stopped = walk(
                donor_lineage, donor_case["genesis_authorization"], peers,
                min_axes, new_active, retired=None, stop_at=donor_hash,
            )
            if not dok:
                if d_idx is None:
                    return _fail(idx, f"donor walk fails at genesis: {d_reason}")
                return _fail(idx, f"donor walk fails at donor entry {d_idx}: {d_reason}")
            if stopped is None:
                return _fail(idx, "donor walk never reaches the donor biography hash")
            if stopped["kind"] != "transfer_out":
                return _fail(idx, "donor entry at the donor biography hash is not a transfer_out")
            dp = stopped["proposal"]
            if not isinstance(dp, dict) or dp.get("to") != lineage_id:
                return _fail(idx, "donor transfer_out to is not this lineage")
            if dp.get("segment_hash") != proposal["segment_hash"]:
                return _fail(idx, "donor transfer_out segment_hash does not match transfer_in")

        # --- commit: checkpoint from AFTER state, receipts against BEFORE witnesses
        gates = gates_root(after_authority, after_revoked, after_frozen, after_successors, after_witnesses)
        ck = checkpoint_hash(idx + 1, genesis_hash, gates, bio_claim, last_checkpoint, lineage_id)
        cmsg = signed_msg("MLAA-0.2/commit", ck)
        if not receipts_hold(commit["receipts"], cmsg, before_witnesses):
            return _fail(idx, "commit receipts do not hold over the checkpoint commit message")

        # --- commit the state
        witnesses_before_last = before_witnesses
        last_receipts = commit["receipts"]
        authority = after_authority
        successors = after_successors
        witnesses = after_witnesses
        revoked = after_revoked
        frozen = after_frozen
        prior_hash = bio_claim
        position = list(entry_sdkp)
        last_checkpoint = ck

        if stop_at is not None and prior_hash == stop_at:
            return (True, None, "", entry)

    if stop_at is not None:
        return _fail(None, "donor walk never reaches the donor biography hash")

    # --- section 6: retired carriers, outermost walk only
    # retired is None for donor sub-walks (see header note 3).
    if retired:
        if entries:
            if witnesses_before_last is None:
                return _fail(len(entries) - 1, "retired check has no witnesses before the last entry")
            carrier_by_id = {w["id"]: w["carrier"] for w in witnesses_before_last}
            count = 0
            for r in last_receipts or []:
                if isinstance(r, dict) and r.get("node") in carrier_by_id:
                    if carrier_by_id[r["node"]] not in retired:
                        count += 1
            if count < 3:
                return _fail(
                    len(entries) - 1,
                    f"retired check: only {count} receipts on the last entry are on a carrier not in retired",
                )
    return (True, None, "", None)


def self_checks():
    # constitution root
    got = H("constitution", b"MLAA-0.2")
    if got != CONSTITUTION_ROOT:
        raise SystemExit(f"self-check failed: constitution root {got} != {CONSTITUTION_ROOT}")
    # checkpoint vector from the spec
    payload = {
        "attested_trace_len": 1,
        "birth_root": "22" * 32,
        "character_root": "00" * 32,
        "consumed_root": "00" * 32,
        "constitution_root": CONSTITUTION_ROOT,
        "gates_root": "33" * 32,
        "kind": "checkpoint",
        "mutation_sequence": 1,
        "organism_id": "00ff",
        "prev_checkpoint_hash": "11" * 32,
        "schema_version": "0.7",
        "sequence": 1,
        "timestamp": "0.000000",
        "trace_head": "44" * 32,
    }
    got_ck = hashlib.sha256(canon(payload)).hexdigest()
    want_ck = "d4d3fae42ce5f302910cb19a5d629b7c88e1477e24fff28ae6d6516db08b87a7"
    if got_ck != want_ck:
        raise SystemExit(f"self-check failed: checkpoint {got_ck} != {want_ck}")


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vectors", help="mlaa_v0_2_blind_vectors.json")
    ap.add_argument("--spec", default=None, help="MLAA_v0_2_Wire_Spec.md")
    ap.add_argument("--verdicts", default=None)
    ap.add_argument("--raw", default=None)
    args = ap.parse_args()

    self_checks()

    nonce = secrets.token_hex(16)
    nonce_source = "OS CSPRNG via Python secrets.token_hex (fresh per run, not copied from any sealed artifact)"

    vectors_path = Path(args.vectors)
    data = json.loads(vectors_path.read_text())
    terrain = data.get("terrain", {})
    min_axes = terrain.get("min_axes", 2)
    if not is_int(min_axes):
        print("terrain.min_axes is not an integer", file=sys.stderr)
        return 2
    cases = data.get("cases", [])

    lines = []
    def emit(s=""):
        lines.append(s)
        print(s)

    emit("MLAA-0.2 blind verifier: raw output")
    emit(f"verifier source sha256: {sha256_file(Path(__file__))}")
    emit(f"vectors file sha256: {sha256_file(vectors_path)}")
    if args.spec:
        emit(f"spec file sha256: {sha256_file(Path(args.spec))}")
    emit(f"fresh nonce: {nonce}")
    emit(f"nonce source: {nonce_source}")
    emit(f"terrain min_axes: {min_axes}")
    emit(f"cases: {len(cases)}")
    emit("self-checks: constitution_root ok, checkpoint vector ok")
    emit("ML-DSA-65 verified via OpenSSL pkeyutl (raw pub -> DER SPKI). Ed25519 / Ed448 via cryptography.")
    emit("")

    verdict_lines = []
    valid_count = 0
    for case in cases:
        cid = case.get("id", "?")
        peers = case.get("peers", {})
        retired = case.get("retired", [])
        if not isinstance(retired, list):
            retired = []
        # outermost active pair: (this lineage, None). Lineage id read from genesis when possible.
        lineage = case.get("lineage", {})
        gid = None
        if isinstance(lineage, dict) and isinstance(lineage.get("genesis"), dict):
            gid = lineage["genesis"].get("lineage_id")
        active = {(gid, None)} if isinstance(gid, str) else set()
        ok, fail_idx, reason, _ = walk(
            lineage, case.get("genesis_authorization"), peers, min_axes,
            active, retired if retired else None, stop_at=None,
        )
        if ok:
            valid_count += 1
            emit(f"{cid}: VALID")
            verdict_lines.append(f"{cid} VALID")
        else:
            if fail_idx is None:
                emit(f"{cid}: INVALID at genesis: {reason}")
                verdict_lines.append(f"{cid} INVALID genesis")
            else:
                emit(f"{cid}: INVALID at entry {fail_idx}: {reason}")
                verdict_lines.append(f"{cid} INVALID {fail_idx}")
    emit("")
    emit(f"summary: {valid_count} VALID, {len(cases) - valid_count} INVALID, of {len(cases)}")
    emit(f"ML-DSA-65 OpenSSL verify calls: {_openssl_calls[0]}")
    emit(f"signature cache entries: {len(_sig_cache)}")
    emit(f"fresh nonce (repeat for receipt): {nonce}")

    if args.verdicts:
        Path(args.verdicts).write_text("\n".join(verdict_lines) + "\n", encoding="utf-8")
    if args.raw:
        Path(args.raw).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
