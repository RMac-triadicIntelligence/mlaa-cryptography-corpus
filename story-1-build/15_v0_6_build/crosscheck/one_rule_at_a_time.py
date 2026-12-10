#!/usr/bin/env python3
"""Take one v0.6 rule out at a time and look at what changes. No predictions.

For each rule: the v0.6 source with that one line changed is run through the v0.6 battery and through
60 random schedules. Printed: which battery lines came back different from the unchanged module, and
the schedule counts. A rule whose removal changes nothing is a rule nothing here is watching.

usage: one_rule_at_a_time.py <v0.2 sources> <v0.6 sources> [live carrier]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

V2, V6 = sys.argv[1], sys.argv[2]
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"
RULES = [
    ("deny-needs-grant", "a refusal is journaled only when the outside really granted the entry, here",
     "if granted(state, entry):       # RULE deny-needs-grant", "if True:       # RULE deny-needs-grant"),
    ("rederive", "a holder keeps a pass only as what it works the pass out to be",
     "if (decision, reason) != claim:                                         # RULE rederive", "if False:                                         # RULE rederive"),
    ("slot", "a holder keeps a pass only at the slot the pass names",
     "if slot is not None and (len(self.journal[lid]) + 1, self.heads[lid][-1]) != tuple(slot):   # RULE slot", "if False:   # RULE slot"),
    ("shut-off", "a proposal whose refusal is jointly recorded leaves dwelling",
     'if verdict[0] == "REJECT" and self._shut:           # RULE shut-off', "if False:           # RULE shut-off"),
    ("prefix-first", "the gate takes in what the holders jointly hold before it proposes",
     "self.recover()                                                 # RULE prefix-first", "pass                                                 # RULE prefix-first"),
]
SOURCE = open(os.path.join(V6, "mlaa6.py"), encoding="utf-8").read()


def run(source):
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "crosscheck"))
        open(os.path.join(root, "mlaa6.py"), "w", encoding="utf-8").write(source)
        shutil.copy(os.path.join(V6, "mlaa6_battery.py"), root)
        shutil.copy(os.path.join(V6, "crosscheck", "schedules6.py"), os.path.join(root, "crosscheck"))
        battery = subprocess.run([sys.executable, "-B", os.path.join(root, "mlaa6_battery.py"), V2, LIVE], capture_output=True, text=True)
        schedules = subprocess.run([sys.executable, "-B", os.path.join(root, "crosscheck", "schedules6.py"), V2, root, LIVE, "60"], capture_output=True, text=True)
    lines, tag = {}, None
    for line in battery.stdout.splitlines():
        m = re.match(r"  (\S+)\s", line)
        if m and not line.startswith("       ->"):
            tag = m.group(1)
        elif line.startswith("       ->") and tag:
            lines[tag] = line
    counts = dict(re.findall(r"^  ([SN]\d)\s+(\d+)", schedules.stdout, flags=re.M))
    crashed = (battery.returncode != 0 and not lines) or not counts
    return lines, counts, battery.stderr.strip().splitlines()[-1:] + schedules.stderr.strip().splitlines()[-1:], crashed


base_lines, base_counts, _err, _crashed = run(SOURCE)
print(f"One v0.6 rule taken out at a time. live carrier: {LIVE}")
print(f"unchanged module: {len(base_lines)} battery lines; 60 schedules: " + ", ".join(f"{k} {v}" for k, v in sorted(base_counts.items())))
for name, what, old, new in RULES:
    assert SOURCE.count(old) == 1, name
    lines, counts, err, crashed = run(SOURCE.replace(old, new))
    changed = sorted((t for t in base_lines if lines.get(t) != base_lines[t]), key=lambda t: list(base_lines).index(t))
    missing = [t for t in changed if t not in lines]
    moved = {k: f"{base_counts.get(k)} -> {v}" for k, v in sorted(counts.items()) if v != base_counts.get(k)}
    print(f"  without '{name}' ({what})")
    print(f"       -> battery lines that came back different: {', '.join(changed) or 'none'}" + (f" (did not get as far as: {', '.join(missing)})" if missing else ""))
    print(f"       -> schedule counts that moved: {', '.join(f'{k} {v}' for k, v in moved.items()) or 'none'}" + (f"; stopped with: {err}" if err else ""))
