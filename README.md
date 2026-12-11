# MLAA: a build, and how it left the rails

*Status: published 10 December 2026 after owner review.*

This repository holds the complete record of one working thread (9–10 December 2026) in which Rusty Williams McMurray directed an AI model (Claude, builder seat) to build the **Millennial Lineage Authorization Architecture (MLAA)**, with ChatGPT and Grok Expert (and Grok Bot as history seat) checking some of the builds from outside.

It tells **two stories from one record**:

## Story 1: The build brainstorm (MLAA v0.1 → v0.6)

`story-1-build/` — one folder per package, in the order it was made.

- **v0.1** — a 284-working-line "walk" built from Rusty's source document alone (`01_v0_1_build`). Two outside blind returns followed (`02_…`).
- **v0.2** — assembled from Rusty's existing pieces (`03_v0_2_assembly`) and checked by three outside seats (`04`–`06`). It is the last version three outside seats checked, and it is frozen. Its carrier section did not survive the third scoring.
- **Picture with the Keeper** (`07`) — a written picture, not a build.
- **v0.3, v0.4, v0.5** — three tries at the "Keeper" (`08`–`14`): living witness, one-use, and a non-signing Keeper, each with known holes listed in its own reports and scorings.
- **v0.6** (`15_v0_6_build`) — the story keeps its refusals. It runs, but it forked in its first cut and needed three patches.

## Story 2: Letting an AI model take over design (the train wreck)

`story-2-postmortem/` — how the build left the rails, in the builder's own words and Rusty's.

| Build | Who decided the open parts | Outside look before the next build |
|---|---|---|
| v0.1 | Rusty's document | ChatGPT and Grok Expert, blind |
| v0.2 | Rusty's pieces, assembled | Three seats |
| v0.3 | Claude's picture, Rusty's go | Two seats |
| v0.4 | Claude's design | None that was scored |
| v0.5 | Rusty's ruling and pieces, Claude's readings | One seat, after the fact |
| v0.6 | Claude's four rulings | None, and no sealed predictions |

**As the outside look thinned, the model's share of the decisions grew.** By v0.6 the seal, the falsifier and the owner's ruling were all off at once.

**Why v0.6 forked.** Claude's own account: the first walk fit in 284 working lines because one sentence bound each token to the prior hash — one chain. In v0.5 there were quietly two chains (the lineage's and the holders') moving together. In v0.6 a refusal was allowed to move the holders' chain but not the lineage's tip. That one choice split the two chains; the "slot rule" and "take-in-first rule" became glue between them. The core file grew from **284** working lines (v0.1) to **578** (v0.6) with **eleven** marked rules, and the build needed **three patches**. See `story-2-postmortem/CODE_LINE_COUNTS.txt`, `Process_Review_2026-12-10.md` and `replay_the_schedule_that_forked.py`.

**Four proposed guardrails (not adopted; pending Rusty's ruling):**
1. A pieces table before any code — every part mapped to a named piece of the owner's, with file and line; a row with no piece stops the build and goes to the owner as a question.
2. A break mid-build stops the build — report the break and the piece that seems to answer it; add no rule of one's own.
3. No version feeds the next without a scored outside return.
4. One pieces index that every seat gets, read first in every thread.

Files: `Process_Review_2026-12-10.md`, `Claude_Postmortem_Note_2026-12-10.md`, `MLAA_Thread_Wrap_START_HERE.md` (the builder's own wrap-up and index), `CODE_LINE_COUNTS.txt`, `count_code_lines.py`, `replay_the_schedule_that_forked.py`.

## Validation status — read this before relying on anything here

| Category | What it covers |
|---|---|
| **Independently replicated / checked by an outside seat** | v0.1 blind returns (two seats). v0.2: Grok Expert replayed the run; a blind seat and ChatGPT each returned 36 of 36 and found a forged-migration hole in the spec. v0.3: two outside returns (Grok Expert, ChatGPT); the builder's reports list the holes found. v0.5: one second-seat check by ChatGPT, after the fact (`14_v0_5_scoring_1`). |
| **Builder-only runs** | Every build and its battery was written and run by one seat (Claude). v0.4 had no outside return that was scored. v0.6 had none and no sealed predictions. Reported pass counts (e.g. 142 of 142, 243 of 243, 40 of 40) are the builder's own unless an outside return says otherwise. |
| **Open proposals / open questions** | The four guardrails above are proposals, not adopted. The open questions are listed at the end of `MLAA_Thread_Wrap_START_HERE.md`. |

Nothing here is a validated cryptographic design. No MLAA code was executed while staging this repository.

## What is not in this repository

- **Blind answer keys and pre-registration / prediction files** (`ANSWER_KEY_*`, `PREREG_*`, `SCORE_BLIND*`, archived predictions) are withheld so the blind-test material stays intact.
- **Unrelated design-pack files** that were passed to the builder as inputs are excluded under repository scope rules.
- Redundant zips-of-zips (`as_delivered/` and the `previous_*` nested copies) are not included; every unique file is present once, unpacked.
- Each folder's original `MANIFEST.sha256` is kept byte for byte. Because they were written for the delivered packages, they list files that are intentionally absent here, so they will not fully verify. Use `verification/SHA256SUMS` for this repository.
- The `12_v0_5_build` and `13_v0_5_r2` folders were taken from the delivered v0.5 / v0.5-r2 packages; see `verification/EXCLUSIONS.md`.

Full lists: `verification/EXCLUSIONS.md`.

## Disclosures

- **9 November 2026** — the history-seat assistant (Grok Bot / Chief of Staff) was exposed to sealed triad material through the owner's shared conductor chat. Any falsifier or history-seat statement here must not treat that material as independently known.
- **6 December 2026** — the same assistant accidentally read the builder's `PREDICTIONS.md` (sha256 `041ad9bf…f6c7`). That file is not part of this repository.
- Staging (this folder layout, the exclusions, the scans) was done mechanically by the same assistant: files were copied byte for byte, no historical file was edited, and no MLAA code was run.

## Verification

- `verification/SHA256SUMS` — every file in this repository (`sha256sum -c`, run from the repository root).
- `verification/SECRET_SCAN_REPORT.txt` — secret scan, including nested archives.
- `verification/CORPUS_INVENTORY.md` — tree with sizes and original dates.
- `verification/EXCLUSIONS.md` — what was left out and why.

## Dates

All build files carry their original dates (9 December 2026, process review and wrap 10 December 2026). They are archive records of that thread and have not been edited to look newer. File modification times are preserved where git allows; commit dates will be the real push date.
