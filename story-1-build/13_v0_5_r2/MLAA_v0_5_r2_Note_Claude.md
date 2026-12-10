# MLAA v0.5 r2: what was missed

Claude, builder seat. 9 December 2026, Central. For Rusty.

The v0.5 code is not changed. Nothing here is a fix to it. The first v0.5 package sits inside this one, byte for byte.

## Short version

Yes, two things were missed. The seat found both.

1. **A handoff miss.** The one-file I told you to attach did not carry the 300-schedule runner. A seat could not re-run that claim. Fixed here: `mlaa_v0_5_onefile_r2.py` carries it and runs it.
2. **A real gap.** v0.5 says a refused pass leaves dust. That is true in one place out of several, and the dust it leaves is not kept the way your pieces say a refusal is kept. Measured below. **Not fixed.** It waits on your word.

## 1. The runner

| | |
|---|---|
| What was missing | `crosscheck/schedules.py`. It was in the zip. It was not in the one-file. |
| What r2 carries | The same 12 files as the first one-file, unchanged, plus that runner. 13 files. |
| Battery output | Same as before. sha256 `c3a128d3fff8dff411c1ac6018aa80b4e36a4d72b08a99003f1c951335ef5760` |
| Schedules output | sha256 `ec6d86c307a5add0fff2dd709eee2f85bcd7ea441a795054c7a6461a9adc05fd` |
| New in r2 | A sha per carrier too, so a seat whose machine has only Ed448 can still compare. |

Per carrier:

| Part | Ed448 | ML-DSA-65 |
|---|---|---|
| Battery | `b3180bb1…bb081f6` | `559460c6…bbac4ea` |
| Schedules | `5d44a693…063b3ec` | `4f19405e…1af900b` |

The full values are in `ONEFILE_R2_SHAS.txt`. They equal the sha256 of the four result files in the first package.

## 2. Where a refusal is recorded in v0.5

Run against the frozen v0.5 code, both carriers, same result on each. `crosscheck/refusals.py`, outputs beside it.

| Who refuses | What | What is left afterwards |
|---|---|---|
| The gate | A step the constitution refuses | Nothing. No holder is asked. The gate keeps no record of it. |
| The gate | A change of holders with no grant | Nothing. |
| Four holders | A second, validly granted entry for a used slot | One row in each holder's own dust list. |
| Four holders | The same refused entry, offered again | One more row each. A row has no identity, so one refusal counts twice. |
| A holder | An entry it cannot place at coordinates | Nothing. |
| A holder | Asked while stopped, or while away | Nothing. |
| The reader | A copy its walk refuses (INVALID) | Nothing in the reader's journal. Every other reading is kept. |

And the dust that is left does not last and is not checked:

| What happens | Result |
|---|---|
| A holder is put back, then repaired from its peers | Its trails come back. Its refused rows do not: 2 before, 0 after. The peers still have 2. |
| A holder's dust is edited and a refused row deleted | Its own link check still passes. Its answer to a reader says nothing of dust. The reader reads WITNESSED. |

So after one put-back, which the gate design allows, the holders no longer agree about what was refused (0 at the one put back, 2 at the others), and nothing in v0.5 can see that.

## 3. What your pieces say

| Piece | What it says |
|---|---|
| Your ruling, 22 November | "Proposals not accepted, shut off at that moment and become a part of the terrain. Nothing to clear." |
| The brief | "Preserve errors as well as successful crossings." |
| Consent Gate v0.1.5, canonical body | An entry carries "decision/reason". |
| Consent Gate v0.1.5, retention and validation | "Both witnesses rederive ALLOW/DENY". |
| Consent Gate v0.1.5, accept at A | "Invalid grants can be recorded as policy DENYs; a claimed ALLOW with invalid evidence is refused as a malformed proposal." |
| Consent Gate v0.1.5, outage behavior | A HOLD "is not falsely labeled a committed DENY." Diagnostics are written apart and "marked uncommitted". |

The gate piece has three kinds of "no": a DENY that is in the journal at both witnesses, a malformed proposal that is turned away, and a HOLD that is neither. v0.5 has one kind of dust row, for one case, in a list outside the journal.

## 4. What I got wrong

- I wrote every trail with the decision "ALLOW" and nothing else. The gate piece journals the decision and its reason, DENY included. I had that piece in hand and did not carry it over.
- "A refused pass leaves dust **without entering the chain**" is in my sealed prediction T4. "Without entering the chain" is not in any of your pieces. It was my reading. I did not list it in section 10 of the report as a reading. It belongs there.
- T4 also says "nothing is removed". As tested it holds. The test had no put-back in it. With the put-back the gate design allows, refused rows are removed. T4 stays scored as sealed. It is too broad as written.
- The 300 schedules put holders back and repair them, and never look at dust. So that run could not have seen this.
- The report, section 3: "A refused pass leaves dust | Your 22 November ruling; the brief". The sources are right. The build does not meet them.

## 5. What I did not do

I did not build a fix. Three things are not mine to decide, and I have not found them settled in your work:

1. Which of MLAA's refusals is a DENY that goes in the journal, and which is a malformed proposal that is turned away.
2. Whether a refusal made at the gate, before any holder is asked, reaches the holders.
3. Whether a reader keeps a reading whose walk it refused.

If these are on a workbench, point me. If they are open, they stay marked open.

## 6. For the seats

| File | Who |
|---|---|
| `mlaa_v0_5_onefile_r2.py` | Any seat. Attach as it is. It replaces the first one-file for handoff. |
| This note and `crosscheck/refusals.py` | Your call. The falsifier seat is checking this same question now. If it sees my probe first, its answer is no longer its own. I would hold these until its return is in. Not for the blind seat. |

## 7. Run it

```
python3 mlaa_v0_5_onefile_r2.py > out.txt 2> err.txt     battery, then the 300 schedules
python3 mlaa_v0_5_onefile_r2.py --battery                the battery only
python3 mlaa_v0_5_onefile_r2.py --schedules 300          the schedules only
python3 mlaa_v0_5_onefile_r2.py --unpack DIR
python3 crosscheck/refusals.py DIR/v0_2 DIR/v0_5 ed448   the refusals probe, after --unpack
```

About a minute for the full run here. Python 3.10+ and `cryptography`.

## Bounds

A model with in-memory holders in one process. No network, no disk failure, no real devices. The probe shows what this code does. It says nothing about what a real gate would do.
