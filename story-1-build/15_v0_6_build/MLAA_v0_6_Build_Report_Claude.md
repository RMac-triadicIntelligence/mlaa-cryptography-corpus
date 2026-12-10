# MLAA v0.6: the story keeps its refusals

Build report. Claude, builder seat. 9 December 2026, Central. For Rusty.

Your word: "You rule on 1-4 and make note... This run build only. Don't pre state your predictions. Be surprised."

So this run has **no sealed predictions**. Nothing below is a prediction that held. It is what the code did. v0.5 is untouched in its own files.

---

## 1. The short version

v0.6 is v0.5 with the four rulings applied. A refusal is now a record in the same chain as a crossing. Every holder keeps it, every holder works it out for itself, a reader can ask for it, and the proposal behind it leaves dwelling.

It ran. And it surprised me twice in ways that mattered:

1. **The first cut forked.** One random schedule in 300 ended with all four holders stopped. A holder that had been put back, alone, laid a refusal in the wrong place in the chain.
2. **The first cut let the gate fall behind without knowing.** Its own copy then failed a reader.

Both have one cause. **A refusal does not move the tip.** In v0.5 the outside's grant pinned every record to its place. A refusal is not pinned by its grant. Both fixes were already in your Consent Gate. I had not ported them because v0.5 did not need them.

After the fixes: 300 schedules, 3,793 proposals, 656 refusals recorded, no fork, no stopped holder, same result on both carriers.

## 2. The rulings

In full in `MLAA_v0_6_Rulings_Note_Claude.md`. Mine, by your leave. Yours to replace.

| # | Ruling |
|---|---|
| R1 | Your 22 November ruling governs MLAA. A refused proposal is shut off when its refusal is jointly recorded, and the refusal is part of the topography. |
| R2 | A refusal is journaled only when the outside really granted exactly that entry at that tip and the constitution refuses it. Anything else is turned away and journaled nowhere. |
| R3 | A refusal travels to the holders as a pass. Each holder re-derives it. The gate says REJECT only after the joint record. |
| R4 | A reader keeps every reading, refused ones too. |

## 3. What changed from v0.5

Everything not listed is v0.5 as it was. The full difference is `mlaa5_to_mlaa6.diff`.

| Part | v0.5 | v0.6 |
|---|---|---|
| A record | Always a crossing | A crossing or a refusal, with its reason, in one chain |
| The carried copy | The crossings | The whole story in order. Nothing in it says which entries were refused. The walk works it out. |
| A holder | Kept refused passes in a side list | No side list. Refusals are in the journal, so the holder's own check, its peers and its readers all cover them |
| A pass | An entry | An entry, what the carrier says it is, and the slot it goes in. The holder checks all three. |
| The gate, on a refusal | REJECT, nothing recorded | Carries it to the holders. REJECT after three hold it. The proposal leaves dwelling. |
| The gate, before proposing | Nothing | Takes in what the holders jointly hold |
| The gate, no holder reachable | REJECT | HOLD |
| The reader | Dropped a reading its walk refused | Keeps it, with the reason and the bytes it was handed |
| The role rule (a holder seat must be a holder) | Only in the walk | In the one judgment everyone uses |

## 4. What happened

66 lines in `RESULTS_v0_6_*.txt`, the same on both carriers. The ones that carry the weight:

| Line | What was done | What came back |
|---|---|---|
| B1 | The outside grants a one-axis step | REJECT (terrain). Kept by four as a refusal. Position and tip did not move. Dwelling empty. |
| A | The second seat's two expectations | Both met: the refused proposal leaves a deposit at every holder, and the reader's journal goes 1, 2, 3 |
| C2 | The same with two holders away | HOLD. Nothing handed back. When they return it is recorded, and the next proposal goes through. |
| D2 to D5 | Forged grant, wrong authority, old tip | Turned away. No record at any holder. |
| D8 | A real refusal carried as if it were a crossing | Turned away by all four |
| D10 | A good step carried as if it were a refusal | Turned away by all four |
| E1 | A holder put back to before two refusals, then compared with peers | It gets both refusals back. r2 found the opposite in v0.5. |
| E2 | A holder's refusal record edited, or cut out | Its own check fails. Its peers stop it. A reader reads QUARANTINE. |
| E3 | One refusal offered twice | One record |
| F6, F7 | A copy with refusals left out | Walks alone. A reader with no one to ask: WELL-FORMED. A reader who asks: QUARANTINE. |
| F11, F13 | A forged refusal; a refused entry with ALLOW written on it | INVALID |
| G1 | One reader handed seven things, five of them bad | Seven records kept |
| H1, H2 | The same step refused five times, then a good step | Five records. The good step crosses. A refusal forbids nothing. |
| J1 | The outside grants a change of holders that seats a signer | REJECT, recorded as a refusal. The lineage goes on. |
| L1 | The schedule that broke the first cut | No fork. HOLD until the others return. |

**Schedules** (`crosscheck/SCHEDULES6_*.txt`): 300 of 30 steps, one granted step in four moving one axis.

| | |
|---|---|
| Proposals | 3,793 |
| ACCEPT | 1,775 |
| REJECT that shut the proposal off | 603 |
| REJECT turned away (grant out of date) | 65 |
| HOLD | 1,350 |
| Carried rules S1 to S4 broken | 0 |
| A refusal handed back with fewer than three holding it | 0 |
| A holder whose refusals differ from the gate's at the end | 0 |

## 5. What surprised me

In the order they came.

1. **The gate fell behind and did not know.** Someone other than the gate carried a true refusal to the holders. The gate's next step was accepted and written into its copy without that refusal. A reader then read the gate's own copy as QUARANTINE. I had half seen this coming while I wrote the gate and left it in to look. It did what I feared. Fixed with the gate's own rule.
2. **The fork.** I did not see this coming at all. The fixed cases never found it. One random schedule did. It is now case L1.
3. **Both come from one fact.** A refusal moves nothing, so the grant no longer says where a record belongs. The whole of v0.5's safety on this point was resting on something it never stated.
4. **The two tilts differ on refusals.** Under alpha, a refusal never lies where a crossing lies. Under beta, they share places. Alpha's first coordinate is "axes moved", which is the very thing the terrain rule tests. So under alpha the topography shows the wall and the road apart. Under beta it does not.
5. **A held refusal does not strand the next grant.** After a held crossing is recorded, the next grant is out of date and is turned away. After a held refusal is recorded, the next proposal goes straight through, because the tip never moved.
6. **One window serves any number of refusals.** The frozen v0.2 gate leaves a window open after REJECT, and a refusal does not move the tip the window is tied to.
7. **How much is left waiting.** At the end of the schedules, 1,161 of 3,793 proposals were still in dwelling. Every one had been told HOLD or had been turned away for an out-of-date grant. None was in the story. My test never comes back for them. Nothing in MLAA ends them either.
8. **A reserved refusal can be lost** with the one holder that held it, as a reserved crossing can. Its proposal then waits in dwelling.

## 6. Found in v0.5 while building

| What | Shown by |
|---|---|
| v0.5 accepts a granted change of holders that seats a signer, records it at all four, and then its own walk refuses the lineage. Every reader reads INVALID while the gate goes on accepting. | Run against frozen v0.5 tonight. In v0.6 it is a recorded refusal (J1). |
| In v0.5 a proposal that was held and later recorded never leaves dwelling. | Measured on frozen v0.5. Fixed under R1 (K1). |
| v0.5's schedule runner counts "reservations lost". That count could never be anything but 0. | Reading its code. Replaced in the v0.6 runner. |

## 7. The v0.5 battery, run against v0.6

`crosscheck/V0_5_BATTERY_ON_V0_6_*.txt`. The forty rows sealed for v0.5, with v0.6 standing where v0.5 stood. Same on both carriers.

| | |
|---|---|
| Rows that come out as v0.5 sealed them | 38 of 40 |
| T4 | Differs. This is the row the rulings were aimed at: a pass wrongly carried as a crossing now leaves no dust. |
| G2 | Differs, for a side reason. Every stopping part of it still holds. It fails only on a clause that counted a dust row. |
| The six v0.5 mutants | All still caught |
| The eight v0.5 extras | All still as built |

## 8. One rule out at a time

`crosscheck/ONE_RULE_AT_A_TIME_*.txt`. Each new rule removed in turn, to see what notices.

| Rule removed | Battery lines that change | Schedules (60) |
|---|---|---|
| A refusal needs a real grant | 22 | none |
| A holder re-derives what a pass is | 10 | none |
| A pass names its slot | L1 only | the fork returns |
| A recorded refusal shuts the proposal off | 19 | 115 proposals left that are in the story |
| The gate takes in the holders' record first | 6 | none |

The slot rule is watched by one fixed case and by the random schedules. That is thin.

## 9. Costs

- **The story grows with every refusal.** Every holder and every carried copy keeps them all, for good.
- **The outside can fill the story.** It can grant refused steps without limit, and each one is kept.
- **Only granted refusals are remembered.** Something the outside never granted leaves no record anywhere but an uncommitted local note.
- **A cleaned story cannot be told from the true one without asking.** A copy with its refusals left out walks.
- **A refusal waits for three holders** like anything else. With two reachable, a proposal that will be refused sits at HOLD and blocks the next.
- **Uncommitted notes grow without bound** at a holder that is sent bad passes.

## 10. Holes, marked

| Hole | State |
|---|---|
| What ends a proposal told to wait | No piece found. It stays in dwelling. |
| An outside "no" | Has no form. Silence only. |
| Refusal reasons not exercised | frozen, role-overlap, carrier-unknown, revoke-target, freeze-state. Only terrain, seat-not-a-holder and governance-moved were run. |
| Two gates on one lineage | Not built, as in v0.5 (the gate's sessions and fences). The slot rule narrows it. It does not close it. |
| A refused succession or emergency act | Turned away, not recorded. My choice. |
| Everything v0.5 left open | Still open: deliveries, succession on silence, the decision after QUARANTINE, who pins holders, record against effect, the topography bending the next pass, the blind wire spec. |

## 11. Choices of mine to confirm or replace

1. Age counts crossings, not refusals.
2. Only the authority's grant makes a DENY.
3. A proposal told to wait, or turned away, stays in dwelling.
4. A turned-away thing may leave an uncommitted note.
5. Carried from v0.5 and still unanswered: is the Keeper the one that passes or the one that holds; do the two encodings stand.

## 12. What this is not

- **Not predicted.** No expectations were written first, at your word. So a line here cannot be scored as right or wrong. It can only be re-run.
- **Not validated.** One builder's code, run by the builder.
- **A model.** In-memory holders in one process. No network, no disk failure, no real devices.
- **The four rulings are mine.** If one is wrong, what stands on it goes with it.

## 13. For the seats

| File | Who |
|---|---|
| `mlaa_v0_6_onefile.py` | Any seat. Attach as it is. It carries the v0.6 module, its battery, the frozen v0.2 and v0.5 sources, and the cross-check runners. |
| This report and the rulings note | Your call. Not for the blind seat. |

Each seat is asked for one thing: **a lineage, a schedule or a reader that v0.6 wrongly accepts, wrongly refuses, or forks on**, with the command that shows it. The slot rule is the place I would look first.

```
python3 mlaa_v0_6_onefile.py > out.txt 2> err.txt     battery, the v0.5 battery against v0.6, 300 schedules
python3 mlaa_v0_6_onefile.py --rules                  one rule out at a time (slow)
python3 mlaa_v0_6_onefile.py --unpack DIR
```

The sha256 of each part's output on my run is in `ONEFILE_SHAS.txt`.
