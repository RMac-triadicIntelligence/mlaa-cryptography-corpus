"""Use ChatGPT's verifier as a THIRD verifier over the full battery case set and the tamper sweep."""
import contextlib, importlib.util, io, sys
sys.path.insert(0, sys.argv[1])                      # my shipped package (trusted)
spec = importlib.util.spec_from_file_location("chatgpt_verify", sys.argv[2])   # their file, read in full first
G = importlib.util.module_from_spec(spec); sys.modules["chatgpt_verify"] = G; spec.loader.exec_module(G)
import mlaa_battery as B, mlaa_reference as R, mlaa_walk as W, mlaa_verify_independent as V2

with contextlib.redirect_stdout(io.StringIO()):
    rc = B.main()
agree, miss = 0, []
for label, lineage, auth, peers, expected_ok, expected_index in B.CASES:
    ok, idx = G.verify(lineage, auth, 2, peers)
    if ok == expected_ok and (ok or idx == expected_index): agree += 1
    else: miss.append((label, ok, idx, expected_ok, expected_index))
print(f"battery exit={rc}; battery lineages (both carriers): ChatGPT verifier agrees on verdict+entry {agree}/{len(B.CASES)}")
for m in miss: print("  DISAGREE", m)

for era2 in ("ml-dsa-65", "ed448"):
    r = R.build_reference(era2)
    tried = same = refused = 0
    for name, lineage, auth in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth)):
        bundle = {"lineage": lineage, "genesis_authorization": auth}
        for path in B.leaves(bundle):
            trial = B.clone(bundle)
            if not B.tamper_leaf(trial, path): continue
            tried += 1
            mine = W.walk(trial["lineage"], trial["genesis_authorization"], r.terrain, r.peers)[0]
            theirs = G.verify(trial["lineage"], trial["genesis_authorization"], 2, r.peers)[0]
            same += mine == theirs; refused += not theirs
    print(f"tamper sweep, era-2 {era2}: ChatGPT verifier refused {refused}/{tried}; same verdict as reference on {same}/{tried}")
    print(f"  genuine A/B accepted by ChatGPT verifier: {G.verify(r.A, r.A_auth, 2, r.peers)[0]}, {G.verify(r.B, r.B_auth, 2, r.peers)[0]}")
