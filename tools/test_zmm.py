#!/usr/bin/env python3
"""Zmm (ldm/stm/pushm/popm) checks on the Python simulator:
  1. kernel_rr_zmm.nul is exactly what tools/make_kernel_zmm.py produces
  2. reserved encodings are rejected (not silently accepted)
  3. a page fault in the middle of an stm leaves memory and registers untouched (no partial effect) and the instruction restarts
  4. kernel comparison table: same results, fewer instructions, less code, cycles and energy as modelled
The JavaScript simulator and the RTL are checked against the Python one by site/test_nulcore.py and tools/cosim_nulcore.py."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N

bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

ok(subprocess.run([sys.executable, ROOT + "/tools/make_kernel_zmm.py", "--check"]).returncode == 0, "kernel_rr_zmm.nul is out of date: run tools/make_kernel_zmm.py")

# 2. reserved encodings
def enc(first, base, last, wb=0, junk=0, op=0x3A): return op << 26 | first << 21 | base << 16 | last << 11 | junk << 1 | wb
def runs(word):
    c = N.Core([word, 0x3F << 26], bytes(64)); c.r[1] = N.DATA_BASE
    try: c.step(); return True
    except (AssertionError, Exception): return False
ok(runs(enc(2, 1, 4)), "plain stm r1, r2, r4 must run")
ok(not runs(enc(4, 1, 2)), "first above last must be rejected")
ok(not runs(enc(1, 1, 4, wb=1)), "base inside the list with write-back must be rejected")
ok(not runs(enc(2, 1, 4, junk=1)), "reserved bits must be zero")
c = N.Core([enc(2, 1, 4), 0x3F << 26], bytes(64)); c.r[1] = N.DATA_BASE + 2
try: c.step(); ok(False, "misaligned base must be rejected")
except Exception: pass

# 3. page fault in the middle of an stm
src = """main:
    li   r9, 0x80010FF8
    li   r1, 11
    li   r2, 22
    li   r3, 33
    li   r4, 44
before: stm r9, r1, r4
    hlt
handler: hlt
"""
pr = nulasm.assemble(src, "pf"); lab = {k: N.BASE + 4 * v for k, v in pr.labels.items()}
c = N.Core(pr.words, pr.data)
ROOT_PT, L2 = 0x80020000, 0x80021000
def put(a, v): o = a - N.BASE; c.mem[o:o + 4] = (v & 0xFFFFFFFF).to_bytes(4, "little")
put(ROOT_PT + 4 * (0x80000000 >> 22), L2 | N.PTE_V)
put(L2 + 4 * ((0x80000000 >> 12) & 0x3FF), 0x80000000 | N.PTE_V | N.PTE_R | N.PTE_X)       # code page
put(L2 + 4 * ((0x80010000 >> 12) & 0x3FF), 0x80010000 | N.PTE_V | N.PTE_R | N.PTE_W)       # first data page; the next page is not mapped
c.csr["ptbase"] = ROOT_PT; c.csr["status"] = 0; c.csr["tvec"] = lab["handler"]
snap = bytes(c.mem[N.DATA_BASE - N.BASE: N.DATA_BASE - N.BASE + 0x2000])
for _ in range(7): c.step()
ok(c.csr["cause"] == N.CAUSE_SFAULT, f"cause {c.csr['cause']} (expected store page fault)")
ok(c.csr["tval"] == 0x80011000, f"fault address {c.csr['tval']:#x}")
ok(c.csr["epc"] == lab["before"], "epc must point at the stm so it can restart")
ok(bytes(c.mem[N.DATA_BASE - N.BASE: N.DATA_BASE - N.BASE + 0x2000]) == snap, "memory changed although the instruction faulted")
ok(c.r[1:5] == [11, 22, 33, 44] and c.r[9] == 0x80010FF8, "registers changed although the instruction faulted")
put(L2 + 4 * ((0x80011000 >> 12) & 0x3FF), 0x80011000 | N.PTE_V | N.PTE_R | N.PTE_W)      # map it and restart at epc
c.pc = c.csr["epc"]; c.halted = False; c.csr["status"] = 0; c.step()
off = 0x80010FF8 - N.BASE
ok([int.from_bytes(c.mem[off + 4 * i: off + 4 * i + 4], "little") for i in range(4)] == [11, 22, 33, 44], "restarted stm did not store all four words")

# 4. comparison
def run(f):
    p = nulasm.assemble(open(ROOT + "/isa/programs_ext/" + f).read(), f); k = N.Core(p.words, p.data); k.run(3_000_000)
    w = lambda a: int.from_bytes(k.mem[a - N.BASE:a - N.BASE + 4], "little")
    n = (w(N.DATA_BASE + 12) - 0x80038000) // 4; return k, [w(0x80038000 + 4 * i) for i in range(n)][-7:], len(p.words), nulasm.energy(k)
a, ra, wa, ea = run("kernel_rr.nul"); b, rb, wb_, eb = run("kernel_rr_zmm.nul")
ok(ra[3:6] == rb[3:6] == [1125750, 21413400, 16381], "kernel task results differ")
ok(ra[0:3] == rb[0:3], "kernel-reported per-task instruction counts differ")
pct = lambda x, y: f"{100 * (y - x) / x:+.0f}%"
print(f"kernel      instructions {a.n:6d} -> {b.n:6d} ({pct(a.n, b.n)})   code words {wa} -> {wb_} ({pct(wa, wb_)})")
print(f"            cycles       {a.n + a.extra_cycles:6d} -> {b.n + b.extra_cycles:6d} ({pct(a.n + a.extra_cycles, b.n + b.extra_cycles)})   energy (model units) {ea:.0f} -> {eb:.0f} ({pct(ea, eb)})")
print("ALL OK" if not bad else f"{bad} FAILURE(S)"); sys.exit(1 if bad else 0)
