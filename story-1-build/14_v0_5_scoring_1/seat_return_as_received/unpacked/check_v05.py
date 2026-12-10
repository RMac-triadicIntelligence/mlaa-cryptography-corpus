"""MLAA v0.5 second-seat checks. Supply the original one-file build as the sole argument."""
import argparse
import copy
import hashlib
import itertools
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import cryptography


def reader_controls(world, kept, earlier):
    matched = 0
    total = 0
    for reach in range(5):
        current_expected = ("WELL-FORMED", "HOLD", "HOLD", "WITNESSED", "WITNESSED")[reach]
        older_expected = ("WELL-FORMED", "HOLD", "HOLD", "BEHIND", "BEHIND")[reach]
        for holders in itertools.combinations(world.holders, reach):
            for name, lineage, expected in (
                ("current", kept.lineage, current_expected),
                ("older", earlier, older_expected),
            ):
                observed, _ = world.reader(holders).read(
                    lineage, kept.auth, world.terrain_rules, world.peers
                )
                total += 1
                if observed == expected:
                    matched += 1
                else:
                    print(f"    reader mismatch: {name}, {[h.id for h in holders]}, {observed}, expected {expected}")
    print(f"  Reader access controls: {matched}/{total} match (16 holder subsets x 2 copies)")
    return matched == total


def check_configuration(model, carrier, tilt):
    print(f"\nAuthority {carrier}, tilt {tilt}")
    world = model.World()
    kept = model.Kept(world, auth_carrier=carrier, tilt=tilt)
    earlier = None
    gate_results, dust_totals, tip_lengths = [], [], []
    for position in ([2, 2, 0, 0], [3, 2, 0, 0], [3, 3, 0, 0]):
        verdict, reason = kept.grow(position)
        dust = [sum(model.topography(h, kept.id).values()) for h in world.holders]
        trails = [model.volume(h, kept.id) for h in world.holders]
        gate_results.append((verdict, reason))
        dust_totals.append(sum(dust))
        tip_lengths.append(len(kept.lineage["entries"]))
        if earlier is None:
            earlier = copy.deepcopy(kept.lineage)
        print(f"  {position}: {verdict} ({reason}), dust per holder {dust}, trails {trails}, dwelling count {len(kept.D)}")

    reader = world.reader()
    incomplete_copy = {"genesis": copy.deepcopy(kept.lineage["genesis"])}
    read_verdicts, journal_lengths = [], []
    for name, candidate in (
        ("complete", kept.lineage),
        ("missing entries field", incomplete_copy),
        ("complete", kept.lineage),
    ):
        verdict, detail = reader.read(candidate, kept.auth, world.terrain_rules, world.peers)
        read_verdicts.append(verdict)
        journal_lengths.append(len(reader.journal))
        print(f"  Reader, {name}: {verdict} ({detail}), journal count {len(reader.journal)}")

    quorum_ok = reader_controls(world, kept, earlier)
    controls_ok = (
        quorum_ok
        and gate_results == [("ACCEPT", "ok"), ("REJECT", "terrain"), ("ACCEPT", "ok")]
        and tip_lengths == [1, 1, 2]
        and all(h.check(kept.id) for h in world.holders)
        and read_verdicts == ["WITNESSED", "INVALID", "WITNESSED"]
    )
    records_rejected_proposal = dust_totals[1] > dust_totals[0]
    records_each_read = journal_lengths == [1, 2, 3]
    print(f"  Gate, journal integrity, and reader verdict controls: {'PASS' if controls_ok else 'FAIL'}")
    print(f"  Any holder gained dust for the gate-refused proposal: {records_rejected_proposal}")
    print(f"  A reader journal entry for each of the three calls: {records_each_read}")
    return controls_ok, records_rejected_proposal, records_each_read


def run(bundle, source):
    print("MLAA v0.5 second-seat check")
    print(f"Python {platform.python_version()}, cryptography {cryptography.__version__}")
    print("One-file SHA-256:", hashlib.sha256(bundle.read_bytes()).hexdigest())
    subprocess.run(
        [sys.executable, "-B", str(bundle), "--unpack", str(source)],
        check=True, stdout=subprocess.DEVNULL,
    )
    legacy, current = source / "v0_2", source / "v0_5"
    predictions = current / "PREREG_v0_5.json"
    digest = hashlib.sha256(predictions.read_bytes()).hexdigest()
    seal = (current / "PREREG_v0_5.sha256").read_text().split()[0]
    print(f"Predictions in file: {len(json.loads(predictions.read_bytes())['predictions'])}")
    print(f"Preregistration SHA-256: {digest} (matches bundled seal: {digest == seal})")
    sys.path[:0] = [str(current), str(legacy)]
    original_argv = sys.argv
    try:
        sys.argv = ["mlaa5_battery.py", str(legacy), "ed448"]
        import mlaa5_battery as battery
    finally:
        sys.argv = original_argv
    import mlaa5 as model
    print("\nBuilder controls C1-C4 (the supplied controls use Ed25519)")
    battery.controls()
    controls_ok = (
        digest == seal
        and [r[0] for r in battery.ROWS] == ["C1", "C2", "C3", "C4"]
        and all(want == got for _, want, got, _ in battery.ROWS)
    )
    gaps = 0
    runs = 0
    for carrier in ("ed448", "ml-dsa-65"):
        if carrier not in model.L.SIGNERS:
            print(f"Skipping {carrier}: unavailable in this cryptography installation")
            continue
        for tilt in ("alpha", "beta"):
            ok, proposal_recorded, each_read_recorded = check_configuration(model, carrier, tilt)
            controls_ok = controls_ok and ok
            gaps += int(not proposal_recorded) + int(not each_read_recorded)
            runs += 1
    print(f"\nConfigurations run: {runs}. Baseline controls: {'PASS' if controls_ok else 'FAIL'}.")
    print(f"Unmet memory expectations: {gaps}/{2 * runs} observations across two claims.")
    if not controls_ok:
        return 2
    return int(gaps > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("onefile", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="mlaa_v05_review_") as directory:
        return run(args.onefile.resolve(), Path(directory))


if __name__ == "__main__":
    raise SystemExit(main())
