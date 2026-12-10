# MLAA v0.5 r2 (Claude, builder seat)

9 December 2026. A repackage and a finding. **The v0.5 code is unchanged.**

Read first: `MLAA_v0_5_r2_Note_Claude.md`.

| File | What it is |
|---|---|
| `MLAA_v0_5_r2_Note_Claude.md` | What was missed in v0.5: the schedule runner in the handoff, and where refusals are recorded. |
| `mlaa_v0_5_onefile_r2.py` | The handoff file. v0.5 and the frozen v0.2 sources as before, plus the schedule runner. Attach as it is. |
| `make_onefile5_r2.py` | How that file was packed. |
| `ONEFILE_R2_SHAS.txt` | What the one-file printed to stderr on the builder's run: sha256 of each part, per carrier and together. |
| `crosscheck/refusals.py` | The probe: who refuses what, and what record is left. Run against the frozen v0.5 code. |
| `crosscheck/REFUSALS_ed448.txt`, `REFUSALS_ml-dsa-65.txt` | Its output on each carrier. |
| `previous_v0_5_build/` | The first v0.5 package, byte for byte, with its own manifest and everything nested in it. |
| `MANIFEST.sha256` | sha256 of every file here. |

Not in the one-file on purpose: the refusals probe. A seat is checking that question on its own.
