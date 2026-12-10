#!/usr/bin/env python3
"""Pack the v0.4 build and the frozen v0.2 sources it imports into ONE runnable file.
usage: make_onefile4.py <dir holding the frozen v0.2 sources>   ->  mlaa_v0_4_onefile.py"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = sys.argv[1]
FILES = [("v0_2/" + n, os.path.join(V2, n)) for n in (
    "mlaa2_walk.py", "mlaa2_live.py", "mlaa2_reference.py", "mlaa2_battery.py", "mlaa2_verify_independent.py",
    "kernel/humble_seed_v0_7_1.py", "kernel/LICENSE_the-terrain-remembers", "kernel/NOTICE_the-terrain-remembers")]
FILES += [("v0_4/" + n, os.path.join(HERE, n)) for n in (
    "mlaa4_keeper.py", "mlaa4_live.py", "mlaa4_battery.py", "PREREG_v0_4.json", "PREREG_v0_4.sha256")]
packed = {}
for name, path in FILES:
    if os.path.exists(path):
        packed[name] = open(path, encoding="utf-8").read()
runner = '''#!/usr/bin/env python3
"""MLAA v0.4 in one file: the one-use Keeper build, the predictions sealed before it,
and the frozen v0.2 sources it imports. Nothing needs unzipping.

  python3 mlaa_v0_4_onefile.py > out.txt 2> err.txt     run the battery (once per live carrier this machine has)
  python3 mlaa_v0_4_onefile.py --unpack DIR              write the sources out to read them

Needs Python 3.10+ and `cryptography` (Ed25519 and Ed448; ML-DSA-65 if the build has it).
The SHA-256 of what was printed goes to stderr.
"""
import hashlib, os, subprocess, sys, tempfile

FILES = %s

def unpack(root):
    for name, text in FILES.items():
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--unpack":
        unpack(sys.argv[2]); print("wrote", len(FILES), "files into", sys.argv[2]); return 0
    carriers = ["ed448"]
    try:
        from cryptography.hazmat.primitives.asymmetric import mldsa  # noqa: F401
        carriers.append("ml-dsa-65")
    except Exception:
        pass
    out, code = [], 0
    with tempfile.TemporaryDirectory() as root:
        unpack(root)
        for carrier in carriers:
            run = subprocess.run([sys.executable, "-B", os.path.join(root, "v0_4", "mlaa4_battery.py"), os.path.join(root, "v0_2"), carrier],
                                 capture_output=True, text=True)
            out.append(run.stdout); sys.stderr.write(run.stderr); code = code or run.returncode
    text = "\\n".join(out)
    sys.stdout.write(text)
    sys.stderr.write("battery output sha256: " + hashlib.sha256(text.encode("utf-8")).hexdigest() + "\\n")
    return code

if __name__ == "__main__":
    raise SystemExit(main())
''' % ascii(packed)
out = os.path.join(HERE, "mlaa_v0_4_onefile.py")
open(out, "w", encoding="ascii").write(runner)
print("packed", len(packed), "files ->", out, os.path.getsize(out), "bytes")
