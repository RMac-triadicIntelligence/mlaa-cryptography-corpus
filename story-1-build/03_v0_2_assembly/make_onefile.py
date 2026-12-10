#!/usr/bin/env python3
"""Build mlaa_v0_2_onefile.py: every source file of the v0.2 build, embedded as text with its SHA-256."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["mlaa2_walk.py", "mlaa2_live.py", "mlaa2_reference.py", "mlaa2_battery.py",
         "mlaa2_verify_independent.py", "kernel/humble_seed_v0_7_1.py"]

HEAD = '''#!/usr/bin/env python3
"""
MLAA v0.2 -- the whole build in one file
========================================

    python3 mlaa_v0_2_onefile.py                 run the battery; prints its output
    python3 mlaa_v0_2_onefile.py --unpack DIR    write the source files into DIR and stop

Needs Python 3.10+ and the `cryptography` package. With a build that has
ML-DSA-65 the battery runs twice (ML-DSA-65 and Ed448 as second carrier);
without it, the Ed448 half only.

Every embedded file is checked against its SHA-256 before it is written.
kernel/humble_seed_v0_7_1.py is Humble Seed v0.7.1, unmodified (Soulshine).
The blind vectors and their key are NOT in this file, so section V is skipped.

The battery's own output goes to stdout unchanged. One extra line, the
SHA-256 of that output, goes to stderr.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

FILES = {
'''

TAIL = '''}


def write_all(directory):
    for name, (digest, text) in FILES.items():
        data = text.encode("utf-8")
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit("embedded file does not match its hash: " + name)
        path = os.path.join(directory, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--unpack":
        os.makedirs(sys.argv[2], exist_ok=True)
        write_all(sys.argv[2])
        print("wrote", len(FILES), "files into", sys.argv[2])
        return 0
    work = tempfile.mkdtemp(prefix="mlaa_v0_2_")
    try:
        write_all(work)
        run = subprocess.run([sys.executable, "-B", "mlaa2_battery.py"], cwd=work, capture_output=True)
        sys.stdout.buffer.write(run.stdout)
        sys.stdout.flush()
        sys.stderr.buffer.write(run.stderr)
        sys.stderr.write("battery output sha256: " + hashlib.sha256(run.stdout).hexdigest() + "\\n")
        return run.returncode
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
'''

parts = [HEAD]
for name in NAMES:
    with open(os.path.join(HERE, name), "r", encoding="utf-8", newline="") as handle:
        text = handle.read()
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    parts.append(f"    {name!r}: ({digest!r},\n        {ascii(text)}),\n")
parts.append(TAIL)
with open(os.path.join(HERE, "mlaa_v0_2_onefile.py"), "w", encoding="ascii", newline="\n") as handle:
    handle.write("".join(parts))
print("built mlaa_v0_2_onefile.py,", os.path.getsize(os.path.join(HERE, "mlaa_v0_2_onefile.py")), "bytes")
