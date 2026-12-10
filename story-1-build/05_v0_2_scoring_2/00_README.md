# MLAA v0.2 — Scoring 2 (Claude, 9 December 2026)

Scoring of the third-party blind seat's return on the v0.2 wire spec and blind vectors.
The v0.2 package and Scoring 1 are unchanged; byte-identical copies are in `previous_scoring_1/`.

## Read first
`MLAA_v0_2_Scoring_2_Claude.md` — section 1 is the short version.

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_2_Scoring_2_Claude.md` | The scoring note. |
| `SCORE_BLIND_3.txt` | The blind return against the private key, case by case. **Holds the key's reasons.** |
| `FRESH_VECTORS_SCORE.txt` | The blind verifier on freshly generated vectors (new keys). |
| `THIRD_VERIFIER_ed448.txt`, `THIRD_VERIFIER_ml-dsa-65.txt` | The blind verifier beside the builder's walk: tamper sweep, ten probes, forged-migration forks. |
| `rerun/` | The blind verifier re-run here on the original 36 vectors, as returned and with the ML-DSA primitive swapped. |
| `crosscheck/score_blind.py` | Scores a blind return against the key and checks for borrowed labels. |
| `crosscheck/run_with_mldsa_shim.py` | Runs the blind verifier unmodified, swapping only its ML-DSA primitive. |
| `crosscheck/third_verifier_v0_2.py` | The tamper sweep, probes and forged-migration comparison. |
| `returns/blind_seat/` | The three files exactly as received, plus the analysis and verdicts copied out of the zip for reading. |
| `previous_scoring_1/` | Scoring 1, byte-identical, which itself holds the v0.2 package in `previous_v0_2/`. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
V2=previous_scoring_1/previous_v0_2
python3 -I crosscheck/score_blind.py returns/blind_seat/verdicts_from_zip.txt returns/blind_seat/Metaraw_output.txt \
    $V2/ANSWER_KEY_v0_2_keep_private.json $V2/mlaa2_walk.py $V2/mlaa2_verify_independent.py
python3 -I crosscheck/run_with_mldsa_shim.py returns/blind_seat/Metamlaa_verifier.py $V2/mlaa_v0_2_blind_vectors.json
python3 -I crosscheck/third_verifier_v0_2.py $V2 returns/blind_seat/Metamlaa_verifier.py \
    previous_scoring_1/crosscheck/forged_migration.py ed448
```
Needs Python 3.10+ and `cryptography` with Ed448 and ML-DSA-65.
The first and third commands should reproduce `SCORE_BLIND_3.txt` and `THIRD_VERIFIER_ed448.txt` byte for byte.

## Hold back
- From ChatGPT (falsifier) until its return is in: this note and Scoring 1.
- From any new blind seat: everything here.
- `previous_scoring_1/previous_v0_2/` holds the v0.2 answer key and Build Report.
