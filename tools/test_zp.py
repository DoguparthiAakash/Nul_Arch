#!/usr/bin/env python3
"""Zp packed int8 ops: Python simulator vs. lane values computed here from the written definition (not from nulisa)."""
import os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N

def lanes(v): return [((v >> 8 * i) & 255) - (256 if (v >> 8 * i) & 128 else 0) for i in range(4)]
def pack(l): return sum((x & 255) << 8 * i for i, x in enumerate(l))
def clamp(x): return max(-128, min(127, x))
REF = {"padd8": lambda a, b: pack([x + y for x, y in zip(lanes(a), lanes(b))]),
       "psub8": lambda a, b: pack([x - y for x, y in zip(lanes(a), lanes(b))]),
       "paddsat8": lambda a, b: pack([clamp(x + y) for x, y in zip(lanes(a), lanes(b))]),
       "pmax8": lambda a, b: pack([max(x, y) for x, y in zip(lanes(a), lanes(b))])}
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

def exec_(mn, a, b):
    t = f"main:\n li r1, {a}\n li r2, {b}\n {mn} r3, r1, r2\n hlt\n" if mn != "phsum8" else f"main:\n li r1, {a}\n phsum8 r3, r1\n hlt\n"
    p = nulasm.assemble(t, "zp"); c = N.Core(p.words, p.data); c.run(1000); return c.r[3]

edge = [0, 0x7F7F7F7F, 0x80808080, 0xFFFFFFFF, 0x7F81FF01, 0x01807F02, 0x01010101, 0x80017F80]
random.seed(7); vals = edge + [random.getrandbits(32) for _ in range(40)]
n = 0
for mn, f in REF.items():
    for a in vals:
        for b in random.sample(vals, 12):
            ok(exec_(mn, a, b) == f(a, b), f"{mn} {a:#x} {b:#x}"); n += 1
for a in vals:
    ok(exec_("phsum8", a, 0) == sum(lanes(a)) & 0xFFFFFFFF, f"phsum8 {a:#x}"); n += 1
# the example program
p = nulasm.assemble(open(ROOT + "/isa/programs_ext/zp_basic.nul").read(), "zp_basic"); c = N.Core(p.words, p.data); c.run(1000)
a, b = 0x7F81FF01, 0x01807F02
exp = [REF["padd8"](a, b), REF["psub8"](a, b), REF["paddsat8"](a, b), REF["pmax8"](a, b), sum(lanes(a)) & 0xFFFFFFFF, sum(lanes(b)) & 0xFFFFFFFF]
got = [int.from_bytes(bytes(c.mem[N.DATA_BASE - N.BASE + 4 * i:][:4]), "little") if hasattr(c, "mem") else None for i in range(6)]
print("zp_basic results", [hex(g) if g is not None else None for g in got])
if got[0] is not None: ok(got == exp, f"zp_basic expected {[hex(x) for x in exp]}")
print(f"{n} cases"); print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
