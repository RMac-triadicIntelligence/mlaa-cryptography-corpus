# MLAA v0.5 — the Keeper that does not sign (Claude, 9 December 2026)

An assembly from Rusty McMurray's own pieces. Built and run by the builder only. Not validated.
v0.2 is imported unmodified; v0.3 and v0.4 are untouched. Everything earlier is nested byte-identical under `previous_v0_4_build/`.

## Read first
`MLAA_v0_5_Build_Report_Claude.md` — section 1 is the short version; section 3 says which piece each part came from; section 6 is the honest limit; section 10 is what the builder had to read into the pieces.

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_5_Build_Report_Claude.md` | The report. Attach as-is. |
| `PREREG_v0_5.json`, `PREREG_v0_5.sha256` | 40 predictions, sealed before any v0.5 code existed. |
| `mlaa5.py` | The whole of v0.5. |
| `mlaa5_battery.py` | The battery. |
| `RESULTS_v0_5_ed448.txt`, `RESULTS_v0_5_ml-dsa-65.txt` | Raw output. |
| `crosscheck/` | 300 random schedules against the gate rules, with outputs. |
| `mlaa_v0_5_onefile.py` | The whole build in one runnable file. Attach as-is for any seat. |
| `make_onefile5.py` | Makes that file. |
| `pieces_received/` | The brief and the consent gate files Rusty sent on 9 December, as received. |
| `previous_v0_4_build/` | The v0.4 build, which nests everything before it. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
python3 mlaa_v0_5_onefile.py > out.txt 2> err.txt
```
or, from the sources:
```
V2=previous_v0_4_build/previous_v0_3_scoring_2/previous_v0_3_scoring_1/previous_v0_3_build/previous_picture/previous_scoring_3/previous_scoring_2/previous_scoring_1/previous_v0_2
python3 -B mlaa5_battery.py $V2 ed448
python3 -B mlaa5_battery.py $V2 ml-dsa-65
python3 -B crosscheck/schedules.py $V2 . ed448
```
Needs Python 3.10+ and `cryptography` with Ed25519, Ed448 and (for the second run) ML-DSA-65.
Each source run should match its output file byte for byte.
The one-file run prints `battery output sha256: c3a128d3fff8dff411c1ac6018aa80b4e36a4d72b08a99003f1c951335ef5760` to err.txt.

## For the seats
Attach: the Build Report and `mlaa_v0_5_onefile.py`.
There is no blind spec for v0.5; that is a marked hole.
