#!/usr/bin/env python3
"""
MLAA v0.1 -- fresh vector set r2 (9 Dec 2026)

New keys, new cases, never shown to any seat. Same wire spec, unchanged.
Covers the spec paths the first set left without a vector (named in the
blind-round returns), and puts ML-DSA-65 signatures into a vector file.

Usage:  python3 make_fresh_r2.py <dir of the r1 package> <path to a third verifier .py or "-">
Writes mlaa_fresh_vectors_r2.json and ANSWER_KEY_r2_keep_private.json beside this script.
Every case must get the same verdict and refusing entry from all verifiers, or nothing is written.
"""
import importlib.util
import json
import os
import random
import sys

sys.path.insert(0, sys.argv[1])
import mlaa_battery as B
import mlaa_live as L
import mlaa_reference as R
import mlaa_verify_independent as V2
import mlaa_walk as W

THIRD = None
if len(sys.argv) > 2 and sys.argv[2] != "-":
    spec = importlib.util.spec_from_file_location("third_verifier", sys.argv[2])
    THIRD = importlib.util.module_from_spec(spec)
    sys.modules["third_verifier"] = THIRD
    spec.loader.exec_module(THIRD)

HERE = os.path.dirname(os.path.abspath(__file__))


def book_for(lineage, peers):
    needed = {e["proposal"].get("from") for e in lineage["entries"] if e["kind"] == "transfer_in"}
    return {k: v for k, v in (peers or {}).items() if k in needed}


def main():
    r = R.build_reference("ed448")
    pq = R.build_reference("ml-dsa-65")
    A, B_ = r.A, r.B
    cases = []

    def add(label, lineage, auth, peers, what):
        cases.append((label, lineage, auth, book_for(lineage, peers), what))

    add("genuine-A", A, r.A_auth, r.peers, "a new reference lineage A")
    add("genuine-B", B_, r.B_auth, r.peers, "a new reference lineage B, walking into donor A")
    add("no-entries", B.cut(A, 0), r.A_auth, r.peers, "good genesis, zero entries: valid by the spec")
    add("B-before-transfer", B.cut(B_, 1), r.B_auth, r.peers, "B cut back to one entry: a valid old snapshot")

    x = B.append_signed(B.cut(A, 2), r.PA1._private, "ed25519", "mutation", {"set": {"trait": "n", "value": 1}}, [3, 3, 1, 1, 7])
    add("terrain-length", x, r.A_auth, r.peers, "entry with FIVE coordinates after four, signed by the true authority")

    x = B.append_signed(B.cut(A, 2), r.PA1._private, "ed25519", "succession",
                        {"new_principal": {"carrier": "carrier-of-2400", "pub": "00ff"}}, [3, 2, 2, 1])
    add("unknown-heir-carrier", x, r.A_auth, r.peers, "succession to a carrier no verifier here knows")

    x = B.clone(A); x["entries"][-1]["token"]["note"] = "extra"; B.rechain(x, 5)
    add("token-extra-key", x, r.A_auth, r.peers, "tip token carries a fifth key; hashes recomputed")

    x = B.append_signed(B.cut(A, 2), r.PA1._private, "ed25519", "mutation", {"set": {"trait": "n", "value": 1}}, [3, True, 2, 1])
    add("boolean-coordinate", x, r.A_auth, r.peers, "a coordinate is JSON true, signed by the true authority")

    x = B.clone(A); x["entries"][-1]["biography_hash"] = x["entries"][-1]["biography_hash"].upper()
    add("uppercase-hash", x, r.A_auth, r.peers, "tip biography hash written in uppercase hex")

    wrong_book = {r.A_id: {"lineage": A, "genesis_authorization": r.B_auth}}
    cases.append(("donor-wrong-founding", B.clone(B_), r.B_auth, wrong_book,
                  "transfer-in whose donor is supplied with the wrong genesis authorization"))

    add("pq-genuine-A", pq.A, pq.A_auth, pq.peers, "lineage A with ML-DSA-65 as second carrier (needs an ML-DSA build)")
    x = B.clone(pq.A); sig = x["entries"][3]["token"]["sig"]
    x["entries"][3]["token"]["sig"] = ("00" if sig[:2] != "00" else "01") + sig[2:]; B.rechain(x, 3)
    add("pq-bad-signature", x, pq.A_auth, pq.peers, "one ML-DSA-65 token signature altered; hashes recomputed")

    random.shuffle(cases)
    out, key = [], {}
    for n, (label, lineage, auth, book, what) in enumerate(cases, start=1):
        vid = f"f{n:02d}"
        ok, reason, index = W.walk(lineage, auth, r.terrain, book)
        ok2, _why, index2 = V2.verify_bundle(lineage, auth, book, 2)
        verdicts = {(ok, index), (ok2, index2)}
        if THIRD is not None:
            verdicts.add(tuple(THIRD.verify(lineage, auth, 2, book)))
        if len(verdicts) != 1:
            raise SystemExit(f"verifiers disagree on {label}: {verdicts}")
        out.append({"id": vid, "lineage": lineage, "genesis_authorization": auth, "peers": book})
        key[vid] = {"label": label, "valid": ok, "reason": reason, "refused_at_entry": index, "what": what}

    doc = {"format": "MLAA-0.1-vectors",
           "note": "Fresh set r2. Same wire spec. Verdicts withheld. Some cases use ml-dsa-65; if your library lacks it, say so.",
           "terrain": {"min_axes": 2}, "cases": out}
    with open(os.path.join(HERE, "mlaa_fresh_vectors_r2.json"), "w", encoding="ascii") as handle:
        json.dump(doc, handle, sort_keys=True, indent=1)
    with open(os.path.join(HERE, "ANSWER_KEY_r2_keep_private.json"), "w", encoding="ascii") as handle:
        json.dump(key, handle, sort_keys=True, indent=1)
    valid = sum(1 for v in key.values() if v["valid"])
    n_ver = 3 if THIRD is not None else 2
    print(f"wrote {len(out)} fresh vectors: {valid} valid, {len(out) - valid} invalid; {n_ver} verifiers agree on every case")


if __name__ == "__main__":
    main()
