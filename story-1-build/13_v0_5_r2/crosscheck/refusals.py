#!/usr/bin/env python3
"""Where does a refusal get recorded in v0.5? A seat asked. Run by the builder against the frozen v0.5 module.

Each row: who refused, what was refused, and what record exists afterwards. Every figure is measured here.
The v0.5 code is not changed by this file and nothing here is a fix.

usage: refusals.py <v0.2 sources> <v0.5 sources> [live carrier]
"""
import copy
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"

import mlaa2_walk as W            # noqa: E402
import mlaa2_live as L            # noqa: E402
import mlaa2_battery as B         # noqa: E402
import mlaa5 as M                 # noqa: E402


def dust(w, x):
    return [len(h.dust[x.id]) for h in w.holders]


def refused(h, x):
    return sum(1 for row in h.dust[x.id] if not row["crossed"])


def entry_for(w, x, base, value):
    state = M.retrace(base, x.auth, w.terrain_rules)[3]
    p, s = {"set": {"trait": "allegiance", "value": value}}, [9 + value, 9 + value, 0, 0]
    token = L.make_token(x.P._private, x.P.carrier, state["prior_hash"], "mutation", p, s)
    e = {"kind": "mutation", "proposal": p, "sdkp": s, "token": token, "commit": None, "biography_hash": W.ZERO}
    e["biography_hash"] = W.biography_hash(state["prior_hash"], e)
    return e


def gate_view(gate):
    """The gate's own state, by value. The ledger and the passes are other objects: for those, which one it points at."""
    view = {}
    for k, v in vars(gate).items():
        if k in ("pcl", "last", "pending"):
            view[k] = id(v)
        elif k == "terrain_rules":
            view[k] = copy.deepcopy(vars(v))          # a plain object with no equality of its own: compare what it holds
        else:
            view[k] = copy.deepcopy(v)
    return view


def gate_changed(a, b):
    return sorted(k for k in a if a[k] != b[k])


print(f"Where a refusal is recorded in v0.5. live carrier: {LIVE}")
w = M.World(); x = M.Kept(w, LIVE); x.grow(); x.grow()
ids = [h.id for h in w.holders]
k1, k2, k4 = w.holders[0], w.holders[1], w.holders[3]
rows = []

# --- at the gate -------------------------------------------------------------------------------
before, view = dust(w, x), gate_view(x.gate)
last = x.lineage["entries"][-1]["sdkp"]
verdict = x.grow([last[0] + 1] + last[1:])                                # a move on one axis only
changed = gate_changed(view, gate_view(x.gate))
rows.append(("the gate", f"a step the constitution refuses ({verdict[1]})",
             f"{verdict[0]}; dust at the four holders before {before}, after {dust(w, x)}; what changed in the gate's own state: {changed or 'nothing'}",
             verdict[0] == "REJECT" and dust(w, x) == before and set(changed) <= {"_window_tip"}))

before, view = dust(w, x), gate_view(x.gate)
verdict = x.gate.submit_governance("witness_change", {"witnesses": [h.public for h in M.World().holders]}, None)
changed = gate_changed(view, gate_view(x.gate))
rows.append(("the gate", f"a change of holders with no grant ({verdict[1]})",
             f"{verdict[0]}; dust before {before}, after {dust(w, x)}; what changed in the gate's own state: {changed or 'nothing'}",
             verdict[0] == "REJECT" and dust(w, x) == before and set(changed) <= {"_window_tip"}))

# --- at the holders ----------------------------------------------------------------------------
snap = k1.snapshot()                                                      # k1 as it stands before any holder has refused anything
second = entry_for(w, x, B.cut(x.lineage, 0), 1)                          # a second, validly granted entry for slot 1
before = dust(w, x)
keeper = w.ledger.pass_(ids, x.id, second)
rows.append(("four holders", "a second entry for a slot already used, validly granted",
             f"the pass is {keeper.state}; dust before {before}, after {dust(w, x)}; the new row at k1: {k1.dust[x.id][-1]}",
             keeper.state == "REFUSED" and dust(w, x) == [n + 1 for n in before]))

before = dust(w, x)
again = w.ledger.pass_(ids, x.id, second)
key = (x.id, second["biography_hash"])
rows.append(("four holders", "the same refused entry offered a second time",
             f"the pass is {again.state}; dust before {before}, after {dust(w, x)} (one more row each: a row has no identity, so the same refusal counts twice); "
             f"the first pass object is still held by the ledger: {any(v is keeper for v in w.ledger.keepers.values())}",
             again.state == "REFUSED" and dust(w, x) == [n + 1 for n in before] and w.ledger.keepers[key] is again and again is not keeper))

before = dust(w, x)
broken = copy.deepcopy(second); broken["sdkp"] = "nowhere"
got = k2.record(x.id, broken)
rows.append(("a holder that looked", "an entry with no coordinates it can place", f"answers {got[1]}; its dust before {before[1]}, after {dust(w, x)[1]}",
             got[0] is None and dust(w, x)[1] == before[1]))

before = dust(w, x)
k4.mode[x.id] = "QUARANTINE"                                              # mode set by this probe, then set back
got = k4.record(x.id, second)
k4.mode[x.id] = "SERVING"
rows.append(("a holder that has stopped", "asked to record (mode set by this probe)", f"answers {got[1]}; its dust before {before[3]}, after {dust(w, x)[3]}",
             got[0] is None and dust(w, x)[3] == before[3]))

before = dust(w, x)
k4.down = True
got = k4.record(x.id, second)
k4.down = False
rows.append(("a holder that is away", "asked to record", f"answers {got[1]}; its dust before {before[3]}, after {dust(w, x)[3]}",
             got[0] is None and dust(w, x)[3] == before[3]))

# --- does the dust last? -----------------------------------------------------------------------
grew = x.grow()
had = refused(k1, x)
k1.restore(snap)                                                          # the put-back the gate design tolerates for one holder
w.ledger.reconcile(ids, x.id)
rows.append(("no one", "k1 is put back to before the refusals, then repaired from its peers",
             f"the next step was {grew[0]}; k1 after repair: mode {k1.mode[x.id]}, trails {k1.tip(x.id)[0]} (k2 has {k2.tip(x.id)[0]}), own link check {k1.check(x.id)}; "
             f"refused rows at k1 before {had}, after {refused(k1, x)}; at k2 still {refused(k2, x)}",
             grew[0] == "ACCEPT" and k1.mode[x.id] == "SERVING" and k1.tip(x.id) == k2.tip(x.id) and k1.check(x.id) and had == 2 and refused(k1, x) == 0 and refused(k2, x) == 2))

sound = k2.check(x.id)
k2.dust[x.id][-1]["reason"] = "nothing happened here"
del k2.dust[x.id][2]
reply = k2.answer(x.id, "00" * 16, [2])
reader = w.reader()
verdict = reader.read(x.lineage, x.auth, w.terrain_rules)
rows.append(("no one", "k2's dust is edited and a refused row is deleted",
             f"k2's own link check before {sound}, after {k2.check(x.id)}; k2's answer to a reader mentions dust: {'dust' in repr(reply)}; "
             f"a reader then reads {verdict[0]}; refused rows now k1 {refused(k1, x)}, k2 {refused(k2, x)}, k3 {refused(w.holders[2], x)}, k4 {refused(k4, x)}",
             sound and k2.check(x.id) and "dust" not in repr(reply) and verdict[0] == "WITNESSED"))

# --- at the reader -----------------------------------------------------------------------------
kept = len(reader.journal)
bad = B.clone(x.lineage); bad["entries"][0]["sdkp"][0] += 1
verdict = reader.read(bad, x.auth, w.terrain_rules)
rows.append(("the reader", f"a copy the walk refuses ({verdict[1]})", f"{verdict[0]}; records in the reader's own journal before {kept}, after {len(reader.journal)}",
             verdict[0] == "INVALID" and len(reader.journal) == kept))

kept = len(reader.journal)
fork = B.cut(x.lineage, 1); fork["entries"].append(entry_for(w, x, fork, 3))
verdict = reader.read(fork, x.auth, w.terrain_rules)
rows.append(("the reader", "a copy whose trail the holders do not hold",
             f"{verdict[0]}; records in the reader's journal before {kept}, after {len(reader.journal)}; the new one says {reader.journal[-1]['verdict']}, "
             f"conflicts {len(reader.journal[-1]['trace']['conflicts'])}",
             verdict[0] == "QUARANTINE" and len(reader.journal) == kept + 1))

for who, what, record, as_read in rows:
    print(f"  {who:<26} {what}")
    print(f"  {'':<26} -> {record}   [{'as the builder read the code' if as_read else 'NOT as the builder read the code'}]")
print()
print("In short:")
print("  1. A refusal at the gate leaves nothing anywhere.")
print("  2. A refusal by a holder that looked leaves one row in that holder's own list. The row is outside the hash chain, outside the holder's link check,")
print("     never told to a reader, never compared between holders, and has no identity (the same refusal offered twice is two rows).")
print("  3. That row does not survive the one thing the gate design tolerates: a holder put back and repaired gets its trails back and loses its refused rows.")
print("  4. A holder that cannot place the entry, has stopped, or is away leaves nothing.")
print("  5. A copy the reader's walk refuses leaves nothing in the reader's journal. Every other reading is kept.")
raise SystemExit(0 if all(r[3] for r in rows) else 1)
