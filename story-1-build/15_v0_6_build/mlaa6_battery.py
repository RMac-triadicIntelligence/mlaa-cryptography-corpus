#!/usr/bin/env python3
"""MLAA v0.6 -- what happens. No predictions were written for this run.

Rusty McMurray, 9 December 2026: "Don't pre state your predictions. Be surprised."
So nothing here is scored against an expected label. Each line says what was
done and what came back. The report says which lines the builder did not expect.

usage: mlaa6_battery.py <v0.2 sources> [live carrier]
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = sys.argv[1]
LIVE = sys.argv[2] if len(sys.argv) > 2 else "ed448"
sys.path.insert(0, PKG)
sys.path.insert(0, HERE)

import mlaa2_walk as W            # noqa: E402  frozen v0.2
import mlaa2_live as L            # noqa: E402  frozen v0.2
import mlaa2_battery as B         # noqa: E402  frozen v0.2 (clone, cut)
import mlaa6 as M                 # noqa: E402

LINES = 0


def say(line=""):
    print(line)


def saw(tag, what, came):
    global LINES
    LINES += 1
    say(f"  {tag:<4} {what}")
    say(f"       -> {came}")


def world(tilt="alpha", carrier=None):
    w = M.World()
    return w, M.Kept(w, carrier or LIVE, tilt=tilt)


def seats(w):
    return [h.id for h in w.holders]


def next_slot(w, x):
    """The slot after what k4 holds now: the index and the parent head a carrier would name."""
    k = w.holders[3]
    return (len(k.journal[x.id]) + 1, k.heads[x.id][-1])


def at(w, x):
    """What each of the four holds, in one line."""
    c = [M.volume(h, x.id) for h in w.holders]
    r = [M.refusals(h, x.id) for h in w.holders]
    k = [h.check(x.id) for h in w.holders]
    t = [len(h.turned[x.id]) for h in w.holders]
    return f"crossings {c}, refusals {r}, own check {k}, uncommitted notes {t}"


def one_axis(x):
    p = x.gate.position
    return [p[0] + 1] + p[1:]


def two_axes(x):
    p = x.gate.position
    return [p[0] + 1, p[1] + 1] + p[2:]


def craft(w, x, sdkp, by, value=0, tip=None, kind="mutation", proposal=None):
    """An entry for the slot after the gate's copy, with a grant signed by `by` for `tip` (default: the tip now)."""
    state = M.retrace(x.lineage, x.auth, w.terrain_rules, w.peers)[3]
    tip = tip or state["prior_hash"]
    proposal = proposal or {"set": {"trait": "probe", "value": value}}
    token = L.make_token(by._private, by.carrier, tip, kind, proposal, list(sdkp))
    entry = {"kind": kind, "proposal": proposal, "sdkp": list(sdkp), "token": token, "commit": None, "biography_hash": W.ZERO}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    return entry


def offer(x, sdkp, token_by="authority", window=True, tip=None):
    """The organism proposes; then a grant from `token_by` (or none); then the gate."""
    proposal = {"set": {"trait": "probe", "value": len(x.D) + 100}}
    pid = x.O.propose(x.D, "mutation", proposal, list(sdkp))
    if window:
        x.gate.open_window(x.P.open_window(x.gate.lineage_id, x.gate.tip))
    if token_by is None:
        token = None
    elif token_by == "authority":
        token = x.P.authorize(tip or x.gate.tip, "mutation", proposal, list(sdkp))
    else:
        token = L.make_token(token_by._private, token_by.carrier, tip or x.gate.tip, "mutation", proposal, list(sdkp))
    return x.gate.submit(x.D, pid, token)


def spots(counter):
    return ", ".join(f"{''.join(map(str, k))} x{v}" for k, v in sorted(counter.items()))


# --------------------------------------------------------------------------
def seat_table():
    say("[A] The second seat's two expectations, and its table, put to v0.6")
    for tilt in ("alpha", "beta"):
        w, x = world(tilt)
        rows = []
        for position in ([2, 2, 0, 0], [3, 2, 0, 0], [3, 3, 0, 0]):
            verdict = x.grow(position)
            rows.append(f"{position} {verdict[0]} ({verdict[1]}): deposits {[sum(M.topography(h, x.id).values()) for h in w.holders]}, "
                        f"crossings {[M.volume(h, x.id) for h in w.holders]}, in dwelling {len(x.D)}")
        reader = w.reader()
        lengths, verdicts = [], []
        for candidate in (x.lineage, {"genesis": copy.deepcopy(x.lineage["genesis"])}, x.lineage):
            verdicts.append(reader.read(candidate, x.auth, w.terrain_rules, w.peers)[0])
            lengths.append(len(reader.journal))
        saw(f"A.{tilt[0]}", f"tilt {tilt}: three proposals, the middle one moving one axis; then one reader, three calls, the middle copy missing its entries",
            "; ".join(rows) + f". Reader: {verdicts}, journal after each call {lengths}")
    say()


def a_refusal():
    say("[B] One refusal, start to finish")
    w, x = world()
    x.grow(); x.grow()
    before = (len(x.D), x.gate.position, x.gate.tip, len(x.lineage["entries"]))
    verdict = x.grow(one_axis(x))
    after = (len(x.D), x.gate.position, x.gate.tip, len(x.lineage["entries"]))
    keeper = x.gate.last
    saw("B1", "the outside grants a step that moves one axis; the terrain rule wants two",
        f"gate: {verdict[0]} ({verdict[1]}); the pass: {keeper.state}, carried as {keeper.claim[0]}, kept by {len(keeper.laid)}; in dwelling before {before[0]}, after {after[0]}; "
        f"position moved: {before[1] != after[1]}; tip moved: {before[2] != after[2]}; entries in the gate's copy before {before[3]}, after {after[3]}")
    saw("B2", "what the four hold", at(w, x))
    saw("B3", "the story, as anyone walking the gate's copy works it out", " ".join(f"{d}({r})" for d, r in M.story(x.lineage, x.auth, w.terrain_rules, w.peers)))
    k1 = w.holders[0]
    crossed = {tuple(row["trail"]["sdkp"]) for row in k1.journal[x.id] if row["trail"]["decision"] == "ALLOW"}
    denied = {tuple(row["trail"]["sdkp"]) for row in k1.journal[x.id] if row["trail"]["decision"] == "DENY"}
    saw("B4", "where things lie at k1 (four coordinates, then how many)", f"all: {spots(M.topography(k1, x.id))}; crossings lie at {sorted(crossed)}; the refusal lies at {sorted(denied)}; "
        f"a place holding both kinds: {sorted(crossed & denied) or 'none'}")
    reader = w.reader()
    saw("B5", "a reader with all four channels reads the gate's copy", str(reader.read(x.lineage, x.auth, w.terrain_rules, w.peers)))
    verdict = x.grow()
    saw("B6", "the next proposal, a two-axis step", f"gate: {verdict[0]} ({verdict[1]}); {at(w, x)}; in dwelling {len(x.D)}")
    say()


def refusal_and_reach():
    say("[C] A refusal when holders are away")
    for away in (1, 2, 3, 4):
        w, x = world()
        x.grow()
        for h in w.holders[4 - away:]:
            h.down = True
        verdict = x.grow(one_axis(x))
        keeper = x.gate.last
        mid = f"gate: {verdict[0]} ({verdict[1]}); the pass: {keeper.state if keeper else None}; in dwelling {len(x.D)}; gate's copy {len(x.lineage['entries'])} entries; refusals held {[M.refusals(h, x.id) for h in w.holders]}"
        second = x.grow()
        for h in w.holders:
            h.down = False
        third = x.grow()
        fourth = x.grow()
        saw(f"C{away}", f"{away} of 4 away when a one-axis step is granted; then another proposal while they are still away; then all return and two more proposals",
            f"{mid}. While away, next: {second[0]} ({second[1]}). After return: {third[0]} ({third[1]}), then {fourth[0]} ({fourth[1]}). "
            f"Now: {at(w, x)}; still in dwelling: {[d['sdkp'] for d in x.D._held.values()] or 'nothing'}; "
            f"story: {' '.join(d[0] + '(' + r + ')' for d, r in M.story(x.lineage, x.auth, w.terrain_rules, w.peers))}")
    say()


def turned_away():
    say("[D] Things that are turned away, and things carried under a false claim")
    w, x = world()
    x.grow()
    old_tip = x.gate.tip
    x.grow()
    stranger = L.ExternalPrincipal(LIVE)

    def snap():
        return (len(x.D), [len(h.journal[x.id]) for h in w.holders], len(x.gate.turned), [len(h.turned[x.id]) for h in w.holders], len(x.lineage["entries"]))

    def delta(a, b):
        return (f"in dwelling {a[0]} -> {b[0]}; records at holders {a[1]} -> {b[1]}; gate's uncommitted notes {a[2]} -> {b[2]}; "
                f"holders' uncommitted notes {a[3]} -> {b[3]}; gate's copy {a[4]} -> {b[4]}")

    cases = [
        ("D1", "a one-axis step with no grant at all", lambda: offer(x, one_axis(x), token_by=None)),
        ("D2", "a one-axis step, the grant signed by the organism itself", lambda: offer(x, one_axis(x), token_by=x.O)),
        ("D3", "a one-axis step, the grant signed by some other authority", lambda: offer(x, one_axis(x), token_by=stranger)),
        ("D4", "a one-axis step, the real authority's grant but for an older tip", lambda: offer(x, one_axis(x), tip=old_tip)),
        ("D5", "a two-axis step, the real authority's grant but for an older tip", lambda: offer(x, two_axes(x), tip=old_tip)),
        ("D6", "a one-axis step, properly granted, with no new window opened (the windows opened for D2 to D5 were at this same tip)", lambda: offer(x, one_axis(x), window=False)),
        ("D7", "a change of holders with no grant", lambda: x.gate.submit_governance("witness_change", {"witnesses": [h.public for h in M.World().holders]}, None)),
    ]
    a = snap(); verdict = offer(x, one_axis(x), window=False); b = snap()
    saw("D0", "a one-axis step, properly granted, on a tip where no window has been opened", f"gate: {verdict[0]} ({verdict[1]}); {delta(a, b)}")
    for tag, what, act in cases:
        a = snap(); verdict = act(); b = snap()
        saw(tag, what, f"gate: {verdict[0]} ({verdict[1]}); {delta(a, b)}")

    # carried straight to the holders, under a claim
    entry = craft(w, x, one_axis(x), x.P, value=1)
    a = snap(); k = w.ledger.pass_(seats(w), x.id, entry); b = snap()
    saw("D8", "a properly granted one-axis step carried to the holders as if it were a crossing", f"the pass: {k.state} {sorted(set(k.refused.values()))}; {delta(a, b)}")
    a = snap(); k = w.ledger.pass_(seats(w), x.id, entry, claim=("DENY", "role-overlap"), slot=next_slot(w, x)); b = snap()
    saw("D9", "the same entry carried as a refusal, but for the wrong reason", f"the pass: {k.state} {sorted(set(k.refused.values()))}; {delta(a, b)}")
    good = craft(w, x, two_axes(x), x.P, value=2)
    a = snap(); k = w.ledger.pass_(seats(w), x.id, good, claim=("DENY", "terrain"), slot=next_slot(w, x)); b = snap()
    saw("D10", "a properly granted two-axis step carried as a refusal (a gate trying to shut a good proposal off)", f"the pass: {k.state} {sorted(set(k.refused.values()))}; {delta(a, b)}")
    bare = craft(w, x, one_axis(x), x.P, value=3)
    a = snap(); k = w.ledger.pass_(seats(w), x.id, bare, claim=("DENY", "terrain")); b = snap()
    saw("D11a", "another properly granted one-axis entry carried as what it is, a refusal for the terrain rule, but naming no slot", f"the pass: {k.state} {sorted(set(k.refused.values()))}; {delta(a, b)}")
    slot = next_slot(w, x)
    a = snap(); k = w.ledger.pass_(seats(w), x.id, entry, claim=("DENY", "terrain"), slot=slot); b = snap()
    saw("D11", "the same, naming the next slot, carried by someone other than the gate", f"the pass: {k.state}; {delta(a, b)}")
    a = snap(); k = w.ledger.pass_(seats(w), x.id, entry, claim=("DENY", "terrain"), slot=slot); b = snap()
    saw("D12", "the same refusal carried again to the same slot", f"the pass: {k.state}; {delta(a, b)}")
    a = snap(); got = w.holders[0].record(x.id, entry, ("DENY", "terrain"), next_slot(w, x)); b = snap()
    saw("D12b", "the same refusal put to k1 directly, naming the slot after the one it holds it at", f"k1: {'kept' if got[0] else 'turned away'} ({got[1]}); {delta(a, b)}")
    a = snap(); k = w.ledger.pass_(seats(w), x.id, entry); b = snap()
    saw("D13", "the recorded refusal carried again as a crossing", f"the pass: {k.state} {sorted(set(k.refused.values()))}; {delta(a, b)}")
    reader = w.reader()
    saw("D14", "the gate did not carry D11. A reader now reads the gate's copy", str(reader.read(x.lineage, x.auth, w.terrain_rules, w.peers)))
    a = snap(); verdict = x.grow(); b = snap()
    saw("D15", "the gate's next ordinary proposal", f"gate: {verdict[0]} ({verdict[1]}); {delta(a, b)}; holders agree with each other: {len({h.tip(x.id) for h in w.holders}) == 1}")
    saw("D16", "a reader reads the gate's copy after that", str(w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)) + f"; {at(w, x)}")
    say()


def does_it_last():
    say("[E] Does a refusal last, and is it checked (the r2 findings, asked again)")
    w, x = world()
    x.grow()
    k1, k2 = w.holders[0], w.holders[1]
    snapshot = k1.snapshot()
    x.grow(one_axis(x)); x.grow(one_axis(x)); x.grow()
    before = [M.refusals(h, x.id) for h in w.holders]
    k1.restore(snapshot)
    put_back = (M.volume(k1, x.id), M.refusals(k1, x.id))
    w.ledger.reconcile(seats(w), x.id)
    saw("E1", "k1 is put back to before two refusals and a crossing, then compares with its peers",
        f"refusals before {before}; k1 just after the put-back: crossings {put_back[0]}, refusals {put_back[1]}; after comparing: {at(w, x)}; k1 mode {k1.mode[x.id]}; "
        f"all four hold one head: {len({h.tip(x.id) for h in w.holders}) == 1}")
    row = next(i for i, r in enumerate(k2.journal[x.id]) if r["trail"]["decision"] == "DENY")
    genuine = copy.deepcopy(k2.journal[x.id])
    k2.journal[x.id][row]["trail"]["reason"] = "nothing happened here"
    edited = k2.check(x.id)
    k2.journal[x.id] = copy.deepcopy(genuine)
    del k2.journal[x.id][row]; del k2.heads[x.id][row + 1]
    deleted = k2.check(x.id)
    mode = k2.rejoin(x.id, w.holders)
    verdict = w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)
    saw("E2", "k2's record of a refusal is edited; then, instead, the record is cut out and the later heads moved up",
        f"own check after the edit: {edited}; own check after the cut: {deleted}; k2 comparing with its peers after the cut: {mode}; a reader asking all four: {verdict}")
    w2, y = world()
    y.grow()
    entry = craft(w2, y, one_axis(y), y.P, value=7)
    slot = next_slot(w2, y)
    first = w2.ledger.pass_(seats(w2), y.id, entry, claim=("DENY", "terrain"), slot=slot)
    again = w2.ledger.pass_(seats(w2), y.id, entry, claim=("DENY", "terrain"), slot=slot)
    saw("E3", "one refusal offered to the holders twice", f"first: {first.state}; second: {again.state}, the same pass object: {again is first}; refusals held {[M.refusals(h, y.id) for h in w2.holders]}")
    w3, z = world()
    z.grow()
    w3.holders[3].down = True
    r1 = z.grow(one_axis(z))
    w3.holders[3].down = False
    w3.holders[2].mode[z.id] = "QUARANTINE"                                # mode set by this battery, then set back
    r2 = z.grow(one_axis(z))
    w3.holders[2].mode[z.id] = "SERVING"
    r3 = z.grow()
    saw("E4", "a refusal while k4 is away; then another while k3 has stopped (mode set here) and k4 is back; then all serving and a two-axis step",
        f"{r1[0]} ({r1[1]}); {r2[0]} ({r2[1]}); {r3[0]} ({r3[1]}). Now: {at(w3, z)}; in dwelling {len(z.D)}")
    say()


def the_story_and_the_reader():
    say("[F] The carried story, with its refusals, in front of a reader")
    w, x = world()
    x.grow()
    x.grow(one_axis(x))                                            # refusal A, at tip 1
    x.grow([x.gate.position[0], x.gate.position[1] + 1, 0, 0])     # refusal B, at the same tip
    x.grow()
    x.grow(one_axis(x))                                            # refusal C, last
    full = x.lineage
    decisions = M.story(full, x.auth, w.terrain_rules, w.peers)
    saw("F0", "the story", " ".join(f"{d}({r})" for d, r in decisions) + f"; {at(w, x)}")
    for reach in (4, 3, 2, 1, 0):
        saw(f"F{5 - reach}", f"a reader who can reach {reach} of the four reads the whole story", str(w.reader(w.holders[:reach]).read(full, x.auth, w.terrain_rules, w.peers)))

    def variant(tag, what, lineage):
        alone = M.walk5(lineage, x.auth, w.terrain_rules, w.peers)
        asked = w.reader().read(lineage, x.auth, w.terrain_rules, w.peers)
        offline = M.Reader({}).read(lineage, x.auth, w.terrain_rules, w.peers)
        saw(tag, what, f"walked alone: {'walks' if alone[0] else alone[1] + ('' if alone[2] is None else '@' + str(alone[2]))}; a reader with no one to ask: {offline[0]}; a reader asking all four: {asked}")

    dropped = B.clone(full); del dropped["entries"][1]
    variant("F6", "a copy with the first refusal left out", dropped)
    clean = B.clone(full); clean["entries"] = [e for e, d in zip(full["entries"], decisions) if d[0] == "ALLOW"]
    variant("F7", "a copy with every refusal left out: only the crossings", clean)
    swapped = B.clone(full); swapped["entries"][1], swapped["entries"][2] = swapped["entries"][2], swapped["entries"][1]
    variant("F8", "a copy with the two refusals made at the same tip in the other order", swapped)
    shorter = B.clone(full); del shorter["entries"][-1]
    variant("F9", "a copy that stops before the last refusal", shorter)
    extra = B.clone(full); extra["entries"].append(craft(w, x, one_axis(x), x.P, value=9))
    variant("F10", "a copy with one more refusal on the end, granted by the real authority and never taken to the holders", extra)
    forged = B.clone(full); forged["entries"].append(craft(w, x, one_axis(x), x.O, value=9))
    variant("F11", "a copy with one more refusal on the end, 'granted' by the organism", forged)
    moved = B.clone(full); moved["entries"].append(copy.deepcopy(full["entries"][1]))
    variant("F12", "a copy with an old refusal repeated at the end", moved)
    marked = B.clone(full); marked["entries"][1]["decision"] = "ALLOW"
    variant("F13", "a copy in which a refused entry has the word ALLOW written on it", marked)
    say()


def the_reader_keeps():
    say("[G] What the reader keeps")
    w, x = world()
    x.grow(); x.grow(one_axis(x)); x.grow()
    reader = w.reader()
    broken = B.clone(x.lineage); broken["entries"][0]["sdkp"][0] += 1
    handed = [("the story", x.lineage), ("a copy missing its entries", {"genesis": x.lineage["genesis"]}), ("a copy the walk refuses", broken),
              ("the word 'hello'", "hello"), ("nothing", None), ("a thing with no bytes", {"genesis": object()}), ("the story again", x.lineage)]
    out = []
    for name, thing in handed:
        verdict = reader.read(thing, x.auth, w.terrain_rules, w.peers)
        out.append(f"{name}: {verdict[0]} ({verdict[1]}) -> {len(reader.journal)}")
    saw("G1", "one reader, handed seven things in turn (verdict, then records kept so far)", "; ".join(out))
    kept = [(r["verdict"], r.get("reason"), r["lineage"] == x.id, r["story"] is not None, len(r["saw"])) for r in reader.journal]
    saw("G2", "what each kept record says (verdict, reason, names this lineage, names the bytes it was handed, holders it counts as seen)", "; ".join(map(str, kept)))
    fresh = w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)
    saw("G3", "the same story read by a reader with no history, beside the seventh reading above", f"fresh reader: {fresh}; the seventh reading: {reader.journal[-1]['verdict']}")
    quiet = w.reader()
    quiet.read(broken, x.auth, w.terrain_rules, w.peers, keep=False)
    saw("G4", "a refused copy read with keep=False", f"records kept: {len(quiet.journal)}")
    w4, y = world()
    y.grow(); y.grow()
    snaps = [h.snapshot() for h in w4.holders]
    y.grow()
    old = w4.reader(); old.read(y.lineage, y.auth, w4.terrain_rules, w4.peers)
    for n in range(40):
        old.read({"junk": n}, y.auth, w4.terrain_rules, w4.peers)
    for h, s in zip(w4.holders[:3], snaps[:3]):
        h.restore(s)
    shorter = B.cut(y.lineage, 2)
    saw("G5", "a reader reads a story, is then handed forty pieces of junk, then three holders are put back and it is shown the shorter copy",
        f"records kept {len(old.journal)}; the reader who had read before: {old.read(shorter, y.auth, w4.terrain_rules, w4.peers)}; a reader with no history: {w4.reader().read(shorter, y.auth, w4.terrain_rules, w4.peers)}")
    say()


def never_permission():
    say("[H] A refusal is a record. Does it permit or forbid anything?")
    w, x = world()
    x.grow()
    out = []
    for n in range(5):
        verdict = x.grow(one_axis(x))
        out.append(verdict[1])
    k1 = w.holders[0]
    saw("H1", "the same one-axis step granted five times over", f"gate each time: REJECT {out}; refusals held {[M.refusals(h, x.id) for h in w.holders]}; where they lie at k1: {spots(M.topography(k1, x.id))}; in dwelling {len(x.D)}")
    verdict = x.grow()
    saw("H2", "then a two-axis step, with five refusals lying behind it", f"gate: {verdict[0]} ({verdict[1]}); position {x.gate.position}; crossings {[M.volume(h, x.id) for h in w.holders]}")
    refused = next(e for e, d in zip(x.lineage["entries"], M.story(x.lineage, x.auth, w.terrain_rules, w.peers)) if d[0] == "DENY")
    k = w.ledger.pass_(seats(w), x.id, refused)
    got = k1.record(x.id, refused, ("DENY", "terrain"), next_slot(w, x))
    saw("H3", "after the tip has moved on, an old refused entry is carried to the holders again as a crossing; then put to k1 again as a refusal, naming the next slot",
        f"as a crossing: {k.state} {sorted(set(k.refused.values()))}; to k1 as a refusal: {'kept' if got[0] else 'turned away'} ({got[1]}); "
        f"refusals held before 5 each, now {[M.refusals(h, x.id) for h in w.holders]}")
    saw("H4", "the age of the lineage and the size of its topography", f"age (crossings) {M.volume(k1, x.id)}; refusals {M.refusals(k1, x.id)}; deposits {sum(M.topography(k1, x.id).values())}; "
        f"clocks read by the v0.6 module: {sum(open(M.__file__).read().count(word) for word in ('import time', 'datetime', 'time.time', 'monotonic'))}")
    say()


def tilts():
    say("[I] The same events under the two tilts")
    out = {}
    for tilt in ("alpha", "beta"):
        w, x = world(tilt)
        moves = [(1, 1), (1, 0), (0, 1), (2, 1), (0, 2), (1, 1), (3, 0), (1, 2)]
        verdicts = []
        for dx, dy in moves:
            p = x.gate.position
            verdicts.append(x.grow([p[0] + dx, p[1] + dy, 0, 0])[0][0])
        k1 = w.holders[0]
        crossed = sorted({''.join(map(str, r["trail"]["sdkp"])) for r in k1.journal[x.id] if r["trail"]["decision"] == "ALLOW"})
        denied = sorted({''.join(map(str, r["trail"]["sdkp"])) for r in k1.journal[x.id] if r["trail"]["decision"] == "DENY"})
        out[tilt] = (crossed, denied)
        saw(f"I.{tilt[0]}", f"tilt {tilt}: eight granted steps, some moving one axis (A accept, R reject): {''.join(verdicts)}",
            f"crossings lie at {crossed}; refusals lie at {denied}; places holding both kinds: {sorted(set(crossed) & set(denied)) or 'none'}")
    say()


def other_reasons():
    say("[J] Refusals for reasons other than the terrain rule")
    w, x = world()
    x.grow()
    signer = L.ExternalPrincipal(LIVE)
    seats_with_signer = [h.public for h in w.holders[:3]] + [{"id": "s1", **signer.public}]
    token = x.P.authorize(x.gate.tip, "witness_change", {"witnesses": seats_with_signer}, x.gate.position)
    a = [len(h.journal[x.id]) for h in w.holders]
    verdict = x.gate.submit_governance("witness_change", {"witnesses": seats_with_signer}, token)
    saw("J1", "the outside grants a change of holders that seats a signer",
        f"gate: {verdict[0]} ({verdict[1]}); records at holders {a} -> {[len(h.journal[x.id]) for h in w.holders]}; {at(w, x)}; "
        f"story: {' '.join(d + '(' + r + ')' for d, r in M.story(x.lineage, x.auth, w.terrain_rules, w.peers))}; a reader: {w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)}")
    token = x.P.authorize(x.gate.tip, "witness_change", {"witnesses": [h.public for h in w.holders]}, [9, 9, 9, 9])
    try:
        entry = {"kind": "witness_change", "proposal": {"witnesses": [h.public for h in w.holders]}, "sdkp": [9, 9, 9, 9], "token": token, "commit": None, "biography_hash": W.ZERO}
        entry["biography_hash"] = W.biography_hash(x.gate.tip, entry)
        got = M.judge(x.gate.state, entry, w.terrain_rules, w.peers)[:2]
    except Exception as exc:                                       # noqa: BLE001
        got = ("raised", type(exc).__name__)
    saw("J2", "a granted governance act that tries to move the position (judged directly, not carried)", str(got))
    verdict = x.grow()
    saw("J3", "an ordinary step afterwards", f"gate: {verdict[0]} ({verdict[1]}); {at(w, x)}")
    say()


def dwelling_through_a_hold():
    say("[K] Dwelling, through a HOLD")
    w, x = world()
    out = [f"{x.grow()[0]} {len(x.D)}"]
    w.holders[2].down = w.holders[3].down = True
    out.append(f"{x.grow()[0]} {len(x.D)}")
    w.holders[2].down = w.holders[3].down = False
    v = x.grow(); out.append(f"{v[0]}({v[1]}) {len(x.D)}")
    v = x.grow(); out.append(f"{v[0]}({v[1]}) {len(x.D)}")
    held = [d["sdkp"] for d in x.D._held.values()]
    saw("K1", "a step; two holders leave; a step; they return; two more steps (verdict, then how many proposals are in dwelling)",
        "; ".join(out) + f". Still in dwelling: {held}; gate's copy {len(x.lineage['entries'])} entries; {at(w, x)}")
    w2, y = world()
    y.grow()
    w2.holders[2].down = w2.holders[3].down = True
    a = y.grow(one_axis(y)); n1 = len(y.D)
    w2.holders[2].down = w2.holders[3].down = False
    b = y.grow(); n2 = len(y.D)
    c = y.grow(); n3 = len(y.D)
    saw("K2", "the same with a one-axis step held while two are away",
        f"{a[0]}({a[1]}) {n1}; {b[0]}({b[1]}) {n2}; {c[0]}({c[1]}) {n3}. Still in dwelling: {[d['sdkp'] for d in y.D._held.values()]}; {at(w2, y)}; "
        f"story: {' '.join(d + '(' + r + ')' for d, r in M.story(y.lineage, y.auth, w2.terrain_rules, w2.peers))}")
    say()


def the_schedule_that_broke():
    say("[L] The schedule that broke the first cut of v0.6, as a fixed case")
    w, x = world()
    k1, k2, k3, k4 = w.holders
    k1.down = True                                                  # away throughout
    out = [x.grow(one_axis(x))]                                     # refusal 1, kept by k2 k3 k4
    early = k2.snapshot()
    out.append(x.grow(one_axis(x)))                                 # refusal 2, kept by k2 k3 k4
    k3.down = k4.down = True
    out.append(x.grow(one_axis(x)))                                 # refusal 3: only k2 can be reached
    k2.restore(early)                                               # k2 is put back to when it held one record
    out.append(x.grow())
    alone = [len(h.journal[x.id]) for h in w.holders]
    k1.down = k3.down = k4.down = False
    out.append(x.grow())
    out.append(x.grow())
    saw("L1", "k1 away throughout. Two refusals kept by three. Then only k2 reachable: a third refusal is reserved at k2 alone. k2 is put back to when it held one record. "
              "A new proposal. Then everyone returns and two more proposals",
        "gate said: " + "; ".join(f"{v[0]} ({v[1]})" for v in out) + f". Records held while k2 was alone: {alone}. At the end: modes {[h.mode[x.id] for h in w.holders]}; "
        f"all four hold one head: {len({h.tip(x.id) for h in w.holders}) == 1}; {at(w, x)}; a reader asking all four: {w.reader().read(x.lineage, x.auth, w.terrain_rules, w.peers)}; "
        f"still in dwelling: {[d['sdkp'] for d in x.D._held.values()] or 'nothing'}")
    say()


def main():
    say("MLAA v0.6 -- the story keeps its refusals. What happens. No predictions were written for this run.")
    say(f"the outside authority's carrier: {LIVE}. holders have no keys. v0.2 sources: imported unmodified.")
    say()
    seat_table(); a_refusal(); refusal_and_reach(); turned_away(); does_it_last(); the_story_and_the_reader()
    the_reader_keeps(); never_permission(); tilts(); other_reasons(); dwelling_through_a_hold(); the_schedule_that_broke()
    say(f"lines observed: {LINES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
