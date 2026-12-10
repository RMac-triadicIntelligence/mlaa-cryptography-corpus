# MLAA v0.3 — Build Report: the Keeper

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: BUILT AND RUN BY THE BUILDER ONLY. NOT VALIDATED.** No other seat has run it. v0.2 is untouched and imported as it stands.

---

## 1. The short version

1. **The Keeper is built.** A seat on a lineage now names a Keeper. A Keeper has a line of its own: it is founded, and it crosses to a new key it committed to in advance, sealing what it witnessed under the old one.
2. **v0.2's walk was not changed by one byte.** The Keeper went in as one more *carrier* in v0.2's own carrier table. v0.1 said carriers are replaceable substrate. In v0.3 one of them is alive.
3. **37 predictions were sealed before any Keeper code existed. 36 came out as predicted.** That includes the ones I predicted the Keeper would *not* stop.
4. **The forged migration is refused**, in all three layouts where v0.2 accepted it, for a reader who holds the Keepers' current lines.
5. **Four Keepers crossed to a new carrier and the lineage they keep did not change by one byte.** Nothing was re-signed. It still walks, and it goes on growing.
6. **A lone reader with old copies can still be fooled.** That is the limit the picture named, and it is still there. Asking the Keepers the genesis names catches it every time it was tried.
7. **One surprise, and it is in the lineage's favour.** A rule I wrote turned out to be implied by two others.

---

## 2. What was built

| File | What it is |
|---|---|
| `PREREG_v0_3.json` | 37 predictions. SHA-256 `82a2f45b…56f8f0`, sealed 20:56:40Z, before any Keeper code. |
| `mlaa3_keeper.py` | The Keeper's line, the reader's view, and the Keeper as a carrier of the v0.2 walk. 311 lines. |
| `mlaa3_live.py` | Living Keepers (each still runs the Humble Seed v0.7.1 witness, unmodified), a scout round, and the audit that asks them. 228 lines. |
| `mlaa3_battery.py` | Controls, one refusal per rule, today's attacks, the audit, a mutation lane. 493 lines. |
| `RESULTS_v0_3_ed448.txt`, `RESULTS_v0_3_ml-dsa-65.txt` | Raw output on both live carriers. Identical apart from the carrier's name. |
| `mlaa_v0_3_onefile.py` | Everything in one runnable file, for any seat. Attach as-is. |

### A Keeper's line

- **found.** Its first key, and the *hash* of its next key. The Keeper's id is the hash of this event, so its id never depends on a key it will later leave.
- **cross.** It moves to the key it committed to. The event is signed by the key it leaves and the key it arrives at. It commits to the key after that. It **seals** the digest of everything it witnessed under the key it is leaving. Fellow Keepers witness it.

### What a reader asks of a receipt

A receipt from a Keeper cites a point on that Keeper's line. It holds when:

- the Keeper is in force up to that point,
- the signature verifies under the key it had there, and
- either that is the last point the reader holds, **or** the Keeper's next crossing lists this very message in its seal.

The third line is what stops a dead carrier. Whoever later holds a key the Keeper has left can sign anything with it. They cannot put it in the seal, because the seal sits inside an event signed by a key that was only ever published as a hash.

---

## 3. Results against the sealed predictions

Run on Ed448 and ML-DSA-65. Results identical. Repeat runs are byte-identical.

### Controls and rules: all as predicted

| | Result |
|---|---|
| A lineage kept by four Keepers walks | holds |
| Four Keepers cross to a new carrier | lineage byte-identical, walks, grows on |
| Every single-value tamper of the lineage | 86 of 86 refused |
| Every single-value tamper of a Keeper's own line | 114 of 114 stop that line short |
| Nine rule refusals (N1 to N9) | 9 of 9 refused |

### Today's attacks

| Test | Predicted | Got |
|---|---|---|
| **Forged migration**, reader holds current Keeper lines, three layouts | REFUSED | **REFUSED** |
| The forger seats Keepers of its own by a forged witness change | REFUSED | **REFUSED** |
| The same forgeries, reader's copies predate the crossings | WELL-FORMED | WELL-FORMED |
| The forgery when the Keepers never left the dead carrier | WELL-FORMED | WELL-FORMED |
| Those, when the Keepers the genesis names are asked | DETECTED | **DETECTED** (INVALID every time) |
| **Split view**: two histories at one slot | WELL-FORMED | WELL-FORMED |
| One scout round | DETECTED | **DETECTED** |
| After the two robbed Keepers cross and seal | RECOVERED | **RECOVERED** |
| **Thin tip**: three signers, one later leaves a dying carrier | HOLDS | **HOLDS**, nothing re-signed |
| A Keeper that dies without crossing | NOT STOPPED | NOT STOPPED |
| **One Keeper of four** has crossed, three still on the dead carrier | WELL-FORMED | WELL-FORMED; asked: INVALID |
| **Ring** of new Keepers founding each other | REFUSED | **REFUSED** |
| Three settled Keepers in one hand | NOT STOPPED | NOT STOPPED; the honest fourth can only dispute |
| **Stolen Keeper key**: forged receipt while it has not crossed | NOT STOPPED | NOT STOPPED |
| The thief tries to cross the Keeper's line | REFUSED | **REFUSED** |
| After the real Keeper crosses | RECOVERED | **RECOVERED** |
| The thief also holds the hidden next key | NOT STOPPED | NOT STOPPED |
| **Orphan**: authority revoked, no heir; its Keepers cross on their own | HOLDS | **HOLDS**, lineage unchanged |
| A fresh blind round | NOT BUILT | NOT BUILT |

### The audit that asks

| | v0.2 | v0.3 |
|---|---|---|
| Genuine lineage, Keepers asked | VALID | VALID |
| Old snapshot | BEHIND | BEHIND |
| A fork that names the forger's own witnesses | **GENUINE** | **INVALID**: the four Keepers the genesis names all hold another history |
| No one reachable | GENUINE | **WELL-FORMED**, and never more |

### Mutation lane: the one surprise

Seven mutants, each breaking one Keeper rule. Six were caught by the control named for them. The seventh survived.

- **The mutant:** a Keeper may witness its own crossing.
- **Why it survived:** it cannot do so anyway. Under the key it is leaving, its own witness would have to be in the seal of the very event it is witnessing, and the event's hash depends on the seal. Under the key it is arriving at, it is not yet in force. The rule "never itself" is implied by the seal and by being in force.
- **What I did:** left the rule in, stated. The sealed prediction said seven of seven. It was wrong, and it stays on the record as wrong.

---

## 4. What this build answers from today

| Today's finding | v0.3 |
|---|---|
| A holder of dead-carrier keys forges the witness change (Scoring 1) | Refused. The forger cannot seal, cannot cross a Keeper's line, and cannot found Keepers of its own beside Keepers in force. |
| The audit asked only the witnesses the forgery named (Scoring 1) | The audit asks every Keeper the lineage ever seated, starting from the genesis, which is the reader's own anchor. |
| Two dead seats: two histories at one slot (ChatGPT) | Still two well-formed histories at first. A scout round shows it. Once the robbed Keepers cross, the forger's history falls. |
| A genuine tip signed by too few live witnesses is refused forever (ChatGPT) | Gone. A Keeper that leaves a dying carrier seals what it signed, so old receipts keep counting. |
| Moving one seat does not re-seal the past (ChatGPT) | There is no re-sealing. Each Keeper carries its own past across. |
| An orphan cannot move its witnesses (Grok Expert) | Its Keepers move themselves. The orphan stays verifiable. |
| No clock on the wire (ChatGPT) | Still no clock. Order comes from the Keeper's line: what it sealed before it crossed came before. |
| The hashed next key I built at 9am and dropped (my reread) | Back, for every Keeper. |

---

## 5. What it does not do

Stated so the build does not promise more than it holds.

- **A reader with old copies of the Keeper lines is fooled offline.** The cure is to ask. Standing has moved from the lineage to the Keepers; it has not gone away.
- **Three Keepers in one hand, with an authority key,** can still write a history. The fourth can only dispute it.
- **Three Keepers still on a dead carrier** are three seats the forger holds.
- **A Keeper that dies without crossing** leaves its last key in force forever.
- **A thief who also holds a Keeper's hidden next key** becomes that Keeper. Custody is still outside any walk.
- **The hash function** now carries more weight than before, and still has no succession.
- **Not touched by this build:** a delivery taken in twice; the organism leaving no mark on its proposals; an authority unable to reduce itself; how far revocation reaches. All from Scorings 2 and 3, all still open.

---

## 6. Holes, marked

| Hole | Why |
|---|---|
| **Who keeps the first Keepers** | Open by your word. The build pins them from outside as the reader's own list. |
| **A Keeper's own authority** over its crossings | Not built. A crossing here is fixed by the Keeper's earlier commitment and witnessed by fellows. The picture's K7 is half done. |
| **A Keeper passing and leaving ancestors** | Not built. Your thought of this afternoon; I said I would wait for your word. T3b shows what its absence costs. |
| **Scouts** | One job only: carrying what each Keeper holds, and reporting a slot where two differ. What scouts are is open. |
| **A blind wire spec and vectors for v0.3** | Not built. The seats cannot yet verify this from a spec alone. |
| **A second verifier** | Not built. Mine was never independent anyway; the seats' are. |
| **Keepers raising, feeding, choosing or being chosen** | Open by your word. |

---

## 7. Builder's choices: proposals, not rulings

1. **The Keeper as a carrier.** A seat's `carrier` is `keeper` and its `pub` is the Keeper's id. This is why v0.2's walk needed no change.
2. **The seal** as a plain sorted list of message digests inside the crossing event.
3. **Two questions of every Keeper event:** does its line hold together alone, and is it witnessed by Keepers in force. The first depends on one line only. That split is what keeps Keepers who witness each other from locking up.
4. **Three fellows** to witness a founding or a crossing.
5. **Every seat must name a Keeper the reader has settled**, and **no Keeper may be an authority or an heir.** The second was found while building: mounting the Keeper as a carrier would otherwise have let a lineage name a Keeper as its heir. It follows from "its only function is to witness." Tested as X1, outside the sealed list.
6. **A new verdict, DISPUTED,** for when a quorum holds a tip and a named Keeper holds another history. v0.2 would have said VALID.
7. **A Keeper asked about a lineage compares it with what it holds, at the furthest point both reach.** v0.2 asked only about the tip.

---

## 8. Bounds

- One author. Sealed predictions guard against moving the target, not against a shared blind spot: I wrote the predictions, the Keeper and the tests.
- 36 of 37 as predicted means I understood my own design before building it. It does not mean the design is right.
- Four Keepers, one process, one machine. Not four hands.
- No carrier was broken. The forger is handed the keys.
- About three hundred lines of new rule. Small, and unreviewed.

---

## 9. For the seats

Attach as-is: this report, `MLAA_Picture_with_the_Keeper.md`, and `mlaa_v0_3_onefile.py`.

```
python3 mlaa_v0_3_onefile.py > out.txt 2> err.txt
```

The builder's run prints `battery output sha256: 8a421dd3d63a03ff809b5b97117baf3b977a6e0e3c8c11a8fc48c1fa9d123388` to `err.txt` on a machine with ML-DSA-65.

Where I would aim first:

1. **The seal.** Find a receipt that holds under a key the Keeper has left and is not in its seal.
2. **The two questions.** Find Keeper events that witness each other into force with no first Keeper behind them.
3. **The stale reader.** Is there any way for a reader to know its copies are old without asking?
4. **The extra rule in choice 5.** Is there another way a Keeper could come to authorize?
