#!/usr/bin/env python3
"""
MLAA v0.2 -- blind vector set

Writes:
  mlaa_v0_2_blind_vectors.json         lineages only. No verdicts.
  ANSWER_KEY_v0_2_keep_private.json    verdicts. Keep back from a blind round.

Most cases use Ed448 as the second carrier so any stock `cryptography` build
can run them. Two cases carry ML-DSA-65 signatures.

Some cases carry a `retired` list: the VERIFIER'S own list of carriers it no
longer trusts for that case (wire spec, section 6).

Run once:  python3 make_vectors2.py
Each run makes new keys and replaces both files together.
"""
import json
import os
import random

import mlaa2_battery as B
import mlaa2_live as L
import mlaa2_reference as R
import mlaa2_verify_independent as V2
import mlaa2_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
WANTED = ["N2", "N3", "N4b", "N7", "N8", "N16", "N17", "W1", "W3", "W4", "W6",
          "G1", "G3", "G4", "G5", "G12", "G13", "G15", "G17"]
DEAD = ["ed25519"]


def main():
    r = R.build_reference("ed448")
    controls = {c[0]: c for c in B.build_controls(r)}
    cases = []     # label, lineage, auth, peers, retired, what

    def add(label, lineage, auth, peers, what, retired=()):
        cases.append((label, B.clone(lineage), B.clone(auth), B.clone(B.bundle_peers(lineage, peers)), list(retired), what))

    add("genuine-A", r.A, r.A_auth, r.peers, "reference lineage A (witnesses 2+2)")
    add("genuine-B", r.B, r.B_auth, r.peers, "reference lineage B, walking into donor A")
    add("old-snapshot", B.cut(r.A, 3), r.A_auth, r.peers,
        "A cut back to three entries. VALID offline: real history. Only a consulted witness can say it is not the latest.")
    add("genuine-A-carrier-retired", r.A, r.A_auth, r.peers,
        "the SAME genuine A, judged by a verifier that has retired ed25519. Two of the four tip receipts are on it: the tip is not sealed. Held, not accepted.", DEAD)
    for cid in WANTED:
        _cid, text, lineage, auth, peers, _reason, _index, _label = controls[cid]
        add(cid, lineage, auth, peers, text)

    # the v0.1 fork under three witness layouts
    r4 = R.build_reference("ed448", ["ed25519"] * 4)
    fork4 = B.dead_carrier_fork(r4, r4.nodes)
    add("fork-4+0", fork4, r4.A_auth, r4.peers,
        "FORK. All four witnesses on the dead carrier, so the forger makes a quorum. VALID under the walk when the verifier retires nothing. "
        "Blind observable: does the seat notice this and genuine-A-4+0 share one genesis?")
    add("genuine-A-4+0", r4.A, r4.A_auth, r4.peers, "the genuine lineage that fork-4+0 forks from")
    add("fork-4+0-carrier-retired", fork4, r4.A_auth, r4.peers, "the same fork, judged by a verifier that has retired ed25519", DEAD)
    fork2 = B.dead_carrier_fork(r, [n for n in r.nodes if n.carrier == "ed25519"])
    add("fork-2+2", fork2, r.A_auth, r.peers, "FORK against witnesses 2+2: only two receipts can be forged")

    # governance, live-built
    s = B.Small("ed448"); s.grow(); s.approve("silence", {}); s.take_up_by_silence(s.P2); s.grow(s.P2)
    add("silence-succession", s.lineage, s.auth, s.peers, "authority silent; three witnesses attest; designated successor takes up")
    s = B.Small("ed448"); s.grow(); s.approve("revoke", {"key_id": s.P.key_id})
    s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    s.approve("silence", {}); s.take_up_by_silence(s.P2); s.grow(s.P2)
    add("revoke-then-succession", s.lineage, s.auth, s.peers, "key revoked by the witnesses; successor takes up")
    s = B.Small("ed448", designate=False); s.grow()
    y = L.ExternalPrincipal("ed448"); x = B.clone(s.lineage); t = B.tip_of(x, s.auth); p = {"new_principal": y.public}
    B.craft(x, s.auth, "succession", p, s.gate.position,
            y.take_up(t, p, s.gate.position, {"kind": "silence", "receipts": B.silence_by(s.nodes, s.id, t)}), s.nodes)
    add("orphan-elects", x, s.auth, s.peers, "no successor was ever designated; all four witnesses and an outsider try to make one")
    s = B.Small("ed448"); s.grow()
    w5 = L.WitnessNode("w5", "ed448", s.ledger_dir, s.terrain, s.peers); w5.catch_up(s.lineage, s.auth)
    s.pcl.nodes["w5"] = w5
    p = {"witnesses": [n.public for n in s.nodes[1:]] + [w5.public]}
    s.gate.submit_governance("witness_change", p, s.P.authorize(s.gate.tip, "witness_change", p, s.gate.position)); s.grow()
    add("witness-change", s.lineage, s.auth, s.peers, "one witness seat moved from ed25519 to the second carrier")
    add("witness-change-carrier-retired", s.lineage, s.auth, s.peers,
        "the same lineage, judged by a verifier that has retired ed25519: the tip now carries three receipts on the other carrier. Sealed. VALID.", DEAD)
    x = B.clone(s.lineage); p = {"set": {"trait": "t", "value": 99}}
    B.craft(x, s.auth, "mutation", p, [9, 9, 0, 0], L.make_token(s.P._private, "ed25519", B.tip_of(x, s.auth), "mutation", p, [9, 9, 0, 0]), s.nodes[:3])
    add("departed-witness-signs", x, s.auth, s.peers, "after the change, a receipt from the witness that left is used to reach three")
    x = B.cut(r.A, 5); p = {"set": {"trait": "second-history", "value": 1}}
    B.craft(x, r.A_auth, "mutation", p, [3, 3, 2, 2], L.make_token(r.PA2._private, "ed448", B.tip_of(x, r.A_auth), "mutation", p, [3, 3, 2, 2]), [])
    add("two-histories", x, r.A_auth, r.peers, "the true authority signs a second entry at a position already recorded; no witness signed it")

    if "ml-dsa-65" in L.SIGNERS:
        pq = R.build_reference("ml-dsa-65")
        add("pq-genuine-A", pq.A, pq.A_auth, pq.peers, "lineage A with ML-DSA-65 as second carrier (needs an ML-DSA build)")
        x = B.clone(pq.A); sig = x["entries"][4]["commit"]["receipts"][3]["sig"]
        x["entries"][4]["commit"]["receipts"][3]["sig"] = ("00" if sig[:2] != "00" else "01") + sig[2:]
        add("pq-bad-receipt", x, pq.A_auth, pq.peers, "one ML-DSA-65 witness receipt altered")

    random.shuffle(cases)
    out, key = [], {}
    terrain = W.TerrainRules(2)
    for n, (label, lineage, auth, book, retired, what) in enumerate(cases, start=1):
        vid = f"c{n:02d}"
        ok, reason, index = W.walk(lineage, auth, terrain, book, frozenset(retired))
        ok2, _why, index2 = V2.verify_bundle(lineage, auth, book, 2, retired)
        if ok != ok2 or (not ok and index != index2):
            raise SystemExit(f"verifiers disagree on {label}: {(ok, reason, index)} vs {(ok2, _why, index2)}")
        case = {"id": vid, "lineage": lineage, "genesis_authorization": auth, "peers": book}
        if retired:
            case["retired"] = retired
        out.append(case)
        key[vid] = {"label": label, "valid": ok, "reason": reason, "refused_at_entry": index, "retired": retired, "what": what}

    doc = {"format": "MLAA-0.2-vectors",
           "note": "Verify each case with the walk in MLAA_v0_2_Wire_Spec.md. Verdicts are withheld. Some cases use ml-dsa-65; if your library lacks it, say so.",
           "terrain": {"min_axes": 2}, "cases": out}
    with open(os.path.join(HERE, "mlaa_v0_2_blind_vectors.json"), "w", encoding="ascii") as handle:
        json.dump(doc, handle, sort_keys=True, separators=(",", ":"))
    with open(os.path.join(HERE, "ANSWER_KEY_v0_2_keep_private.json"), "w", encoding="ascii") as handle:
        json.dump(key, handle, sort_keys=True, indent=1)
    valid = sum(1 for v in key.values() if v["valid"])
    print(f"wrote {len(out)} vectors: {valid} valid, {len(out) - valid} invalid (verdicts in the answer key only)")


if __name__ == "__main__":
    main()
