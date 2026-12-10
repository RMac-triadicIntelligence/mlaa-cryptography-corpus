#!/usr/bin/env python3
"""Pack the v0.5 build, the frozen v0.2 sources it imports, AND the schedule runner into ONE runnable file.

r2 changes one thing: the first one-file left out crosscheck/schedules.py, so a seat could not
re-run the 300 schedules. Every file the first one-file carried is carried here byte for byte.

usage: make_onefile5_r2.py <frozen v0.2 sources> <frozen v0.5 package>   ->  mlaa_v0_5_onefile_r2.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2, V5 = sys.argv[1], sys.argv[2]
FILES = [("v0_2/" + n, os.path.join(V2, n)) for n in (
    "mlaa2_walk.py", "mlaa2_live.py", "mlaa2_reference.py", "mlaa2_battery.py", "mlaa2_verify_independent.py",
    "kernel/humble_seed_v0_7_1.py", "kernel/LICENSE_the-terrain-remembers", "kernel/NOTICE_the-terrain-remembers")]
FILES += [("v0_5/" + n, os.path.join(V5, n)) for n in (
    "mlaa5.py", "mlaa5_battery.py", "PREREG_v0_5.json", "PREREG_v0_5.sha256", "crosscheck/schedules.py")]
packed = {}
for name, path in FILES:
    packed[name] = open(path, encoding="utf-8").read()
runner = '''#!/usr/bin/env python3
"""MLAA v0.5 in one file, r2: the Keeper that does not sign, the predictions sealed before it,
the frozen v0.2 sources it imports, and the schedule runner the first one-file left out.
Nothing needs unzipping. The v0.5 code is unchanged.

  python3 mlaa_v0_5_onefile_r2.py > out.txt 2> err.txt    the battery, then the random schedules (once per live carrier this machine has)
  python3 mlaa_v0_5_onefile_r2.py --battery                the battery only: same output as the first one-file
  python3 mlaa_v0_5_onefile_r2.py --schedules [N]          the schedules only (300 unless N is given)
  python3 mlaa_v0_5_onefile_r2.py --unpack DIR             write the sources out to read them

Needs Python 3.10+ and `cryptography` (Ed25519 and Ed448; ML-DSA-65 if the build has it).
The SHA-256 of what each part printed goes to stderr, per carrier and together.
"""
import hashlib, os, subprocess, sys, tempfile

FILES = %s

def unpack(root):
    for name, text in FILES.items():
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def part(label, root, carriers, script, extra):
    out, code = [], 0
    for carrier in carriers:
        run = subprocess.run([sys.executable, "-B", os.path.join(root, "v0_5", script)] + extra(root, carrier), capture_output=True, text=True)
        out.append(run.stdout); sys.stderr.write(run.stderr); code = code or run.returncode
        sys.stderr.write("%%s output sha256 (%%s): %%s\\n" %% (label, carrier, sha(run.stdout)))
    text = "\\n".join(out)
    sys.stdout.write(text)
    sys.stderr.write("%%s output sha256: %%s\\n" %% (label, sha(text)))
    return code

def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--unpack":
        unpack(args[1]); print("wrote", len(FILES), "files into", args[1]); return 0
    battery = not args or args[0] == "--battery"
    schedules = not args or args[0] == "--schedules"
    if not (battery or schedules):
        sys.stderr.write(__doc__); return 2
    runs = args[1] if len(args) == 2 and args[0] == "--schedules" else "300"
    carriers = ["ed448"]
    try:
        from cryptography.hazmat.primitives.asymmetric import mldsa  # noqa: F401
        carriers.append("ml-dsa-65")
    except Exception:
        pass
    code = 0
    with tempfile.TemporaryDirectory() as root:
        unpack(root)
        if battery:
            code = part("battery", root, carriers, "mlaa5_battery.py", lambda r, c: [os.path.join(r, "v0_2"), c]) or code
        if battery and schedules:
            sys.stdout.write("\\n" + "=" * 100 + "\\n\\n")
        if schedules:
            code = part("schedules", root, carriers, os.path.join("crosscheck", "schedules.py"),
                        lambda r, c: [os.path.join(r, "v0_2"), os.path.join(r, "v0_5"), c, runs]) or code
    return code

if __name__ == "__main__":
    raise SystemExit(main())
''' % ascii(packed)
out = os.path.join(HERE, "mlaa_v0_5_onefile_r2.py")
open(out, "w", encoding="ascii").write(runner)
print("packed", len(packed), "files ->", out, os.path.getsize(out), "bytes")
