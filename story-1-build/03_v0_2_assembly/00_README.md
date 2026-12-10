# MLAA v0.2 — assembled (Claude, 9 December 2026)

Assembled on Rusty's instruction from MLAA v0.1, the Humble Seed v0.7.1 kernel and *From Reykjavik to Relational Grace* v0.7 §3.

**Read in this order**

1. `MLAA_v0_2_Assembly.md` — the architecture, v0.2. What was mounted from where; the invariants re-sorted; nine rulings needed.
2. `MLAA_v0_2_Build_Report_Claude.md` — what happened when it ran. Full run and full source in its appendices.
3. `next_turn/NEXT_TURN.md` — which file goes to which seat.

**Run it**

```
python3 mlaa2_battery.py                         # exit 0 = harness clean; compare output with RESULTS_v0_2.txt
python3 mlaa2_verify_independent.py mlaa_v0_2_blind_vectors.json
python3 mlaa_v0_2_onefile.py                     # the same build from one file (no vectors, so section V is skipped)
sha256sum -c MANIFEST_v0_2.sha256
```

Needs Python 3.10+ and `cryptography` (a build with ML-DSA-65 for the post-quantum half).

Do not re-run `make_vectors2.py` unless you mean to replace the vector set; it makes new keys. `make_onefile.py` rebuilds `mlaa_v0_2_onefile.py` from the sources.

**What is whose**

- `kernel/humble_seed_v0_7_1.py` is Humble Seed v0.7.1, unmodified, copied from `the-terrain-remembers` (commit `5089caaee7`, Apache-2.0 at that repository's root; Soulshine). Its licence and notice files sit beside it.
- `mlaa2_walk.py` is the canon side of v0.2. Nothing in it is a ruling.
- `previous_r2/` is this morning's package r2, byte for byte: the v0.1 build (r1), Addendum 1, both blind-round returns and the fresh v0.1 vector set.

**Standing:** ASSEMBLED PROPOSAL. NOT FROZEN. NOT VALIDATED by any other seat.
