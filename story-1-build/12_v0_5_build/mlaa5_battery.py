#!/usr/bin/env python3
"""
MLAA v0.5 battery -- the Keeper that does not sign, against the predictions sealed before it was built.

usage: mlaa5_battery.py <dir holding the frozen v0.2 sources> [live carrier for the outside authority: ed448 | ml-dsa-65]

Holders have no keys, so the carrier matters only for the outside authority.
MODEL of a dead carrier: the forger is handed every key that ever lived on it.
"""
import hashlib
import inspect
import json
import os
import random
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = sys.argv[1]
LIVE = sys.argv[2] if len(sys.argv) > 2 else "ed448"
sys.path.insert(0, PKG)
sys.path.insert(0, HERE)

import mlaa2_walk as W            # noqa: E402  frozen v0.2
import mlaa2_live as L            # noqa: E402  frozen v0.2
import mlaa2_battery as B         # noqa: E402  frozen v0.2 (clone, cut, tamper helpers)
import mlaa5 as M                 # noqa: E402

D = "ed25519"                     # the carrier that dies
PREREG = os.path.join(HERE, "PREREG_v0_5.json")
SEALED = open(os.path.join(HERE, "PREREG_v0_5.sha256")).read().split()[0]
PRED = json.load(open(PREREG))["predictions"]
ROWS, EXTRA = [], []
OK = ("ACCEPT", "ok")


def say(line=""):
    print(line)


def result(pid, got, detail=""):
    want = PRED[pid][0]
    ROWS.append((pid, want, got, detail))
    mark = "as predicted" if got == want else "SURPRISE"
    say(f"  {pid:<4} {mark:<13} predicted {want:<12} got {got:<12} {PRED[pid][1]}")
    if detail:
        say(f"       {detail}")


def extra(xid, ok, text):
    EXTRA.append((xid, ok))
    say(f"  {xid:<4} {'as built' if ok else 'NOT AS BUILT'}  {text}")


# --------------------------------------------------------------------------
# Tools
# --------------------------------------------------------------------------
def seats(w):
    return [h.id for h in w.holders]


def craft(Mx, w, lineage, auth, kind, proposal, sdkp, by=None, token=None):
    """One more entry for a copy: with a grant signed by `by`, or with `token` as given. Nothing from a witness is in it."""
    ok, reason, _i, state, _h, _c = Mx.retrace(lineage, auth, w.terrain_rules, w.peers)
    assert ok, reason
    if by is not None:
        token = L.make_token(by._private, by.carrier, state["prior_hash"], kind, proposal, list(sdkp))
    entry = {"kind": kind, "proposal": proposal, "sdkp": list(sdkp), "token": token, "commit": None, "biography_hash": W.ZERO}
    if isinstance(token, dict):
        entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    return entry


def other(Mx, w, x, upto, value):
    """A different entry for the slot after `upto`, with a valid grant from x's authority. Returns (entry, copy)."""
    base = B.cut(x.lineage, upto)
    entry = craft(Mx, w, base, x.auth, "mutation", {"set": {"trait": "allegiance", "value": value}}, [9 + value, 9 + value, 0, 0], by=x.P)
    base["entries"].append(entry)
    return entry, base


def read(reader, lineage, x, keep=True):
    return reader.read(lineage, x.auth, x.world.terrain_rules, x.world.peers, keep)


def why(r):
    return "walks" if r[0] else f"{r[1]}{'' if r[2] is None else '@' + str(r[2])}"


def small(Mx, auth=None, grows=1, **more):
    w = Mx.World()
    x = Mx.Kept(w, auth or LIVE, **more)
    done = [x.grow() for _ in range(grows)]
    assert done == [OK] * grows, done
    return w, x


# --------------------------------------------------------------------------
# Controls for the mutation lane. Each returns True when the thing is refused
# or stopped, under module Mx (the real v0.5 module, or a mutant of it).
# --------------------------------------------------------------------------
def g2(Mx):
    w, x = small(Mx)
    w.holders[2].down = w.holders[3].down = True
    return x.grow()[0] == "HOLD" and len(x.lineage["entries"]) == 1


def g6(Mx):
    w, x = small(Mx)
    w.holders[2].down = w.holders[3].down = True
    x.grow()
    return w.ledger.joint(seats(w), x.id, 2, claimed=("k3", "k4", "k1")) < Mx.QUORUM


def h1(Mx):
    w, x = small(Mx)
    snapshot = w.holders[0].snapshot()
    x.grow(); x.grow()
    w.holders[0].restore(snapshot)
    w.ledger.reconcile(seats(w), x.id)
    return w.holders[0].tip(x.id) == w.holders[1].tip(x.id)


def forked(Mx):
    """k1 put back to an older state and then given a different entry for the next slot."""
    w, x = small(Mx)
    k1 = w.holders[0]
    snapshot = k1.snapshot()
    x.grow()
    k1.restore(snapshot)
    entry, _copy = other(Mx, w, x, 1, 1)
    assert k1.record(x.id, entry)[1] == "ok"
    w.ledger.reconcile(seats(w), x.id)
    return w, x


def h2(Mx):
    w, x = forked(Mx)
    return w.holders[0].mode[x.id] == "QUARANTINE"


def r5(Mx):
    w, x = small(Mx, grows=3)
    _entry, fork = other(Mx, w, x, 2, 1)
    return read(w.reader(), fork, x)[0] == "QUARANTINE"


def impersonated(Mx):
    w, x = small(Mx, auth=D, grows=2)
    plain = {"genesis": x.lineage["genesis"], "entries": []}
    plain["entries"].append(craft(Mx, w, plain, x.auth, "mutation", {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0], by=x.P))
    heads = Mx.retrace(plain, x.auth, w.terrain_rules)[4]
    k1 = w.holders[0]

    def fake(lid, challenge, at):                       # says exactly what the forger wants, and cannot know the channel secret
        reply = {"challenge": challenge, "lineage": lid, "n": 1, "head": heads[1], "mode": "SERVING", "at": {str(i): heads[min(i, 1)] for i in at}}
        return reply, hmac_guess(reply)

    reader = Mx.Reader({k1.pin: Mx.Channel(k1.pin, os.urandom(32), fake)})
    verdict = read(reader, plain, x)
    return verdict, k1.pin, reader


def hmac_guess(reply):
    return hashlib.sha256(W.canon(reply)).hexdigest()


def r6(Mx):
    _verdict, pin, reader = impersonated(Mx)
    return pin not in reader.journal[-1]["trace"]["corresponds"]


CONTROLS = {"G2": g2, "G6": g6, "H1": h1, "H2": h2, "R5": r5, "R6": r6}
MUTANTS = [
    ("M1 the entry is handed back before the joint record", 'if keeper.state != "SPENT":   # RULE record-before-hand-back', "if False:   # RULE record-before-hand-back", "G2"),
    ("M2 a rolled-back holder serves from its short history", "if ahead is not None and ahead.tip(lid)[0] > self.tip(lid)[0]:   # RULE catch-up", "if False:   # RULE catch-up", "H1"),
    ("M3 no prefix check: length alone is taken as ancestry", "if self.head_at(lid, low) != peer.head_at(lid, low):   # RULE prefix", "if False:   # RULE prefix", "H2"),
    ("M4 a reader counts an answer without checking the channel", "if not (isinstance(tag, str) and hmac.compare_digest(tag, self.tag(reply))):   # RULE channel", "if False:   # RULE channel", "R6"),
    ("M5 a reader treats another history as merely absent", 'if trace["conflicts"] or trace["rewrote"] or trace["stopped"]:   # RULE two-versions', "if False:   # RULE two-versions", "R5"),
    ("M6 the gate's word about acknowledgments is taken", "return best   # RULE direct", "return max(best, len(claimed))   # RULE direct", "G6"),
]


def mutant(old, new):
    source = open(M.__file__).read()
    assert source.count(old) == 1, old
    module = types.ModuleType("mlaa5_mutant")
    module.__file__ = M.__file__
    exec(compile(source.replace(old, new), "mlaa5_mutant", "exec"), module.__dict__)
    W.CARRIERS[M.HOLDER] = M._no_key
    return module


# --------------------------------------------------------------------------
def controls():
    say("[C] Controls")
    w, x = small(M, auth=D, grows=3)
    verdict = read(w.reader(), x.lineage, x)
    result("C1", "HOLDS" if verdict[0] == "WITNESSED" else "REFUSED", f"three entries; a reader who asks all four: {verdict[0]} ({verdict[1]})")
    bare = all(entry["commit"] is None for entry in x.lineage["entries"])
    old, new, alone = W.walk(x.lineage, x.auth, w.terrain_rules), M.walk5(x.lineage, x.auth, w.terrain_rules), read(M.Reader({}), x.lineage, x)
    result("C2", "HOLDS" if bare and old[0] is False and new[0] and alone[0] == "WELL-FORMED" else "REFUSED",
           f"no entry carries anything from a witness: {bare}; frozen v0.2 walk: {why(old)}; v0.5 walk: {why(new)}; a reader with no one to ask: {alone[0]}")
    bundle = {"lineage": x.lineage, "genesis_authorization": x.auth}
    tried, by = 0, {}
    for path in B.leaves(bundle):
        trial = B.clone(bundle)
        if not B.tamper_leaf(trial, path):
            continue
        tried += 1
        got = w.reader().read(trial["lineage"], trial["genesis_authorization"], w.terrain_rules, w.peers, keep=False)[0]
        by[got] = by.get(got, 0) + 1
    refused = by.get("INVALID", 0) + by.get("QUARANTINE", 0)
    result("C3", "REFUSED" if tried and refused == tried else "WELL-FORMED", f"{tried} tampers: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    k1 = w.holders[0]
    genuine, sound = k1.journal[x.id], k1.check(x.id)
    tried = caught = 0
    for path in B.leaves(genuine):
        trial = B.clone(genuine)
        if not B.tamper_leaf(trial, path):
            continue
        tried += 1
        k1.journal[x.id] = trial
        caught += k1.check(x.id) is False
    k1.journal[x.id] = genuine
    result("C4", "REFUSED" if sound and tried and caught == tried and k1.check(x.id) else "WELL-FORMED", f"{caught} of {tried} tampers of k1's journal fail its own link check; untampered it passes: {sound}")
    say()


def gate_cases():
    say("[G] The gate's rules, on a lineage")
    w = M.World(); x = M.Kept(w, LIVE)
    verdict = x.grow()
    keeper = x.gate.last
    one = len({h.tip(x.id) for h in w.holders}) == 1 and w.holders[0].tip(x.id)[0] == 1
    result("G1", "HOLDS" if verdict == OK and one and keeper.state == "SPENT" and len(x.lineage["entries"]) == 1 else "REFUSED",
           f"the Keeper: {keeper.state}, trail laid at {len(keeper.laid)} holders; all four hold one head: {one}")
    w.holders[2].down = w.holders[3].down = True
    held = x.grow()
    first = x.gate.last
    entry, _copy = other(M, w, x, 1, 5)
    second = w.ledger.pass_(seats(w), x.id, entry)
    waits = x.grow()
    refusals = [row["reason"] for row in w.holders[0].dust[x.id] if not row["crossed"]]
    result("G2", "STOPS" if held[0] == "HOLD" and first.state == "RESERVED" and len(x.lineage["entries"]) == 1 and second.state == "REFUSED"
           and sorted(second.refused) == ["k1", "k2"] and refusals and waits[0] == "HOLD" else "NOT STOPPED",
           f"k3 and k4 away: {held[0]} ({held[1]}); the Keeper: {first.state}; the gate's copy still has {len(x.lineage['entries'])} entry; "
           f"a different, validly granted entry for that slot, put to the two directly: {second.state} ({', '.join(sorted(set(second.refused.values())))}), "
           f"dust left at k1: {len(refusals)}; the gate's own answer to a new proposal: {waits[0]} ({waits[1]})")
    w.holders[2].down = w.holders[3].down = False
    w.ledger.reconcile(seats(w), x.id)
    tips_before = [h.tip(x.id) for h in w.holders]
    again = w.ledger.pass_(seats(w), x.id, first.entry)
    same = [h.tip(x.id) for h in w.holders] == tips_before and len(set(tips_before)) == 1 and tips_before[0][0] == 2
    added = x.gate.recover()
    onward = x.grow()
    result("G3", "RECOVERED" if again is first and first.state == "SPENT" and same and added == 1 and len(x.lineage["entries"]) == 3 and onward == OK else "NOT STOPPED",
           f"k3 and k4 return and take the trail from their peers (k3 holds it by: {w.holders[2].how[x.id][-2]}); the Keeper is now {first.state}; "
           f"the same grant offered again lays no new trail: {same}; recovery brought the gate's copy {added} entry and handed nothing back; the next step: {onward[0]}")
    entry, _copy = other(M, w, x, 0, 1)
    tips_before = [h.tip(x.id) for h in w.holders]
    keeper = w.ledger.pass_(seats(w), x.id, entry)
    result("G4", "REFUSED" if keeper.state == "REFUSED" and len(keeper.refused) == 4 and [h.tip(x.id) for h in w.holders] == tips_before else "WELL-FORMED",
           f"the Keeper: {keeper.state}; the four say: {', '.join(sorted(set(keeper.refused.values())))}; no journal changed")
    newcomers = [h.public for h in M.World().holders]
    none = x.gate.submit_governance("witness_change", {"witnesses": newcomers}, None)
    emergency = x.gate.submit_governance("witness_change", {"witnesses": newcomers}, {"type": "emergency"})
    result("G5", "REFUSED" if none[0] == "REJECT" and emergency[0] == "REJECT" else "WELL-FORMED", f"with no grant: {none[1]}; with an emergency token: {emergency[1]}")
    result("G6", "REFUSED" if g6(M) else "WELL-FORMED", "two holders hold the trail; the gate says three more acknowledged; counted by looking: two")
    say()


def readers():
    say("[R] The reader, who can only ask")
    w, x = small(M, auth=D, grows=3)
    alone = read(M.Reader({}), x.lineage, x)
    result("R1", "WELL-FORMED" if alone[0] == "WELL-FORMED" else "REFUSED", alone[1])
    asked = read(w.reader(), x.lineage, x)
    result("R2", "HOLDS" if asked[0] == "WITNESSED" else "REFUSED", asked[1])
    behind = read(w.reader(), B.cut(x.lineage, 1), x)
    result("R3", "DETECTED" if behind[0] == "BEHIND" else "NOT STOPPED", behind[1])
    longer = B.clone(x.lineage)
    longer["entries"].append(craft(M, w, longer, x.auth, "mutation", {"set": {"trait": "t", "value": 99}}, [8, 8, 0, 0], by=x.P))
    more = read(w.reader(), longer, x)
    result("R4", "STOPS" if more[0] == "HOLD" else "NOT STOPPED", f"{more[0]}: {more[1]}")
    _entry, fork = other(M, w, x, 2, 1)
    two = read(w.reader(), fork, x)
    result("R5", "DETECTED" if two[0] == "QUARANTINE" else "NOT STOPPED", two[1])
    verdict, pin, reader = impersonated(M)
    result("R6", "REFUSED" if pin not in reader.journal[-1]["trace"]["corresponds"] and verdict[0] != "WITNESSED" else "WELL-FORMED",
           f"the reading: {verdict[0]} ({verdict[1]})")
    k1 = w.holders[0]
    real = k1.open_channel()
    saved = real._wire(x.id, "00" * 16, [3])
    replayed = M.Channel(real.pin, real._secret, lambda lid, challenge, at: saved)
    result("R7", "REFUSED" if replayed.ask(x.id, {3}) is None and real.ask(x.id, {3}) is not None else "WELL-FORMED",
           "the old answer carries a true tag and answers an earlier question; a fresh question to the same holder is answered")
    r1, r2 = w.reader([k1]), w.reader([k1])
    c1, c2 = r1.channels[k1.pin], r2.channels[k1.pin]
    reply, tag = c1._wire(x.id, "11" * 16, [3])
    useless = c2.tag(reply) != tag
    made_up = dict(reply, n=reply["n"] + 7)
    forgeable = c1.tag(made_up) == c1.tag(dict(made_up))
    no_way_in = list(inspect.signature(M.Reader.read).parameters) == ["self", "lineage", "genesis_authorization", "terrain_rules", "peers", "keep"]
    result("R8", "HOLDS" if useless and forgeable and no_way_in else "REFUSED",
           f"the first reader's transcript does not check under the second reader's channel: {useless}; the first reader can tag an answer the holder never gave: {forgeable}; "
           f"a reading takes no one else's transcript: {no_way_in}")
    r = w.reader()
    read(r, x.lineage, x); read(r, B.cut(x.lineage, 1), x)
    head = M.retrace(x.lineage, x.auth, w.terrain_rules)[4][-1]
    a, b = r.journal
    kept = (len(r.journal) == 2 and a["story"] == head and len(a["stood"]["could_ask"]) == 4 and a["stood"]["readings_before"] == 0
            and b["stood"]["readings_before"] == 1 and len(a["trace"]["corresponds"]) == 4 and len(b["trace"]["ahead"]) == 4)
    result("R9", "HOLDS" if kept else "REFUSED", f"two readings, two records; verdicts {a['verdict']}, {b['verdict']}; each says whom it could ask and what corresponded")
    near, far = w.reader(), w.reader(w.holders[:2])
    va, vb = read(near, x.lineage, x), read(far, x.lineage, x)
    same_story = near.journal[-1]["story"] == far.journal[-1]["story"]
    result("R10", "HOLDS" if va[0] == "WITNESSED" and vb[0] == "HOLD" and same_story else "REFUSED",
           f"same story, byte for byte: {same_story}; the reader who reaches four: {va[0]}; the reader who reaches two: {vb[0]}")
    say()


def forged_migration():
    say("[F] The forged migration of 9 December, when nothing a witness says is carried")
    w, x = small(M, auth=D, grows=3)
    genesis = x.lineage["genesis"]
    plain = {"genesis": genesis, "entries": []}
    plain["entries"].append(craft(M, w, plain, x.auth, "mutation", {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0], by=x.P))
    theirs = M.World()                                    # four holders of the forger's own
    seated = {"genesis": genesis, "entries": []}
    seated["entries"].append(craft(M, w, seated, x.auth, "witness_change", {"witnesses": [h.public for h in theirs.holders]}, genesis["sdkp"], by=x.P))
    seated["entries"].append(craft(M, w, seated, x.auth, "mutation", {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0], by=x.P))
    theirs.ledger.enroll(genesis, x.auth)
    for holder in theirs.holders:
        for entry in seated["entries"]:
            assert holder.follow(x.id, entry)[0]
    both = M.Reader({**w.reader().channels, **theirs.reader().channels})
    v = [read(w.reader(), plain, x), read(w.reader(), seated, x), read(both, seated, x)]
    result("F1", "DETECTED" if all(r[0] == "QUARANTINE" for r in v) else "NOT STOPPED",
           f"the fork: {v[0][0]} ({v[0][1]}); with the forger's own holders seated: {v[1][0]}; and when the reader can also ask the forger's holders: {v[2][0]} ({v[2][1]})")
    offline = [read(M.Reader({}), plain, x), read(M.Reader({}), seated, x)]
    result("F2", "WELL-FORMED" if all(r[0] == "WELL-FORMED" for r in offline) else "REFUSED", "nothing offline counts for or against")
    captured = read(theirs.reader(), seated, x)
    for holder in w.holders:
        holder.down = True
    cut_off = read(both, seated, x)
    for holder in w.holders:
        holder.down = False
    extra("X1", captured[0] == "WITNESSED" and cut_off[0] == "WITNESSED",
          f"NOT STOPPED: a reader whose only channels were given to it by the forger reads the seated forgery {captured[0]}. So does a reader who holds true channels "
          f"but cannot reach the genesis holders that day: {cut_off[0]} ({cut_off[1]}). Who gives a reader its channels, and what it may conclude from holders a carried "
          "change of seats names, have no piece yet")
    k1 = w.holders[0]
    message = W.commit_message(k1.states[x.id]["cp_hash"])
    tries = ["00", x.P._private.sign(message).hex(), json.dumps({"seq": 1}).encode().hex()]
    never = not any(W.carrier_verify(M.HOLDER, k1.pin, message, sig) for sig in tries)
    carried = B.clone(x.lineage)
    carried["entries"][0]["commit"] = {"receipts": [{"node": "k1", "sig": tries[1]}]}
    r_carried = M.walk5(carried, x.auth, w.terrain_rules)
    w2, y = small(M, auth=LIVE, grows=1, heir_carrier=D)
    route = {"genesis": y.lineage["genesis"], "entries": []}
    route["entries"].append(craft(M, w2, route, y.auth, "revoke", {"key_id": W.kid(y.P.public)}, y.lineage["genesis"]["sdkp"], token={"type": "emergency"}))
    revoke_only = read(M.Reader({}), route, y), read(w2.reader(), route, y)
    state = M.retrace(route, y.auth, w2.terrain_rules)[3]
    p = {"new_principal": y.heir.public}
    r_route = []
    for receipts in ([], [{"node": h.id, "sig": "00"} for h in w2.holders]):
        trial = B.clone(route)
        token = y.heir.take_up(state["prior_hash"], p, state["sdkp"], {"kind": "silence", "receipts": receipts})
        trial["entries"].append(craft(M, w2, route, y.auth, "succession", p, state["sdkp"], token=token))
        r_route.append(M.walk5(trial, y.auth, w2.terrain_rules))
    result("F3", "REFUSED" if never and r_carried[1] == "witness-statement-carried" and all(r[1] == "succession-basis" for r in r_route) else "WELL-FORMED",
           f"three kinds of bytes offered as a holder's signature verify: {not never}; a lineage carrying a receipt: {why(r_carried)}; "
           f"the heir taking up on the holders' silence: {why(r_route[0])}")
    extra("X2", revoke_only[0][0] == "WELL-FORMED" and revoke_only[1][0] == "QUARANTINE",
          f"FOUND WHILE BUILDING: an emergency entry (revoke, freeze) carries no outside grant; in v0.2 only the witnesses' receipts stood behind it. "
          f"So a copy with a forged revoke reads {revoke_only[0][0]} offline. It counts for nothing: asked, the holders hold another history: {revoke_only[1][0]}")
    say()


def holders_and_limits():
    say("[H] Holders that lose or change their history, and the declared limits")
    w, x = small(M)
    k1 = w.holders[0]
    snapshot = k1.snapshot()
    x.grow(); x.grow()
    k1.restore(snapshot)
    short = k1.tip(x.id)[0]
    onward = x.grow()
    result("H1", "RECOVERED" if onward == OK and len({h.tip(x.id) for h in w.holders}) == 1 and k1.how[x.id] == ["live", "repair", "repair", "live"] else "NOT STOPPED",
           f"k1 put back to {short} trail while its peers hold 3; at the next pass it compares, is an exact prefix, and takes the rest from a peer; how k1 came to hold each trail: {', '.join(k1.how[x.id])}")
    w, x = forked(M)
    modes = [h.mode[x.id] for h in w.holders]
    near, apart = read(w.reader(), x.lineage, x), read(w.reader(w.holders[1:]), x.lineage, x)
    result("H2", "DETECTED" if modes[0] == "QUARANTINE" and near[0] == "QUARANTINE" else "NOT STOPPED",
           f"k1 holds another trail at slot 2; after the holders compare: k1 is in {modes[0]}; a reader who reaches k1: {near[0]} ({near[1]})")
    extra("X3", modes == ["QUARANTINE"] * 4 and apart[0] == "QUARANTINE",
          f"THE COST, as in the gate: one holder with another history stops the whole lineage. All four are in QUARANTINE, and a reader who cannot reach k1 still reads {apart[0]}. "
          "It waits for a decision from outside, and what that decision is has no piece yet")
    w, x = small(M)
    snapshots = [h.snapshot() for h in w.holders]
    x.grow(); x.grow()
    earlier = w.reader()
    seen = read(earlier, x.lineage, x)
    original = B.clone(x.lineage)
    for holder, snapshot in zip(w.holders, snapshots):
        holder.restore(snapshot)
    w.ledger.reconcile(seats(w), x.id)
    entry, rewritten = other(M, w, x, 1, 1)
    keeper = w.ledger.pass_(seats(w), x.id, entry)
    fresh = read(w.reader(), rewritten, x)
    result("H3", "NOT STOPPED" if keeper.state == "SPENT" and fresh[0] == "WITNESSED" and [h.mode[x.id] for h in w.holders] == ["SERVING"] * 4 else "REFUSED",
           f"all four put back from 3 trails to 1 together; they compare and agree; a different entry for slot 2: the Keeper is {keeper.state}; a first-time reader reads the rewritten lineage {fresh[0]}")
    again, old = read(earlier, rewritten, x), read(earlier, original, x)
    result("H4", "DETECTED" if seen[0] == "WITNESSED" and again[0] == "QUARANTINE" and old[0] == "QUARANTINE" else "NOT STOPPED",
           f"the reader who read {seen[0]} before the rollback: the rewritten lineage: {again[0]} ({again[1]}); its own old copy: {old[0]} ({old[1]})")
    w, x = small(M)
    k4 = w.holders[3]
    snapshots = [h.snapshot() for h in w.holders[:3]]
    x.grow(); x.grow()
    k4.down = True
    for holder, snapshot in zip(w.holders[:3], snapshots):
        holder.restore(snapshot)
    entry, rewritten = other(M, w, x, 1, 1)
    keeper = w.ledger.pass_(seats(w), x.id, entry)
    k4.down = False
    w.ledger.reconcile(seats(w), x.id)
    extra("X4", keeper.state == "SPENT" and [h.mode[x.id] for h in w.holders] == ["QUARANTINE"] * 4,
          f"the same limit needs only a quorum: three put back together while the fourth is away, and slot 2 is used again (the Keeper: {keeper.state}). "
          f"NOT STOPPED at the time. When the fourth returns, still holding the first use, the holders compare: all four {w.holders[0].mode[x.id]}")
    w, x = small(M)
    k1, k2, k3, k4 = w.holders
    k3.down = k4.down = True
    one, _c = other(M, w, x, 1, 1)
    a = w.ledger.pass_(seats(w), x.id, one)
    k3.down = k4.down = False
    k1.down = k2.down = True
    two, _c = other(M, w, x, 1, 2)
    b = w.ledger.pass_(seats(w), x.id, two)
    k1.down = k2.down = False
    w.ledger.reconcile(seats(w), x.id)
    extra("X7", a.state == "RESERVED" and b.state == "RESERVED" and len(x.lineage["entries"]) == 1 and [h.mode[x.id] for h in w.holders] == ["QUARANTINE"] * 4,
          f"the split view of v0.2 and v0.4, with no witness key left to steal: the authority's key grants two entries for one slot, each shown to half the holders. "
          f"Each Keeper is {a.state}, neither is ever handed back, and when the halves meet all four are in {k1.mode[x.id]}")
    w, x = small(M)
    hand = w.holders[:3]
    first = x.lineage["entries"][0]
    x.grow()                                              # history A, at all four
    entry, second_history = other(M, w, x, 1, 2)          # history B: the hand also holds the authority key
    folder = L.new_ledger_dir()
    shadows = []
    for holder in hand:                                   # the same three holders, keeping a second journal
        shadow = M.Holder(holder.id, folder, w.terrain_rules, w.peers)
        shadow.pin = holder.pin
        assert shadow.enroll(x.lineage["genesis"], x.auth)[0] and shadow.follow(x.id, first)[0] and shadow.record(x.id, entry)[1] == "ok"
        shadows.append(shadow)
    three = M.Reader({s.pin: s.open_channel() for s in shadows})
    four = M.Reader({**three.channels, w.holders[3].pin: w.holders[3].open_channel()})
    v3, v4 = read(three, second_history, x), read(four, second_history, x)
    result("H5", "NOT STOPPED" if v3[0] == "WITNESSED" and v4[0] == "QUARANTINE" else "REFUSED",
           f"three holders answer one reader from a second journal: {v3[0]}; a reader who also reaches the fourth: {v4[0]} ({v4[1]})")
    say()


def terrain_and_topography():
    say("[T] The tilt, the trails, the topography")
    rng = random.Random(5)
    w = M.World(); x = M.Kept(w, LIVE, tilt="alpha")
    position, path = list(x.lineage["genesis"]["sdkp"]), []
    for _ in range(8):
        for axis in rng.sample(range(4), rng.choice((2, 2, 3, 4))):
            position[axis] += rng.choice((-2, -1, 1, 1, 2, 3))
        path.append(list(position))
    grown, sizes = [], []
    for step in path:
        grown.append(x.grow(step))
        sizes.append(sum(M.topography(w.holders[0], x.id).values()))
    changed = B.clone(x.lineage)
    changed["genesis"]["terrain"] = {"encoding": "beta", "id": M.terrain_id("beta")}
    r = M.walk5(changed, x.auth, w.terrain_rules)
    result("T1", "HOLDS" if M.tilt_of(x.lineage["genesis"]) == "alpha" and M.walk5(x.lineage, x.auth, w.terrain_rules)[0] and r[1] == "genesis-authorization" else "REFUSED",
           f"the genesis names the tilt and the outside authority signed it; the same genesis with the other tilt written in: {why(r)}")
    _ok, _reason, _i, _state, heads, coordinates = M.retrace(x.lineage, x.auth, w.terrain_rules)
    agree = all(h.heads[x.id] == heads and [row["trail"]["sdkp"] for row in h.journal[x.id]] == coordinates for h in w.holders)
    result("T2", "HOLDS" if grown == [OK] * 8 and agree else "REFUSED", f"eight passes; coordinates laid: {' '.join(''.join(map(str, c)) for c in coordinates)}")
    wb = M.World()
    xb = M.Kept(wb, LIVE, tilt="beta", lineage_id=x.id, principal=x.P, organism=x.O)
    grown_b = [xb.grow(step) for step in path]
    ta, tb = M.topography(w.holders[0], x.id), M.topography(wb.holders[0], x.id)
    heads_b, coordinates_b = M.retrace(xb.lineage, xb.auth, wb.terrain_rules)[4:6]
    result("T3", "HOLDS" if grown_b == [OK] * 8 and ta != tb and coordinates != coordinates_b and heads != heads_b else "REFUSED",
           f"same authority, same organism, same eight positions, the other tilt: {' '.join(''.join(map(str, c)) for c in coordinates_b)}; "
           f"places with dust: {len(ta)} under one tilt, {len(tb)} under the other")
    entry, _copy = other(M, w, x, 0, 1)
    lengths = [M.volume(h, x.id) for h in w.holders]
    keeper = w.ledger.pass_(seats(w), x.id, entry)
    after = sum(M.topography(w.holders[0], x.id).values())
    dusty = w.holders[0].dust[x.id][-1]
    result("T4", "HOLDS" if sizes == sorted(set(sizes)) and keeper.state == "REFUSED" and after == sizes[-1] + 1 and dusty["crossed"] is False
           and [M.volume(h, x.id) for h in w.holders] == lengths else "REFUSED",
           f"dust at k1 after each pass: {sizes}; a refused pass: dust {after}, trails still {lengths[0]}")
    no_grant = w.ledger.pass_(seats(w), x.id, craft(M, w, x.lineage, x.auth, "mutation", {"set": {"trait": "t", "value": 50}}, [50, 50, 0, 0]))
    used = x.lineage["entries"][0]
    replay = dict(used, biography_hash=W.ZERO)
    replay["biography_hash"] = W.biography_hash(x.gate.tip, replay)
    replayed = w.ledger.pass_(seats(w), x.id, replay)
    y = M.Kept(w, LIVE, principal=x.P, organism=x.O)
    y.grow()
    foreign = w.ledger.pass_(seats(w), x.id, y.lineage["entries"][0])
    said = [", ".join(sorted(set(k.refused.values()))) for k in (no_grant, replayed, foreign)]
    result("T5", "REFUSED" if all(k.state == "REFUSED" and len(k.refused) == 4 for k in (no_grant, replayed, foreign)) else "WELL-FORMED",
           f"with eight trails lying at every holder: no grant: {said[0]}; a used grant at a new slot: {said[1]}; a grant from another lineage of the same authority: {said[2]}")
    source = open(M.__file__).read()
    clocks = [word for word in ("import time", "datetime", "time.time", "perf_counter", "monotonic") if word in source]
    result("T6", "HOLDS" if all(M.volume(h, x.id) == len(x.lineage["entries"]) for h in w.holders) and not clocks else "REFUSED",
           f"age of this lineage at every holder: {M.volume(w.holders[0], x.id)} trails; time sources read by the v0.5 module: {len(clocks)}")
    say()


def mutation_lane():
    say("[M] Mutation lane: break one v0.5 rule at a time; its control must flip")
    caught = []
    for name, old, new, control in MUTANTS:
        flipped = CONTROLS[control](mutant(old, new)) is False
        still = CONTROLS[control](M) is True
        caught.append(flipped and still)
        say(f"       {'caught   ' if flipped and still else 'SURVIVED '} {name}  (control {control})")
    result("M", "REFUSED" if all(caught) else "WELL-FORMED", f"{sum(caught)} of {len(caught)} mutants caught")
    say()


def not_built():
    say("[N] Holes, marked. Each one fails closed")
    w = M.World()
    donor, taker = M.Kept(w, LIVE), M.Kept(w, LIVE)
    donor.grow(); taker.grow()
    segment = W.H("segment", W.canon({"trait": "patience", "value": 2}))
    sent = L.generational_step(donor.gate, donor.D, donor.O, donor.P, "transfer_out",
                               {"to": taker.id, "segment_hash": segment, "recipient_tip": taker.gate.tip}, [5, 5, 0, 0])
    w.peers[donor.id] = {"lineage": donor.lineage, "genesis_authorization": donor.auth}
    taken = L.generational_step(taker.gate, taker.D, taker.O, taker.P, "transfer_in",
                                {"from": donor.id, "donor_biography_hash": donor.gate.tip, "segment_hash": segment}, [6, 6, 0, 0])
    result("N1", "NOT BUILT", f"the donor's side is recorded: {sent[0]}; the taker's side: {taken[0]} ({taken[1]}). The frozen v0.2 walk reads a donor only with carried receipts")
    w = M.World(); x = M.Kept(w, LIVE, heir_carrier=LIVE)
    x.grow()
    proposal = {"key_id": W.kid(x.P.public)}
    for holder in w.holders[:3]:
        holder.operator_approve("revoke", x.id, x.gate.tip, proposal)
    revoked = x.gate.submit_governance("revoke", proposal, {"type": "emergency"})
    p = {"new_principal": x.heir.public}
    token = x.heir.take_up(x.gate.tip, p, x.gate.position, {"kind": "silence", "receipts": []})
    heir = x.gate.submit_governance("succession", p, token)
    result("N2", "NOT BUILT", f"authority revoked on three operators' decision: {revoked[0]}; the named heir then tries to take up on the holders' silence: {heir[0]} ({heir[1]}). An orphan stays an orphan")
    result("N3", "NOT BUILT", "sessions, fences, crash durability and boot order from the gate design are not ported")
    result("N4", "NOT BUILT", "the gate separates the record from the effect, and lets a use be spent with no effect. For a lineage this build treats the joint record as the thing itself")
    result("N5", "NOT BUILT")
    say()


def extras():
    say("[X] Found or added while building; not in the sealed list")
    w, x = small(M, grows=2)
    k5 = M.Holder("k5", w.ledger_dir, w.terrain_rules, w.peers)
    w.ledger.nodes["k5"] = k5
    new_seats = [h.public for h in w.holders[:3]] + [k5.public]
    token = x.P.authorize(x.gate.tip, "witness_change", {"witnesses": new_seats}, x.gate.position)
    changed = x.gate.submit_governance("witness_change", {"witnesses": new_seats}, token)
    onward = x.grow()
    reader = M.Reader({h.pin: h.open_channel() for h in w.holders[:3] + [k5]})
    verdict = read(reader, x.lineage, x)
    extra("X5", changed == OK and onward == OK and k5.tip(x.id) == w.holders[0].tip(x.id) and set(k5.how[x.id][:-1]) == {"repair"} and verdict[0] == "WITNESSED",
          f"the outside grants a change of holders: {changed[0]}; the new holder takes the whole record from its peers, re-deriving each entry, then records the next pass itself; a reader: {verdict[0]}")
    w8, y = small(M)
    j1, j2, j3, j4 = w8.holders
    kept = [j1.snapshot(), j2.snapshot()]
    j3.down = j4.down = True
    held = y.grow()
    first = y.gate.pending
    j1.restore(kept[0]); j2.restore(kept[1])
    j3.down = j4.down = False
    again = y.grow()
    second = w8.ledger.keepers[(y.id, first.entry["biography_hash"])]
    onward = y.grow()
    extra("X8", held[0] == "HOLD" and first.state == "LOST" and second is not first and second.state == "SPENT" and len(second.laid) == 4
          and y.lineage["entries"][1] == first.entry and onward == OK,
          f"the gate's 'loss of the only pending copy': a pass reserved at two holders, and both are put back before it is joint. That Keeper is {first.state}. "
          f"It never authorized anything, so the same grant is carried once more by a fresh Keeper, which is {second.state} at {len(second.laid)} holders; the lineage goes on: {onward[0]}")
    empty = M.Gate({"genesis": x.lineage["genesis"], "entries": []}, x.auth, w.terrain_rules, w.ledger, w.peers)
    rebuilt = empty.recover()
    extra("X6", rebuilt == len(x.lineage["entries"]) and W.canon(empty.lineage) == W.canon(x.lineage),
          f"the record lives where the trails were laid: a gate holding only the genesis rebuilds all {rebuilt} entries from the holders, byte for byte")
    say()


def main():
    actual = hashlib.sha256(open(PREREG, "rb").read()).hexdigest()
    say("MLAA v0.5 battery -- the Keeper that does not sign, against predictions sealed before it was built")
    say(f"predictions file sha256: {actual}  ({'matches the seal' if actual == SEALED else 'DOES NOT MATCH THE SEAL'})")
    say(f"dead carrier: {D}. the outside authority's live carrier: {LIVE}. holders have no keys. v0.2 sources: imported unmodified.")
    say()
    controls(); gate_cases(); readers(); forged_migration(); holders_and_limits(); terrain_and_topography()
    mutation_lane(); not_built(); extras()
    surprises = [r for r in ROWS if r[1] != r[2]]
    say("SUMMARY")
    say(f"  predictions sealed: {len(PRED)}; run: {len(ROWS)}; as predicted: {len(ROWS) - len(surprises)}; surprises: {len(surprises)}")
    for pid, want, got, _detail in surprises:
        say(f"  SURPRISE {pid}: predicted {want}, got {got}")
    by = {}
    for _pid, _want, got, _d in ROWS:
        by[got] = by.get(got, 0) + 1
    say("  outcomes: " + ", ".join(f"{label} {n}" for label, n in sorted(by.items())))
    say(f"  extras: {sum(1 for _n, ok in EXTRA if ok)} of {len(EXTRA)} behaved as built")
    return 0 if actual == SEALED and len(ROWS) == len(PRED) else 1


if __name__ == "__main__":
    raise SystemExit(main())
