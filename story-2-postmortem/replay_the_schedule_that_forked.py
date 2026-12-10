import random, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = "ed448"
import mlaa6 as M
rng = random.Random(6)
for run in range(300):
    w = M.World(); x = M.Kept(w, LIVE)
    ids = [h.id for h in w.holders]
    snapshots = {h.id: [h.snapshot()] for h in w.holders[:2]}
    reader = w.reader()
    log = []
    for step in range(30):
        act = rng.choice(["grow"] * 6 + ["away", "away", "back", "back", "put back", "keep", "read", "read"])
        if act == "grow":
            p = x.gate.position
            one = rng.random() < 0.25
            verdict = x.grow([p[0] + 1] + p[1:]) if one else x.grow()
            log.append((step, "grow1" if one else "grow2", verdict, [len(h.journal[x.id]) for h in w.holders], [h.down for h in w.holders], len(x.lineage["entries"]), x.gate.pending is not None))
        elif act == "away":
            holder = rng.choice(w.holders); holder.down = True; log.append((step, "away", holder.id))
        elif act == "back":
            h = rng.choice(w.holders); h.down = False; log.append((step, "back", h.id))
        elif act == "keep":
            holder = rng.choice(w.holders[:2]); snapshots[holder.id].append(holder.snapshot()); log.append((step, "keep", holder.id, len(holder.journal[x.id])))
        elif act == "put back":
            holder = rng.choice(w.holders[:2]); s = rng.choice(snapshots[holder.id]); holder.restore(s); log.append((step, "put back", holder.id, len(holder.journal[x.id])))
        else:
            verdict = reader.read(x.lineage, x.auth, w.terrain_rules); log.append((step, "read", verdict))
    for holder in w.holders:
        holder.down = False
    w.ledger.reconcile(ids, x.id)
    pend = x.gate.pending
    if pend is not None:
        k = w.ledger.pass_(ids, x.id, pend.entry, claim=pend.claim)
    x.gate.recover(); x.gate._settle()
    heads = M.retrace(x.lineage, x.auth, w.terrain_rules)[4]
    if not all(h.heads[x.id] == heads and h.check(x.id) and h.mode[x.id] == "SERVING" for h in w.holders):
        print("run", run)
        for l in log: print("  ", l)
        print("  end: gate copy", len(x.lineage["entries"]), "holders", [len(h.journal[x.id]) for h in w.holders], "modes", [h.mode[x.id] for h in w.holders], "checks", [h.check(x.id) for h in w.holders],
              "heads equal", [h.heads[x.id] == heads for h in w.holders], "pending was", None if pend is None else (pend.state, pend.claim, pend.laid, pend.index), "after pass", None if pend is None else k.state)
        print("  story", M.story(x.lineage, x.auth, w.terrain_rules))
        print("  k rows", [[(r["trail"]["decision"]) for r in h.journal[x.id]] for h in w.holders])
        break
