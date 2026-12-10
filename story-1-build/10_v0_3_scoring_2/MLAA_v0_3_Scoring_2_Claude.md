# MLAA v0.3 — Scoring 2

**ChatGPT's Keeper review, and where v0.3 stands after both returns**

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: SCORING NOTE.** The v0.3 code is unchanged. Nothing here is a ruling. Nothing here is built.

---

## 1. The short version

1. **ChatGPT built its own histories and they hold.** Two fresh 80-entry lineages; all four Keepers change signing method; the first 80 entries stay byte-identical; entry 81 is signed under the new keys. A separate reader, with no live modules loaded, verified all 320 old receipts against the seals. I replayed its public records here and got the same counts.
2. **Those are honest runs, and it says so.** It attacked nothing. Its four cautions come from reading the source.
3. **Two of those cautions are real holes.** I built both. A crossing that no fellow witnessed still cancels its Keeper's old receipts. And a Keeper can take up authority in a *donor* lineage, with the recipient's walk accepting the delivery it authorizes.
4. **Counting Scoring 1, v0.3 now has five confirmed holes.** Every one is on the Keeper's own side: what a Keeper may say about itself, and who checks.

---

## 2. ChatGPT's return

| Part | Score |
|---|---|
| v0.2 blind return re-scored against the key now in the archive | 36 / 36. Agrees with my Scoring 3. |
| v0.3 predictions re-scored from my transcripts | 36 / 37 on both carriers. Agrees. |
| Archive identity | 113 manifest entries, the 13 one-file members and the prediction digest all match. It notes, correctly, that the *time* of sealing rests on my word. |
| Fresh run: 80 entries, four crossings, entry 81 | **Holds**, both carriers. Lineage bytes unchanged (143,841 before and after). |
| Fresh run: a tip with exactly three receipts | **Holds** when the crossing Keeper seals honestly. |
| Fresh run: authority revoked, no heir | **Holds.** Four Keepers cross; history verifies; the next entry is refused. |
| Its public reader, replayed here | 320 old receipts with seal membership, 4 new, 4 crossings, 0 events in force with no first Keepers. Same as its report. |

**How independent.** It wrote its own test script and its own checks of signatures and seals, on its own machine. It used my implementation to build and walk. So: independent *use*, not an independent *verifier*. There is still no blind spec for v0.3, and it says that too.

**On the mutation surprise** it is more careful than I was: the test shows what happened to one control, and "whether the rule is redundant in every permitted history remains open." I accept that wording over mine.

---

## 3. Its four cautions

| Caution | Verdict |
|---|---|
| **Freshness.** The same offline reader accepts entry 80 and entry 81. | Correct. The stale reader, already stated. |
| **Historical signatures.** v0.3 has no list of retired algorithms; old receipts need the old verifier to still exist. | Correct as a limit on availability. Not a forgery path: a sealed receipt is vouched for by the seal, which is under the newer key. |
| **What the seal establishes.** The reader checks the next crossing's key continuity and the seal; whether that crossing was *witnessed* is a separate check. | **A hole. Built as P1.** |
| **The Keeper's role.** The role check runs on the main lineage; a donor walked inside it goes through the v0.2 walk. | **A hole. Built as P2.** |

### P1. An unwitnessed crossing still cancels old receipts

- A genuine lineage kept by four Keepers walks.
- One Keeper produces a crossing with its real next key, an empty seal, and **no fellow witnessing it**.
- That crossing is not in force. The Keeper's new key signs nothing that counts.
- A reader holding it refuses the genuine lineage anyway.

This is Scoring 1's U1 made worse. A Keeper does not even need its fellows' signatures to un-witness the past.

### P2. A Keeper authorizes, through a donor

- A fifth Keeper is named heir of a donor lineage. Read directly, the v0.3 walk refuses that donor.
- The Keeper takes up authority there and authorizes a delivery.
- A recipient takes the delivery in. Its gate and four Keepers accept. **The recipient's v0.3 walk accepts.**

"A Keeper witnesses and does nothing else" holds for the lineage being read and not for a lineage it takes a delivery from. I noticed while writing the walk that donors skipped the role check, and I did not put it in the build report. ChatGPT found it by reading.

Script: `crosscheck/chatgpt_points.py`. Output: `CHATGPT_POINTS_ed448.txt`, `CHATGPT_POINTS_ml-dsa-65.txt` (identical).

---

## 4. v0.3 after both returns

### Holds, now run by two parties

- The lineage does not change when its Keepers change keys.
- Old receipts stay good through an honest seal.
- An orphan's Keepers move without it.
- An outsider with a left key cannot forge, cannot cross a Keeper's line, and cannot found a ring.

### Five holes, all built

| # | Hole | Found by |
|---|---|---|
| U1 | A Keeper can leave genuine steps out of its seal | Claude |
| P1 | ...and needs no fellow to do it | ChatGPT (reading), Claude (built) |
| U2 | A Keeper can cross twice; its fellows witness both | Claude |
| U3 | Anyone who asks becomes a Keeper | Claude |
| P2 | A Keeper can authorize inside a donor lineage | ChatGPT (reading), Claude (built) |

### What they have in common

v0.3 protects the lineage from outsiders and trusts each Keeper about itself. The seal is the Keeper's own account. Its fellows sign without looking. No one decides who becomes one. This is v0.1's first finding one level up: the walk showed *a* lineage, not *the* lineage; the Keeper's line shows *a* crossing, not *the* crossing.

The rule that fixes it is the one the whole program stands on, and I did not apply it to the Keeper: **nothing may vouch for itself.** A Keeper's seal is a Keeper vouching for itself.

---

## 5. Where the cures are on the workbench

| Hole | Block |
|---|---|
| U2, P1 | The village rule (a different member, with its own eyes) and the Humble Seed exact-successor witness, mounted for a Keeper's own line. A crossing counts for sealing only once fellows who looked have witnessed it. |
| U1 | Reykjavik v0.6 §2.8 (intent written to the witnesses' journals before the commit) and terrain v1.8 (the witness comes later). What a Keeper witnessed should also be held by those who witnessed it alongside. |
| U3 | Your open question: chosen or given. Reykjavik: a family cannot make its own authority. |
| P2 | One line: apply the role check to every lineage the walk enters. |

Only the last is small. The first three change what a Keeper is, and wait on your word.

---

## 6. Method note

Three returns on v0.3 so far: mine (36 of 37 predicted), Grok Expert's (replicated; read; found nothing), ChatGPT's (fresh honest runs; read; found two). **No seat has yet built an attack.** All five holes were built by the builder, two of them from a reader's pointer. The next packet should ask each seat for one lineage of its own making that the battery does not contain.
