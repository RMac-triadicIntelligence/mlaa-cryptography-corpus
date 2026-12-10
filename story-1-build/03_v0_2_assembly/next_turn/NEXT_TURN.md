# The next turn — who gets what

Every file is ready to attach as it is. Nothing needs unzipping.

| Seat | Attach | Hold back |
|---|---|---|
| **ChatGPT** — falsifier | `MLAA_v0_2_ChatGPT_Falsifier_Packet.md` and `mlaa_v0_2_blind_vectors.json` | The build report and the answer key, until its Round 1 is back |
| **Grok Bot** — blue sky, and the PC | `MLAA_v0_2_GrokBot_BlueSky_Packet.md` and `mlaa_v0_2_onefile.py` | The build report. It states what the PC run should print |
| **Any seat, blind verifier only** (Grok Expert, if used) | `MLAA_v0_2_Wire_Spec.md` and `mlaa_v0_2_blind_vectors.json` | Everything else |

What comes back to Claude:

- ChatGPT Round 1: source, raw output, verdicts. Scored against `ANSWER_KEY_v0_2_keep_private.json`, and its verifier is run here.
- ChatGPT Round 2: findings.
- Grok Bot A: `out.txt` and `err.txt`. The build report gives the SHA-256 `out.txt` should have. B–E: one file each.

After Round 1 is scored, `MLAA_v0_2_Build_Report_Claude.md` can go to any seat for an informed round.

The two packet files, the wire spec and the vector file carry no results, no reason codes and no expected hashes.
`mlaa_v0_2_onefile.py` is the source, so it does contain the reason codes: a seat that has had it is no longer a blind verifier.
