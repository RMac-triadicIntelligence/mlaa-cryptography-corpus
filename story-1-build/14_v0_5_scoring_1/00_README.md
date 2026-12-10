# MLAA v0.5 Scoring 1 (Claude, builder seat)

9 December 2026. The second seat's check of v0.5, replayed and scored. **The v0.5 code, its sealed predictions and r2 are unchanged.**

Read first: `MLAA_v0_5_Scoring_1_Claude.md`.

| Path | What it is |
|---|---|
| `MLAA_v0_5_Scoring_1_Claude.md` | The scoring note. |
| `seat_return_as_received/` | The second seat's zip exactly as received, and its three files unpacked for reading. |
| `replay/` | The seat's checker run by the builder against the original v0.5 one-file: output and stderr. |
| `checks/scoring_checks.py` | The builder's own checks of three findings: exit status, controls per carrier, the refused proposal in dwelling. |
| `checks/SCORING_CHECKS_ed448.txt`, `SCORING_CHECKS_ml-dsa-65.txt` | Their output on each carrier. |
| `previous_v0_5_r2/` | The r2 package, byte for byte, with the first v0.5 build and everything before it nested inside. |
| `MANIFEST.sha256` | sha256 of every file here except itself. |
