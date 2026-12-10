# MLAA v0.3 — Scoring 1

**Grok Expert's return on the Keeper build, and three holes it did not find**

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: SCORING NOTE.** The v0.3 code is unchanged. Nothing here is a ruling. Nothing here is built.

---

## 1. The short version

1. **The run replicated.** Grok Expert's output is byte-for-byte mine, on a different Python. The expected hash was in the report it was given, so this time a match is weaker evidence than last time; I hashed its returned file myself and the sources it unpacked are identical.
2. **Its red team found nothing, and it attacked nothing.** All four answers are read-throughs of the code. No lineage was built. It concluded the seal "holds."
3. **The seal does not hold against the Keeper itself.** I built three attacks against my own v0.3 after reading its reply. All three work.
4. **The cures are on your workbench.** Two of the three holes exist because I applied your rules to the lineage and forgot to apply them to the Keepers.

This is the same pattern as this morning. Grok Expert said of v0.2 "no forgery found," and there was one.

---

## 2. Grok Expert's return

| Part | Score |
|---|---|
| A. Run | **Replicated.** SHA-256 `8a421dd3…123388`, Python 3.10.21, 36 of 37 as predicted. |
| B1. The seal | Read the rule and restated it. No attack built. Missed U1 and U2 below. |
| B2. Rings at founding | Read the rule. Correct as far as it goes. Missed U3. |
| B3. The stale reader | Correct: nothing local tells a reader its copies are old. |
| B4. A Keeper authorizing | Read the check. Nothing found. |
| C. Limits | A restatement of the build report's own list. |
| D. Grace | Still "a witnessed permission to remain unresolved." It has not been told your ruling, and it gives the same answer as this morning. |

File kept as received in `returns/grok_expert/`.

---

## 3. Three holes in v0.3

Built with real keys against the frozen v0.3 code. Script: `crosscheck/unwitness.py`. Output: `UNWITNESS_ed448.txt`, `UNWITNESS_ml-dsa-65.txt` (identical).

### U1. A Keeper can un-witness the past

A Keeper's seal is its own account of what it witnessed. Nothing checks it.

- A genuine lineage: entry 0 signed by all four Keepers, entry 1 a thin tip signed by three.
- One of the three crosses and seals **nothing**. Malice, or a crash that lost its notes.
- Every reader who holds that crossing now refuses the lineage.
- Dropping that Keeper's receipts rescues entry 0. Entry 1 is left with two and is refused for good.

One Keeper, alone, inside its own rules, destroys a genuine step. v0.2 tolerated one false witness. v0.3 as built does not.

The build report says the thin tip "is gone." **That is wrong.** It is gone only when the crossing Keeper seals honestly and completely.

### U2. A Keeper can cross twice

The genuine Keeper makes two different crossings at the same point, one sealing everything and one sealing nothing. Its three fellows witness both. Both are in force. A reader holding the first accepts the lineage; a reader holding the second refuses it.

The fellows witnessed both because in v0.3 **a fellow signs a hash it is handed.** It does not look at the event. It keeps no record of what it witnessed for that Keeper before.

### U3. Anyone who asks becomes a Keeper

A stranger asks three Keepers to stand beside its founding. They sign. It is in force.

The rule "founded beside Keepers in force" stops a ring of strangers. It does not stop a stranger who simply asks, because no one decides.

---

## 4. Where the cures already are

| Hole | What I left out | Where it is on your workbench |
|---|---|---|
| U2 | A fellow must look before it witnesses, and must accept only the one next step | The village rule: a different member, **with its own eyes**. And the Humble Seed owner witness: the exact successor or nothing. I mounted both for lineages and neither for Keepers' own lines. |
| U3 | Someone must decide who becomes a Keeper | Reykjavik: a family cannot make its own authority; a witness change is a protected act. Also your open question, chosen or given. |
| U1 | A Keeper's word about its own past must not be the only record | Reykjavik v0.6 §2.8: the intent is written to the witnesses' journals before the commit. And terrain v1.8: **the witness comes later**. A Keeper that was absent can confirm a step afterwards with its own eyes, which is how a thin tip gets thicker. |

None of these is built. The third needs the most thought: receipts sit outside the biography hash, so a late receipt can be added without changing the lineage. Whether it should be is yours to say.

---

## 5. Status changes to the v0.3 build report

| Claim in the report | Now |
|---|---|
| Thin tip: "Gone." | **WRONG as written.** Holds only if the crossing Keeper seals honestly and completely (U1). |
| T3a HOLDS | True as run. It ran the honest case only. |
| "The seal is what stops a dead carrier." | Still true. It stops an outsider with an old key. It does not bind the Keeper itself. |
| Three fellows witness a crossing or a founding | **Decorative as built.** They count; they do not look (U2, U3). |
| 36 of 37 as predicted | Stands, and shows what it showed: I understood my design. I had not attacked it. |

---

## 6. Method note

Two seats have now replicated a build by running it and then reported no break by reading it. A replication tells you the code runs. A read-through tells you the reviewer followed the author's reasoning. Neither is an attack. For the next packet I would ask each seat to return at least one lineage it built itself that the builder's battery does not contain.
