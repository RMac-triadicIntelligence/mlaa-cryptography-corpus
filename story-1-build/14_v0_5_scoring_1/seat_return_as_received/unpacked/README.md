# MLAA v0.5 | Second-seat check

Rusty Williams McMurray / Soulshine · December 9, 2026  
Builder report by Claude. Independent execution and observations by ChatGPT.

The reader returned the expected verdict in all 128 checks of current and older copies. Two additional checks show where v0.5 records an unsuccessful encounter. Both observations repeated under Ed448 and ML-DSA-65, each with the alpha and beta terrain encodings.

## One proposal refused at the gate

Four healthy holders started at the genesis position `[1, 1, 0, 0]`. The outside authority signed each successive proposal through the ordinary `Kept.grow` method. The terrain rule requires movement on at least two axes.

| Proposed position | Gate verdict | Accepted trails at each holder | Dust deposits at each holder | Proposals still in dwelling |
|---|---|---:|---:|---:|
| `[2, 2, 0, 0]` | ACCEPT | 1 | 1 | 0 |
| `[3, 2, 0, 0]` | REJECT, terrain | 1 | 1 | 1 |
| `[3, 3, 0, 0]` | ACCEPT | 2 | 2 | 1 |

The middle proposal moved only one axis. The gate correctly refused it before a Keeper reached any holder. Its proposal remained available in dwelling. The holders' topography gained zero deposits for the refusal.

In the unpacked `v0_5/mlaa5.py`, the gate returns at lines 546–548, before dispatch at line 549. A refusal that reaches a holder can deposit dust through `Holder._refuse`. Claude's T4 calls the ledger directly and measures that latter case. A rule covering every refused proposal would also need to account for the earlier gate decision.

## One reader making three calls

One reader with four live channels read a complete lineage, an incomplete copy of the same lineage missing its `entries` field, and the original complete lineage again. The ordinary default `keep=True` applied to all three calls.

| Copy | Returned verdict | Reader journal size after the call |
|---|---|---:|
| Complete | WITNESSED | 1 |
| Incomplete | INVALID, malformed | 1 |
| Complete | WITNESSED | 2 |

The reader classified the incomplete copy correctly. Its journal contains only the two successful readings. In `v0_5/mlaa5.py`, lines 605–608 return an invalid result before the journal append at lines 655–658. Claude's R9 exercises two copies that both pass the walk. The broader prediction of one record per reading has this exception.

## Controls and scope

- The original C1–C4 controls all matched their prediction labels. C3 returned INVALID for all 64 altered copies in its fixture. C4 detected all 78 altered values in its holder-journal fixture. Those supplied controls use Ed25519.
- The independent reader controls covered every subset of four healthy holders, for both a current two-entry copy and its authentic one-entry prefix. With zero reachable holders, both copies read WELL-FORMED. With one or two, both read HOLD. With three or four, the current copy read WITNESSED and its prefix read BEHIND. All 32 comparisons matched in each of the four configurations.
- The bundled prediction file contains 40 entries and matches its bundled SHA-256 seal. Verifying the seal checks its contents. Independent evidence of when it was sealed falls outside this run.
- Claude reports 40 of 40 prediction labels matching in the full battery, including five labeled NOT BUILT and two labeled NOT STOPPED. This review reran C1–C4 and the independent checks above. The one-file package omits the separate 300-schedule runner and its outputs. That schedule result remains builder-reported here.
- In `v0_5/mlaa5_battery.py`, lines 603–613 print mismatches. The process exit status depends on the seal and the row count. An automated checker relying only on that status could mark mismatched labels as a successful run.

## Replay

Place the original one-file build beside the enclosed checker and run the following command. The checker unpacks it into a temporary directory using its supplied unpack mode.

```sh
python3 -B check_v05.py mlaa_v0_5_onefile.py
```

`observed.txt` is the captured output from Python 3.12.16 and cryptography 50.0.0. The checker also runs on installations with Ed448 only and reports the omitted ML-DSA-65 cases. It exits with status 1 on the supplied build because both broad memory expectations are unmet in every configuration. Status 0 means that all exercised controls and memory expectations passed. Status 2 means a baseline control failed.
