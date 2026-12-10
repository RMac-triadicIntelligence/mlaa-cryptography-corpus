# MLAA v0.4 — Build Report: the one-use Keeper

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: BUILT AND RUN BY THE BUILDER ONLY. NOT VALIDATED.** No other seat has run it. v0.2 and v0.3 are untouched; v0.2 is imported as it stands.

Your direction: *"Make the keeper follow the same external authorization theorem. And maybe keeper is a one time use and expires."* Then: *"go ahead and build."*

---

## 1. The short version

1. **A Keeper now witnesses one thing and is spent.** A seat on a lineage names a *line* of Keepers. The line lasts. Each Keeper on it is used once.
2. **The Keepers no longer choose who comes next.** The outside of the line fixes the next Keepers by hash, in a counted batch, before any of them is seen.
3. **When the count is spent and the outside is silent, the lineage stops and says why.** When the outside grants a new batch, it goes on. What was already written is never touched.
4. **All five holes of v0.3 are closed or turned into proof.** Section 4.
5. **40 predictions were sealed before any code. 40 came out as predicted.** Read section 11 before trusting that number. v0.3 went 36 of 37 and then had five holes.
6. **One hole was found while building that no seat had flagged**, in v0.3 as well as here. It is closed in this build. Section 5.
7. **Not fixed:** a first-time reader offline, three lines in one hand, and the keeping of keys. Section 7.
8. **The build ironed out some wrinkles and raised three new ones.** Section 6. The sharpest: the outside of a line still fixes *its own* next key. Self-vouching did not end. It moved up one level.
9. **v0.2's walk was not changed by one byte.** The line went in as one more carrier in v0.2's own table.

---

## 2. What was built

| File | What it is |
|---|---|
| `PREREG_v0_4.json` | 40 predictions. SHA-256 `832ea208…b39d7f`, sealed 23:09:52Z, before any v0.4 code. |
| `mlaa4_keeper.py` | The line's rules, the reader's view, the line as a carrier of the v0.2 walk. 449 lines. Verifier only. |
| `mlaa4_live.py` | Living lines, the outside that fixes their Keepers, scouts, the audit that asks. 336 lines. |
| `mlaa4_battery.py` | The battery. 775 lines. |
| `RESULTS_v0_4_ed448.txt`, `RESULTS_v0_4_ml-dsa-65.txt` | Raw output. Identical apart from the carrier's name. |
| `crosscheck/fuzz_lines.py` and its two outputs | A keyless forger rearranging lines and pointers. |
| `crosscheck/v0_3_role_overlap.py` and its two outputs | The hole of section 5, item 1, shown in the frozen v0.3 code. |
| `mlaa_v0_4_onefile.py` | Everything in one runnable file. Attach as-is. |

### A line of Keepers

Three kinds of event, in one chain:

- **found.** Signed by the line's outside. Fixes the first batch of Keepers by hash, and the hash of the outside's own next key. The line's id is the hash of this event.
- **grant.** Signed by the outside key that was fixed by hash earlier. Fixes the next batch. Keepers of the old batch that were never used are retired.
- **witness.** One Keeper's one testimony: its key, now shown, and the digest of the one message it witnessed. It must be the *next* unused Keeper the batch fixed.

### What a receipt is now

In v0.2 and v0.3 a receipt was a signature. In v0.4 it is a **pointer**: line L, position s. It holds when the reader's copy of L holds together through s, L is in force, and the event at s is a testimony about exactly this message.

There is no seal. A testimony is a position on a line, and nothing later on that line can cancel it.

---

## 3. Your theorem, applied to the Keeper

What a v0.3 Keeper decided about itself, and who decides it now:

| The question | v0.3 | v0.4 |
|---|---|---|
| Which key comes next | The Keeper, by its own earlier hash | The outside, by hash, in a counted batch |
| Which of its old testimony still counts | The Keeper, through its seal | No one. A testimony is a fixed position |
| How many times a key signs | As many as it liked | Once |
| Whether a new Keeper may stand | Any three fellows who were asked | Three fellows who looked, each with its operator's decision |
| Whether a Keeper may also authorize | Refused in the lineage read, not in its donors | Refused in both |

**Where it stops short.** The outside of a line fixes the hash of its own next key. That is the outside vouching for its own succession, which is what the v0.3 Keeper did. Reykjavik v0.5 §3.2 asks for more: root rotation needs independent authority and a witnessed transition, and a registry cannot approve its own root replacement. Not built. The chain of "who is outside whom" ends, in this build, at two things that are still open by your word: the reader's own list of first lines, and whoever the outside is.

---

## 4. Results against the sealed predictions

Run on Ed448 and ML-DSA-65. Identical. Repeat runs are byte-identical.

### Controls and rules: all as predicted

| | Result |
|---|---|
| A lineage kept by four lines walks | holds |
| Each line is granted a second batch on a new carrier | lineage byte-identical, walks, grows on, Keepers now on the new carrier |
| Every single-value tamper of the lineage | 86 of 86 refused |
| Every single-value tamper of a line | 270 of 270 stop it short or take it out of force |
| Nine rule refusals (N1 to N9) | 9 of 9 |
| Six mutants of the line rules | 6 of 6 caught |

### The five holes of v0.3

| v0.3 hole | v0.4 | Tests |
|---|---|---|
| **U1** a Keeper un-witnesses the past by sealing nothing | No seal exists. A reader who holds the line is unaffected, and refuses the altered copy as a conflict. | H1a HOLDS |
| **P1** an unwitnessed crossing cancels old receipts | No event can cancel an earlier one. | H1a HOLDS |
| **U2** a Keeper crosses twice and fellows witness both | A Keeper has no next key to choose. Two events at one position under one one-use key are **proof anyone can hold**. Shown for two testimonies and for two grants. | H1b DETECTED |
| **U3** anyone who asks becomes a Keeper | Fellows look at the founding, and each needs its operator's decision. | H4a REFUSED, H4b HOLDS |
| **P2** the role check skipped donors | Applied to every lineage a delivery comes from, and theirs. The living lines also refuse it at the gate. | H5 REFUSED |

What is left of U1, stated plainly: a reader handed **only** the altered copy still refuses a genuine thin tip (H1c, NOT STOPPED, as predicted). The way back is the late witness: the fourth seat follows what it missed, testifies, and that reader accepts, with every hash in the lineage unchanged (H1d, RECOVERED).

### The count

| Test | Predicted | Got |
|---|---|---|
| Batch of three spent, outside silent: next entry | STOPS | **STOPS** (`no-keeper-left`), supply 0 on all four, earlier entries still walk |
| The outside grants again | HOLDS | **HOLDS**, lineage resumes |
| A line dies; thief holds every key it ever showed | REFUSED | **REFUSED**, both with a used key and with a key of its own |
| An *unused* Keeper is stolen from a line's store | NOT STOPPED | NOT STOPPED: one forged testimony |
| The genuine line then uses that position | DETECTED | **DETECTED**: two testimonies under one key |

### Today's attacks

| Test | Predicted | Got |
|---|---|---|
| **Forged migration**, reader holds current lines, three layouts | REFUSED | **REFUSED** |
| The forger seats lines of its own | REFUSED | **REFUSED** |
| The same forgeries, reader holds only founding-day copies | WELL-FORMED | WELL-FORMED |
| Those, when the lines the genesis names are asked | DETECTED | **DETECTED** (INVALID each time) |
| **Split view**: two lines' unused Keepers and the authority key stolen | WELL-FORMED | WELL-FORMED, each for a reader holding the matching copies |
| A scout round, and the two copies side by side | DETECTED | **DETECTED**, both ways |
| The forger's history, reader holds the genuine lines | REFUSED | **REFUSED** |
| **Thin tip**, lines then move to new batches | HOLDS | **HOLDS**, nothing re-signed |
| **Three lines in one hand** | NOT STOPPED | NOT STOPPED; the fourth can only dispute |
| **Orphan**: authority revoked, no heir; its lines are granted new batches | HOLDS | **HOLDS**, lineage unchanged |
| Asking: genuine / old snapshot / no one reachable | VALID / BEHIND / WELL-FORMED | as predicted |
| A blind wire spec | NOT BUILT | NOT BUILT |

---

## 5. Found while building (outside the sealed list)

Sixteen extra checks, all behaving as built. The ones that matter:

1. **A hole no seat had flagged, in v0.3 too.** v0.2 ruled that no key holds two seats. Once a seat names a Keeper instead of a key, that rule cannot see the Keeper's keys. A lineage whose authority key was also fixed as one of its own Keepers walked. Checked against the frozen v0.3 code as well: there, one key authorized an entry and witnessed it as a Keeper, and the walk accepted it (`crosscheck/v0_3_role_overlap.py`). **Closed:** the walk now reads the lines a lineage seats and refuses the overlap, for the authority, the heirs and the organism (X7, X8; mutant caught, X11).
2. **No Keeper may be its own line's outside.** A founding that fixes one of its Keepers as the line's next authority does not hold (X6; mutant caught).
3. **What "expires" can mean.** There is no clock here; you ruled time a building block, not the foundation. So a Keeper can end two ways only: it is spent, or the outside retires it. I built the second as: a new grant retires the unused Keepers of the batch before it (X5). **Proposal.** It is also how a line leaves a dying carrier.
4. **The outside's key is the crown.** If the outside's *next* key is stolen before use, the thief grants itself Keepers without limit, for any reader who has not yet seen that position (X16). NOT STOPPED. Keeping, again.
5. **Keepers are a shared, counted supply.** One lineage took four steps on lines with a batch of four. A second lineage kept by the same lines then asked for one step and was refused (X13). See section 6.
6. **A line has two writers.** A testimony and a grant can both be "the next event". Each copy holds together and no key was used twice: two versions of a line with no one to blame (X12).
7. **A founding is as thin as its three fellows.** Alter one fellow's line for a reader and the new line is not in force for that reader. A fourth fellow standing beside it later brings it back (X15).
8. **Keyless forger, 4,000 rearrangements of genuine lines** (cut, swap, repeat, splice, re-chain): none held together further than it still agreed with the genuine line. **600 receipts pointed at a random position** on the same line: the 565 whose pointer changed were all refused.

---

## 6. Wrinkles: what the build ironed out, and what it raised

You said the build would iron some out. It did.

**Ironed out**

- **One-use against a seat that lasts.** The Keeper is one-use; the line is what a seat names. The lineage did not change by one byte through any grant.
- **"Expires" without a clock.** Spent, or retired by the outside. Nothing else was available.
- **What the count is.** It is three things at once: how many steps a lineage can take while the outside is silent; the most a thief of a line's store can forge before the next grant; and a supply shared by every lineage the line keeps.
- **How much a fellow can look at.** Very little: that a founding holds together. The deciding is all in the operator. Who may become a Keeper is not a question the arithmetic answers.

**Raised**

- **The outside's own succession.** Section 3. If it must be witnessed by fellows, they witness by spending Keepers, and fellows that are out of Keepers cannot witness the grant that would refill another. I have not built it. On paper it can lock up.
- **Who feeds whom.** Your open question was what a Keeper eats. In this build a grant is a feeding, and the Keepers a line is fed are eaten by whichever lineage steps first.
- **A reader who meets the thief first** keeps the thief's version of a line and refuses the genuine one as a conflict. It holds proof that something is wrong and has no rule for what to do about it short of asking.

---

## 7. What it does not do

- **A first-time reader, offline, after a carrier has died.** It holds only the founding and is handed line copies by whoever presents the lineage. Every Keeper key that was ever shown on the dead carrier can be used to rewrite a line from the founding on. That reader walks the forgery (T1b). Asking the lines the genesis names caught it every time. This is the ordinary reader, not a rare one.
- **Three lines in one hand, with the authority key.** One reader holding all four genuine lines walks both histories. Each of the two lines spent two Keepers on two different steps at one slot, and its own line shows both, but only to someone who holds both histories (X3).
- **Keeping.** A stolen Keeper store costs at most the count. A stolen outside key has no limit.
- **The hash function** carries still more weight, and still has no succession.
- **Not touched by this build:** a delivery taken in twice; the organism leaving no mark; an authority unable to reduce itself; how far revocation reaches; a donor's export under retirement; what needs a signature or a witness at all. Your two rulings of today (grace; a transfer is a delivery, not a crossing) are saved and not yet written into any Assembly document.

---

## 8. Holes, marked

| Hole | Why |
|---|---|
| **Who the outside of a line is** | Open by your word. Here: a separate holder of its own keys. |
| **The outside's own succession, witnessed** | Not built. Section 3. |
| **Who keeps the first lines** | Open. Here: the reader's own list. |
| **Taking a line out of force; a line ending** | Not built. A line in force stays in force. |
| **What a reader does with proof of two versions** | No rule. First seen stays. |
| **Scouts** | Two jobs here, both proposals: carry what each line holds of a lineage; carry copies of the lines between readers. |
| **Each line holding its own copies of its fellows' lines** | Simulated. Four lines in one process read one shared view. |
| **A line's length** | One event per testimony, across every lineage it keeps. A reader needs the line whole up to the position cited. |
| **Batch size** | Open. 8 in most tests; 3, 4, 5 and 12 where a test needed it. Not a recommendation. |
| **A blind wire spec and a second verifier** | Not built. |

---

## 9. Builder's choices: proposals, not rulings

1. A seat names a line: carrier `keeper-line`, `pub` is the line's id.
2. A receipt is a pointer, not a signature.
3. One chain per line, written by both the outside and the Keepers.
4. A grant retires the unused Keepers before it.
5. Each outside key signs once; the next is fixed by hash.
6. Three fellows beside a founding, and every fellow listed must hold.
7. A grant needs no fellows.
8. A reader takes only what continues the copy it holds.
9. The late witness. Receipts were never inside the lineage's hashes (true since v0.2), so one can be added later. The v0.2 walk refuses an entry if any listed receipt fails, so the entry is shown again with the late receipt in place of the one that reader cannot check.
10. The role rule read through the lines (section 5, item 1).
11. Living lines refuse to witness a delivery from a donor that breaks the role rule.

---

## 10. Where the parts come from — a correction

After v0.3 I credited the hashed-next-key idea to KERI. You told me the parts were on your workbench. They are. For the record:

| Part | Your workbench |
|---|---|
| Fix by hash before it is shown | **The seal** (`triadic-in-action/METHOD.md`); **commit-reveal** (GRACE chip family workbench record v0.3) |
| A counted batch from outside; stop when it is spent | **Reykjavik v0.7 §3.4**, standing grants for long silence: a consumption budget that descendants cannot enlarge, and when it is exhausted "new protected operations wait" |
| Use once, then spent | **Reykjavik v0.6 §2.8**: reserve a nonce, commit once, mark it spent, never apply twice |
| Expiry never reaches back; a stolen key does not rewrite history | **Reykjavik v0.7 §1.6 and §2.4** |
| An effect stands at its own position, never retroactively | **Reykjavik v0.6 §2.7** |
| No one approves its own root | **Reykjavik v0.5 §3.2** (the rule this build does not yet meet) |
| The witness comes later | **Terrain v1.8**; and Commons v2, where a find is pending until a different member confirms it |
| Nothing may vouch for itself | **External Authorization theorem** (draft, 28 May 2026; unaudited) |

Outside neighbours, to cite and not to credit: KERI's pre-rotation (Samuel M. Smith), and stateful hash-based signatures (Merkle 1979; XMSS, RFC 8391; LMS, RFC 8554), which also fix a counted number of one-time keys by hash and are finished when the count is spent.

---

## 11. Bounds

- **40 of 40 means the code does what I designed.** I sealed the predictions after settling the design and before writing code. It does not mean the design is right.
- One author wrote the predictions, the rules, the tests and the fuzz. A shared blind spot survives all four.
- Four lines, one process, one machine. Not four hands.
- No carrier was broken. The forger is handed the keys the model says it would have.
- About 450 lines of new rule. Small, and unreviewed.

---

## 12. For the seats

Attach as-is: this report and `mlaa_v0_4_onefile.py`.

```
python3 mlaa_v0_4_onefile.py > out.txt 2> err.txt
```

The builder's run prints `battery output sha256: a0aa0ca830feb1fd021c72476fdc2921989ab896bd45dabf3be950dba2e0bd2d` to `err.txt` on a machine with ML-DSA-65.

A read-through did not find v0.3's holes; building did. **Each seat is asked to return one lineage or one line of its own making that this build wrongly accepts or wrongly refuses**, with the command that shows it.

Where I would aim first:

1. **The pointer.** Find a receipt that holds and points at a testimony about something else.
2. **In force.** Find a line that comes into force with no first line behind it.
3. **The role rule through the lines.** Is there another way a key ends up on both sides?
4. **The retire rule.** Can a grant be used to take something back?
5. **The outside.** It vouches for its own next key. What does that cost, concretely?
