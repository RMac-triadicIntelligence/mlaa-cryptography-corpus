#!/usr/bin/env python3
"""A keyless forger rearranges what it can see. Run by the builder against its own v0.4 code.

  F1  Take genuine lines and cut, swap, repeat, splice and re-chain their events WITHOUT any key.
      Property: a rearranged copy holds together only as far as it still agrees with the genuine line.
  F2  Take a genuine lineage and point its receipts at other positions on the same lines.
      Property: the walk accepts only the pointers it was given.

usage: fuzz_lines.py <v0.2 sources> <v0.4 sources> [live carrier]
"""
import random
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"

import mlaa2_walk as W            # noqa: E402
import mlaa2_battery as B         # noqa: E402
import mlaa4_keeper as K          # noqa: E402
import mlaa4_live as V            # noqa: E402

rng = random.Random(4)
w = V.World([LIVE] * 4, LIVE, batch=5); x = V.Kept(w, LIVE)
for step in range(12):
    if step in (4, 9):
        w.grant_all()
    x.grow()
lines = {k.line_id: B.clone(k.line) for k in w.keepers}
ids = sorted(lines)


def agree(lid, shown):
    n = 0
    for a, b in zip(lines[lid], shown):
        if K.event_hash(a) != K.event_hash(b) or a.get("sig") != b.get("sig"):
            break
        n += 1
    return n


def rechain(events, start):
    """Rewrite seq and prev from `start` on, keeping every signature as it was."""
    for i in range(max(start, 1), len(events)):
        events[i]["seq"], events[i]["prev"] = i, K.event_hash(events[i - 1])


def rearrange(lid):
    c, other = B.clone(lines[lid]), B.clone(lines[rng.choice([i for i in ids if i != lid])])
    op, i, j = rng.randrange(8), rng.randrange(1, len(c)), rng.randrange(1, len(c))
    if op == 0:
        del c[i]
    elif op == 1:
        c[i], c[j] = c[j], c[i]
    elif op == 2:
        c.insert(i, B.clone(c[j]))
    elif op == 3:
        c[i] = other[min(i, len(other) - 1)]
    elif op == 4:
        del c[i]; rechain(c, i)
    elif op == 5:
        c[i], c[j] = c[j], c[i]; rechain(c, min(i, j))
    elif op == 6:
        c.append(B.clone(c[i])); rechain(c, len(c) - 1)
    else:
        c[i:i] = [B.clone(e) for e in other[1:1 + rng.randrange(1, 4)]]; rechain(c, i)
    return op, c


trials, held, by_op = 4000, 0, {}
for _ in range(trials):
    lid = rng.choice(ids)
    op, c = rearrange(lid)
    ok = K.holds_through(lid, c) <= agree(lid, c)
    held += ok
    by_op[op] = by_op.get(op, 0) + (not ok)
print(f"Keyless rearrangement of v0.4 lines. live carrier: {LIVE}")
print(f"[F1] {held} of {trials} rearranged copies hold together no further than they agree with the genuine line"
      f" (four lines of {len(lines[ids[0]])} events; breaks by kind of edit: {sum(by_op.values())})")

accepted_changed = accepted_same = refused_same = tried = 0
view = K.View(w.view.anchors, lines)
for _ in range(600):
    trial = B.clone(x.lineage)
    entry = rng.choice(trial["entries"])
    receipt = rng.choice(entry["commit"]["receipts"])
    lid = next(k.line_id for k in w.keepers if k.id == receipt["node"])
    new = K.blob(rng.randrange(0, len(lines[lid]) + 2)).hex()
    same, receipt["sig"] = new == receipt["sig"], new
    ok = K.walk4(trial, x.auth, w.terrain, w.peers, view)[0]
    tried += 1
    accepted_changed += ok and not same
    accepted_same += ok and same
    refused_same += (not ok) and same
print(f"[F2] {tried} receipts pointed at a random position on the same line: accepted with a changed pointer {accepted_changed}; "
      f"unchanged pointers accepted {accepted_same}, refused {refused_same}")
K.set_view(None)
raise SystemExit(0 if held == trials and accepted_changed == 0 and refused_same == 0 else 1)
