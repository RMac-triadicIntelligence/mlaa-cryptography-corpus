#!/usr/bin/env python3
"""Builder's checks of the second seat's v0.5 return. Run against the frozen v0.5 sources. Nothing here changes them.

  A  the battery's exit status: one prediction label is flipped in memory (the sealed file is not touched), the battery is run, the status is read
  B  the controls C1, C3, C4 again, once per carrier, with the outside authority ON that carrier (the battery's own controls use Ed25519 in every run)
  C  a proposal the gate refuses: where it is afterwards, and for how long

usage: scoring_checks.py <v0.2 sources> <v0.5 sources> [live carrier]
"""
import contextlib
import io
import sys

V2, V5 = sys.argv[1], sys.argv[2]
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"
sys.path.insert(0, V2); sys.path.insert(0, V5)
argv, sys.argv = sys.argv, ["mlaa5_battery.py", V2, LIVE]
import mlaa5_battery as BT        # noqa: E402  the frozen v0.5 battery
sys.argv = argv
import mlaa2_battery as B         # noqa: E402
import mlaa5 as M                 # noqa: E402

print(f"Builder's checks of the second seat's return. live carrier: {LIVE}")
ok_all = True

# --- A ------------------------------------------------------------------------------------------
sealed_label = BT.PRED["T6"][0]
BT.PRED["T6"][0] = "REFUSED"                                   # in memory only; T6 will still come out HOLDS
out = io.StringIO()
with contextlib.redirect_stdout(out):
    status = BT.main()
BT.PRED["T6"][0] = sealed_label
text = out.getvalue()
summary = next(line.strip() for line in text.splitlines() if line.strip().startswith("predictions sealed:"))
surprise = next((line.strip() for line in text.splitlines() if line.strip().startswith("SURPRISE T6")), "no surprise line")
seal_line = "matches the seal" in text
a_ok = status == 0 and "surprises: 1" in summary and seal_line
ok_all &= a_ok
print("A  the battery's exit status")
print(f"   one label flipped in memory; the sealed file untouched (seal still matches: {seal_line})")
print(f"   the battery printed: {summary}")
print(f"   and: {surprise}")
print(f"   exit status: {status}   [{'the seat is right: a mismatch does not change the status' if a_ok else 'NOT as the seat reported'}]")
print()

# --- B ------------------------------------------------------------------------------------------
print("B  controls C1, C3, C4 with the outside authority on each carrier")
for carrier in ("ed25519", LIVE):
    w = M.World(); x = M.Kept(w, carrier)
    grown = [x.grow() for _ in range(3)]
    c1 = w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)[0]
    bundle = {"lineage": x.lineage, "genesis_authorization": x.auth}
    tried, by = 0, {}
    for path in B.leaves(bundle):
        trial = B.clone(bundle)
        if not B.tamper_leaf(trial, path):
            continue
        tried += 1
        got = w.reader().read(trial["lineage"], trial["genesis_authorization"], w.terrain_rules, w.peers, keep=False)[0]
        by[got] = by.get(got, 0) + 1
    k1 = w.holders[0]
    genuine, sound = k1.journal[x.id], k1.check(x.id)
    jtried = caught = 0
    for path in B.leaves(genuine):
        trial = B.clone(genuine)
        if not B.tamper_leaf(trial, path):
            continue
        jtried += 1
        k1.journal[x.id] = trial
        caught += k1.check(x.id) is False
    k1.journal[x.id] = genuine
    b_ok = (grown == [("ACCEPT", "ok")] * 3 and c1 == "WITNESSED" and tried > 0 and by.get("INVALID", 0) + by.get("QUARANTINE", 0) == tried
            and by.get("WITNESSED", 0) == 0 and sound and jtried > 0 and caught == jtried)
    ok_all &= b_ok
    print(f"   authority {carrier:<10} C1 reader asks all four: {c1}; C3 {tried} tampers of the carried copy: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items()))
          + f"; C4 {caught} of {jtried} tampers of k1's journal fail its own check   [{'holds' if b_ok else 'DOES NOT HOLD'}]")
print()

# --- C ------------------------------------------------------------------------------------------
print("C  a proposal the gate refuses")
w = M.World(); x = M.Kept(w, LIVE)
rows = [("start", None, len(x.D))]
for position in ([2, 2, 0, 0], [3, 2, 0, 0], [3, 3, 0, 0], [4, 4, 0, 0], [5, 5, 0, 0]):
    verdict = x.grow(position)
    rows.append((position, verdict, len(x.D)))
held = [x.D.peek(pid) for pid in sorted(x.D._held)]
dust = [sum(M.topography(h, x.id).values()) for h in w.holders]
trails = [M.volume(h, x.id) for h in w.holders]
for position, verdict, n in rows[1:]:
    print(f"   {position}: {verdict[0]} ({verdict[1]}); proposals held in dwelling afterwards: {n}")
print(f"   what dwelling still holds after three more accepted steps: {held}")
print(f"   dust per holder {dust}, trails per holder {trails}: the refused proposal is nowhere in the topography")
c_ok = ([r[1][0] for r in rows[1:]] == ["ACCEPT", "REJECT", "ACCEPT", "ACCEPT", "ACCEPT"] and [r[2] for r in rows] == [0, 0, 1, 1, 1, 1]
        and len(held) == 1 and held[0]["sdkp"] == [3, 2, 0, 0] and dust == trails == [4, 4, 4, 4])
ok_all &= c_ok
print(f"   [{'the seat is right, and it lasts: the refused proposal is not shut off and not part of the terrain; it stays held' if c_ok else 'NOT as the seat reported'}]")
raise SystemExit(0 if ok_all else 1)
