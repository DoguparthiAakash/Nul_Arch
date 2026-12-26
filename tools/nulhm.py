#!/usr/bin/env python3
"""NUL-HM: reference model of a hybrid machine whose instruction words carry a 3-bit paradigm tag.

One 32-bit word, bits [31:29] choose how the rest is decoded:
  0 RISC     register-register / load-store          4 VLIW     two operations in one word
  1 STACK    operand stack                           5 SIMD     four 8-bit lanes in a register
  2 ACC      accumulator                             6 TTA      one data transport (move) per word
  3 OISC     subleq (one instruction)                7 ENGINE   systolic matrix unit (modeled)
Dataflow and CGRA are not modeled here (see docs/architecture/NUL_HM.md). The cost model is one cycle per word, except
the engine, which uses the latency formula of a skewed systolic array. Everything printed is MODELED, not measured on hardware.

  python3 tools/nulhm.py            run the self-checks and print the comparison table"""
import sys

M32 = 0xFFFFFFFF
def s32(x): x &= M32; return x - (1 << 32) if x >> 31 else x
def sx(x, n): x &= (1 << n) - 1; return x - (1 << n) if x >> (n - 1) else x

# ---------------------------------------------------------------- encoders (the assembler)
RISC_OPS = {"halt": 0, "add": 1, "sub": 2, "addi": 3, "lw": 4, "sw": 5, "bne": 6, "jmp": 7, "mul": 8, "li": 9, "blt": 10}
def risc(op, rd=0, rs1=0, x=0): return 0 << 29 | RISC_OPS[op] << 24 | rd << 19 | rs1 << 14 | (x & 0x3FFF)
STACK_OPS = {"push": 0, "add": 1, "mul": 2, "lw": 3, "sw": 4, "dup": 5, "drop": 6, "swap": 7, "rpush": 8, "rpop": 9, "bnz": 10, "sub": 11}
def stack(op, imm=0): return 1 << 29 | STACK_OPS[op] << 24 | (imm & 0xFFFFFF)
ACC_OPS = {"lda": 0, "sta": 1, "add": 2, "mul": 3, "ldai": 4, "addi": 5, "sub": 6}
def acc(op, x=0): return 2 << 29 | ACC_OPS[op] << 24 | (x & 0xFFFFFF)
def oisc(a, b, target): return 3 << 29 | a << 24 | b << 19 | (target & 0xFFFF)            # subleq: R[b] -= R[a]; if R[b] <= 0: pc = target
SLOT_OPS = {"nop": 0, "add": 1, "sub": 2, "mul": 3, "lw": 4, "sw": 5, "addi": 6}
def slot(op="nop", rd=0, rs1=0, x=0): return SLOT_OPS[op] << 10 | rd << 7 | rs1 << 4 | (x & 15)        # registers r0..r7 only; x is rs2 or a 4-bit immediate
def vliw(a, b): return 4 << 29 | a << 14 | b
SIMD_OPS = {"padd": 0, "pmul": 1, "pdot": 2, "phsum": 3}
def simd(op, rd, rs1, rs2=0): return 5 << 29 | SIMD_OPS[op] << 24 | rd << 19 | rs1 << 14 | rs2 << 9
PORT = {f"r{i}": i for i in range(16)}; PORT.update({"add.a": 32, "add.t": 33, "add.r": 34, "mul.a": 40, "mul.t": 41, "mul.r": 42,
                                                     "ld.t": 48, "ld.r": 49, "st.a": 50, "st.t": 51})
def tta(src, dst): return 6 << 29 | (PORT[src] if isinstance(src, str) else 0x80 | src) << 16 | PORT[dst] << 8 | 0          # an int src is a small constant
def engine(ra, rb, rc): return 7 << 29 | ra << 19 | rb << 14 | rc << 9


# ---------------------------------------------------------------- the machine
class Machine:
    def __init__(self, prog, mem=None):
        self.prog = list(prog); self.mem = dict(mem or {}); self.R = [0] * 32; self.S = []; self.A = 0
        self.pc = 0; self.cycles = 0; self.words = 0; self.halted = False; self.ops = 0
        self.tta = {"add.a": 0, "add.r": 0, "mul.a": 0, "mul.r": 0, "ld.r": 0, "st.a": 0}; self.mix = {}

    def w(self, a): return self.mem.get(a & ~3, 0)
    def run(self, limit=1_000_000):
        while not self.halted and self.words < limit: self.step()
        return self

    def step(self):
        w = self.prog[self.pc]; self.pc += 1; self.words += 1; self.cycles += 1; tag = w >> 29; R = self.R
        self.mix[tag] = self.mix.get(tag, 0) + 1
        if tag == 0:
            op = w >> 24 & 31; rd = w >> 19 & 31; rs1 = w >> 14 & 31; x = w & 0x3FFF; sxv = sx(x, 14); self.ops += 1
            if op == 0: self.halted = True
            elif op == 1: R[rd] = (R[rs1] + R[x & 31]) & M32
            elif op == 2: R[rd] = (R[rs1] - R[x & 31]) & M32
            elif op == 3: R[rd] = (R[rs1] + sxv) & M32
            elif op == 4: R[rd] = self.w(R[rs1] + sxv)
            elif op == 5: self.mem[(R[rs1] + sxv) & ~3 & M32] = R[rd]
            elif op == 6:
                if R[rd] != R[rs1]: self.pc += sxv - 1
            elif op == 7: self.pc = x
            elif op == 8: R[rd] = (R[rs1] * R[x & 31]) & M32
            elif op == 9: R[rd] = sxv & M32
            elif op == 10:
                if s32(R[rd]) < s32(R[rs1]): self.pc += sxv - 1
            R[0] = 0
        elif tag == 1:
            op = w >> 24 & 31; imm = w & 0xFFFFFF; S = self.S; self.ops += 1
            if op == 0: S.append(sx(imm, 24) & M32)
            elif op in (1, 2, 11): b = S.pop(); a = S.pop(); S.append(((a + b) if op == 1 else (a * b) if op == 2 else (a - b)) & M32)
            elif op == 3: S.append(self.w(S.pop()))
            elif op == 4: a = S.pop(); v = S.pop(); self.mem[a & ~3] = v
            elif op == 5: S.append(S[-1])
            elif op == 6: S.pop()
            elif op == 7: S[-1], S[-2] = S[-2], S[-1]
            elif op == 8: S.append(R[imm & 31])
            elif op == 9: R[imm & 31] = S.pop(); R[0] = 0
            elif op == 10:
                if S.pop() != 0: self.pc += sx(imm, 24) - 1
        elif tag == 2:
            op = w >> 24 & 31; x = w & 0xFFFFFF; self.ops += 1
            if op == 0: self.A = R[x & 31]
            elif op == 1: R[x & 31] = self.A; R[0] = 0
            elif op == 2: self.A = (self.A + R[x & 31]) & M32
            elif op == 3: self.A = (self.A * R[x & 31]) & M32
            elif op == 4: self.A = sx(x, 24) & M32
            elif op == 5: self.A = (self.A + sx(x, 24)) & M32
            elif op == 6: self.A = (self.A - R[x & 31]) & M32
        elif tag == 3:
            a, b, t = w >> 24 & 31, w >> 19 & 31, w & 0xFFFF; self.ops += 1
            R[b] = (R[b] - R[a]) & M32; R[0] = 0
            if s32(R[b]) <= 0: self.pc = t
        elif tag == 4:
            old = list(R); self.ops += 2
            for sl in (w >> 14 & 0x3FFF, w & 0x3FFF):
                op = sl >> 10 & 15; rd = sl >> 7 & 7; r1 = sl >> 4 & 7; x = sl & 15
                if op == 1: R[rd] = (old[r1] + old[x & 7]) & M32
                elif op == 2: R[rd] = (old[r1] - old[x & 7]) & M32
                elif op == 3: R[rd] = (old[r1] * old[x & 7]) & M32
                elif op == 4: R[rd] = self.w(old[r1] + 4 * x)
                elif op == 5: self.mem[(old[r1] + 4 * x) & ~3] = old[rd]
                elif op == 6: R[rd] = (old[r1] + sx(x, 4)) & M32
            R[0] = 0
        elif tag == 5:
            op = w >> 24 & 31; rd = w >> 19 & 31; a = R[w >> 14 & 31]; b = R[w >> 9 & 31]; self.ops += 4
            la = [sx(a >> (8 * i), 8) for i in range(4)]; lb = [sx(b >> (8 * i), 8) for i in range(4)]
            if op == 0: R[rd] = sum(((x + y) & 255) << (8 * i) for i, (x, y) in enumerate(zip(la, lb)))
            elif op == 1: R[rd] = sum(((x * y) & 255) << (8 * i) for i, (x, y) in enumerate(zip(la, lb)))
            elif op == 2: R[rd] = (R[rd] + sum(x * y for x, y in zip(la, lb))) & M32           # dot product of four byte pairs, accumulated
            elif op == 3: R[rd] = sum(la) & M32
            R[0] = 0
        elif tag == 6:
            s = w >> 16 & 0xFF; d = w >> 8 & 0xFF; self.ops += 1; T = self.tta
            inv = {v: k for k, v in PORT.items()}
            v = (s & 0x7F) if s & 0x80 else (R[s] if s < 16 else T[inv[s]])
            name = inv[d]
            if d < 16: R[d] = v & M32; R[0] = 0
            elif name == "add.a": T["add.a"] = v
            elif name == "add.t": T["add.r"] = (T["add.a"] + v) & M32
            elif name == "mul.a": T["mul.a"] = v
            elif name == "mul.t": T["mul.r"] = (T["mul.a"] * v) & M32
            elif name == "ld.t": T["ld.r"] = self.w(v)
            elif name == "st.a": T["st.a"] = v
            elif name == "st.t": self.mem[T["st.a"] & ~3] = v
        else:                                                    # tag 7: 4x4 integer matrix multiply on a modeled systolic array
            ra, rb, rc = R[w >> 19 & 31], R[w >> 14 & 31], R[w >> 9 & 31]; n = 4; self.ops += n ** 3
            for i in range(n):
                for j in range(n):
                    self.mem[rc + 4 * (i * n + j)] = sum(s32(self.w(ra + 4 * (i * n + k))) * s32(self.w(rb + 4 * (k * n + j))) for k in range(n)) & M32
            self.cycles += 3 * n - 2 - 1                          # skewed array: first result after n cycles, last after 3n-2; the word itself already cost one


# ---------------------------------------------------------------- the same task in every style: dot product of two vectors of eight int8 values
A_ = [3, -2, 5, 7, -1, 4, 6, -8]; B_ = [2, 9, -4, 1, 3, -5, 2, 6]; EXPECT = sum(x * y for x, y in zip(A_, B_))
XA, XB, OUT = 0x1000, 0x1100, 0x1200                           # unpacked arrays (one int per word), result address
PA, PB = 0x1300, 0x1400                                        # packed arrays (four int8 per word)
def unpacked(): return {**{XA + 4 * i: v & M32 for i, v in enumerate(A_)}, **{XB + 4 * i: v & M32 for i, v in enumerate(B_)}}
def pack(v): return sum((x & 255) << (8 * i) for i, x in enumerate(v)) & M32
def packed(): return {PA: pack(A_[:4]), PA + 4: pack(A_[4:]), PB: pack(B_[:4]), PB + 4: pack(B_[4:])}
def result(m): return s32(m.w(OUT))

def prog_risc():
    p = [risc("li", 1, 0, XA), risc("li", 2, 0, XB), risc("li", 3, 0, 8), risc("li", 4, 0, 0)]      # r1,r2 pointers, r3 count, r4 sum
    loop = len(p)
    p += [risc("lw", 5, 1, 0), risc("lw", 6, 2, 0), risc("mul", 5, 5, 6), risc("add", 4, 4, 5),
          risc("addi", 1, 1, 4), risc("addi", 2, 2, 4), risc("addi", 3, 3, -1), risc("bne", 3, 0, loop - len(p) - 7)]
    p[-1] = risc("bne", 3, 0, loop - (len(p) - 1)); p += [risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]
    return p

def prog_stack():
    p = [stack("push", 0)]                                      # running sum on the stack
    for i in range(8):
        p += [stack("push", XA + 4 * i), stack("lw"), stack("push", XB + 4 * i), stack("lw"), stack("mul"), stack("add")]
    p += [stack("push", OUT), stack("sw"), risc("halt")]; return p

def prog_acc():
    p = [risc("li", 1, 0, XA), risc("li", 2, 0, XB), risc("li", 3, 0, 8), risc("li", 4, 0, 0)]
    loop = len(p)
    p += [risc("lw", 5, 1, 0), risc("lw", 6, 2, 0), acc("lda", 5), acc("mul", 6), acc("add", 4), acc("sta", 4),
          risc("addi", 1, 1, 4), risc("addi", 2, 2, 4), risc("addi", 3, 3, -1), risc("bne", 3, 0, 0)]
    p[-1] = risc("bne", 3, 0, loop - (len(p) - 1)); p += [risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]; return p

def prog_vliw():
    p = [risc("li", 1, 0, XA), risc("li", 2, 0, XB), risc("li", 3, 0, 4), risc("li", 4, 0, 0)]
    loop = len(p)
    p += [vliw(slot("lw", 5, 1, 0), slot("lw", 6, 2, 0)),
          vliw(slot("lw", 7, 1, 1), slot("mul", 5, 5, 6)),
          vliw(slot("lw", 6, 2, 1), slot("add", 4, 4, 5)),
          vliw(slot("mul", 7, 7, 6), slot("nop")),
          vliw(slot("add", 4, 4, 7), slot("nop")),
          risc("addi", 1, 1, 8), risc("addi", 2, 2, 8), risc("addi", 3, 3, -1), risc("bne", 3, 0, 0)]
    p[-1] = risc("bne", 3, 0, loop - (len(p) - 1)); p += [risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]; return p

def prog_simd():
    p = [risc("li", 1, 0, PA), risc("li", 2, 0, PB), risc("li", 4, 0, 0), risc("lw", 5, 1, 0), risc("lw", 6, 2, 0), simd("pdot", 4, 5, 6),
         risc("lw", 5, 1, 4), risc("lw", 6, 2, 4), simd("pdot", 4, 5, 6), risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]
    return p

def prog_tta():
    p = [risc("li", 4, 0, 0)]
    for i in range(8):
        p += [risc("li", 8, 0, XA + 4 * i), tta("r8", "ld.t"), tta("ld.r", "mul.a"),     # a[i] -> multiplier operand
              risc("li", 8, 0, XB + 4 * i), tta("r8", "ld.t"), tta("ld.r", "mul.t"),     # b[i] -> trigger the multiply
              tta("r4", "add.a"), tta("mul.r", "add.t"), tta("add.r", "r4")]             # sum += product, three moves
    p += [risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]; return p

def matmul_task():
    n = 4; A = [[(i * 3 + j) % 5 - 2 for j in range(n)] for i in range(n)]; B = [[(i + 2 * j) % 7 - 3 for j in range(n)] for i in range(n)]
    base = {0x1500 + 4 * (i * n + j): A[i][j] & M32 for i in range(n) for j in range(n)}; base.update({0x1600 + 4 * (i * n + j): B[i][j] & M32 for i in range(n) for j in range(n)})
    C = [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    sysp = [risc("li", 1, 0, 0x1500), risc("li", 2, 0, 0x1600), risc("li", 3, 0, 0x1700), engine(1, 2, 3), risc("halt")]
    # scalar version: three nested loops, written with the RISC tag
    p = [risc("li", 10, 0, 0x1500), risc("li", 11, 0, 0x1600), risc("li", 12, 0, 0x1700), risc("li", 13, 0, 0), risc("li", 20, 0, 4)]      # r13 = i
    i_loop = len(p)
    p += [risc("li", 14, 0, 0)]                                                                                                   # j
    j_loop = len(p)
    p += [risc("li", 15, 0, 0), risc("li", 16, 0, 0)]                                                                             # k, sum
    k_loop = len(p)
    p += [risc("li", 17, 0, 16), risc("mul", 18, 13, 17), risc("li", 17, 0, 4), risc("mul", 19, 15, 17), risc("add", 18, 18, 19),        # &A[i][k] offset
          risc("add", 18, 18, 10), risc("lw", 21, 18, 0),
          risc("mul", 18, 15, 17), risc("mul", 18, 18, 17), risc("mul", 19, 14, 17), risc("add", 18, 18, 19), risc("add", 18, 18, 11), risc("lw", 22, 18, 0),
          risc("mul", 21, 21, 22), risc("add", 16, 16, 21), risc("addi", 15, 15, 1), risc("bne", 15, 20, 0)]
    p[-1] = risc("bne", 15, 20, k_loop - (len(p) - 1))
    p += [risc("mul", 18, 13, 20), risc("add", 18, 18, 14), risc("addi", 23, 0, 4), risc("mul", 18, 18, 23), risc("add", 18, 18, 12), risc("sw", 16, 18, 0),
          risc("addi", 14, 14, 1), risc("bne", 14, 20, 0)]
    p[-1] = risc("bne", 14, 20, j_loop - (len(p) - 1))
    p += [risc("addi", 13, 13, 1), risc("bne", 13, 20, 0)]; p[-1] = risc("bne", 13, 20, i_loop - (len(p) - 1)); p += [risc("halt")]
    return base, C, sysp, p


def check():
    bad = 0; rows = []
    def go(name, prog, mem, note):
        nonlocal bad
        m = Machine(prog, mem).run(); got = result(m); good = got == EXPECT; bad += not good
        rows.append((name, len(prog), m.words, m.cycles, m.ops, good, note))
    go("RISC loop", prog_risc(), unpacked(), "one op per word")
    go("STACK, unrolled", prog_stack(), unpacked(), "no register operands; every value goes through the stack")
    go("ACC + RISC loop", prog_acc(), unpacked(), "accumulator replaces one temp register")
    go("VLIW 2-slot + RISC", prog_vliw(), unpacked(), "two ops per word, unrolled by 2")
    go("SIMD 4x int8 + RISC", prog_simd(), packed(), "packed bytes: layout differs from the rows above")
    go("TTA moves + RISC", prog_tta(), unpacked(), "operations happen by moving data to unit ports")
    # OISC: subleq can only subtract and branch, so only a tiny case is shown (9 - 5); a multiply would need a loop of subtractions
    oi = [risc("li", 1, 0, 5), risc("li", 2, 0, 9), oisc(1, 2, 3), risc("li", 7, 0, OUT), risc("sw", 2, 7, 0), risc("halt")]
    m = Machine(oi, {}).run(); good = s32(m.w(OUT)) == 4; bad += not good
    rows.append(("OISC subleq (9 - 5 only)", len(oi), m.words, m.cycles, m.ops, good, "one instruction; multiply would need a loop of subtractions"))
    # hybrid: a single program that uses four tags (RISC setup, SIMD dot, ACC add, STACK scale, RISC store)
    h = [risc("li", 1, 0, PA), risc("li", 2, 0, PB), risc("li", 4, 0, 0), risc("lw", 5, 1, 0), risc("lw", 6, 2, 0), simd("pdot", 4, 5, 6),
         risc("lw", 5, 1, 4), risc("lw", 6, 2, 4), simd("pdot", 4, 5, 6), stack("rpush", 4), stack("push", 2), stack("mul"), stack("rpop", 4),
         acc("lda", 4), acc("addi", 1), acc("sta", 4), risc("li", 7, 0, OUT), risc("sw", 4, 7, 0), risc("halt")]
    m = Machine(h, packed()).run(); good = s32(m.w(OUT)) == EXPECT * 2 + 1; bad += not good
    rows.append(("HYBRID (4 tags in one program)", len(h), m.words, m.cycles, m.ops, good, "(dot x 2) + 1 using SIMD, STACK, ACC and RISC words"))
    print(f"{'style':32}{'code words':>11}{'words run':>10}{'cycles':>8}{'result ok':>10}   note")
    for n, c, w, cy, o, g, note in rows: print(f"{n:32}{c:>11}{w:>10}{cy:>8}{str(g):>10}   {note}")
    base, C, sysp, scal = matmul_task()
    for name, p in (("scalar 4x4 matmul (RISC loops)", scal), ("systolic engine word (modeled)", sysp)):
        m = Machine(p, base).run(); ok = all(s32(m.w(0x1700 + 4 * (i * 4 + j))) == C[i][j] for i in range(4) for j in range(4)); bad += not ok
        print(f"{name:32}{len(p):>11}{m.words:>10}{m.cycles:>8}{str(ok):>10}   {'3n-2 cycle skewed array model' if 'systolic' in name else 'multiply-adds done one at a time'}")
    print("ALL OK" if not bad else f"{bad} FAILURE(S)"); return bad


if __name__ == "__main__": sys.exit(1 if check() else 0)
