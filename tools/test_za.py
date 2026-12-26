#!/usr/bin/env python3
"""Za atomics (cas, amoadd, amoswap): semantics, reserved cases, and a two-hart interleaving test where a cas spin lock must give
mutual exclusion (and the same code without the lock must lose updates, so the test can fail). JS vs Python and RTL are checked by
site/test_nulcore.py and tools/cosim_nulcore.py."""
import os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)
w = lambda c, o: int.from_bytes(c.mem[N.DATA_BASE - N.BASE + o:][:4], "little")

p = nulasm.assemble(open(ROOT + "/isa/programs_ext/za_basic.nul").read(), "za_basic"); c = N.Core(p.words, p.data); c.run(1000)
ok([w(c, 8 + 4 * i) for i in range(7)] == [0, 1, 0, 5, 10, 0x1234, 1], f"za_basic results {[hex(w(c, 8 + 4 * i)) for i in range(7)]}")
ok(w(c, 0) == 0 and w(c, 4) == 0x1234, "lock released, counter holds the swapped value")

def one(src):
    q = nulasm.assemble(src, "t"); k = N.Core(q.words, q.data); k.run(100); return k
k = one("main:\n la r1, 0x80010002\n li r2, 1\n amoadd r3, r1, r2\n hlt\n") if False else None
for mn in ("cas", "amoadd", "amoswap"):
    try: one(f"main:\n li r1, 0x80010002\n li r2, 1\n {mn} r3, r1, r2\n hlt\n"); ok(False, f"misaligned {mn} must be rejected")
    except Exception: pass
# a failed cas leaves memory alone, a successful one writes; rd = r0 is allowed (result discarded)
k = one("main:\n li r1, 0x80010000\n li r2, 7\n li r3, 3\n cas r3, r1, r2\n lw r4, [r1, 0]\n hlt\n"); ok(k.r[3] == 0 and k.r[4] == 0, "cas with wrong expectation must not write")
k = one("main:\n li r1, 0x80010000\n li r2, 7\n li r3, 0\n cas r3, r1, r2\n lw r4, [r1, 0]\n hlt\n"); ok(k.r[4] == 7, "cas with the right expectation writes")
k = one("main:\n li r1, 0x80010000\n li r2, 9\n amoadd r0, r1, r2\n lw r4, [r1, 0]\n hlt\n"); ok(k.r[4] == 9 and k.r[0] == 0, "amoadd with rd = r0")

# two harts share one memory; random interleaving of single steps. Each hart adds 1 to a counter 40 times.
def prog(locked):
    acq = "spin:\n    li r3, 0\n    cas r3, r20, r2\n    bne r3, r0, spin\n" if locked else ""
    rel = "    li r6, 0\n    amoswap r6, r20, r6\n" if locked else ""
    return f"""main:
    la r20, 0x80010000
    li r2, 1
    li r7, 40
    addi r21, r20, 4
loop:
{acq}    lw r4, [r21, 0]
    addi r4, r4, 1
    sw r4, [r21, 0]
{rel}    addi r7, r7, -1
    bne r7, r0, loop
    hlt
"""
def race(locked, seed):
    q = nulasm.assemble(prog(locked), "race"); a = N.Core(q.words, q.data); b = N.Core(q.words, q.data); b.mem = a.mem
    r = random.Random(seed); n = 0
    while not (a.halted and b.halted):
        h = r.choice([x for x in (a, b) if not x.halted]); 
        for _ in range(r.randrange(1, 4)):
            if not h.halted: h.step()
        n += 1; assert n < 200000, "livelock"
    return w(a, 4)
res = [race(True, s) for s in range(100)]
ok(all(v == 80 for v in res), f"locked counter must be 80 every time, got {sorted(set(res))}")
lost = [race(False, s) for s in range(100)]
ok(any(v < 80 for v in lost), "the unlocked control must lose updates (otherwise the test proves nothing)")
print(f"100 interleavings: locked always 80; unlocked control lost updates in {sum(v < 80 for v in lost)}")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
