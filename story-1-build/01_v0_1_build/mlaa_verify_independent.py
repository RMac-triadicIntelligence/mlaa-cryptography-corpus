#!/usr/bin/env python3
"""
MLAA v0.1 -- second verifier
============================

Re-verifies serialized MLAA v0.1 lineages. It imports nothing from
mlaa_walk.py or mlaa_live.py and was written from the wire format, in a
different shape (exceptions instead of return codes, one class).

Honest limit: it has the same author as the reference walk. "Independent"
here means "shares no code". It does not mean a second mind. A verifier
written by another seat from MLAA_v0_1_Wire_Spec.md alone is what would
satisfy section 10's "independently re-verified".

Usage:
    python3 mlaa_verify_independent.py mlaa_blind_vectors.json
"""
import hashlib
import json
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed448, ed25519

try:
    from cryptography.hazmat.primitives.asymmetric import mldsa
except Exception:
    mldsa = None

LOADERS = {
    "ed25519": ed25519.Ed25519PublicKey.from_public_bytes,
    "ed448": ed448.Ed448PublicKey.from_public_bytes,
}
if mldsa is not None:
    LOADERS["ml-dsa-65"] = mldsa.MLDSA65PublicKey.from_public_bytes

ENTRY_KEYS = {"kind", "proposal", "sdkp", "token", "biography_hash"}
TOKEN_KEYS = {"carrier", "key_id", "binding", "sig"}
KIND_SET = {"mutation", "transfer_out", "transfer_in", "forgiveness", "succession"}


class Refused(Exception):
    def __init__(self, why, at=None):
        super().__init__(why)
        self.why, self.at = why, at


def cj(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def tagged(tag, *chunks):
    m = hashlib.sha256(tag.encode("ascii") + b"\x00")
    for chunk in chunks:
        m.update(len(chunk).to_bytes(8, "big") + chunk)
    return m.hexdigest()


def hexish(s, exact=None):
    if not isinstance(s, str) or not s or len(s) % 2:
        return False
    if exact is not None and len(s) != exact:
        return False
    return not set(s) - set("0123456789abcdef")


def coords(c):
    return (
        isinstance(c, list)
        and len(c) >= 2
        and all(type(v) is int for v in c)
    )


def signature_holds(carrier, pub_hex, message, sig_hex):
    loader = LOADERS.get(carrier)
    if loader is None:
        return False
    try:
        loader(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
    except (InvalidSignature, ValueError, TypeError):
        return False
    return True


def kid(carrier, pub_hex):
    return tagged("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


class Verifier:
    def __init__(self, min_axes, book):
        self.min_axes = min_axes
        self.book = book or {}

    # -- founding ----------------------------------------------------------
    def _found(self, lineage, founding):
        if not isinstance(lineage, dict) or set(lineage) != {"genesis", "entries"}:
            raise Refused("shape")
        if not isinstance(lineage["entries"], list):
            raise Refused("shape")
        g = lineage["genesis"]
        good_genesis = (
            isinstance(g, dict)
            and g.get("format") == "MLAA-0.1"
            and g.get("hash_carrier") == "sha256"
            and hexish(g.get("lineage_id"))
            and hexish(g.get("organism_key_id"), 64)
            and coords(g.get("sdkp"))
        )
        good_founding = (
            isinstance(founding, dict)
            and set(founding) == {"carrier", "pub", "sig"}
            and isinstance(founding["carrier"], str)
            and hexish(founding["pub"])
            and hexish(founding["sig"])
        )
        if not (good_genesis and good_founding):
            raise Refused("shape")
        if kid(founding["carrier"], founding["pub"]) == g["organism_key_id"]:
            raise Refused("founder is the organism")
        root = tagged("genesis", cj(g))
        if not signature_holds(
            founding["carrier"], founding["pub"],
            b"MLAA-0.1/genesis\x00" + bytes.fromhex(root), founding["sig"],
        ):
            raise Refused("founding signature")
        return g, root

    # -- the walk ----------------------------------------------------------
    def check(self, lineage, founding, stop_at=None, trail=frozenset()):
        g, tip = self._found(lineage, founding)
        authority = (founding["carrier"], founding["pub"])
        where = list(g["sdkp"])
        me, organism = g["lineage_id"], g["organism_key_id"]

        for n, e in enumerate(lineage["entries"]):
            try:
                authority, tip, where = self._one(e, authority, tip, where, me, organism, trail)
            except Refused as r:
                raise Refused(r.why, n) from None
            if stop_at is not None and tip == stop_at:
                return e
        if stop_at is not None:
            raise Refused("no such point in donor")
        return None

    def _one(self, e, authority, tip, where, me, organism, trail):
        if not isinstance(e, dict) or set(e) != ENTRY_KEYS:
            raise Refused("shape")
        if e["kind"] not in KIND_SET or not isinstance(e["proposal"], dict):
            raise Refused("shape")
        if not coords(e["sdkp"]) or not hexish(e["biography_hash"], 64):
            raise Refused("shape")
        t = e["token"]
        if t is None:
            raise Refused("no token")
        if not isinstance(t, dict) or set(t) != TOKEN_KEYS:
            raise Refused("shape")
        if not (isinstance(t["carrier"], str) and hexish(t["key_id"], 64)
                and hexish(t["binding"], 64) and hexish(t["sig"])):
            raise Refused("shape")

        carrier, pub = authority
        sitting = kid(carrier, pub)
        if organism in (t["key_id"], sitting):
            raise Refused("token is the organism's own")

        want = tagged(
            "bind",
            bytes.fromhex(tip),
            bytes.fromhex(tagged("proposal", cj(
                {"kind": e["kind"], "proposal": e["proposal"], "sdkp": e["sdkp"]}))),
        )
        if t["binding"] != want:
            raise Refused("token bound elsewhere")
        if t["carrier"] != carrier or t["key_id"] != sitting:
            raise Refused("not the authority in force")
        if not signature_holds(carrier, pub, b"MLAA-0.1/token\x00" + bytes.fromhex(want), t["sig"]):
            raise Refused("token signature")

        if len(where) != len(e["sdkp"]):
            raise Refused("terrain")
        if sum(a != b for a, b in zip(where, e["sdkp"])) < self.min_axes:
            raise Refused("terrain")

        event = {"kind": e["kind"], "proposal": e["proposal"], "sdkp": e["sdkp"], "token": t}
        if e["biography_hash"] != tagged("bio", bytes.fromhex(tip), cj(event)):
            raise Refused("biography hash")

        if e["kind"] == "succession":
            heir = e["proposal"].get("new_principal")
            if not (isinstance(heir, dict) and isinstance(heir.get("carrier"), str)
                    and hexish(heir.get("pub"))):
                raise Refused("shape")
            if heir["carrier"] not in LOADERS:
                raise Refused("unknown carrier")
            if kid(heir["carrier"], heir["pub"]) == organism:
                raise Refused("heir is the organism")
            authority = (heir["carrier"], heir["pub"])

        if e["kind"] == "transfer_in":
            p = e["proposal"]
            donor, point, seg = p.get("from"), p.get("donor_biography_hash"), p.get("segment_hash")
            if not (isinstance(donor, str) and hexish(point, 64) and hexish(seg, 64)):
                raise Refused("shape")
            page = self.book.get(donor)
            if not (isinstance(page, dict) and "lineage" in page and "genesis_authorization" in page):
                raise Refused("donor not available")
            if (donor, point) in trail:
                raise Refused("transfer cycle")
            try:
                gave = self.check(page["lineage"], page["genesis_authorization"],
                                  stop_at=point, trail=trail | {(donor, point)})
            except Refused:
                raise Refused("donor does not verify") from None
            same = (
                page["lineage"]["genesis"]["lineage_id"] == donor
                and gave["kind"] == "transfer_out"
                and gave["proposal"].get("to") == me
                and gave["proposal"].get("segment_hash") == seg
            )
            if not same:
                raise Refused("cross-hash does not match")

        return authority, e["biography_hash"], list(e["sdkp"])


def verify_bundle(lineage, founding, book=None, min_axes=2):
    """(ok, why, index_of_refusal)"""
    try:
        Verifier(min_axes, book).check(lineage, founding)
        return True, "ok", None
    except Refused as r:
        return False, r.why, r.at
    except Exception as exc:  # fail-closed
        return False, "crash:" + type(exc).__name__, None


def main(path):
    with open(path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    min_axes = doc.get("terrain", {}).get("min_axes", 2)
    for case in doc["cases"]:
        ok, why, at = verify_bundle(
            case["lineage"], case["genesis_authorization"], case.get("peers"), min_axes
        )
        where = "" if at is None else f" at entry {at}"
        print(f'{case["id"]}  {"VALID  " if ok else "INVALID"}  {why}{where}')


if __name__ == "__main__":
    main(sys.argv[1])
