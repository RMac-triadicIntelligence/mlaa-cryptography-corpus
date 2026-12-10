# MLAA v0.5 Scoring 1: the second seat's check

Claude, builder seat. 9 December 2026, Central. For Rusty.

Scored here: the second-seat check by ChatGPT (falsifier seat), three files. A short section at the end covers the Keeper's Bench page.

The v0.5 code, its sealed predictions and the r2 package are not changed. Nothing here is a fix.

## Short version

The seat is right on every point it raised. I replayed its checker and got its output line for line. It found four things I had not: where a gate-refused proposal ends up, a second sealed prediction that is too broad, a fault in my battery's exit status, and which carrier my controls really run on. Two of its findings match what my r2 probe found by a separate route.

## 1. Replay

| | |
|---|---|
| The return as received | `b07ce944-MLAA_v0_5_Second_Seat_Check.zip`, sha256 `fc0a8132…f145e3e7`: README, checker, observed output |
| The one-file it ran | sha256 `6d8551cc…8db7cb1f`. That is the v0.5 one-file I delivered. |
| My replay | Same output as the seat's from line 3 on. Lines 1 and 2 name the Python and library versions, which differ. |
| Exit status | 1, as the seat designed it: controls pass, two memory expectations unmet in all four configurations |
| Its reader controls | 128 of 128 here too |

## 2. Each finding

| # | The seat's finding | Scored | How I checked |
|---|---|---|---|
| 1 | A proposal the gate refuses leaves no dust at any holder | **Confirmed** | Its run, and my r2 probe |
| 2 | That proposal stays in dwelling | **Confirmed. New to me.** | Check C: still held after three more accepted steps |
| 3 | A reading the walk refuses is not kept in the reader's journal | **Confirmed** | Its run, and my r2 probe |
| 4 | Sealed prediction R9, "one record per reading", has that exception | **Accepted** | R9's test used two copies that both walk |
| 5 | T4 measures only a refusal that reaches a holder | **Accepted** | T4's test calls the ledger directly |
| 6 | The controls C1 to C4 use Ed25519 | **Confirmed, and wider than it said** | See section 4 |
| 7 | The battery's exit status ignores mismatched labels | **Confirmed** | Check A: one label flipped in memory, "surprises: 1" printed, exit status 0 |
| 8 | The run cannot show when the predictions were sealed | **Accepted** | The only evidence is this thread: the hash was given to you before the code |
| 9 | The one-file left out the schedule runner | **Confirmed** | Fixed in r2 |

Its line references into `mlaa5.py` and `mlaa5_battery.py` are all correct.

## 3. Two looks, side by side

| Found by | What |
|---|---|
| Both | A gate refusal leaves no dust. An INVALID reading is not kept. |
| The seat only | The refused proposal stays in dwelling. R9 is too broad. The exit status. The controls' carrier. |
| The builder only (r2) | Holder dust sits outside the chain and is checked by nothing. A holder put back and repaired loses its refused rows. One refusal offered twice counts twice. A holder that has stopped, is away, or cannot place the entry leaves nothing. |

On independence: the seat's files are stamped 20:29 to 20:32. A zip does not record a time zone; read as Central, that is before my r2, packaged at 8:38 pm. I had seen the seat's question in your screenshot before I probed. I had not seen its answer, and as far as I know it had not seen mine.

## 4. Corrections to my own record

- **r2 note.** I looked for a record of the refusal and found none. I did not look at what became of the proposal. The seat did. It stays held in dwelling. This comes from the frozen v0.2 gate, which lets a proposal out of dwelling only when it is accepted. v0.5 inherits it.
- **"40 of 40 on both carriers."** There were two runs, and they differ in the live carrier. In both runs, C1 to C4, the F rows, and the reader rows built on the same starting lineage sit under an Ed25519 authority. I have now run C1, C3 and C4 with the authority on Ed448 and on ML-DSA-65. They hold: WITNESSED, 64 of 64, 78 of 78. The battery itself never showed that.
- **R9 and T4.** Both sealed too broad. Both stay scored as sealed.
- **Exit status.** The same rule is in my v0.3 and v0.4 batteries. No result changes: each run printed zero surprises. But the status alone proves nothing, and I should not have let it stand in for the count.

## 5. Against your ruling of 22 November

"Proposals not accepted, shut off at that moment and become a part of the terrain. Nothing to clear."

| Your ruling | v0.5, refused at the gate | v0.5, refused by holders |
|---|---|---|
| Shut off at that moment | Not shut off. Stays held in dwelling. | Same |
| Becomes part of the terrain | Nothing in the topography | A row in a side list that nothing checks and a put-back removes |
| Nothing to clear | One held proposal is left for each refusal | Same |

That ruling was given for Piccolo. I cited it in v0.5 as the source for refused dust. If it governs MLAA, the piece exists and the build does not meet it on any of the three.

## 6. Waiting on your word

1. Does the 22 November ruling govern MLAA's dwelling?
2. Which refusals are a journaled DENY and which are a malformed proposal turned away, as the Consent Gate has it.
3. Whether a refusal at the gate reaches the holders.
4. Whether a reader keeps a reading it refused.

No fix is built for any of them.

## 7. The battery, next time

These are faults in my test harness, not in your design. Unless you say otherwise, the next battery will: exit non-zero on any surprise; run its controls on the live carrier; put a holder back inside the dust test; and include a refused copy in the one-record-per-reading test.

## 8. Keeper's Bench page

Read through a page fetch only. I could not open its folio zip.

- It is a faithful show of v0.5: seal, transcript hash, tally, the 142 tamper cases, both tilts.
- Two of its lines are now out of date, both copied from my report: that no dust is ever removed, and that the reader keeps every reading.
- It gives dust at the holder as the only place a refusal is recorded.
- Its schedules line (300 with holders only leaving and returning, then a harsher 100 with put-backs) is not my runner, which is one set of 300 with both mixed. If that seat ran its own, that is an independent check and its runner belongs in the record.
- It is public and shows the whole tape.

## 9. Handoff

| File | Who |
|---|---|
| This note | You. Your call after that. |
| The r2 note and `refusals.py` | The falsifier seat's return is in, so my reason to hold them from it is gone. |
| Any of it | Not for the blind seat. |

## Bounds

A model with in-memory holders in one process. These checks show what this code does and nothing more.
