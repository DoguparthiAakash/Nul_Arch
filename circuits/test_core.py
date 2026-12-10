"""Executes RV-lite programs on the transistor-level NUL-mini core (Modeled)."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from cmos import Simulator  # noqa: E402
from core import build_core  # noqa: E402

N = 8
MASK = (1 << N) - 1
F3 = {"add": 0, "sub": 0, "and": 7, "or": 6, "xor": 4}


def r_type(op, rd, rs1, rs2):
    f7 = 0x20 if op == "sub" else 0
    return f7 << 25 | rs2 << 20 | rs1 << 15 | F3[op] << 12 | rd << 7 | 0x33


def i_type(op, rd, rs1, imm):
    f3 = {"addi": 0, "andi": 7, "ori": 6, "xori": 4}[op]
    return (imm & 0xFFF) << 20 | rs1 << 15 | f3 << 12 | rd << 7 | 0x13


def beq(rs1, rs2, off):
    o = off & 0x1FFF
    return ((o >> 12) & 1) << 31 | ((o >> 5) & 0x3F) << 25 | rs2 << 20 | rs1 << 15 | \
        ((o >> 1) & 0xF) << 8 | ((o >> 11) & 1) << 7 | 0x63


def ref_step(regs, pc, ins):
    """Reference semantics of the subset (8-bit, 8 regs, truncated imm)."""
    opc = ins & 0x7F
    rd, f3, rs1, rs2 = (ins >> 7) & 7, (ins >> 12) & 7, (ins >> 15) & 7, (ins >> 20) & 7
    rv = lambda r: 0 if r == 0 else regs[r]
    if opc in (0x33, 0x13):
        a = rv(rs1)
        b = rv(rs2) if opc == 0x33 else (ins >> 20) & MASK
        sub = opc == 0x33 and (ins >> 30) & 1 and f3 == 0
        res = {0: (a - b if sub else a + b), 7: a & b, 6: a | b, 4: a ^ b}[f3] & MASK
        if rd:
            regs = regs[:]
            regs[rd] = res
        return regs, (pc + 4) & MASK
    if opc == 0x63:
        off = (((ins >> 25) & 7) << 5 | ((ins >> 8) & 0xF) << 1) & MASK
        return regs, ((pc + off) if rv(rs1) == rv(rs2) else pc + 4) & MASK
    return regs, (pc + 4) & MASK


class Harness:
    def __init__(self):
        self.c = build_core(N, 8)
        self.s = Simulator(self.c)
        self.s.set(clk=0, clk_b=1, rst=1, **{f"inst{i}": 0 for i in range(32)})
        self.t = self.s.settle()

    def pins(self, **kw):
        self.s.set(**kw)
        assert self.s.settle(), "did not settle"

    def pc(self):
        return sum(int(self.s.read(f"pc{i}")) << i for i in range(N))

    def regs(self):
        out = [0]
        for k in range(1, 8):
            v = [self.s.read(f"q{k}_{b}") for b in range(N)]
            out.append(None if "X" in v else sum(int(x) << b for b, x in enumerate(v)))
        return out

    def cycle(self, ins, rst=0):
        bits = {f"inst{i}": (ins >> i) & 1 for i in range(32)}
        self.pins(clk=0, clk_b=1, rst=rst, **bits)   # master transparent, inputs applied
        self.pins(clk=1, clk_b=0)                    # complementary edge: state updates

class CoreTests(unittest.TestCase):
    def test_size_reported(self):
        self.assertGreater(build_core(N, 8).count, 4000)

    def test_directed_program(self):
        prog = [i_type("addi", 1, 0, 5), i_type("addi", 2, 0, 3), r_type("add", 3, 1, 2),
                r_type("sub", 4, 1, 2), r_type("and", 5, 1, 2), r_type("or", 6, 1, 2),
                r_type("xor", 7, 1, 2), beq(3, 3, 8), i_type("addi", 3, 0, 99),
                i_type("xori", 1, 1, 0xFF)]
        h = Harness()
        h.cycle(0, rst=1)
        self.assertEqual(h.pc(), 0)
        regs, pc = [0] * 8, 0
        for _ in range(9):
            ins = prog[pc // 4]
            h.cycle(ins)
            regs, pc = ref_step(regs, pc, ins)
            self.assertEqual(h.pc(), pc)
            for k, v in enumerate(h.regs()):
                if v is not None and not (k and regs[k] == 0 and v is None):
                    self.assertEqual(v, regs[k], (k, hex(ins)))
        self.assertEqual(regs[3:5], [8, 2])          # add, sub results
        self.assertNotEqual(regs[3], 99)             # branch skipped the clobber

    def test_random_programs_match_reference(self):
        rng = random.Random(2026)
        h = Harness()
        h.cycle(0, rst=1)
        regs, pc = [0] * 8, 0
        # seed registers so none is X
        for r in range(1, 8):
            ins = i_type("addi", r, 0, rng.randrange(256))
            h.cycle(ins)
            regs, pc = ref_step(regs, pc, ins)
        for _ in range(14):
            kind = rng.randrange(3)
            rd, a, b = rng.randrange(8), rng.randrange(8), rng.randrange(8)
            if kind == 0:
                ins = r_type(rng.choice(list(F3)), rd, a, b)
            elif kind == 1:
                ins = i_type(rng.choice(["addi", "andi", "ori", "xori"]), rd, a, rng.randrange(-128, 128))
            else:
                ins = beq(a, b, rng.choice([4, 8, 12]))
            h.cycle(ins)
            regs, pc = ref_step(regs, pc, ins)
            self.assertEqual(h.pc(), pc, hex(ins))
            self.assertEqual(h.regs(), regs, hex(ins))


if __name__ == "__main__":
    unittest.main()
