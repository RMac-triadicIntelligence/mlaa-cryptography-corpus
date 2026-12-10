#!/usr/bin/env python3
"""The v0.5 battery, unchanged, with its v0.5 sealed predictions, run against the v0.6 module.

Nothing was predicted for v0.6. This asks a narrower thing: of the forty rows sealed for v0.5,
which come out differently when v0.6 stands where v0.5 stood? A row marked SURPRISE below is a
v0.5 expectation that v0.6 no longer meets. The v0.5 files are copied, not changed.

usage: v0_5_battery_on_v0_6.py <v0.2 sources> <v0.5 sources> <v0.6 sources> [live carrier]
"""
import os
import shutil
import subprocess
import sys
import tempfile

V2, V5, V6 = sys.argv[1], sys.argv[2], sys.argv[3]
LIVE = sys.argv[4] if len(sys.argv) > 4 else "ed448"
with tempfile.TemporaryDirectory() as root:
    for name in ("mlaa5_battery.py", "PREREG_v0_5.json", "PREREG_v0_5.sha256"):
        shutil.copy(os.path.join(V5, name), os.path.join(root, name))
    shutil.copy(os.path.join(V6, "mlaa6.py"), os.path.join(root, "mlaa5.py"))      # v0.6 stands where v0.5 stood
    run = subprocess.run([sys.executable, "-B", os.path.join(root, "mlaa5_battery.py"), V2, LIVE], capture_output=True, text=True)
print("THE v0.5 BATTERY, UNCHANGED, RUN AGAINST THE v0.6 MODULE. Its title line below is v0.5's own.")
sys.stdout.write(run.stdout)
sys.stderr.write(run.stderr)
raise SystemExit(run.returncode)
