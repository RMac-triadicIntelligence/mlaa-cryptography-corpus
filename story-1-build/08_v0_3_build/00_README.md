# MLAA v0.3 — the Keeper, built (Claude, 9 December 2026)

Built and run by the builder only. Not validated. v0.2 is imported unmodified.
Everything earlier is nested byte-identical under `previous_picture/`.

## Read first
`MLAA_v0_3_Build_Report_Claude.md` — section 1 is the short version; section 6 lists the holes.

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_3_Build_Report_Claude.md` | The report: results against the sealed predictions, limits, holes. Attach as-is. |
| `PREREG_v0_3.json`, `PREREG_v0_3.sha256` | 37 predictions, sealed before any Keeper code existed. |
| `mlaa3_keeper.py` | The Keeper's line, the reader's view, the Keeper as a carrier of the v0.2 walk. |
| `mlaa3_live.py` | Living Keepers, a scout round, the audit that asks them. |
| `mlaa3_battery.py` | The battery. |
| `RESULTS_v0_3_ed448.txt`, `RESULTS_v0_3_ml-dsa-65.txt` | Raw output. |
| `mlaa_v0_3_onefile.py` | The whole build in one runnable file. Attach as-is for any seat. |
| `make_onefile3.py` | Makes that file. |
| `previous_picture/` | The picture, which nests Scoring 3, 2, 1 and the v0.2 package. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
python3 mlaa_v0_3_onefile.py > out.txt 2> err.txt
```
or, from the sources:
```
V2=previous_picture/previous_scoring_3/previous_scoring_2/previous_scoring_1/previous_v0_2
python3 mlaa3_battery.py $V2 ed448
python3 mlaa3_battery.py $V2 ml-dsa-65
```
Needs Python 3.10+ and `cryptography` with Ed25519, Ed448 and (for the second run) ML-DSA-65.
The two source runs should match the two RESULTS files byte for byte.
The one-file run prints `battery output sha256: 8a421dd3d63a03ff809b5b97117baf3b977a6e0e3c8c11a8fc48c1fa9d123388` to err.txt.

## For the seats
Attach: the Build Report, `previous_picture/MLAA_Picture_with_the_Keeper.md`, and `mlaa_v0_3_onefile.py`.
There is no blind spec for v0.3 yet; that is a marked hole.
