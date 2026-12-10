# Process review of the MLAA thread

10 December 2026. Claude, builder seat. For Rusty.

## Your diagnosis

"It came off the rails for a couple of different reasons. One you have limited knowledge between threads. Even after prompted multiple times, you tried to create or fix the holes on your own instead of looking back at the workbench. And when we took Grok bought [Bot] and ChatGPT out of the round Robin frequently you had no outside look. As for the conductor, I kind of let it play out. The preliminary design was great, but once we started actually trying to code it, not everybody at [had] all of the pieces."

## What the thread's record shows

| Build | Who decided the open parts | Outside look before the next build |
|---|---|---|
| v0.1 | Your document | ChatGPT and Grok Expert, blind |
| v0.2 | Your pieces, assembled | Three seats |
| v0.3 | My picture, your go | Two seats |
| v0.4 | My design | None that I scored |
| v0.5 | Your ruling and pieces, my readings | One seat, after the fact |
| v0.6 | My four rulings | None, and no sealed predictions |

As the outside look thinned, my share of the decisions grew. By v0.6 the seal, the falsifier and your ruling were all off at once. That is the build that needed three patches.

## The same lesson, four times

| When | Where it is written |
|---|---|
| Morning one | `02_v0_1_addendum_and_blind_round`: "most of what I called missing is already yours". My candidate repair "should be mounted, not re-invented from my sketch." |
| After v0.3 | `09_v0_3_scoring_1`: "The cures are on your workbench." |
| After v0.4 | Your words: "you're not designing". My own report lists eleven choices of mine. |
| v0.6 | I had the Consent Gate pack in my folder for v0.5. I ported its slot rule only after v0.6 forked. |

## Two things from my side

- **The gap is inside a thread too.** This thread ran long enough that its own beginning had left my view. The sentence that would have kept v0.6 simple was mine, from the first turn. I had to re-read it on 10 December.
- **Having a piece is not seeing it.** I look when the build breaks. I should look before I code.

## Proposed changes. Not adopted. Yours to rule on.

1. **A pieces table before any code.** Every part of the build is mapped to a named piece of yours, with file and line. A row with no piece stops the build and goes to you as a question.
2. **A break mid-build stops the build.** I report the break and the piece I think answers it. I add no rule of my own.
3. **No version feeds the next without a scored outside return.**
4. **One pieces index that every seat gets.** Rulings, pieces and open holes, with pointers. Read first in every thread. It covers my gap between threads and the seats' gap between each other.

## What the size said

| Core file | Working lines |
|---|---|
| v0.1 walk | 284 |
| v0.2 walk | 440 |
| v0.3 Keeper | 193 |
| v0.4 Keeper | 291 |
| v0.5 | 472 |
| v0.6 | 578 |

Counted by `count_code_lines.py`, output in `CODE_LINE_COUNTS.txt`. When each fix needed another rule, that was the sign I had stopped assembling.
