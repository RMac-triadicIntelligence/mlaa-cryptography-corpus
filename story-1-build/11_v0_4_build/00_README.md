# MLAA v0.4 — the one-use Keeper, built (Claude, 9 December 2026)

Built and run by the builder only. Not validated. v0.2 is imported unmodified; v0.3 is untouched.
Everything earlier is nested byte-identical under `previous_v0_3_scoring_2/`.

## Read first
`MLAA_v0_4_Build_Report_Claude.md` — section 1 is the short version; section 6 is the wrinkles; section 8 lists the holes.

## What is here
| File | What it is |
|---|---|
| `MLAA_v0_4_Build_Report_Claude.md` | The report. Attach as-is. |
| `PREREG_v0_4.json`, `PREREG_v0_4.sha256` | 40 predictions, sealed before any v0.4 code existed. |
| `mlaa4_keeper.py` | The line's rules, the reader's view, the line as a carrier of the v0.2 walk. |
| `mlaa4_live.py` | Living lines, the outside that fixes their Keepers, scouts, the audit that asks. |
| `mlaa4_battery.py` | The battery. |
| `RESULTS_v0_4_ed448.txt`, `RESULTS_v0_4_ml-dsa-65.txt` | Raw output. |
| `crosscheck/` | A keyless fuzz of the lines, and a check of one hole against the frozen v0.3 code, with outputs. |
| `mlaa_v0_4_onefile.py` | The whole build in one runnable file. Attach as-is for any seat. |
| `make_onefile4.py` | Makes that file. |
| `previous_v0_3_scoring_2/` | Scoring 2 of v0.3, which nests everything before it. |
| `MANIFEST.sha256` | Hashes of every file in this package. |

## Run it again
```
python3 mlaa_v0_4_onefile.py > out.txt 2> err.txt
```
or, from the sources:
```
V3=previous_v0_3_scoring_2/previous_v0_3_scoring_1/previous_v0_3_build
V2=$V3/previous_picture/previous_scoring_3/previous_scoring_2/previous_scoring_1/previous_v0_2
python3 -B mlaa4_battery.py $V2 ed448
python3 -B mlaa4_battery.py $V2 ml-dsa-65
python3 -B crosscheck/fuzz_lines.py $V2 . ed448
python3 -B crosscheck/v0_3_role_overlap.py $V2 $V3 ed448
```
Needs Python 3.10+ and `cryptography` with Ed25519, Ed448 and (for the second run) ML-DSA-65.
Each source run should match its output file byte for byte.
The one-file run prints `battery output sha256: a0aa0ca830feb1fd021c72476fdc2921989ab896bd45dabf3be950dba2e0bd2d` to err.txt.

## For the seats
Attach: the Build Report and `mlaa_v0_4_onefile.py`.
There is no blind spec for v0.4; that is a marked hole.
