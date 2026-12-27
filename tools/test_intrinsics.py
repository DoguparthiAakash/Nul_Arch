#!/usr/bin/env python3
"""NULCC intrinsics for Zp (packed int8) and Za (atomics): compile tools/intrinsics_zpza.c at -O0 and -O1, run it, compare with expected values
computed here from the definitions (bytewise wraparound, signed saturation, signed byte maximum, byte sum, old-value results)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nucc, nulisa as N

def lanes(v): return [(v >> (8 * i)) & 255 for i in range(4)]
def pack(l): return sum((x & 255) << (8 * i) for i, x in enumerate(l))
def s8(x): return x - 256 if x > 127 else x
def sat(x): return max(-128, min(127, x)) & 255
a, b = 0x01020304, 0x7F7F0102
exp = [pack([x + y for x, y in zip(lanes(a), lanes(b))]), pack([x - y for x, y in zip(lanes(a), lanes(b))]),
       pack([sat(s8(x) + s8(y)) for x, y in zip(lanes(0x7F7F7F7F), lanes(0x01010101))]),
       pack([x if s8(x) >= s8(y) else y for x, y in zip(lanes(0x01FF0203), lanes(0x02000104))]), sum(lanes(0x01020304)),
       5, 8, 8, 100, 0, 1, 1, 1]
bad = 0
for flags in ([], ["-O1"]):
    prog = nucc.build([ROOT + "/tools/intrinsics_zpza.c"], flags)
    c = N.Core(prog.words, prog.data); c.run()
    got = [int.from_bytes(c.mem[0x38000 + 4 * i:0x38000 + 4 * i + 4], "little") for i in range(len(exp))]
    ok = got == exp; bad += not ok
    print(("ok   " if ok else "FAIL ") + f"intrinsics {' '.join(flags) or '-O0'}: {len(prog.words)} instructions", "" if ok else f"\n  got {[hex(x) for x in got]}\n  exp {[hex(x) for x in exp]}")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(1 if bad else 0)
