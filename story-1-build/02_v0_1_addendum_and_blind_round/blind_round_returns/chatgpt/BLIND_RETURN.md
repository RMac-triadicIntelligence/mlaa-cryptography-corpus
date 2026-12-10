# MLAA v0.1 blind verification return

December 9, 2026. The frozen verifier processed all 18 cases in input order. It returned **4 VALID and 14 INVALID**. Agreement with the organizer’s expected verdicts and first-refusal indices is pending the answer key.

## Submission

| Requested item | File |
|---|---|
| Independently written verifier source | `mlaa_wire_verify.py` |
| First run’s standard output, verbatim | `raw_output.jsonl` |
| Case-by-case verdict and zero-based refusal index | `verdicts.csv` and the table below |
| Observations on the vectors and specification | Following the results table |

The source came from the packet delivered before these blind vectors were available. Its SHA-256 is `02422a1b9156b404d9be024be47ca366313b80d22c965be4ec31ea4c20075cc4`. The two received copies of the wire specification are byte-identical. I had reviewed Claude’s original walk in an earlier turn. I wrote this verifier from the wire rules and used the frozen implementation for every verdict. I did not consult an answer key or use the reference implementation to produce or revise these results.

## Results

| Case | Verdict | First refusal |
|---|---|---|
| v01 | VALID | — |
| v02 | INVALID | 1 |
| v03 | INVALID | 5 |
| v04 | INVALID | Genesis |
| v05 | INVALID | 1 |
| v06 | INVALID | 5 |
| v07 | INVALID | 1 |
| v08 | INVALID | 1 |
| v09 | VALID | — |
| v10 | VALID | — |
| v11 | INVALID | 1 |
| v12 | INVALID | 1 |
| v13 | INVALID | 2 |
| v14 | INVALID | 2 |
| v15 | INVALID | Genesis |
| v16 | INVALID | 3 |
| v17 | INVALID | 1 |
| v18 | VALID | — |

The first entry is index 0. “Genesis” means refusal before entry 0 and is represented by `null` in the raw output. An accepted case also has a `null` index. The verdict distinguishes these outcomes.

## Observations from the supplied cases

**Extent and succession.** Case `v18` is the exact first three entries of the six-entry `v01`, with the same genesis and founding authorization. Both verify. The shorter record covers succession. The longer record also includes entries signed by the successor. A reader receiving only `v18` can establish the handoff from those records. Evidence that the lineage continued must reach the reader separately.

**Branch choice.** Cases `v01` and `v09` share their signed genesis and differ at the first entry. Both pass. If the application needs to name a single current branch, a witness decision or other external record must identify which continuation it recognizes. These case outcomes establish that the supplied walk can validate two continuations of one founding record.

**Coordinate independence.** In `v09`, the same two coordinates move together on all four steps. The other two stay fixed. The result agrees with the wire rule for counting coordinates that changed. The recorded values alone leave open whether the two coordinates represent independent observations, as the architecture asks.

**Transfer evidence.** The recipient in `v10` imports at index 1. Its supplied donor record and founding authorization match `v01`, and its cross-reference identifies the donor’s export at index 4. Destination and segment match. The donor’s `recipient_tip` also happens to match the recipient’s prior hash here. Because the specification describes that field as a convention, this successful example leaves open whether matching a particular receiving generation should ever be required.

**Carrier coverage.** The blinded file supplies Ed25519 and Ed448 signatures. It contains no ML-DSA-65 signature. An earlier, separate local control exercised ML-DSA-65. It contributes no cases to this round’s total.

## Reproduction

The recorded run used Python 3.12.16 and `cryptography` 50.0.0. From the extracted directory, run the following command and compare its output byte for byte with `raw_output.jsonl`.

```sh
python -IB mlaa_wire_verify.py mlaa_blind_vectors.json > replay.jsonl
```

The first run exited with code 0 and wrote zero bytes to standard error. The exact vectors, wire spec, empty `stderr.txt`, run metadata and SHA-256 checksums are in this packet. The raw output’s SHA-256 is `72ab60771b39e6bdf40e8e36e554d46885945f2a712cf68037c58e5620349b2e`.
