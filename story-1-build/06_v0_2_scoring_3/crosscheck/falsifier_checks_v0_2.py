#!/usr/bin/env python3
"""Three verifiers side by side on MLAA v0.2, and ChatGPT's Round 2 claims built with real keys.

Verifiers
  builder   the frozen v0.2 reference walk (Claude)
  blind     the third-party blind seat's verifier (ML-DSA primitive swapped, nothing else)
  chatgpt   ChatGPT's frozen Round 1 verifier, unmodified

ChatGPT's Round 2 used clauses, supplied cases and arithmetic, and built no new
lineages. This script builds the lineages its arguments describe.

usage: falsifier_checks_v0_2.py <v0.2 sources> <blind mlaa_verifier.py> <chatgpt verifier.py>
                                <forged_migration.py> <third_verifier_v0_2.py> [era-2 carrier]
"""
import importlib.util
import sys

PKG, BLIND, CHATGPT, FM_PATH, TV_PATH = sys.argv[1:6]
ERA2 = sys.argv[6] if len(sys.argv) > 6 else "ed448"
sys.path.insert(0, PKG)

from cryptography.hazmat.primitives.asymmetric import mldsa   # noqa: E402
import mlaa2_walk as W            # noqa: E402
import mlaa2_live as L            # noqa: E402
import mlaa2_reference as R       # noqa: E402
import mlaa2_battery as B         # noqa: E402


def load(name, path, argv=None):
    saved = sys.argv
    if argv is not None:
        sys.argv = argv
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = saved


TV = load("third_verifier", TV_PATH, argv=[TV_PATH, PKG, BLIND, FM_PATH, ERA2])   # loads the blind verifier + shim
BV, FM = TV.BV, TV.FM
CG = load("chatgpt_verifier", CHATGPT)
TERRAIN = W.TerrainRules(min_axes=2)
D, LIVE = "ed25519", ERA2
RET = ["ed25519"]


def say(line=""):
    print(line)


def v_builder(lineage, auth, peers, retired=()):
    ok, _reason, index = W.walk(lineage, auth, TERRAIN, peers, retired=frozenset(retired))
    return ok, index


def v_blind(lineage, auth, peers, retired=()):
    ok, index, _reason = TV.blind(lineage, auth, peers, retired)
    return ok, index


def v_chatgpt(lineage, auth, peers, retired=()):
    try:
        return CG.walk(lineage, auth, 2, peers or {}, list(retired))
    except Exception as exc:
        return None, "CRASH " + type(exc).__name__


VERIFIERS = (("builder", v_builder), ("blind", v_blind), ("chatgpt", v_chatgpt))


def show(v):
    if v[0] is None:
        return str(v[1])
    return "VALID" if v[0] else f"INVALID at {'genesis' if v[1] is None else v[1]}"


def three(label, lineage, auth, peers, retired=()):
    got = [(name, fn(lineage, auth, peers, retired)) for name, fn in VERIFIERS]
    first = got[0][1]
    agree = all(g[1][0] == first[0] and (first[0] or g[1][1] == first[1]) for g in got)
    say(f"  {label}")
    say("      " + " | ".join(f"{name}: {show(v)}" for name, v in got) + f"   -> {'ALL AGREE' if agree else 'DISAGREE'}")
    return got, agree


def both3(label, lineage, auth, peers, retired=()):
    """Stand-in for third_verifier.both so its probes P1-P10 run three ways."""
    got, agree = three(label, lineage, auth, peers, retired)
    return (got[0][1][0], got[0][1][1], ""), (got[1][1][0], got[1][1][1], ""), agree


TV.both, TV.say = both3, say


# ---------------------------------------------------------------- 1. tamper sweep, three ways
def sweep(r):
    say("[1] Single-value tamper sweep, three verifiers")
    fine = True
    for name, lineage, auth in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth)):
        bundle = {"lineage": lineage, "genesis_authorization": auth}
        tried = same = 0
        refused = {n: 0 for n, _ in VERIFIERS}
        for path in B.leaves(bundle):
            trial = B.clone(bundle)
            if not B.tamper_leaf(trial, path):
                continue
            tried += 1
            got = [fn(trial["lineage"], trial["genesis_authorization"], r.peers) for _, fn in VERIFIERS]
            for (n, _), g in zip(VERIFIERS, got):
                refused[n] += g[0] is False
            same += all(g[0] == got[0][0] and g[1] == got[0][1] for g in got)
        say(f"  lineage {name}: {tried} tampers; refused by " + ", ".join(f"{n} {c}" for n, c in refused.items()) + f"; same refusing entry across all three on {same}")
        fine = fine and all(c == tried for c in refused.values()) and same == tried
    say()
    return fine


# ---------------------------------------------------------------- 2. ChatGPT's Round 2 claims, built
def real_receipt_entry(x, kind, proposal, sdkp, token, forged_signers, honest_node):
    """An entry at x's tip carrying forged receipts for `forged_signers` plus ONE
    receipt obtained from a real, honest witness node by asking it directly."""
    state = B.forced_state(x.lineage, x.auth)
    entry = {"kind": kind, "proposal": proposal, "sdkp": list(sdkp), "token": token, "commit": None, "biography_hash": W.ZERO}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    receipt, why = honest_node.commit(x.id, entry)
    cp_hash = B.forced_step(state, entry)["cp_hash"]
    entry["commit"] = {"receipts": B.receipts_by(forged_signers, cp_hash) + ([receipt] if receipt else [])}
    return entry, why


def claims():
    say("[2] ChatGPT's Round 2 claims about Assembly section 6, built with real keys")
    out = {}

    say(" Q1  'k <= 1: nothing changes' REFUTED by availability: one seat on the dead carrier, and the tip")
    say("     happened to be signed by exactly three witnesses, that seat among them. No one is dishonest.")
    x = FM.Lineage([D, LIVE, LIVE, LIVE]); x.grow()
    x.nodes[3].down = True
    v = x.grow()
    signers = sorted(rc["node"] for rc in x.lineage["entries"][-1]["commit"]["receipts"])
    say(f"      last entry accepted by the gate: {v[0]}; signed by {', '.join(signers)} (w1 is the dead-carrier seat)")
    three("that lineage, nothing retired", x.lineage, x.auth, x.peers)
    out["Q1"] = three("the SAME lineage, dead carrier retired", x.lineage, x.auth, x.peers, RET)

    say(" Q2  'k = 2: the fork cannot be made' REFUTED: two seats and the authority key on the dead carrier.")
    say("     The forger shows its entry to ONE live witness; the real authority's entry reaches the other.")
    x = FM.Lineage([D, D, LIVE, LIVE]); x.grow()
    stolen = [n for n in x.nodes if n.carrier == D]
    parent = B.clone(x.lineage)
    p, pos = {"set": {"trait": "allegiance", "value": 1}}, [7, 7, 0, 0]
    token = L.make_token(x.P._private, x.P.carrier, B.tip_of(x.lineage, x.auth), "mutation", p, pos)
    entry, why = real_receipt_entry(x, "mutation", p, pos, token, stolen, x.nodes[2])
    forged = B.clone(parent); forged["entries"].append(entry)
    say(f"      live witness w3, asked directly, signs the forger's entry: {why}")
    v = x.grow()
    signers = sorted(rc["node"] for rc in x.lineage["entries"][-1]["commit"]["receipts"])
    say(f"      the real authority's next entry, through the gate: {v[0]}; signed by {', '.join(signers)}")
    same_slot = len(forged["entries"]) == len(x.lineage["entries"]) and forged["entries"][-1]["biography_hash"] != x.lineage["entries"][-1]["biography_hash"]
    say(f"      two different entries at the same slot, same parent: {same_slot}")
    a = three("history 1: the forger's entry (receipts: two forged + live w3)", forged, x.auth, x.peers)
    b = three("history 2: the real authority's entry (receipts: three real witnesses)", x.lineage, x.auth, x.peers)
    say(f"      v0.2 audit, witnesses consulted: history 1 {L.audit(forged, x.auth, x.terrain, x.peers, x.registry)[0]}, history 2 {L.audit(x.lineage, x.auth, x.terrain, x.peers, x.registry)[0]}")
    out["Q2"] = (a, b, same_slot)

    say(" Q3  'Moving one seat and writing one more entry re-seals the whole history' REFUTED as universal:")
    say("     all four seats began on the dying carrier, and ONE is moved.")
    x = FM.Lineage([D, D, D, D]); x.grow()
    fresh = L.WitnessNode("m1", LIVE, x.ledger_dir, x.terrain, x.peers)
    fresh.catch_up(x.lineage, x.auth)
    x.pcl.nodes["m1"], x.registry["m1"] = fresh, fresh
    p = {"witnesses": [fresh.public] + [n.public for n in x.nodes[1:]]}
    x.gate.submit_governance("witness_change", p, x.P.authorize(x.gate.tip, "witness_change", p, x.gate.position))
    x.grow()
    out["Q3"] = three("4+0, one seat moved, one more entry, dead carrier retired", x.lineage, x.auth, x.peers, RET)

    say(" Q4  the donor's export under retirement: ChatGPT read 'these same rules' as covering the donor;")
    say("     the builder and the blind seat did not. Recipient: four live seats. Donor: 2+2.")
    donor = FM.Lineage([D, D, LIVE, LIVE], auth_carrier=LIVE)
    rec = FM.Lineage([LIVE, LIVE, LIVE, LIVE], auth_carrier=LIVE)
    donor.grow(); rec.grow()
    seg = W.H("segment", W.canon({"trait": "patience", "value": 2}))
    L.generational_step(donor.gate, donor.D, donor.O, donor.P, "transfer_out", {"to": rec.id, "segment_hash": seg, "recipient_tip": rec.gate.tip}, [5, 5, 0, 0])
    rec.peers[donor.id] = {"lineage": donor.lineage, "genesis_authorization": donor.auth}
    v = L.generational_step(rec.gate, rec.D, rec.O, rec.P, "transfer_in", {"from": donor.id, "donor_biography_hash": donor.gate.tip, "segment_hash": seg}, [6, 6, 0, 0])
    say(f"      recipient's import accepted by its gate and witnesses: {v[0]}")
    three("the recipient, nothing retired", rec.lineage, rec.auth, rec.peers)
    out["Q4"] = three("the recipient, dead carrier retired (its own tip: four live receipts)", rec.lineage, rec.auth, rec.peers, RET)

    say(" Q5  'C5's full four-role disjointness is checked' REFUTED: authority and heir list")
    s = B.Small(ERA2, designate=False)
    p = {"successors": [s.P.public]}
    alt = B.clone(s.lineage)
    B.craft(alt, s.auth, "succession_constitution", p, s.gate.position, L.make_token(s.P._private, s.P.carrier, B.tip_of(alt, s.auth), "succession_constitution", p, s.gate.position), s.nodes)
    q5a = three("the authority names ITSELF as its own heir", alt, s.auth, s.peers)
    prop = {"new_principal": s.P.public}
    tip = B.tip_of(alt, s.auth)
    basis = {"kind": "handoff", "sig": s.P._private.sign(W.handoff_message(W.binding_for(tip, "succession", prop, s.gate.position))).hex()}
    B.craft(alt, s.auth, "succession", prop, s.gate.position, s.P.take_up(tip, prop, s.gate.position, basis), s.nodes)
    q5b = three("...and then hands over to itself", alt, s.auth, s.peers)
    h = L.ExternalPrincipal(ERA2)
    alt = B.clone(s.lineage); p = {"successors": [h.public, h.public]}
    B.craft(alt, s.auth, "succession_constitution", p, s.gate.position, L.make_token(s.P._private, s.P.carrier, B.tip_of(alt, s.auth), "succession_constitution", p, s.gate.position), s.nodes)
    q5c = three("the same heir listed twice", alt, s.auth, s.peers)
    out["Q5"] = (q5a, q5b, q5c)

    say(" Q6  'the reach of revocation across roles': a REVOKED authority key is seated as a witness")
    s = B.Small(ERA2)
    s.approve("revoke", {"key_id": W.kid(s.P.public)})
    R.governance(s.gate, "revoke", {"key_id": W.kid(s.P.public)}, {"type": "emergency"})
    for node in s.nodes[:3]:
        node.operator_approve("silence", s.id, s.gate.tip, {})
    verdict, _n = s.take_up_by_silence(s.P2)
    say(f"      revoke by the witnesses, then the heir takes up by silence: {verdict[0]}")
    seat = {"id": "w9", **s.P.public}
    p = {"witnesses": [seat] + [n.public for n in s.nodes[1:]]}
    alt = B.clone(s.lineage)
    B.craft(alt, s.auth, "witness_change", p, s.gate.position, L.make_token(s.P2._private, s.P2.carrier, B.tip_of(alt, s.auth), "witness_change", p, s.gate.position), s.nodes)
    out["Q6"] = three("the new authority seats the revoked key as witness w9", alt, s.auth, s.peers)
    say()
    return out


# ---------------------------------------------------------------- 3. forged migration, three ways
def forged_migration():
    say("[3] The forged-migration forks of Scoring 1, three verifiers, dead carrier retired")
    rows = []
    for name, layout, kw in (
        ("4+0 seats, authority on the dead carrier", [D, D, D, D], {}),
        ("3+1 seats, authority on the dead carrier", [D, D, D, LIVE], {}),
        ("2+2 seats, authority on the dead carrier", [D, D, LIVE, LIVE], {}),
        ("4+0 seats, authority safe, heir on the dead carrier", [D, D, D, D], {"auth_carrier": LIVE, "heir_carrier": D}),
        ("4+0 seats, authority safe, heir safe", [D, D, D, D], {"auth_carrier": LIVE, "heir_carrier": LIVE}),
    ):
        x = FM.Lineage(layout, **kw); x.grow(); x.grow(); x.migrate_off_dead()
        fork, _ = FM.forged_migration_fork(x, cut_at=0)
        got, agree = three(f"{name}: FORGERY", fork, x.auth, x.peers, RET)
        rows.append((name, got, agree))
    say()
    return rows


def main():
    say(f"Three verifiers on MLAA v0.2. era-2 carrier: {ERA2}")
    say(f"blind verifier sha256  : {BV.sha256_file(BLIND)}")
    say(f"chatgpt verifier sha256: {BV.sha256_file(CHATGPT)}")
    say()
    r = R.build_reference(ERA2)
    sweep_ok = sweep(r)
    say("[1b] The ten probes of Scoring 2 (P1-P10), now three ways")
    p_out = TV.probes(r)
    q_out = claims()
    rows = forged_migration()
    say("SUMMARY")
    say(f"  tamper sweep: every tamper refused by all three at the same entry: {sweep_ok}")
    flat = []
    for key in sorted(p_out, key=lambda k: int(k[1:])):
        items = p_out[key] if isinstance(p_out[key], list) else [p_out[key]]
        flat += [(key, it[2]) for it in items]
    say(f"  probes P1-P10: all three agree on {sum(1 for _k, a in flat if a)} of {len(flat)}")
    say(f"  Q1 one dead seat among exactly three tip signers, carrier retired: {' | '.join(n + ' ' + show(v) for n, v in q_out['Q1'][0])}")
    a, b, same = q_out["Q2"]
    say(f"  Q2 two histories at one slot with two dead seats: history 1 {' | '.join(n + ' ' + show(v) for n, v in a[0])}")
    say(f"                                                    history 2 {' | '.join(n + ' ' + show(v) for n, v in b[0])}")
    say(f"  Q3 4+0, one seat moved, carrier retired: {' | '.join(n + ' ' + show(v) for n, v in q_out['Q3'][0])}")
    say(f"  Q4 donor export under retirement: {' | '.join(n + ' ' + show(v) for n, v in q_out['Q4'][0])}")
    for tag, item in zip(("a self as heir", "b self-succession", "c heir twice"), q_out["Q5"]):
        say(f"  Q5{tag}: {' | '.join(n + ' ' + show(v) for n, v in item[0])}")
    say(f"  Q6 revoked key seated as a witness: {' | '.join(n + ' ' + show(v) for n, v in q_out['Q6'][0])}")
    for name, got, agree in rows:
        say(f"  forgery, {name}: " + " | ".join(f"{n} {'ACCEPTS' if v[0] else 'refuses'}" for n, v in got))


if __name__ == "__main__":
    main()
