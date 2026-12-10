#!/usr/bin/env python3
"""The blind seat's verifier used as a THIRD verifier of MLAA v0.2.

It was written from the wire spec alone. Here it is run, unmodified apart from
the ML-DSA primitive (see run_with_mldsa_shim.py), beside the builder's
reference walk on material it has never seen:

  1. every single-value tamper of the reference lineages A and B
  2. probes of the claims in its ANALYSIS.md, built with real keys
  3. the forged-migration forks of Scoring 1

usage: third_verifier_v0_2.py <v0.2 sources dir> <blind mlaa_verifier.py> <forged_migration.py> [era-2 carrier]
"""
import importlib.util
import sys

PKG, BLIND, FM_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
ERA2 = sys.argv[4] if len(sys.argv) > 4 else "ed448"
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


BV = load("blind_verifier", BLIND)


def _shim(pub_hex, sig_hex, msg):
    BV._openssl_calls[0] += 1
    try:
        mldsa.MLDSA65PublicKey.from_public_bytes(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), msg)
        return True
    except Exception:
        return False


BV._verify_mldsa65 = _shim
FM = load("forged_migration", FM_PATH, argv=[FM_PATH, PKG, ERA2])
FM.say = lambda *a, **k: None

TERRAIN = W.TerrainRules(min_axes=2)


def say(line=""):
    print(line)


def ref(lineage, auth, peers, retired=()):
    ok, reason, index = W.walk(lineage, auth, TERRAIN, peers, retired=frozenset(retired))
    return ok, index, reason


def blind(lineage, auth, peers, retired=()):
    gid = lineage.get("genesis", {}).get("lineage_id") if isinstance(lineage, dict) else None
    active = {(gid, None)} if isinstance(gid, str) else set()
    try:
        ok, index, reason, _ = BV.walk(lineage, auth, peers or {}, 2, active, list(retired) or None, None)
    except Exception as exc:                                   # a crash is a finding, not a verdict
        return None, None, "CRASH " + type(exc).__name__
    return ok, index, reason


def both(label, lineage, auth, peers, retired=()):
    a, b = ref(lineage, auth, peers, retired), blind(lineage, auth, peers, retired)
    show = lambda v: "VALID" if v[0] else f"INVALID at {'genesis' if v[1] is None else v[1]}"   # noqa: E731
    agree = a[0] == b[0] and (a[0] or a[1] == b[1])
    say(f"  {label}")
    say(f"      builder's walk : {show(a)}" + ("" if a[0] else f"   [{a[2]}]"))
    say(f"      blind verifier : {show(b) if b[0] is not None else b[2]}" + ("" if b[0] in (True, None) else f"   [{b[2]}]"))
    say(f"      {'AGREE' if agree else 'DISAGREE'}")
    return a, b, agree


# ---------------------------------------------------------------- 1. tamper sweep
def sweep(r):
    say("[1] Single-value tamper sweep: change ONE value anywhere in a genuine lineage")
    grand = True
    for name, lineage, auth in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth)):
        bundle = {"lineage": lineage, "genesis_authorization": auth}
        tried = same = refused_ref = refused_blind = 0
        differ = []
        for path in B.leaves(bundle):
            trial = B.clone(bundle)
            if not B.tamper_leaf(trial, path):
                continue
            tried += 1
            a = ref(trial["lineage"], trial["genesis_authorization"], r.peers)
            b = blind(trial["lineage"], trial["genesis_authorization"], r.peers)
            refused_ref += a[0] is False
            refused_blind += b[0] is False
            if a[0] == b[0] and (a[0] or a[1] == b[1]):
                same += 1
            else:
                differ.append(("/".join(str(p) for p in path), a, b))
        say(f"  lineage {name}: {tried} tampers; builder refused {refused_ref}; blind verifier refused {refused_blind}; same verdict AND same refusing entry on {same}")
        for where, a, b in differ[:8]:
            say(f"      differs at {where}: builder {a[0]}@{a[1]} [{a[2]}]  blind {b[0]}@{b[1]} [{b[2]}]")
        grand = grand and refused_ref == tried and refused_blind == tried
    genuine = [both(f"genuine {n}, untouched", l, a, r.peers) for n, l, a in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth))]
    say()
    return grand and all(g[0][0] and g[1][0] for g in genuine)


# ---------------------------------------------------------------- 2. probes
def flip_case(sig):
    """Same bytes, different spelling: upper-case every hex letter."""
    return sig.upper()


def probes(r):
    say("[2] Probes of the blind seat's ANALYSIS.md, built with real keys")
    out = {}

    say(" P1  'No double-transfer prevention': the SAME recipient claims the same delivery a second time")
    claim = {"from": r.A_id, "donor_biography_hash": r.A_hash_at_transfer, "segment_hash": r.segment_hash}
    v = L.generational_step(r.gate_b, r.DB, r.OB, r.PB, "transfer_in", dict(claim), [4, 3, 2, 1])
    say(f"      live gate and four witnesses: {v[0]} ({v[1]})")
    out["P1"] = both("B, with a second transfer_in of the same donor entry", r.B, r.B_auth, r.peers)

    say(" P2  '...claimed by more than one recipient': a THIRD lineage claims the delivery addressed to B")
    c = FM.Lineage(["ed25519", "ed25519", ERA2, ERA2])
    forged = B.clone(c.lineage)
    B.craft(forged, c.auth, "transfer_in", dict(claim), [2, 2, 0, 0],
            L.make_token(c.P._private, c.P.carrier, B.tip_of(forged, c.auth), "transfer_in", dict(claim), [2, 2, 0, 0]), c.nodes)
    out["P2"] = both("C claims A's delivery to B (C's own authority and witnesses sign)", forged, c.auth, r.peers)

    say(" P3  an exchange in both directions: B now delivers to A, and A takes it in")
    seg = W.H("segment", W.canon({"trait": "courage", "value": 1}))
    R.development(r.gate_b, r.DB, r.OB, r.PB, "transfer_out", {"to": r.A_id, "segment_hash": seg, "recipient_tip": r.gate_a.tip}, [5, 4, 2, 1])
    b_hash = r.gate_b.tip
    v = L.generational_step(r.gate_a, r.DA, r.OA, r.PA2, "transfer_in", {"from": r.B_id, "donor_biography_hash": b_hash, "segment_hash": seg}, [4, 4, 2, 2])
    say(f"      live gate and four witnesses: {v[0]} ({v[1]})")
    out["P3"] = both("A, after taking in from B what B had earlier taken from A", r.A, r.A_auth, r.peers)

    say(" P4  'Proposal shapes are not pinned down': an extra key in a proposal, honestly signed")
    v = L.generational_step(r.gate_a, r.DA, r.OA, r.PA2, "mutation", {"set": {"trait": "joy", "value": 1}, "note": "extra"}, [5, 5, 2, 2])
    say(f"      live gate and four witnesses: {v[0]} ({v[1]})")
    out["P4"] = both("A, with a mutation whose proposal carries an unlisted key", r.A, r.A_auth, r.peers)

    say(" P5  spelling: one commit receipt's signature re-spelled in UPPER-CASE hex (same bytes)")
    trial = B.clone(r.A)
    sig = trial["entries"][0]["commit"]["receipts"][0]["sig"]
    trial["entries"][0]["commit"]["receipts"][0]["sig"] = flip_case(sig)
    changed = sig != flip_case(sig)
    out["P5"] = both(f"A, entry 0, receipt 0 signature upper-cased (changed: {changed})", trial, r.A_auth, r.peers)

    say(" P6  spelling: the genesis authorization signature re-spelled in UPPER-CASE hex (same bytes)")
    auth = B.clone(r.A_auth); auth["sig"] = flip_case(auth["sig"])
    out["P6"] = both("A, genesis authorization signature upper-cased", r.A, auth, r.peers)

    say(" P7  'Succession does not revoke the old authority': the old authority is named heir again and returns")
    s = B.Small(ERA2)                       # founder s.P, heir s.P2
    R.hand_over(s.gate, s.P, s.P2)
    p = {"successors": [s.P.public]}
    R.governance(s.gate, "succession_constitution", p, s.P2.authorize(s.gate.tip, "succession_constitution", p, s.gate.position))
    R.hand_over(s.gate, s.P2, s.P)
    out["P7"] = both("founder hands over, is named heir by its successor, and is handed back", s.lineage, s.auth, s.peers)

    say(" P8  'Silence does not bind the proposal': the same three silence receipts used for two different heirs")
    h1, h2 = L.ExternalPrincipal(ERA2), L.ExternalPrincipal(ERA2)
    s = B.Small(ERA2, designate=False)
    p = {"successors": [h1.public, h2.public]}
    R.governance(s.gate, "succession_constitution", p, s.P.authorize(s.gate.tip, "succession_constitution", p, s.gate.position))
    s.approve("revoke", {"key_id": W.kid(s.P.public)})
    R.governance(s.gate, "revoke", {"key_id": W.kid(s.P.public)}, {"type": "emergency"})
    receipts = B.silence_by(s.nodes[:3], s.id, s.gate.tip)
    pair = []
    for label, heir in (("first heir", h1), ("second heir", h2)):
        alt = B.clone(s.lineage)
        prop = {"new_principal": heir.public}
        tok = heir.take_up(s.gate.tip, prop, s.gate.position, {"kind": "silence", "receipts": B.clone(receipts)})
        B.craft(alt, s.auth, "succession", prop, s.gate.position, tok, s.nodes)
        pair.append(both(f"succession of the {label}, on the SAME silence receipts", alt, s.auth, s.peers))
    out["P8"] = pair

    say(" P9  'Frozen plus revoked can deadlock': frozen, authority revoked, no heir named")
    s = B.Small(ERA2, designate=False)
    s.approve("freeze", {}); R.governance(s.gate, "freeze", {}, {"type": "emergency"})
    s.approve("revoke", {"key_id": W.kid(s.P.public)})
    R.governance(s.gate, "revoke", {"key_id": W.kid(s.P.public)}, {"type": "emergency"})
    stuck = []
    alt = B.clone(s.lineage)
    B.craft(alt, s.auth, "unfreeze", {}, s.gate.position, L.make_token(s.P._private, s.P.carrier, B.tip_of(alt, s.auth), "unfreeze", {}, s.gate.position), s.nodes)
    stuck.append(both("the revoked authority tries to unfreeze (all four witnesses sign)", alt, s.auth, s.peers))
    stranger = L.ExternalPrincipal(ERA2)
    alt = B.clone(s.lineage)
    prop = {"new_principal": stranger.public}
    tok = stranger.take_up(s.gate.tip, prop, s.gate.position, {"kind": "silence", "receipts": B.silence_by(s.nodes, s.id, s.gate.tip)})
    B.craft(alt, s.auth, "succession", prop, s.gate.position, tok, s.nodes)
    stuck.append(both("an unnamed key takes up by silence (all four witnesses sign)", alt, s.auth, s.peers))
    out["P9"] = stuck

    say(" P10 'Emergency tokens carry no authentication': the authority freezes ITSELF on its own signature")
    s = B.Small(ERA2)
    alt = B.clone(s.lineage)
    B.craft(alt, s.auth, "freeze", {}, s.gate.position, L.make_token(s.P._private, s.P.carrier, B.tip_of(alt, s.auth), "freeze", {}, s.gate.position), s.nodes)
    out["P10"] = both("a freeze signed by the authority in force (all four witnesses sign)", alt, s.auth, s.peers)
    say()
    return out


# ---------------------------------------------------------------- 3. forged migration
def forged(layouts):
    say("[3] The forged-migration forks of Scoring 1, shown to the blind verifier (dead carrier retired)")
    rows = []
    for name, layout, kw in layouts:
        x = FM.Lineage(layout, **kw)
        x.grow(); x.grow(); x.migrate_off_dead()
        fork, _ = FM.forged_migration_fork(x, cut_at=0)
        a, b, agree = both(f"{name}: FORGERY", fork, x.auth, x.peers, retired=["ed25519"])
        g = both(f"{name}: genuine lineage", x.lineage, x.auth, x.peers, retired=["ed25519"])
        rows.append((name, a[0], b[0], agree, g[0][0], g[1][0]))
    say()
    return rows


def main():
    say(f"Third verifier: the blind seat's verifier beside the builder's walk. era-2 carrier: {ERA2}")
    say(f"blind verifier source sha256: {BV.sha256_file(BLIND)}")
    say()
    r = R.build_reference(ERA2)
    sweep_ok = sweep(r)
    out = probes(r)
    d, l = "ed25519", ERA2
    rows = forged([
        ("4+0 seats, authority on the dead carrier, migrated in time", [d, d, d, d], {}),
        ("3+1 seats, authority on the dead carrier, migrated in time", [d, d, d, l], {}),
        ("2+2 seats, authority on the dead carrier, migrated in time", [d, d, l, l], {}),
        ("4+0 seats, authority safe, heir on the dead carrier", [d, d, d, d], {"auth_carrier": l, "heir_carrier": d}),
        ("4+0 seats, authority safe, heir safe", [d, d, d, d], {"auth_carrier": l, "heir_carrier": l}),
    ])
    say("SUMMARY")
    say(f"  tamper sweep: nothing tampered was accepted by either verifier: {sweep_ok}")
    flat = []
    for key in sorted(out, key=lambda k: int(k[1:])):
        items = out[key] if isinstance(out[key], list) else [out[key]]
        for n, (a, b, agree) in enumerate(items):
            flat.append((key + ("abcdef"[n] if len(items) > 1 else ""), a[0], b[0], agree))
    for key, a, b, agree in flat:
        say(f"  {key:<4} builder {'VALID  ' if a else 'INVALID'}  blind {'VALID  ' if b else 'INVALID'}  {'agree' if agree else 'DISAGREE'}")
    for name, a, b, agree, ga, gb in rows:
        say(f"  forgery, {name}: builder {'ACCEPTS' if a else 'refuses'}, blind {'ACCEPTS' if b else 'refuses'}")


if __name__ == "__main__":
    main()
