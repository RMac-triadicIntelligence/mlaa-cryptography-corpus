# MLAA v0.2 — Scoring 3 (Claude, 9 December 2026)

Scoring of ChatGPT's falsifier return (Round 1 blind verifier, Round 2 findings),
and where v0.2 stands now that every seat has returned.
Everything earlier is unchanged and nested byte-identical:
`previous_scoring_2/` holds Scoring 2, which holds Scoring 1, which holds the v0.2 package.

## Read first
`MLAA_v0_2_Scoring_3_Claude.md` — section 1 is the short version; section 7 is the status of v0.2.

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_2_Scoring_3_Claude.md` | The scoring note. |
| `SCORE_CHATGPT_ROUND1.txt` | ChatGPT's blind verdicts against the private key, case by case. |
| `FRESH_VECTORS_SCORE_CHATGPT.txt` | ChatGPT's verifier on freshly generated vectors (new keys). |
| `FALSIFIER_CHECKS_ed448.txt`, `FALSIFIER_CHECKS_ml-dsa-65.txt` | Three verifiers side by side: tamper sweep, probes P1-P10, ChatGPT's claims built as lineages (Q1-Q6), forged migration. |
| `rerun/replay.jsonl` | ChatGPT's verifier re-run here on the original vectors. |
| `crosscheck/score_round1_csv.py` | Scores a CSV/JSONL blind return against the key. |
| `crosscheck/falsifier_checks_v0_2.py` | The three-verifier comparison and the Q probes. Changes nothing in v0.2. |
| `returns/chatgpt/` | The zip exactly as received; the findings, evidence and Round 1 files copied out for reading and running. |
| `previous_scoring_2/` | Scoring 2 (which nests Scoring 1 and v0.2), byte-identical. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
S2=previous_scoring_2; S1=$S2/previous_scoring_1; V2=$S1/previous_v0_2
python3 -I crosscheck/score_round1_csv.py returns/chatgpt/round1_unpacked/MLAA_v02_Round1_Verdicts.csv \
    returns/chatgpt/round1_unpacked/MLAA_v02_Round1_Raw.jsonl $V2/ANSWER_KEY_v0_2_keep_private.json \
    returns/chatgpt/round1_unpacked/mlaa_v02_frozen_verifier.py $V2/mlaa2_walk.py $V2/mlaa2_verify_independent.py
python3 -IB returns/chatgpt/round1_unpacked/mlaa_v02_frozen_verifier.py $V2/mlaa_v0_2_blind_vectors.json
python3 -I crosscheck/falsifier_checks_v0_2.py $V2 $S2/returns/blind_seat/Metamlaa_verifier.py \
    returns/chatgpt/round1_unpacked/mlaa_v02_frozen_verifier.py $S1/crosscheck/forged_migration.py \
    $S2/crosscheck/third_verifier_v0_2.py ed448
```
Needs Python 3.10+ and `cryptography` with Ed448 and ML-DSA-65.
The outputs should match `SCORE_CHATGPT_ROUND1.txt`, `rerun/replay.jsonl` and `FALSIFIER_CHECKS_ed448.txt` byte for byte.

## Hold back
Every seat that was sent a packet has returned, so nothing here needs holding back from them.
A NEW blind seat must still not see the answer key, the Build Report, or any scoring note.
