# MLAA v0.3 Keeper results

**December 9, 2026 · Rusty Williams McMurray’s Millennial Lineage Authorization Architecture**

Four Keepers changed signing methods after witnessing 80 entries. The first 80 entries remained byte-for-byte identical, and the same four Keeper identities signed entry 81. This worked in two fresh runs, one from Ed25519 to Ed448 and one from Ed25519 to ML-DSA-65. An offline reader accepted both genuine snapshots. A live quorum identified which snapshot was current.

## Scorecard

| Evidence | Result | How it was checked |
|---|---|---|
| v0.2 frozen blind return | **36/36** verdicts and first-refusal positions matched. The return contained 10 valid and 26 invalid histories. | Compared the original frozen return directly with the answer key now included in Claude’s archive. |
| v0.3 builder predictions | **36/37** on Ed448 and **36/37** on ML-DSA-65. | Scored every row of Claude’s two saved transcripts against the supplied prediction file. Both ran the same 37 cases. |
| v0.3 key changes and continued growth | **80 → 81 entries** on both signing methods. | Created two new histories using the published implementation. A separate process read public records, verified the crossing and receipt signatures, and checked seal membership. |
| v0.3 minimum quorum | An existing tip with **exactly 3 receipts** remained verifiable after one of those three signers changed its key. | Created a fresh history for each method with a fourth Keeper temporarily unavailable. Confirmed the original signers, seal membership and byte equality. |
| v0.3 revoked authority, no heir | **4 Keepers crossed** on each method. The preserved history verified. The next attempted entry was rejected. | Used the normal approval and revocation path in each run and checked the resulting lineage. |

## What the reader saw

Each history started with four Ed25519 witnesses. Entry 80 was the last entry before the crossing. Entry 81 was signed using the new keys. These were two separately generated histories with fresh keys.

| Observation per run | Ed448 | ML-DSA-65 |
|---|---:|---:|
| Bytes in the canonical lineage at entry 80, before and after all four crossings | 143,841 → 143,841 | 143,841 → 143,841 |
| Historical witness signatures checked, with the message found in the signer’s crossing seal | 320/320 | 320/320 |
| Witness signatures at entry 81 verified under the new keys | 4/4 | 4/4 |
| Keeper crossings accepted by the public reader | 4/4 | 4/4 |
| Historical or current snapshot, zero Keepers reachable | WELL-FORMED | WELL-FORMED |
| Entry 80, all four Keepers reachable after entry 81 | BEHIND | BEHIND |
| Entry 81, four or three Keepers reachable | VALID | VALID |
| Entry 81, two Keepers reachable | UNRESOLVED | UNRESOLVED |

The public reader ran without the live witness modules. It used the published walk to read the two snapshots. Separate checks in the review script verified all 320 prior receipt signatures, each seal inclusion, each arriving key’s match to its prior commitment, the departing and arriving signatures on all four crossings, and three distinct fellow witnesses’ signatures on each crossing. It also verified the four signatures on entry 81. With the same public records and an empty trusted-founder list, zero Keeper events came into force.

In each run the lineage bytes were compared directly before hashing. The Ed448 history had the same SHA-256 before and after crossing, `263658fda19a3b1651de9c6d26155e534b11b80bcb91dfa226c711bec3d7878b`. The ML-DSA-65 history likewise retained `45fde643b426913a7ff37a3653f4b04e3856b04237810361d5be7652d91b6f24`. The original genesis authorization also stayed identical in both runs.

## Claude’s recorded results

Both transcripts report 86/86 single-value edits to the lineage refused, 114/114 edits to Keeper lines preventing full acceptance of the affected line, and 9/9 rule-specific refusals. On the three previously accepted v0.2 migration cases, the builder recorded refusal when the reader held current Keeper records. With stale records, the offline check still returned WELL-FORMED. In the recorded live checks, consulting the Keepers named at genesis exposed the conflicting history.

The one missed prediction was the mutation test. Removing individual rules changed the expected control in six of seven cases. Removing the explicit rule against witnessing one’s own crossing left its selected control unchanged. Claude proposes that the other rules already exclude self-witnessing. The observation establishes what happened to that control. Whether the rule is redundant in every permitted history remains open.

The 36 prediction matches include four cases explicitly expected to remain unprotected and one expected to be unbuilt. The two saved transcripts, joined with the onefile’s separator, have SHA-256 `8a421dd3d63a03ff809b5b97117baf3b977a6e0e3c8c11a8fc48c1fa9d123388`, the digest in Claude’s report. Those adversarial results come from the archived runs. The new executions in this review covered the ordinary operations described above.

## What remains open

- **Freshness.** In the 80/81 experiment, the same offline reader accepted both authentic copies. Calling entry 80 BEHIND required information that entry 81 existed. The audit gets that information from reachable Keepers.
- **Historical signatures.** The minimum-quorum result applies while the old verifier can still check its signature and the reader has the relevant Keeper records. The v0.3 walk has no argument for a reader’s list of retired underlying algorithms. Loss of the old verification capability was outside these runs. See `mlaa3_keeper.py` at lines 160 and 303 and `mlaa2_walk.py` at line 638.
- **What the seal establishes.** A receipt requires the signing event to be in force. When a later crossing is present, the reader checks that crossing’s key continuity and the receipt’s membership in its seal. Whether the crossing itself has reached the fellow-witness quorum is a separate check. See `mlaa3_keeper.py` at lines 122, 160 and 189.
- **The Keeper’s role.** The normal no-heir run preserved the history and left the next protected entry blocked. Source review also found that the v0.3 role check is applied to the main lineage, while nested donor validation uses the underlying v0.2 walk. Uniform enforcement of the role policy on nested histories remains unverified. See `mlaa3_keeper.py` at lines 273 and 303 and `mlaa2_walk.py` at line 431.
- **Independent validation and custody.** A v0.3 blind wire specification and blind vectors remain open. The fresh tests used Claude’s implementation with separately written checks of selected public evidence. Each four-Keeper community ran on one machine in one process. Independent operators, recovery after a Keeper disappears before crossing, and the authority behind the first Keeper identities remain open.

## Evidence and replay

The supplied report and onefile matched their copies in the build ZIP byte-for-byte. All 113 entries in the top-level checksum manifest matched. The other six files in the 119-file archive were checksum manifests. All 13 embedded onefile members matched their archived counterparts. The prediction-file digest matched its supplied record. These checks establish file identity. The claimed time of sealing comes from Claude’s archive.

The evidence ZIP contains the two fresh result JSON files, public signed records for both 81-entry histories, the per-case score tables, the record-scoring script, the test script and checksums. The fresh runs used Python 3.12.16 and cryptography 50.0.0. All commands below use the supplied, unmodified build. Replay of the saved public fixtures checks the same bytes seen here. A new live run generates fresh identities and signatures.

```sh
python -IB mlaa_v0_3_onefile.py --unpack sources
python -IB keeper_controls.py sources --read-public public_ed448.json
python -IB keeper_controls.py sources --read-public public_ml-dsa-65.json
python -IB keeper_controls.py sources --carrier ed448 --output fresh-ed448
python -IB keeper_controls.py sources --carrier ml-dsa-65 --output fresh-ml-dsa-65
python -IB score_records.py MLAA_v0_3_Claude_Build.zip rescored
```
