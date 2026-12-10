#!/usr/bin/env python3
"""Pack v0.6, the frozen v0.2 sources it imports, and the v0.5 battery it is compared against, into ONE runnable file.
usage: make_onefile6.py <frozen v0.2 sources> <frozen v0.5 package>   ->  mlaa_v0_6_onefile.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2, V5 = sys.argv[1], sys.argv[2]
FILES = [("v0_2/" + n, os.path.join(V2, n)) for n in (
    "mlaa2_walk.py", "mlaa2_live.py", "mlaa2_reference.py", "mlaa2_battery.py", "mlaa2_verify_independent.py",
    "kernel/humble_seed_v0_7_1.py", "kernel/LICENSE_the-terrain-remembers", "kernel/NOTICE_the-terrain-remembers")]
FILES += [("v0_5/" + n, os.path.join(V5, n)) for n in ("mlaa5.py", "mlaa5_battery.py", "PREREG_v0_5.json", "PREREG_v0_5.sha256")]
FILES += [("v0_6/" + n, os.path.join(HERE, n)) for n in (
    "mlaa6.py", "mlaa6_battery.py", "mlaa5_to_mlaa6.diff", "crosscheck/schedules6.py", "crosscheck/v0_5_battery_on_v0_6.py", "crosscheck/one_rule_at_a_time.py")]
packed = {name: open(path, encoding="utf-8").read() for name, path in FILES}
runner = '''#!/usr/bin/env python3
"""MLAA v0.6 in one file: the story keeps its refusals. Nothing needs unzipping.
Carried: the v0.6 module and its battery, the frozen v0.2 sources it imports, the frozen v0.5 module
and battery it is compared against, and three cross-check runners.

No predictions were written for v0.6. Its battery says what happens and scores nothing.

  python3 mlaa_v0_6_onefile.py > out.txt 2> err.txt    the battery, the v0.5 battery run against v0.6, and 300 random schedules
  python3 mlaa_v0_6_onefile.py --battery                the v0.6 battery only
  python3 mlaa_v0_6_onefile.py --differential           the v0.5 battery, unchanged, run against the v0.6 module
  python3 mlaa_v0_6_onefile.py --schedules [N]          the random schedules only (300 unless N is given)
  python3 mlaa_v0_6_onefile.py --rules                  one v0.6 rule taken out at a time (slow)
  python3 mlaa_v0_6_onefile.py --unpack DIR             write the sources out to read them

Each part runs once per live carrier this machine has (Ed448; ML-DSA-65 if the build has it).
Needs Python 3.10+ and `cryptography`. The SHA-256 of what each part printed goes to stderr.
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
        run = subprocess.run([sys.executable, "-B", os.path.join(root, "v0_6", script)] + extra(root, carrier), capture_output=True, text=True)
        out.append(run.stdout); sys.stderr.write(run.stderr); code = code or run.returncode
        sys.stderr.write("%%s output sha256 (%%s): %%s\\n" %% (label, carrier, sha(run.stdout)))
    text = "\\n".join(out)
    sys.stdout.write(text)
    sys.stdout.write("\\n" + "=" * 100 + "\\n\\n")
    sys.stderr.write("%%s output sha256: %%s\\n" %% (label, sha(text)))
    return code

def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--unpack":
        unpack(args[1]); print("wrote", len(FILES), "files into", args[1]); return 0
    known = ("--battery", "--differential", "--schedules", "--rules")
    if args and args[0] not in known:
        sys.stderr.write(__doc__); return 2
    want = lambda name: (not args and name != "--rules") or (args and args[0] == name)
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
        v2, v5, v6 = (os.path.join(root, d) for d in ("v0_2", "v0_5", "v0_6"))
        if want("--battery"):
            code = part("battery", root, carriers, "mlaa6_battery.py", lambda r, c: [v2, c]) or code
        if want("--differential"):
            code = part("differential", root, carriers, os.path.join("crosscheck", "v0_5_battery_on_v0_6.py"), lambda r, c: [v2, v5, v6, c]) or code
        if want("--schedules"):
            code = part("schedules", root, carriers, os.path.join("crosscheck", "schedules6.py"), lambda r, c: [v2, v6, c, runs]) or code
        if want("--rules"):
            code = part("rules", root, carriers, os.path.join("crosscheck", "one_rule_at_a_time.py"), lambda r, c: [v2, v6, c]) or code
    return code

if __name__ == "__main__":
    raise SystemExit(main())
''' % ascii(packed)
out = os.path.join(HERE, "mlaa_v0_6_onefile.py")
open(out, "w", encoding="ascii").write(runner)
print("packed", len(packed), "files ->", out, os.path.getsize(out), "bytes")
