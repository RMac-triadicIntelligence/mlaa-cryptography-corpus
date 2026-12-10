# MLAA v0.5 — Build Report: the Keeper that does not sign

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: BUILT AND RUN BY THE BUILDER ONLY. NOT VALIDATED.** No other seat has run it. v0.2, v0.3 and v0.4 are untouched; v0.2 is imported as it stands.

Your words this evening: *"You're not designing. You're solving a puzzle that I've built."* And the ruling this build stands on: *"Gate witnesses don't sign, so a reader has to ask them, and nothing they say can be carried to a third party."*

---

## 1. The short version

1. **This is an assembly.** Every part names the piece of your workbench it came from (section 3). Where I found no piece, the hole is marked and left (section 9). What I had to read into the pieces is listed for you to confirm or replace (section 10).
2. **Keepers do not sign.** No holder has a key. Nothing a witness says is anywhere in the carried lineage. A reader asks, over a channel that proves something to that reader and to no one else.
3. **The tilt is fixed from outside, once, in the genesis.** Every trail is laid at its four coordinates. Four holders and a reader, each working alone, put every trail in the same place.
4. **40 predictions were sealed before any code. 40 came out as predicted.** That says the code does what I assembled. Read section 11.
5. **300 random schedules** of holders going away and being put back: an entry was never handed back with fewer than three holders holding it, no holder ever quarantined, and every schedule ended with all four holding exactly the gate's copy.
6. **The offline forgery that no version since v0.2 could stop has no category now.** Nothing offline counts. Asked, every forgery read QUARANTINE.
7. **The split view has no witness key left to steal.** With the authority's key and a partition, two entries for one slot were each reserved at half the holders. Neither was ever handed back.
8. **Not stopped:** a reader whose channels come from the wrong hand; a quorum of holders put back together; three holders in one hand. The last two are declared limits, as in your gate.
9. **The honest limit of this build:** the topography is laid and kept, and nothing yet reads it to decide anything. Section 6.

---

## 2. What was built

| File | What it is |
|---|---|
| `PREREG_v0_5.json` | 40 predictions. SHA-256 `aabac280…746c3334`, sealed 01:14:12Z (7:14 pm Central), before any v0.5 code. |
| `mlaa5.py` | The whole of v0.5: holders, the one-use pass, trails, the tilt, the gate, the reader. 695 lines. |
| `mlaa5_battery.py` | The battery. 617 lines. |
| `RESULTS_v0_5_ed448.txt`, `RESULTS_v0_5_ml-dsa-65.txt` | Raw output. Identical apart from the carrier's name. |
| `crosscheck/schedules.py` and its two outputs | 300 random schedules against the gate rules. |
| `mlaa_v0_5_onefile.py` | Everything in one runnable file. Attach as-is. |
| `pieces_received/` | The brief and the consent gate files you sent tonight, as received. |

### The parts, in build-words

- **Holder.** A place where trails lie. It checks every pass for itself against the outside grant, keeps the full record in a hash-chained journal, answers when asked, and signs nothing.
- **Pass.** One outside grant carried once through the holders. Available, then reserved, then spent. This is what I built the Keeper as (section 10, item 1).
- **Trail.** The record of one pass at one holder: which slot, which entry, the four coordinates, the tilt it was laid under, and the hash of the trail before it.
- **Tilt.** Which of two SDKP encodings this lineage uses. It sits in the genesis under the outside authority's signature.
- **Topography.** All the dust at a holder, by coordinates: trails, and refused passes too.
- **Gate.** Hands an entry back only after three holders hold the same trail. While a slot is reserved, new proposals wait.
- **Reader.** Walks a copy alone, works out where every trail must lie, then asks. Keeps every reading as a record of its own.

### What a reader can say

| Verdict | Meaning |
|---|---|
| WELL-FORMED | The outside grants are in order. No holder could be asked. Never more than this, offline. |
| WITNESSED | Three seated holders hold exactly this, now. |
| BEHIND | Three hold this and more. |
| HOLD | Holders answered, and not enough of them hold it. |
| QUARANTINE | A holder holds another trail where this story's trail should be, or where this reader once found one. Stop; it needs a decision from outside. |
| INVALID | The walk refuses it. |

---

## 3. Where each part came from

| Part of v0.5 | Your piece |
|---|---|
| No holder signs; hashes identify bytes and approve nothing | Consent Gate v0.1.5, "No self-issued authority" |
| Each holder checks the outside grant for itself | Consent Gate I1; the v0.2 constitution, unmodified |
| One-sided record is pending; three hold it before anything is handed back | Consent Gate "Meaning of commit", I3; Reykjavik v0.7 §3.2 for four and three |
| Available, reserved, spent; the same grant offered again lays nothing new | Consent Gate I4 |
| New proposals wait while a slot is reserved | Consent Gate, case T04 |
| A reservation whose only copies are lost may be carried again, once | Consent Gate "Loss of the only pending copy" |
| Holders compare directly, never through the gate | Consent Gate "Independent channels", I5 |
| Exact-prefix catch-up; "a length difference alone is not proof of ancestry" | Consent Gate "Compare before copying" |
| Another trail at the same slot: QUARANTINE | Consent Gate "Compare before copying" |
| Copying later is not proof of earlier | Consent Gate "Historical repair is not retrospective proof" |
| No device adds or authorizes its own replacement | Consent Gate "Rejoin refusal" |
| The reader's channel: pinned, fresh, and not a signature | Consent Gate "Independent channels" |
| The limits, declared and kept out of the pass count | Consent Gate L01, L02 |
| The tilt chosen from outside and bound before experience | Topographic memory v0.4 |
| Dust accumulates at coordinates and none is removed | Topographic memory v0.4; terrain line v1.4 |
| An event is recorded after it happens as four coordinates | GRACE chip record; origami SDKP code |
| Age is how much has been laid, not a clock | GRACE chip record |
| A refused pass leaves dust | Your 22 November ruling; the brief, "preserve errors as well" |
| A record of past authority is not current authority | "The Story Stays the Same" |
| A reading is a new event, tied to the unchanged story, with where the reader stood | "The Story Stays the Same" |
| The Humble Seed exact-successor witness inside every holder | Humble Seed v0.7.1, unmodified, as in v0.2 |

---

## 4. Results against the sealed predictions

Run with the outside authority on Ed448 and on ML-DSA-65. Identical. Repeat runs are byte-identical.

### Controls

| | Result |
|---|---|
| A lineage kept by four holders that never sign; a reader asks all four | WITNESSED |
| The carried copy | Nothing from a witness in it. The frozen v0.2 walk refuses it; the v0.5 walk says WELL-FORMED and no more |
| Every single-value tamper of the carried lineage | 64 of 64 INVALID |
| Every single-value tamper of one holder's journal | 78 of 78 fail its own link check |
| Six mutants of the v0.5 rules | 6 of 6 caught |

### The gate's rules, on a lineage

| Test | Predicted | Got |
|---|---|---|
| A healthy pass | HOLDS | **HOLDS**: one trail at all four, handed back once |
| Only two holders reachable | STOPS | **STOPS**: reserved at two, HOLD, nothing handed back; a different entry for that slot is refused by both |
| The other two return | RECOVERED | **RECOVERED**: they take the trail from their peers; the gate's copy catches up; nothing is handed back; the same grant offered again lays nothing |
| A second entry for a slot already jointly recorded, validly granted | REFUSED | **REFUSED** by all four |
| Holders changed with no outside grant | REFUSED | **REFUSED** |
| The gate claims holders acknowledged | REFUSED | **REFUSED**: counted by looking |

### The reader

| Test | Predicted | Got |
|---|---|---|
| Can reach no holder | WELL-FORMED | WELL-FORMED |
| Can reach the holders | HOLDS | **WITNESSED** |
| An old copy | DETECTED | **BEHIND** |
| A copy one entry longer than the holders hold | STOPS | **HOLD** |
| A fork made with the stolen authority key | DETECTED | **QUARANTINE** |
| An impersonator answers without the channel secret | REFUSED | **REFUSED** |
| An old answer replayed | REFUSED | **REFUSED** |
| Nothing is carried | HOLDS | **HOLDS**: the transcript does not check for a second reader, and the first reader can make one itself |
| A reading is an event | HOLDS | **HOLDS** |
| Two readers in different places, one unchanged story | HOLDS | **HOLDS**: WITNESSED and HOLD |

### The forged migration, and holders that lose or change their history

| Test | Predicted | Got |
|---|---|---|
| Forged migration, reader asks the genesis holders | DETECTED | **QUARANTINE**, with and without the forger's own holders |
| The same, reader can ask no one | WELL-FORMED | WELL-FORMED |
| Forged witness statements; the heir taking up on silence | REFUSED | **REFUSED** |
| One holder put back to an older state | RECOVERED | **RECOVERED** from its peers |
| One holder with another history | DETECTED | **QUARANTINE** |
| **Declared limit:** all four put back together | NOT STOPPED | NOT STOPPED: a spent slot is used again |
| That limit, for a reader who had read before | DETECTED | **QUARANTINE** |
| **Declared limit:** three holders in one hand | NOT STOPPED | NOT STOPPED for a reader who reaches only those three; QUARANTINE with the fourth |

### The tilt, the trails, the topography

| Test | Predicted | Got |
|---|---|---|
| The tilt is under the outside authority's signature | HOLDS | **HOLDS**: writing in the other tilt breaks the signature |
| Four holders and a reader lay every trail at the same coordinates | HOLDS | **HOLDS**, eight passes |
| The same events under the other tilt | HOLDS | **HOLDS**: a different topography |
| Nothing is removed; a refused pass leaves dust | HOLDS | **HOLDS** |
| A record is never permission | REFUSED | **REFUSED**, three ways |
| Age without a clock | HOLDS | **HOLDS**: no time source is read |

---

## 5. Found while building (outside the sealed list)

1. **I left out one of your gate's rules, and it mattered.** My first cut let the gate propose again for a slot that was reserved at holders it could not reach. An honest gate could then split the holders into two reserved halves and stop the lineage. Your gate says new proposals wait. I added it, and the 300 schedules are the test.
2. **An emergency entry carries no outside grant.** Revoke and freeze are unsigned in v0.2; only the witnesses' receipts stood behind them. With nothing carried, a copy with a forged revoke reads WELL-FORMED offline. It counts for nothing: asked, the holders hold another history (X2).
3. **Shorter is not rewritten.** My first reader treated a holder that held less than before as a second version. Your gate repairs one holder put back and quarantines only on another trail in the same place. The reader now does the same.
4. **Who gives a reader its channels is the root.** A reader whose channels came from the forger read the forgery WITNESSED. So did a reader with true channels who could not reach the genesis holders that day and was answered by the forger's (X1). No piece yet.
5. **One holder with another history stops everything.** All four quarantine, and a reader who cannot even reach that holder still reads QUARANTINE (X3). That is your gate's rule and its cost. What the outside decision is has no piece yet.
6. **The declared limit needs only a quorum.** Three put back together while the fourth is away: the slot is used again. When the fourth returns, all four quarantine (X4).
7. **The record lives where the trails were laid.** A gate holding only the genesis rebuilt the whole lineage from the holders, byte for byte (X6).
8. **A change of holders, granted from outside, works live.** The new holder takes the record from its peers, re-deriving every entry (X5).

---

## 6. What the terrain does here, and what it does not

**It does:** fix where every trail lies. The coordinates are inside each trail, so holders under different tilts cannot agree on a single head. Anyone holding the same tilt can retrace where a trail must be, then go and ask there.

**It does not:** decide anything. No rule in v0.5 reads the topography. That is deliberate. The brief says a record of past authority is not current authority, so the dust may not grant permission.

**The piece that would read it** is the one where what lies near the present coordinates tilts the basin, and a crossing follows. That is grace, by your ruling of today. No MLAA version has built grace, and topographic memory's own run had zero crossings in 32 histories. So in v0.5 the light passes and leaves its trail, and the trails add up, and the kaleidoscope does not yet bend the next light.

---

## 7. What the ruling costs, stated once

- No one can audit from a copy. WELL-FORMED is the most a copy can earn.
- A holder could later deny what it held.
- A reader a thousand years on needs living holders and a channel to them.
- Any two holders away: HOLD. One holder with another history: everything stops.

---

## 8. Not stopped

| | |
|---|---|
| A reader given its channels by the wrong hand | Reads a forgery WITNESSED. Root of trust; open. |
| A quorum of holders put back together | Declared limit. A reader who read before catches it; a first-time reader does not. |
| Three holders in one hand, with the authority's key | Declared limit. |
| The authority's key itself, stolen | It is the authority. As in every version. |

---

## 9. Holes, marked

| Hole | Why |
|---|---|
| **Deliveries between lineages** | Fails closed. The frozen v0.2 walk reads a donor only with carried receipts. Your transfer ruling is still not built. |
| **Succession when the authority is silent** | Fails closed. A holder's statement of silence cannot be carried. An orphan stays an orphan. |
| **The outside decision after QUARANTINE** | No piece found. A stopped lineage stays stopped. |
| **Who pins the holders and gives readers their channels** | Open. Here: given from outside, by no one named. |
| **What a reader may conclude from holders a carried change of seats names** | No piece found. |
| **The gate's sessions, fences, crash durability and boot order** | Not ported. A gate that restarts and forgets a reserved slot can split the holders. |
| **Record against effect** | The gate lets a use be spent with no effect. For a lineage I treated the joint record as the thing itself. |
| **The topography bending the next pass; grace; the crossing** | Section 6. |
| **The reader's own coordinates** | The brief places the reader in SDKP. Here a reading records whom it could ask, not where it stands. |
| **The hash function's own succession** | Carried by every version. |
| **A blind wire spec and a second verifier** | Not built. |

---

## 10. My readings, for you to confirm or replace

1. **Which thing is the Keeper.** You said the light is the Keeper, it travels and leaves trails, and it stays one-use. You also ruled that witnesses don't sign and a reader asks them. I built the Keeper as the one pass, and called the places that keep the trails *holders*; the holders are what a reader asks. If the Keeper is the holder, only the names change.
2. **The two encodings.** The brief puts the operational definitions on the builder. Mine are patterned on topographic memory's two. Alpha: axes moved; whether one axis carries more than half; size of the step; which gate. Beta: largest single move; whether the moves agree in direction; direction of the step; which axis moved most. They carry no weight in what is accepted.
3. **Four and three.** Your gate needs both of two. Reykjavik takes three of four, and MLAA v0.2 already runs on that. I kept four and three.
4. **The whole lineage stops on one fork.** That is how I read "a differing prefix enters QUARANTINE" for four holders. I did not let a majority decide which history is real.
5. **The reader's own earlier readings count as its evidence.** That is what catches the rollback limit for a reader who had read before.
6. **The words** WITNESSED and holder are mine.

---

## 11. Bounds

- **40 of 40 means the code does what I assembled.** I sealed the predictions after reading your pieces and before writing code. v0.4 also went 40 of 40, and its largest joint was one I had made up.
- The assembly can be wrong where I misread a piece. Section 10 is where to look first.
- The consent gate is a design and a test plan; nothing in it had been run. This is the first time its rules have executed, on a different subject, with a handful of its 54 cases.
- The brief is marked proposed, not validated. Topographic memory's own result was negative.
- Four holders, one process, one machine. The channel is a shared secret in memory.
- One author wrote the predictions, the module, the tests and the schedules.

---

## 12. For the seats

Attach as-is: this report and `mlaa_v0_5_onefile.py`.

```
python3 mlaa_v0_5_onefile.py > out.txt 2> err.txt
```

The builder's run prints `battery output sha256: c3a128d3fff8dff411c1ac6018aa80b4e36a4d72b08a99003f1c951335ef5760` to `err.txt` on a machine with ML-DSA-65.

**Each seat is asked to return one lineage, one schedule, or one reader that this build wrongly accepts or wrongly refuses**, with the command that shows it.

Where I would aim first:

1. **The pieces.** Did I misread the gate, the brief or topographic memory anywhere in section 3?
2. **A schedule that splits honest holders.** Mine found none in 300. The gate's own fences are not ported.
3. **The reader.** Is there a way to read WITNESSED without three true holders, other than the two in section 8?
4. **The emergency path.** An entry with no outside grant, in a world where nothing a witness says is carried.
5. **Section 6.** What should read the topography, and from which piece?
