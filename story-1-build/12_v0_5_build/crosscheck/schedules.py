#!/usr/bin/env python3
"""Random schedules against the v0.5 gate rules. Run by the builder against its own code.

An honest authority and an honest gate. Holders go away and come back at random.
Two of the four (k1, k2) are also put back to older states at random; k3 and k4 never are,
so every jointly recorded trail always survives at one holder at least (the gate design's own tolerance).
One reader keeps reading through it all.

Checked after every step:
  S1  whenever the gate hands an entry back, at least three holders hold that trail at that moment
  S2  no holder ever enters QUARANTINE (with an honest authority there is never a second version)
  S4  the reader never reads QUARANTINE, and never reads WITNESSED unless three reachable holders hold exactly its copy
Checked at the end, with everyone back and compared:
  S3  all four holders hold exactly the gate's copy, and each journal passes its own link check

usage: schedules.py <v0.2 sources> <v0.5 sources> [live carrier] [schedules]
"""
import random
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"
RUNS = int(sys.argv[4]) if len(sys.argv) > 4 else 300

import mlaa5 as M                 # noqa: E402

rng = random.Random(5)
bad = {"S1": 0, "S2": 0, "S3": 0, "S4": 0}
seen = {"ACCEPT": 0, "HOLD": 0, "REJECT": 0, "put back": 0, "away": 0, "readings": {}, "repairs": 0, "lost": 0}
for run in range(RUNS):
    w = M.World(); x = M.Kept(w, LIVE)
    ids = [h.id for h in w.holders]
    snapshots = {h.id: [h.snapshot()] for h in w.holders[:2]}
    reader = w.reader()
    for step in range(30):
        act = rng.choice(["grow"] * 6 + ["away", "away", "back", "back", "put back", "keep", "read", "read"])
        if act == "grow":
            verdict = x.grow()
            seen[verdict[0]] += 1
            if verdict[0] == "ACCEPT":
                heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
                n = len(x.lineage["entries"])
                if sum(1 for h in w.holders if h.head_at(x.id, n) == heads[n]) < M.QUORUM:
                    bad["S1"] += 1
        elif act == "away":
            holder = rng.choice(w.holders); holder.down = True; seen["away"] += 1
        elif act == "back":
            rng.choice(w.holders).down = False
        elif act == "keep":
            holder = rng.choice(w.holders[:2]); snapshots[holder.id].append(holder.snapshot())
        elif act == "put back":
            holder = rng.choice(w.holders[:2]); holder.restore(rng.choice(snapshots[holder.id])); seen["put back"] += 1
        else:
            verdict = reader.read(x.lineage, x.auth, w.terrain_rules)
            seen["readings"][verdict[0]] = seen["readings"].get(verdict[0], 0) + 1
            heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
            n = len(x.lineage["entries"])
            holding = sum(1 for h in w.holders if not h.down and h.tip(x.id) == (n, heads[n]))
            if verdict[0] == "QUARANTINE" or (verdict[0] == "WITNESSED" and holding < M.QUORUM):
                bad["S4"] += 1
        if any(h.mode[x.id] == "QUARANTINE" for h in w.holders):
            bad["S2"] += 1
    for holder in w.holders:
        holder.down = False
    w.ledger.reconcile(ids, x.id)
    if x.gate.pending is not None:
        w.ledger.pass_(ids, x.id, x.gate.pending.entry)
    x.gate.recover()
    heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
    if not all(h.heads[x.id] == heads and h.check(x.id) and h.mode[x.id] == "SERVING" for h in w.holders):
        bad["S3"] += 1
    seen["repairs"] += sum(h.how[x.id].count("repair") for h in w.holders)
    seen["lost"] += sum(1 for k in w.ledger.keepers.values() if k.state == "LOST")
print(f"Random schedules against the v0.5 gate rules. live carrier: {LIVE}")
print(f"{RUNS} schedules of 30 steps. handed back: {seen['ACCEPT']}; HOLD: {seen['HOLD']}; refused: {seen['REJECT']}; holders sent away: {seen['away']}; "
      f"holders put back to an older state: {seen['put back']}; trails taken from a peer: {seen['repairs']}; reservations lost with their only copies: {seen['lost']}")
print("readings: " + ", ".join(f"{k} {v}" for k, v in sorted(seen["readings"].items())))
for name, text in (("S1", "an entry handed back while fewer than three holders held it"), ("S2", "a step after which some holder was in QUARANTINE"),
                   ("S3", "a schedule that did not end with all four holding exactly the gate's copy"), ("S4", "a reading of QUARANTINE, or of WITNESSED without three reachable holders holding the copy")):
    print(f"  {name}  {bad[name]:>4}  {text}")
raise SystemExit(0 if not any(bad.values()) else 1)
