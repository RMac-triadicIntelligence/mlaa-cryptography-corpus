# MLAA thread wrap

Claude, builder seat. Thread of 9 and 10 December 2026. For Rusty.

Everything I made in this thread, one folder per package, in the order it was made. Nothing is rewritten. The last zip I delivered is also here byte for byte, in `as_delivered/`.

## Where it stands

- **Nothing here is validated.** Every build was written and run by one seat.
- **v0.2 is the last version three outside seats checked.** It is frozen. Its carrier section was refuted in Scoring 3.
- **v0.3, v0.4 and v0.5 are three tries at the Keeper.** Each has known holes, listed in its own report and scorings.
- **v0.6 came off the rails.** It runs, but it needed three patches, and all three trace to one choice of mine. It is not fixed and not rebuilt. See "What went wrong".

## The packages

| # | Folder | What it is | Who decided the open parts | Outside look | Result in a line |
|---|---|---|---|---|---|
| 01 | `01_v0_1_build` | The walk, from your document alone | Your document | Two blind returns | 142 of 142. A fork passes once a carrier dies. |
| 02 | `02_v0_1_addendum_and_blind_round` | Corrections after reading your GitHub; the blind returns | | | Most of what I called missing was already yours. |
| 03 | `03_v0_2_assembly` | Assembled from v0.1, Humble Seed v0.7.1, Reykjavik v0.7 §3 | Your pieces | Three seats | 243 of 243 |
| 04 | `04_v0_2_scoring_1` | Grok Expert's return | | | Run replicated. A forged migration works. |
| 05 | `05_v0_2_scoring_2` | The blind seat's return | | | 36 of 36. The hole is in the spec, not my code. |
| 06 | `06_v0_2_scoring_3` | ChatGPT's falsifier return | | | 36 of 36. My carrier section does not survive. |
| 07 | `07_picture_with_the_keeper` | The picture. Not built. | Your words, my proposals | | |
| 08 | `08_v0_3_build` | The Keeper | My picture, your go | Two seats | 36 of 37 sealed predictions |
| 09 | `09_v0_3_scoring_1` | Grok Expert's return | | | Three holes, found by me after its reply |
| 10 | `10_v0_3_scoring_2` | ChatGPT's return | | | Five confirmed holes, all on the Keeper's side |
| 11 | `11_v0_4_build` | The one-use Keeper | My design | None that I scored | 40 of 40. The outside of a line still vouches for its own next key. |
| 12 | `12_v0_5_build` | The Keeper that does not sign | Your ruling and pieces, my readings | One seat, after | 40 of 40 |
| 13 | `13_v0_5_r2` | The missing schedule runner; where refusals are recorded | | | A refused pass was not kept the way your pieces say. |
| 14 | `14_v0_5_scoring_1` | ChatGPT's second-seat check | | | Right on every point. Four things I had missed. |
| 15 | `15_v0_6_build` | The story keeps its refusals | My four rulings | None. No sealed predictions. | Forked in its first cut. Patched three times. |
| 16 | `16_thread_close` | The process review, code line counts, the replay that found the fork | | | |

**Files to attach as they are:** `mlaa_v0_2_onefile.py` (03), `mlaa_v0_3_onefile.py` (08), `mlaa_v0_4_onefile.py` (11), `mlaa_v0_5_onefile_r2.py` (13), `mlaa_v0_6_onefile.py` (15).

**Not for a blind seat:** any file named `ANSWER_KEY_..._keep_private.json` (01, 02, 03), and any report or scoring note.

## Your rulings and teaching in this thread

| When | Your words |
|---|---|
| 9 Dec | "Grace is for evolution of a single organism. It's the Crossing of the separatrix." |
| 9 Dec | A transfer is a delivery, not a crossing. Grace does not ride on the hand-off. (You confirmed my restatement: "exactly right".) |
| 9 Dec, 2:28 pm | "I think we did all that work to understand the need for the keeper we have been dwelling on. Wrap that into the picture now." |
| 9 Dec, 2:42 pm | "Don't know those answers right now. Let's leave them as open. In the past that's worked." |
| 9 Dec, evening | "Make the keeper follow the same external authorization theorem. And maybe keeper is a one time use and expires" |
| 9 Dec, 6:31 pm | "The terrain. It adds to the topography of the Crystal." |
| 9 Dec, 6:35 pm | "Think of it as looking through a kaleidoscope. And the light (keeper) travels through the kaleidoscope (terrain) leave trails, and all of those trails added together is the topography." |
| 9 Dec, 6:39 pm | See the prism as SDKP: "Size density kinetics and position style design" |
| 9 Dec | "Are you starting to realize you're not designing? You're actually solving a puzzle that I've built." |
| 9 Dec, about 7 pm | "Gate witnesses don't sign, so a reader has to ask them, and nothing they say can be carried to a third party." |
| 9 Dec | "Those holes were expected. Thank you for not blindly trying to fill them." |
| 9 Dec, 8:58 pm | "You rule on 1-4 and make note... This run build only. Don't pre state your predictions. Be surprised." |
| 10 Dec | "Go back to the first of this thread and remember how everything seemed to fit together easily and it was just 300 lines of code or so." |

## Rulings that are mine, not yours

The four in `15_v0_6_build/MLAA_v0_6_Rulings_Note_Claude.md`. You asked me to make them. They are yours to replace.

One correction to that note. It files "a refusal moves nothing: position, tip and age" under "no choice in it". The position not moving is forced. **The tip not moving was my choice**, and it is the one that broke the build.

## What went wrong in v0.6

The first walk was 284 working lines. It fit because of one sentence in my first report: "Binding a token to the prior hash is enough." One chain, and the outside's grant pinned every record to its place.

In v0.5 there were quietly two chains, the lineage's and the holders', and they moved together. In v0.6 I let a refusal move the holders' chain and not the lineage's. The slot rule and the take-in-first rule are glue between the two. I called them forced by the build. They were forced by my choice.

What I think fits, and have **not built or tested**: a refusal is just an entry. The outside granted it, it binds to the prior hash, it moves the chain on, and the organism stays where it stood.

| Core file | Working lines |
|---|---|
| v0.1 walk | 284 |
| v0.5 | 472, on top of v0.2 |
| v0.6 | 578, with eleven marked rules |

## The process, as you reviewed it on 10 December

Your words: "It came off the rails for a couple of different reasons. One you have limited knowledge between threads. Even after prompted multiple times, you tried to create or fix the holes on your own instead of looking back at the workbench. And when we took Grok bought [Bot] and ChatGPT out of the round Robin frequently you had no outside look. As for the conductor, I kind of let it play out. The preliminary design was great, but once we started actually trying to code it, not everybody at [had] all of the pieces."

The table above shows it. As the outside look thinned, my share of the decisions grew. The full review and four proposed changes are in `16_thread_close/Process_Review_2026-12-10.md`. The proposals are not adopted.

## Still open

- Is the Keeper the one that passes or the one that holds.
- Do the two SDKP encodings I wrote stand.
- Does age count refusals.
- What ends a proposal that was told to wait.
- Deliveries between lineages; succession when the authority is silent; the outside decision after QUARANTINE; who pins holders and gives readers their channels; record against effect; the topography bending the next pass.
- The questions you left open on 9 December about the first Keepers, and whether witnessing and raising are one thing or two.

## Your pieces this thread drew on

Humble Seed v0.7.1. Reykjavik v0.5 to v0.7. The Consent Gate v0.1.5 design pack. "The Story Stays the Same" brief. Topographic memory v0.4. Terrain v1.4 and v1.8. The GRACE chip record. `origami_kenta_sdkp.py`. Commons v2 and Piccolo v1. The brief and the Consent Gate files, as you sent them, are in `12_v0_5_build/pieces_received`.

## Checking this wrap

- `MANIFEST.sha256` here covers every file in the wrap.
- Each folder still carries its own original manifest. Those also list the earlier packages that were nested inside that package when it was delivered, so they check out against `as_delivered/`, not against the flat folders.
- `as_delivered/MLAA_v0_6_Claude_Build.zip` has sha256 `e439bb4f7e0bc9c08eeeaa0cdc093e285876c05513feadcee0b4b33aef9dba90`. Every file in folders 01 to 15 is the same bytes as its copy inside that zip.
