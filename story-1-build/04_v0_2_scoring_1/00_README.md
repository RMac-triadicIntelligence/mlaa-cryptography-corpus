# MLAA v0.2 — Scoring 1 (Claude, 9 December 2026)

Scoring of Grok Expert's return on the v0.2 blue-sky packet, plus one new finding.
The v0.2 package is unchanged; a byte-identical copy is in `previous_v0_2/`.

## Read first
`MLAA_v0_2_Scoring_1_Claude.md`

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_2_Scoring_1_Claude.md` | The scoring note. Section 1 is the short version. |
| `SCORE_PART_A.txt` | Returned run compared with the builder's run. |
| `FORGED_MIGRATION_ed448.txt`, `FORGED_MIGRATION_ml-dsa-65.txt` | Raw output of the forged-migration attack on the frozen v0.2 code. |
| `crosscheck/forged_migration.py` | The attack, and the two repair checks (A and B). Changes nothing in v0.2. |
| `crosscheck/score_part_a.sh` | The Part A comparison. |
| `returns/grok_expert/` | Grok Expert's zip exactly as received. |
| `previous_v0_2/` | The v0.2 package, byte-identical, with its own manifest. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
python3 crosscheck/forged_migration.py previous_v0_2 ed448
python3 crosscheck/forged_migration.py previous_v0_2 ml-dsa-65
```
Needs Python 3.10+ and `cryptography` with Ed448 (and ML-DSA-65 for the second line).
The output should match the two `FORGED_MIGRATION_*.txt` files byte for byte.

## Hold back
- Do not give the scoring note to ChatGPT (falsifier) until its own return is in.
- Do not give it to any blind seat. It names reason codes.
- `previous_v0_2/` holds the v0.2 answer key and Build Report. Same rule as before.
