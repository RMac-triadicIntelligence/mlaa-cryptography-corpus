#!/usr/bin/env python3
"""Random schedules against the v0.6 rules, with refusals mixed in. Run by the builder against its own code.

An honest authority and an honest gate. About one granted step in four moves one axis only, so the terrain refuses it.
Holders go away and come back at random. Two of the four (k1, k2) are also put back to older states at random;
k3 and k4 never are (the gate design's own tolerance). One reader keeps reading through it all.

Carried rules, checked after every step (these are v0.5's, not predictions about v0.6):
  S1  whenever the gate hands back ACCEPT, at least three holders hold that record at that moment
  S2  no holder ever enters QUARANTINE
  S4  the reader never reads QUARANTINE, and never reads WITNESSED unless three reachable holders hold exactly its copy
Checked at the end, with everyone back and compared:
  S3  all four holders hold exactly the gate's copy, and each journal passes its own link check
Counted for v0.6, and only counted:
  N1  a REJECT that shut a proposal off while fewer than three holders held the refusal at that moment
  N2  a step after which the gate's own copy did not walk
  N3  a proposal still in dwelling at the end whose pass is in the story (crossed or refused)
  N4  a holder whose refusals differ from the gate's copy at the end

usage: schedules6.py <v0.2 sources> <v0.6 sources> [live carrier] [schedules]
"""
import random
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"
RUNS = int(sys.argv[4]) if len(sys.argv) > 4 else 300

import mlaa6 as M                 # noqa: E402

rng = random.Random(6)
bad = {"S1": 0, "S2": 0, "S3": 0, "S4": 0}
new = {"N1": 0, "N2": 0, "N3": 0, "N4": 0}
seen = {"ACCEPT": 0, "HOLD": 0, "REJECT shut off": 0, "REJECT turned away": 0, "put back": 0, "away": 0, "readings": {}, "repairs": 0, "never": 0,
        "refusals": 0, "crossings": 0, "left": 0, "proposals": 0}
why_left, why_turned, why_hold = {}, {}, {}
for run in range(RUNS):
    w = M.World(); x = M.Kept(w, LIVE)
    ids = [h.id for h in w.holders]
    snapshots = {h.id: [h.snapshot()] for h in w.holders[:2]}
    reader = w.reader()
    fate = {}
    for step in range(30):
        act = rng.choice(["grow"] * 6 + ["away", "away", "back", "back", "put back", "keep", "read", "read"])
        if act == "grow":
            p = x.gate.position
            verdict = x.grow([p[0] + 1] + p[1:]) if rng.random() < 0.25 else x.grow()
            fate[x.D._counter] = verdict
            seen["proposals"] += 1
            heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
            n = len(x.lineage["entries"])
            holding = sum(1 for h in w.holders if h.head_at(x.id, n) == heads[n]) if heads else 0
            if verdict[0] == "ACCEPT":
                seen["ACCEPT"] += 1
                bad["S1"] += holding < M.QUORUM
            elif verdict[0] == "REJECT" and x.gate._shut:
                seen["REJECT shut off"] += 1
                new["N1"] += holding < M.QUORUM
            elif verdict[0] == "REJECT":
                seen["REJECT turned away"] += 1
                why_turned[verdict[1]] = why_turned.get(verdict[1], 0) + 1
            else:
                seen["HOLD"] += 1
                key = verdict[1] if not verdict[1][0].isdigit() else "fewer than three hold it"
                why_hold[key] = why_hold.get(key, 0) + 1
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
        new["N2"] += not M.walk5(x.lineage, x.auth, w.terrain_rules)[0]
    for holder in w.holders:
        holder.down = False
    w.ledger.reconcile(ids, x.id)
    if x.gate.pending is not None:
        w.ledger.pass_(ids, x.id, x.gate.pending.entry, claim=x.gate.pending.claim, slot=x.gate.pending.slot)
    x.gate.recover(); x.gate._settle()
    heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
    if not all(h.heads[x.id] == heads and h.check(x.id) and h.mode[x.id] == "SERVING" for h in w.holders):
        bad["S3"] += 1
    decisions = M.story(x.lineage, x.auth, w.terrain_rules)
    crossings, refusals = sum(d[0] == "ALLOW" for d in decisions), sum(d[0] == "DENY" for d in decisions)
    seen["crossings"] += crossings; seen["refusals"] += refusals
    new["N4"] += sum(1 for h in w.holders if M.refusals(h, x.id) != refusals or M.volume(h, x.id) != crossings)
    told = {repr(e["proposal"]) for e in x.lineage["entries"]}
    for pid, held in x.D._held.items():
        seen["left"] += 1
        new["N3"] += repr(held["proposal"]) in told
        v = fate[pid]
        key = v[0] + (" " + (v[1] if not v[1][0].isdigit() else "fewer than three hold it") if v[0] != "ACCEPT" else "")
        why_left[key] = why_left.get(key, 0) + 1
        seen["never"] += v[0] == "HOLD" and v[1][0].isdigit()
    seen["repairs"] += sum(h.how[x.id].count("repair") for h in w.holders)
tally = lambda d: ", ".join(f"{k}: {v}" for k, v in sorted(d.items())) or "none"      # noqa: E731
print(f"Random schedules against the v0.6 rules, refusals mixed in. live carrier: {LIVE}")
print(f"{RUNS} schedules of 30 steps. proposals: {seen['proposals']}; ACCEPT: {seen['ACCEPT']}; REJECT that shut the proposal off: {seen['REJECT shut off']}; "
      f"REJECT turned away: {seen['REJECT turned away']}; HOLD: {seen['HOLD']}")
print(f"holders sent away: {seen['away']}; holders put back to an older state: {seen['put back']}; records taken from a peer: {seen['repairs']}; passes reserved at one or two holders and never recorded after: {seen['never']}")
print(f"in the stories at the end: crossings {seen['crossings']}, refusals {seen['refusals']}")
print(f"why the gate said HOLD: {tally(why_hold)}")
print(f"why the gate turned a proposal away: {tally(why_turned)}")
print(f"proposals still in dwelling at the end: {seen['left']}, by the last thing the gate told them: {tally(why_left)}")
print("readings: " + ", ".join(f"{k} {v}" for k, v in sorted(seen["readings"].items())))
for name, text in (("S1", "ACCEPT handed back while fewer than three holders held the record"), ("S2", "a step after which some holder was in QUARANTINE"),
                   ("S3", "a schedule that did not end with all four holding exactly the gate's copy"), ("S4", "a reading of QUARANTINE, or of WITNESSED without three reachable holders holding the copy")):
    print(f"  {name}  {bad[name]:>4}  {text}")
for name, text in (("N1", "a REJECT that shut a proposal off while fewer than three holders held the refusal"), ("N2", "a step after which the gate's own copy did not walk"),
                   ("N3", "a proposal still in dwelling at the end whose pass is in the story"), ("N4", "a holder whose crossings or refusals differ from the gate's copy at the end")):
    print(f"  {name}  {new[name]:>4}  {text}")
raise SystemExit(0 if not any(bad.values()) else 1)
