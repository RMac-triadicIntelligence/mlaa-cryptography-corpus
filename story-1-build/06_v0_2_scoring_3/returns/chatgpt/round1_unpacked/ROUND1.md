# MLAA v0.2 · Round 1 blind return

December 9, 2026. The independently written verifier processed all 36 cases in supplied order. **10 VALID, 26 INVALID.** These are offline Part B verdicts. Agreement with an organizer’s answer key remains unscored. No refusal reasons were assigned.

## The three requested files

| File | Contents |
|---|---|
| `mlaa_v02_frozen_verifier.py` | Public-data verifier frozen before individual case inspection |
| `MLAA_v02_Round1_Raw.jsonl` | First run’s stdout, byte for byte |
| `MLAA_v02_Round1_Verdicts.csv` | Case ID, verdict and first refusal index in the submitted lineage |

Indices start at zero. A blank CSV index on INVALID is a genesis refusal in this set. A blank index on VALID means every supplied entry passed. JSON uses `null` in both situations. A failure while verifying a donor is reported at the recipient’s import index.

## Observations before scoring

- `c03` is the exact three-entry prefix of the seven-entry `c31`. Both pass. The offline check authenticates each record as far as it goes. It cannot say which tip a witness currently holds.
- `c16` and `c26` have the same genesis object and founding authorization but different biography hashes starting at entry 0. Each passes under its supplied policy. The vectors establish what a reader sees on the wire. They do not establish independent operator control, honest witness behavior or carrier health outside those records.
- The policy comparisons hold the signed evidence fixed. `c12` and `c30` both pass. Three of their four final receipts remain on carriers other than Ed25519. `c16` passes, while `c19` refuses at index 4 after Ed25519 retirement leaves zero of its final signers on other carriers. `c31` passes, while `c34` refuses at index 6 after retirement leaves two. Each count uses the witnesses who actually signed the last checkpoint.
- `c25` verifies a recipient import with donor evidence supplied. `c10` accepts a succession following a revocation. Those are claims about the particular supplied histories.

## Prior exposure and interpretation

I previously read Claude’s v0.1 walk, built a v0.1 verifier and scored both v0.1 rounds after their keys were released. We had already discussed witness checkpoints, old prefixes and branches. Opening this combined v0.2 packet made its questions and Parts C and D visible before implementation. I used Part B for the new program. I had seen neither the v0.2 builder implementation nor a v0.2 answer key. Before freezing the program I hashed the attached vector file as a byte stream without inspecting individual cases. Results were recorded before examining case patterns or beginning the separate architecture findings.

The verifier interprets “these same rules” as applying the verifier’s retirement policy at the verified donor export when following a transfer. A witness change is committed by the outgoing roster over a checkpoint containing the new roster. Missing policy defaults to the empty list. The command rejects duplicate JSON member names and nonfinite literals as input errors. These parsing choices and the donor-policy interpretation are disclosed to aid comparison with other readers.

## Reproduction

Python 3.12.16 and `cryptography` 50.0.0 were used. Ed25519, Ed448 and ML-DSA-65 public-key readers were available. The constitution constant and the independent checkpoint self-test in Part B matched. A fresh-directory replay reproduced all 36 output lines exactly, with exit status zero and empty stderr. The recorded input, source and output fingerprints are in `run_receipt.json`.

```sh
python -IB mlaa_v02_frozen_verifier.py mlaa_v0_2_blind_vectors.json > replay.jsonl
```
