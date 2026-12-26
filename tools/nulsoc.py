#!/usr/bin/env python3
"""NXS-2 reference floorplan: block table, address map checks, a descriptor-driven matrix engine model attached to the
NUL-N1 reference simulator through a memory-mapped doorbell, and an SVG floorplan.
Everything here is SPECIFIED or MODELED. Nothing is synthesized or measured."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N

# (row, col, span, name, kind, status) laid out as in the reference picture the project is using; NUL names for each block
BLOCKS = [
 (0,0,1,"PCIe / peripheral I/O","io","not started"), (0,1,1,"Display engine","gfx","not started"), (0,2,1,"LPDDR5 ctrl 0","mem","not started"), (0,3,1,"LPDDR5 ctrl 1","mem","not started"),
 (1,0,1,"NUL-P1 core 0","cpu","NUL-N1 RTL (ISA), cluster not started"), (1,1,1,"NUL-P1 core 1","cpu","as core 0"), (1,2,1,"NUL-P1 core 2","cpu","as core 0"), (1,3,1,"NUL-P1 core 3","cpu","as core 0"),
 (2,0,1,"L2 cache 0","cache","not started"), (2,1,1,"L2 cache 1","cache","not started"), (2,2,1,"L2 cache 2","cache","not started"), (2,3,1,"L2 cache 3","cache","not started"),
 (3,0,2,"System level cache (target 8 MiB)","cache","not started"), (3,2,2,"NUL-XB interconnect (crossbar)","fabric","not started"),
 (4,0,1,"NUL-T systolic array","tensor","model: tools/nulhm.py, tools/nulsoc.py"), (4,1,1,"NUL-T local memory","tensor","model"),
 (4,2,1,"NUL-U MAC engine","neural","model"), (4,3,1,"NUL-U SRAM","neural","model"),
]
GFX = ["NUL-G cluster %d" % i for i in range(4)]

# address map (physical). Core RAM stays at 0x80000000 as in NUL-ISA v0.1.
MAP = [("boot ROM", 0x00001000, 0x10000), ("NUL-T engine registers", 0x40000000, 0x1000), ("NUL-U engine registers", 0x40001000, 0x1000),
       ("display registers", 0x40002000, 0x1000), ("PCIe config + windows", 0x50000000, 0x10000000), ("DRAM (LPDDR5)", 0x80000000, 0x40000000)]
def check_map():
    bad = []
    s = sorted(MAP, key=lambda m: m[1])
    for (n1, b1, z1), (n2, b2, z2) in zip(s, s[1:]):
        if b1 + z1 > b2: bad.append(f"{n1} overlaps {n2}")
    for n, b, z in s:
        if b % 0x1000 or z % 0x1000: bad.append(f"{n} not page aligned")
        if b + z > 1 << 32: bad.append(f"{n} past 4 GiB")
    return bad

# ---------------- matrix engine (NUL-T / NUL-U): descriptor in memory, doorbell write, done flag in memory
DOORBELL = 0x40000000          # store the descriptor address here to start
# descriptor (8 words): 0 op (1 = int8 matmul, C = A x B, int32 accumulate)  1 A addr  2 B addr  3 C addr  4 M  5 N  6 K  7 status (0 idle/busy, 1 done, 0xE.. error)
def put(buf, o, v): buf[o:o + 4] = v.to_bytes(4, "little")
class Engine:
    def __init__(self, dim=4, sat=False): self.dim = dim; self.busy_cycles = 0; self.jobs = 0
    def cycles(self, m, n, k):          # skewed systolic array, dim x dim tiles, one tile after another: fill + K + drain
        d = self.dim; tiles = -(-m // d) * -(-n // d); return tiles * (k + 2 * d - 2)
    def run(self, mem, base, desc):
        g = lambda i: int.from_bytes(mem[desc - base + 4 * i:][:4], "little")
        op, a, b, c, m, n, k = (g(i) for i in range(7))
        def err(code): put(mem, desc - base + 28, code); return 0
        if op != 1: return err(0xE0000001)
        if not (m and n and k) or max(m, n, k) > 256: return err(0xE0000002)
        for addr, size in ((a, m * k), (b, k * n), (c, 4 * m * n)):
            if addr < base or addr + size > base + len(mem) or (size == 4 * m * n and addr % 4): return err(0xE0000003)
        s8 = lambda x: x - 256 if x > 127 else x
        A = [[s8(mem[a - base + i * k + j]) for j in range(k)] for i in range(m)]
        B = [[s8(mem[b - base + i * n + j]) for j in range(n)] for i in range(k)]
        for i in range(m):
            for j in range(n):
                v = sum(A[i][t] * B[t][j] for t in range(k)) & 0xFFFFFFFF
                put(mem, c - base + 4 * (i * n + j), v)
        put(mem, desc - base + 28, 1)
        self.jobs += 1; cy = self.cycles(m, n, k); self.busy_cycles += cy; return cy

class SoCCore(N.Core):
    """NUL-N1 reference simulator plus the doorbell. The ISA is unchanged: it is an ordinary word store to an address outside RAM."""
    def __init__(self, words, data=b"", engine=None):
        super().__init__(words, data); self.engine = engine or Engine(); self.engine_cycles = 0
    def st(self, a, v, size):
        if a == DOORBELL and size == 4: self.engine_cycles += self.engine.run(self.mem, N.BASE, v); return
        super().st(a, v, size)

def floorplan_svg():
    col = {"io":"#e5e7eb","gfx":"#bfdbfe","mem":"#fde68a","cpu":"#fecaca","cache":"#fca5a5","fabric":"#fed7aa","tensor":"#ddd6fe","neural":"#bbf7d0"}
    L = [(0,0,2,"PCIe / peripheral I/O","io"),(0,2,2,"Display engine","gfx"),(0,4,2,"LPDDR5 ctrl 0","mem"),(0,6,2,"LPDDR5 ctrl 1","mem")]
    L += [(1,i,1,"NUL-P1 core %d" % i,"cpu") for i in range(4)] + [(2,i,1,"L2 cache %d" % i,"cache") for i in range(4)]
    L += [(1,4,2,"NUL-G cluster 0","gfx"),(1,6,2,"NUL-G cluster 1","gfx"),(2,4,2,"NUL-G cluster 2","gfx"),(2,6,2,"NUL-G cluster 3","gfx")]
    L += [(3,0,4,"System level cache (target 8 MiB)","cache"),(3,4,4,"NUL-XB interconnect","fabric")]
    L += [(4,0,2,"NUL-T systolic array","tensor"),(4,2,2,"NUL-T local memory","tensor"),(4,4,2,"NUL-U MAC engine","neural"),(4,6,2,"NUL-U SRAM","neural")]
    g, cw, rh = 8, 108, 52; W = 8 * (cw + g) + g; H = 5 * (rh + g) + g + 34
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="13"><rect width="{W}" height="{H}" fill="white"/>']
    for r, c, sp, t, k in L:
        x, y, w = g + c * (cw + g), g + r * (rh + g), sp * cw + (sp - 1) * g
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{rh}" rx="4" fill="{col[k]}" stroke="#334155"/><text x="{x + w // 2}" y="{y + rh // 2 + 5}" text-anchor="middle">{t}</text>')
    o.append(f'<text x="{g}" y="{H - 10}" font-size="11" fill="#475569">NXS-2 reference floorplan. Specified, not implemented; not to scale. Only the NUL-N1 core ISA exists as RTL.</text></svg>')
    return "\n".join(o) + "\n"

# ---------------- checks
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

def main():
    for m in check_map(): ok(False, m)
    print("address map:"); [print(f"  {n:26}{b:#012x}  {z:#x}") for n, b, z in MAP]
    # matmul demo: scalar loops vs the engine, same result
    M = Nn = K = 8
    A = bytes((i * 7 + 3) % 256 for i in range(M * K)); B = bytes((i * 5 + 11) % 256 for i in range(K * Nn))
    s8 = lambda x: x - 256 if x > 127 else x
    exp = [sum(s8(A[i * K + t]) * s8(B[t * Nn + j]) for t in range(K)) & 0xFFFFFFFF for i in range(M) for j in range(Nn)]
    data = A + B + bytes(4 * M * Nn) + (1).to_bytes(4, "little") + (N.DATA_BASE).to_bytes(4, "little") + (N.DATA_BASE + 64).to_bytes(4, "little") + (N.DATA_BASE + 128).to_bytes(4, "little") + M.to_bytes(4, "little") + Nn.to_bytes(4, "little") + K.to_bytes(4, "little") + bytes(4)
    desc = N.DATA_BASE + 64 + 64 + 256
    src = f"""main:
    li r1, {desc:#x}
    li r2, 0x40000000
    sw r1, [r2, 0]          ; doorbell
    lw r3, [r1, 28]         ; done flag
    hlt
"""
    # scalar baseline: int8 multiply-accumulate loops, same data, no engine
    base_src = f"""main:
    li r10, {N.DATA_BASE:#x}
    li r11, {N.DATA_BASE + 64:#x}
    li r12, {N.DATA_BASE + 128:#x}
    li r4, 0                ; i
iloop:
    li r5, 0                ; j
jloop:
    li r6, 0                ; sum
    li r7, 0                ; t
tloop:
    li r8, {K}
    mul r9, r4, r8
    add r9, r9, r7
    add r9, r9, r10
    lb r13, [r9, 0]
    mul r9, r7, r8
    add r9, r9, r5
    add r9, r9, r11
    lb r14, [r9, 0]
    mul r13, r13, r14
    add r6, r6, r13
    addi r7, r7, 1
    li r8, {K}
    blt r7, r8, tloop
    li r8, {Nn}
    mul r9, r4, r8
    add r9, r9, r5
    add r9, r12, r9, lsl 2
    sw r6, [r9, 0]
    addi r5, r5, 1
    blt r5, r8, jloop
    addi r4, r4, 1
    blt r4, r8, iloop
    hlt
"""
    p = nulasm.assemble(src, "engine"); c = SoCCore(p.words, data); c.run(1000)
    got = [int.from_bytes(c.mem[N.DATA_BASE - N.BASE + 128 + 4 * i:][:4], "little") for i in range(M * Nn)]
    ok(got == exp, "engine result differs from the independent int8 matmul"); ok(c.r[3] == 1, "done flag not set")
    q = nulasm.assemble(base_src, "scalar"); s = N.Core(q.words, data); s.run(5_000_000)
    got2 = [int.from_bytes(s.mem[N.DATA_BASE - N.BASE + 128 + 4 * i:][:4], "little") for i in range(M * Nn)]
    ok(got2 == exp, "scalar baseline differs")
    print(f"8x8x8 int8 matmul: scalar loops {s.n} instructions; engine program {c.n} instructions + {c.engine_cycles} modeled engine cycles ({c.engine.dim}x{c.engine.dim} array)")
    # error paths: unknown op, zero size, address outside RAM
    for fld, val, code in ((0, 9, 0xE0000001), (4, 0, 0xE0000002), (1, 0x10, 0xE0000003)):
        d = bytearray(data); put(d, desc - N.DATA_BASE + 4 * fld, val); e = SoCCore(p.words, bytes(d)); e.run(1000)
        ok(e.r[3] == code, f"descriptor field {fld}={val:#x} should give {code:#x}, got {e.r[3]:#x}")
    # modeled latency scales with tile count
    en = Engine(4); ok(en.cycles(4, 4, 4) == 4 + 6 and en.cycles(8, 8, 8) == 4 * (8 + 6), "latency formula")
    # a plain store outside RAM and outside the doorbell still faults
    f = SoCCore(nulasm.assemble("main:\n li r1, 0x40000008\n sw r1, [r1, 0]\n hlt\n", "x").words)
    try: f.run(100); ok(False, "store to an unmapped address must fault")
    except Exception: pass
    if "--svg" in sys.argv:
        open(ROOT + "/docs/architecture/images/nxs2_floorplan.svg", "w").write(floorplan_svg()); print("wrote floorplan svg")
    print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
if __name__ == "__main__": main()
