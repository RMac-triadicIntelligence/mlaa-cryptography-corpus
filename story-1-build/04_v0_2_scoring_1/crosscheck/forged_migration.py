#!/usr/bin/env python3
"""Forged-migration attack on the v0.2 PROPOSAL "a sealed tip seals the past".

Written 9 December 2026 while scoring Grok Expert's red-team return (Part D).
Grok Expert's first bullet said retirement is not retroactive to non-tip
receipts and stopped at "no forgery found". This script builds the forgery
that bullet points toward, against the FROZEN v0.2 code, unmodified.

MODEL of a dead carrier (as in the v0.2 battery): the adversary is handed
every ed25519 private key that existed in the lineage's history.

The attack: fork from a point where the dead carrier still held a quorum of
witness seats; forge a witness_change that seats the adversary's own
witnesses on a LIVE carrier; add one entry sealed by them. The fork's tip is
then sealed on trusted carriers, which is all `retired` asks.

usage: forged_migration.py <dir holding the frozen v0.2 sources>
"""
import sys

PKG = sys.argv[1]
sys.path.insert(0, PKG)

import mlaa2_walk as W            # noqa: E402
import mlaa2_live as L            # noqa: E402
import mlaa2_reference as R       # noqa: E402
import mlaa2_battery as B         # noqa: E402

DEAD = {"ed25519"}
LIVE = "ed448" if len(sys.argv) < 3 else sys.argv[2]
LINES = []


def say(line=""):
    LINES.append(line)
    print(line)


class Adv:
    """An adversary-owned witness key on a live carrier."""

    def __init__(self, node_id):
        self.id, self.carrier = node_id, LIVE
        self._private = L.SIGNERS[LIVE].generate()

    @property
    def public(self):
        return {"id": self.id, **L.public_of(self.carrier, self._private)}


class Lineage:
    """A small live lineage. `layout` is the witness carriers at founding.
    `auth_carrier` / `heir_carrier` choose where authority and heir live."""

    def __init__(self, layout, auth_carrier="ed25519", heir_carrier=None):
        self.terrain, self.peers = W.TerrainRules(), {}
        self.ledger_dir = L.new_ledger_dir()
        self.nodes = R.make_nodes(layout, self.terrain, self.peers, self.ledger_dir)
        self.registry = {n.id: n for n in self.nodes}
        self.pcl = L.ProtectedCommitLedger(self.nodes)
        self.P, self.O, self.D = L.ExternalPrincipal(auth_carrier), L.Organism(), L.DwellingMedium()
        self.heir = L.ExternalPrincipal(heir_carrier) if heir_carrier else None
        successors = [self.heir.public] if self.heir else []
        self.lineage, self.auth = L.found_lineage(self.P, self.O, [1, 1, 0, 0], [n.public for n in self.nodes], successors)
        self.id = self.lineage["genesis"]["lineage_id"]
        self.pcl.enroll(self.lineage["genesis"], self.auth)
        self.gate = L.AuthorizationGate(self.lineage, self.auth, self.terrain, self.pcl, self.peers)
        self.n = 1
        self.founders = list(self.nodes)

    def grow(self):
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, [self.n, self.n, 0, 0])

    def migrate_off_dead(self):
        """The HONEST migration: every seat on the dead carrier moves to a new
        node on the live carrier, recorded by the old quorum, then one entry."""
        new_set = []
        for k, node in enumerate(self.nodes):
            if node.carrier in DEAD:
                fresh = L.WitnessNode(f"m{k + 1}", LIVE, self.ledger_dir, self.terrain, self.peers)
                ok = fresh.catch_up(self.lineage, self.auth)
                assert ok == (True, "ok"), ok
                self.pcl.nodes[fresh.id], self.registry[fresh.id] = fresh, fresh
                new_set.append(fresh)
            else:
                new_set.append(node)
        p = {"witnesses": [n.public for n in new_set]}
        v = self.gate.submit_governance("witness_change", p, self.P.authorize(self.gate.tip, "witness_change", p, self.gate.position))
        assert v == ("ACCEPT", "ok"), v
        self.nodes = new_set
        v = self.grow()
        assert v == ("ACCEPT", "ok"), v


def forged_migration_fork(x, cut_at=0):
    """Fork x's lineage at entry `cut_at` using only keys on the dead carrier."""
    stolen_witnesses = [n for n in x.founders if n.carrier in DEAD]
    f = B.cut(x.lineage, cut_at)
    sdkp = lambda: list(B.forced_state(f, x.auth)["sdkp"])          # noqa: E731
    adv = [Adv(f"x{i}") for i in range(1, 5)]
    steps = []

    def token_as_authority(kind, proposal, position):
        if x.P.carrier in DEAD:
            return L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), kind, proposal, position)
        return None

    if x.P.carrier in DEAD:
        steps.append("authority key is on the dead carrier: sign as the authority")
    elif x.heir is not None and x.heir.carrier in DEAD:
        # Authority is safe. The heir is not. Reduce, attest silence, take up.
        steps.append("authority key is safe; heir key is on the dead carrier: emergency revoke, forged silence, take up as heir")
        state = B.forced_state(f, x.auth)
        B.craft(f, x.auth, "revoke", {"key_id": W.kid(state["principal"])}, sdkp(), {"type": "emergency"}, stolen_witnesses)
        tip = B.tip_of(f, x.auth)
        p = {"new_principal": x.heir.public}
        basis = {"kind": "silence", "receipts": B.silence_by(stolen_witnesses, x.id, tip)}
        B.craft(f, x.auth, "succession", p, sdkp(), x.heir.take_up(tip, p, sdkp(), basis), stolen_witnesses)
    else:
        steps.append("neither authority nor heir key is on the dead carrier: only forged receipts are available")

    def as_current_authority(kind, proposal, position):
        if x.P.carrier in DEAD:
            return L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), kind, proposal, position)
        if x.heir is not None and x.heir.carrier in DEAD:
            return L.make_token(x.heir._private, x.heir.carrier, B.tip_of(f, x.auth), kind, proposal, position)
        return {"type": "emergency"}

    p = {"witnesses": [a.public for a in adv]}
    B.craft(f, x.auth, "witness_change", p, sdkp(), as_current_authority("witness_change", p, sdkp()), stolen_witnesses)
    p = {"set": {"trait": "allegiance", "value": 1}}
    pos = [9, 9, 0, 0]
    B.craft(f, x.auth, "mutation", p, pos, as_current_authority("mutation", p, pos), adv)
    return f, steps


def naive_fork(x):
    """The v0.2 battery's own fork (E1/E2): forged entries, no forged migration."""
    if x.P.carrier not in DEAD:
        return None
    stolen_witnesses = [n for n in x.founders if n.carrier in DEAD]
    f = B.cut(x.lineage, 0)
    p, pos = {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0]
    B.craft(f, x.auth, "mutation", p, pos, L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), "mutation", p, pos), stolen_witnesses)
    return f


def forgeable_points(lineage, auth, retired):
    """PROPOSED REPAIR A (not in v0.2). Positions of the presented history at
    which a holder of the retired carrier's keys could have written the next
    entry as government: the retired carrier held a quorum of witness seats
    AND the authority key or a designated heir key."""
    points = []
    for n in range(len(lineage["entries"]) + 1):
        state = B.forced_state(lineage, auth, n)
        seats = sum(1 for w in state["witnesses"] if w["carrier"] in retired)
        keys = [state["principal"]] if state["principal"] else []
        keys += list(state["successors"])
        if seats >= W.QUORUM and any(k["carrier"] in retired for k in keys):
            points.append(n)
    return points


def seats_on_retired_through_history(lineage, auth, retired):
    """PROPOSED REPAIR (not in v0.2): the most seats a retired carrier ever
    held, at any point of the presented history, genesis included."""
    worst = 0
    for n in range(len(lineage["entries"]) + 1):
        state = B.forced_state(lineage, auth, n)
        worst = max(worst, sum(1 for w in state["witnesses"] if w["carrier"] in retired))
    return worst


def ask_own_registry(lineage, auth, terrain, peers, registry):
    """PROPOSED REPAIR (not in v0.2): ask the witnesses the VERIFIER knows for
    this lineage, whether or not the presented copy still names them."""
    state = W.final_state(lineage, auth, terrain, peers)
    if state is None:
        return {}
    return {node_id: node.check_current(state["cp"]) for node_id, node in sorted(registry.items()) if not node.down}


def run(name, layout, auth_carrier="ed25519", heir_carrier=None, migrate=False):
    x = Lineage(layout, auth_carrier, heir_carrier)
    x.grow(); x.grow()
    if migrate:
        x.migrate_off_dead()
    k = sum(1 for c in layout if c in DEAD)
    fork, steps = forged_migration_fork(x, cut_at=0)
    genuine_offline = L.audit(x.lineage, x.auth, x.terrain, x.peers, {}, retired=DEAD)
    genuine_live = L.audit(x.lineage, x.auth, x.terrain, x.peers, x.registry, retired=DEAD)
    offline = W.walk(fork, x.auth, x.terrain, x.peers)
    strict = W.walk(fork, x.auth, x.terrain, x.peers, retired=DEAD)
    audit_offline = L.audit(fork, x.auth, x.terrain, x.peers, {}, retired=DEAD)
    audit_live = L.audit(fork, x.auth, x.terrain, x.peers, x.registry, retired=DEAD)
    worst_fork = seats_on_retired_through_history(fork, x.auth, DEAD)
    worst_genuine = seats_on_retired_through_history(x.lineage, x.auth, DEAD)
    fp_genuine, fp_fork = forgeable_points(x.lineage, x.auth, DEAD), forgeable_points(fork, x.auth, DEAD)
    nf = naive_fork(x)
    nf_strict = W.walk(nf, x.auth, x.terrain, x.peers, retired=DEAD) if nf else None
    own = ask_own_registry(fork, x.auth, x.terrain, x.peers, x.registry)
    say(f"[{name}] founding witnesses {k}+{4 - k} (dead+live); authority on {auth_carrier}; heir on {heir_carrier or 'none'}; honest migration done: {migrate}")
    say(f"    adversary: {steps[0]}")
    say(f"    genuine lineage   audit offline, carrier retired : {genuine_offline[0]}")
    say(f"    genuine lineage   audit with witnesses consulted : {genuine_live[0]}")
    if nf_strict is not None:
        say(f"    plain fork (battery E2), dead carrier retired    : {nf_strict[0]} {nf_strict[1]}" + ("" if nf_strict[2] is None else f"@{nf_strict[2]}"))
    say(f"    FORK  walk, nothing retired                      : {offline[0]} {offline[1]}" + ("" if offline[2] is None else f"@{offline[2]}"))
    say(f"    FORK  walk, dead carrier retired                 : {strict[0]} {strict[1]}" + ("" if strict[2] is None else f"@{strict[2]}"))
    say(f"    FORK  v0.2 audit offline, carrier retired        : {audit_offline[0]}")
    say(f"    FORK  v0.2 audit, verifier's witnesses reachable : {audit_live[0]}  ({audit_live[1]})")
    say(f"    most seats the retired carrier ever held          : genuine {worst_genuine}, fork {worst_fork}")
    say(f"    repair A  forgeable points in the history         : genuine {'none' if not fp_genuine else fp_genuine}, fork {'none' if not fp_fork else fp_fork}")
    tally = {}
    for label in own.values():
        tally[label] = tally.get(label, 0) + 1
    say(f"    repair B  verifier asks its OWN known witnesses   : {dict(sorted(tally.items())) if own else 'fork does not walk'}")
    say()
    return {"name": name, "k": k, "fork_strict": strict[0], "fork_audit_live": audit_live[0], "genuine_offline": genuine_offline[0],
            "worst_genuine": worst_genuine, "worst_fork": worst_fork, "own": tally, "fp_genuine": fp_genuine, "fp_fork": fp_fork}


def main():
    say("Forged-migration attack on v0.2 'a sealed tip seals the past'")
    say(f"frozen v0.2 sources: unmodified. dead carrier: ed25519. live carrier: {LIVE}. quorum {W.QUORUM} of {W.WITNESSES}.")
    say()
    d, l = "ed25519", LIVE
    rows = [
        run("1  4+0, never migrated", [d, d, d, d]),
        run("2  4+0, migrated in time", [d, d, d, d], migrate=True),
        run("3  3+1, migrated in time", [d, d, d, l], migrate=True),
        run("4  2+2, migrated in time", [d, d, l, l], migrate=True),
        run("5  1+3, migrated in time", [d, l, l, l], migrate=True),
        run("6  4+0, authority safe, heir on dead carrier", [d, d, d, d], auth_carrier=l, heir_carrier=d, migrate=True),
        run("7  4+0, authority safe, heir safe", [d, d, d, d], auth_carrier=l, heir_carrier=l, migrate=True),
        run("8  4+0, authority safe, no heir", [d, d, d, d], auth_carrier=l, migrate=True),
    ]
    say("SUMMARY")
    for r in rows:
        broke = r["fork_strict"] is True
        a = "flags the genuine lineage too" if r["fp_genuine"] else "genuine lineage clean"
        b = max(r["own"].items(), key=lambda kv: kv[1])[0] if r["own"] else "n/a"
        say(f"  {r['name']:<46} forgery accepted offline, carrier retired: {'YES' if broke else 'no '} | v0.2 audit, witnesses reachable: {r['fork_audit_live']:<8}| repair A: {a} | repair B: {b}")
    wounded = [r["name"].split()[0] for r in rows if r["fork_strict"] is True]
    say()
    say(f"cases where the forgery is accepted: {', '.join(wounded)}")
    say("condition in every one of them: at the fork point the dead carrier held a quorum of witness seats AND the authority key or an heir key.")
    return rows


if __name__ == "__main__":
    main()
