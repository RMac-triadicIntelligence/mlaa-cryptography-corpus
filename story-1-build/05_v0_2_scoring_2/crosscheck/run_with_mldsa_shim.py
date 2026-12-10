#!/usr/bin/env python3
"""Run the blind seat's verifier UNMODIFIED, with one substitution: its
ML-DSA-65 primitive (a call out to the `openssl` command, which on this
machine is 3.0.13 and has no ML-DSA) is replaced by the same primitive from
Python `cryptography`. Nothing else in its module is touched: its canon, its
hashes, its walk, its receipts logic all run as returned.

usage: run_with_mldsa_shim.py <mlaa_verifier.py> <args for its main...>
"""
import importlib.util
import sys

from cryptography.hazmat.primitives.asymmetric import mldsa

path, rest = sys.argv[1], sys.argv[2:]
spec = importlib.util.spec_from_file_location("blind_verifier", path)
mod = importlib.util.module_from_spec(spec)
sys.modules["blind_verifier"] = mod
spec.loader.exec_module(mod)


def shim(pub_hex, sig_hex, msg):
    mod._openssl_calls[0] += 1          # keep its own counter honest
    try:
        mldsa.MLDSA65PublicKey.from_public_bytes(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), msg)
        return True
    except Exception:
        return False


mod._verify_mldsa65 = shim
sys.argv = [path] + rest
raise SystemExit(mod.main())
