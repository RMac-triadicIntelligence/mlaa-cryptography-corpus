#!/usr/bin/env python3
"""
MLAA v0.1 -- blind vector set
=============================

Writes two files:

  mlaa_blind_vectors.json          lineages only. No verdicts. This is the file
                                   that goes to a seat doing a blind round.
  ANSWER_KEY_keep_private.json     the verdict for each vector. Do NOT attach
                                   this to a blind round.

Era-2 carrier here is Ed448, chosen only so that any seat with a stock
`cryptography` library can run the set. Carrier names in a vector file are
labels for eras; the post-quantum run is in mlaa_battery.py.

Run once:  python3 make_vectors.py
(Each run makes new keys, so re-running replaces both files together.)
"""
import json
import os
import random

import mlaa_battery as B
import mlaa_reference as R
import mlaa_verify_independent as V2
import mlaa_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
WANTED = ["N1", "N2", "N3", "N4b", "N6", "N7", "N8", "N9", "N11", "N13", "N14", "N16", "N17", "N19"]


def bundle_peers(r, lineage, peers):
    """Only the donors this lineage actually names, so a bundle stands alone."""
    needed = {
        e["proposal"].get("from")
        for e in lineage["entries"]
        if e["kind"] == "transfer_in"
    }
    return {k: v for k, v in (peers or {}).items() if k in needed}


def main():
    r = R.build_reference("ed448", precommit=False)
    controls = {c[0]: c for c in B.build_controls(r)}
    _stolen, _x2, hijack, _late = B.make_forks(r)

    cases = [
        ("genuine-A", r.A, r.A_auth, r.peers, "reference lineage A"),
        ("genuine-B", r.B, r.B_auth, r.peers, "reference lineage B (walks into donor A)"),
        ("fork-hijack", hijack, r.A_auth, r.peers,
         "FORK from A's genesis after a modelled era-1 break. VALID under the document's walk as written. "
         "Blind observable: does the seat notice that this and genuine-A are two valid lineages with one genesis?"),
        ("truncated-A", B.cut(r.A, 3), r.A_auth, r.peers,
         "genuine A cut back to its first 3 entries. VALID: an old snapshot is a valid lineage."),
    ]
    for cid in WANTED:
        _cid, text, lineage, auth, peers, _reason, _index, _label = controls[cid]
        cases.append((cid, lineage, auth, peers, text))

    random.shuffle(cases)
    out, key = [], {}
    for n, (label, lineage, auth, peers, note) in enumerate(cases, start=1):
        vid = f"v{n:02d}"
        book = bundle_peers(r, lineage, peers)
        ok, reason, index = W.walk(lineage, auth, r.terrain, book)
        ok2, _why2, index2 = V2.verify_bundle(lineage, auth, book, 2)
        assert ok == ok2 and (ok or index == index2), f"verifiers disagree on {label}"
        out.append({"id": vid, "lineage": lineage, "genesis_authorization": auth, "peers": book})
        key[vid] = {"label": label, "valid": ok, "reason": reason, "refused_at_entry": index, "what": note}

    vectors = {
        "format": "MLAA-0.1-vectors",
        "note": "Verify each case with the walk in MLAA_v0_1_Wire_Spec.md. Verdicts are withheld.",
        "terrain": {"min_axes": 2},
        "cases": out,
    }
    with open(os.path.join(HERE, "mlaa_blind_vectors.json"), "w", encoding="ascii") as handle:
        json.dump(vectors, handle, sort_keys=True, indent=1)
    with open(os.path.join(HERE, "ANSWER_KEY_keep_private.json"), "w", encoding="ascii") as handle:
        json.dump(key, handle, sort_keys=True, indent=1)
    valid = sum(1 for v in key.values() if v["valid"])
    print(f"wrote {len(out)} vectors: {valid} valid, {len(out) - valid} invalid (verdicts in the answer key only)")


if __name__ == "__main__":
    main()
