#!/usr/bin/env python3
"""Builds NUL-OS (unoptimized and optimized), boots it on the Python reference simulator and on the browser simulator with the same
scripted session, and checks the terminal text, package installation, dependency rules and that both simulators agree exactly."""
import json, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
import run_nul_os as R

SCRIPT = ["help", "nupkg list", "nupkg install bench", "nupkg install fib", "nupkg install bench", "bench", "nupkg install hello", "hello",
          "nupkg install calc", "calc 123456 x 789", "calc 1000 / 7", "calc 1000 % 7", "calc -9 / 2", "calc 5 / 0", "nupkg install primes", "primes 60",
          "nupkg install sort", "sort 5 3 9 -1 7", "fib 30", "nupkg remove fib", "nupkg show calc", "echo hello   world", "ls", "uname", "uptime", "nope", "nupkg remove bench",
          "nupkg remove fib", "fib 5", "halt"]
EXPECT = ["nupkg: bench depends on fib, which is not installed", "Setting up fib (1.0)", "Setting up bench (1.0)", "fib(20) = 6765", "Hello from a package running on the NUL core!",
          "\n97406784\n", "\n142\n", "\n6\n", "\n-4\n", "division by zero", "2 3 5 7 11 13 17 19 23 29 31 37 41 43 47 53 59", "(17 primes)", "-1 3 5 7 9", "fib(30) = 832040",
          "nupkg: cannot remove fib, bench depends on it", "Package: calc", "Status: installed", "hello world", "NUL-OS 0.1", "nope: command not found", "Removed bench", "Removed fib",
          "fib: command not found", "halted"]
bad = 0
def ok(c, m):
    global bad
    if not c: bad += 1; print("FAIL", m)
for o1 in (False, True):
    with tempfile.TemporaryDirectory() as d:
        iso = d + "/t.iso"; subprocess.run([sys.executable, ROOT + "/tools/build_nul_os.py", "--out", iso] + (["--O1"] if o1 else []), check=True, capture_output=True)
        out, c = R.session(R.read_iso(iso), SCRIPT)
        for e in EXPECT: ok(e in out, f"O{int(o1)}: missing {e!r}")
        ok(c.halted, "machine halted")
        j = json.loads(subprocess.run(["node", ROOT + "/tools/js_nul_os.js", iso] + SCRIPT, check=True, capture_output=True, text=True).stdout)
        ok(j["out"] == out, f"O{int(o1)}: browser simulator output differs")
        ok(j["n"] == c.n, f"O{int(o1)}: instruction counts differ: {j['n']} vs {c.n}")
        print(f"O{int(o1)}: {c.n} instructions, {len(out)} characters, simulators agree: {j['out'] == out and j['n'] == c.n}")
print("ALL OK" if not bad else f"{bad} FAILURE(S)"); sys.exit(1 if bad else 0)
