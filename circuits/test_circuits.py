"""Switch-level verification of the transistor-level blocks (Modeled).

Run: python3 -m unittest discover -s circuits -p "test_*.py" -v
"""
import itertools
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import blocks as B  # noqa: E402
from cmos import Circuit, Simulator, evaluate  # noqa: E402
from cmos import to_verilog as cmos_to_verilog  # noqa: E402


def bits(value, n, prefix):
    return {f"{prefix}{i}": (value >> i) & 1 for i in range(n)}


def word(result, n, prefix):
    out = 0
    for i in range(n):
        v = result[f"{prefix}{i}"]
        assert v in ("0", "1"), f"{prefix}{i} = {v}"
        out |= int(v) << i
    return out


class GateTests(unittest.TestCase):
    TABLES = {
        "inv": (B.inverter, lambda a: 1 - a[0], 2),
        "nand2": (B.nand2, lambda a: 1 - (a[0] & a[1]), 4),
        "nor2": (B.nor2, lambda a: 1 - (a[0] | a[1]), 4),
        "and2": (B.and2, lambda a: a[0] & a[1], 6),
        "or2": (B.or2, lambda a: a[0] | a[1], 6),
        "xor2": (B.xor2, lambda a: a[0] ^ a[1], 12),
    }

    def test_truth_tables_and_counts(self):
        for name, (make, fn, count) in self.TABLES.items():
            c = make()
            self.assertEqual(c.count, count, name)
            for v in itertools.product((0, 1), repeat=len(c.inputs)):
                got = evaluate(c, **dict(zip(c.inputs, v)))["y"]
                self.assertEqual(got, str(fn(v)), f"{name}{v}")

    def test_mux2(self):
        c = B.mux2()
        self.assertEqual(c.count, 12)
        for a, b, s in itertools.product((0, 1), repeat=3):
            self.assertEqual(evaluate(c, a=a, b=b, s=s)["y"], str(b if s else a))

    def test_gates_are_complementary(self):
        """Every static gate output is a clean 0/1 for every input (never X or Z)."""
        for name, (make, _, _) in self.TABLES.items():
            c = make()
            for v in itertools.product((0, 1), repeat=len(c.inputs)):
                self.assertIn(evaluate(c, **dict(zip(c.inputs, v)))["y"], ("0", "1"), name)

    def test_nmos_pmos_balance(self):
        for name, (make, _, _) in self.TABLES.items():
            n, p = make().count_by_kind()
            self.assertEqual(n, p, name)

    def test_broken_netlist_is_detected(self):
        """A NAND missing one PMOS must NOT produce a clean value for a=1,b=0
        (its output floats and keeps the unknown initial charge)."""
        c = Circuit("bad_nand", ["a", "b"], ["y"])
        c.nmos("a", "y", "s")
        c.nmos("b", "s", "GND")
        c.pmos("a", "y", "VDD")          # PMOS for b is missing
        self.assertNotIn(evaluate(c, a=1, b=0)["y"], ("0", "1"))

    def test_unknown_input_propagates_x(self):
        self.assertEqual(evaluate(B.inverter(), a="X")["y"], "X")
        # NAND with a=0 is 1 regardless of an unknown b
        self.assertEqual(evaluate(B.nand2(), a=0, b="X")["y"], "1")


class ArithmeticTests(unittest.TestCase):
    def test_full_adder_exhaustive(self):
        fa = B.full_adder()
        self.assertEqual(fa.count, 28)
        self.assertEqual(fa.count_by_kind(), (14, 14))
        for a, b, c in itertools.product((0, 1), repeat=3):
            r = evaluate(fa, a=a, b=b, cin=c)
            s = a + b + c
            self.assertEqual((r["sum"], r["cout"]), (str(s & 1), str(s >> 1)))

    def test_ripple_adder_counts(self):
        for n in (1, 4, 8, 32, 64):
            self.assertEqual(B.ripple_adder(n).count, 28 * n)

    def test_ripple_adder_4bit_exhaustive(self):
        c = B.ripple_adder(4)
        for a, b, cin in itertools.product(range(16), range(16), (0, 1)):
            r = evaluate(c, **bits(a, 4, "a"), **bits(b, 4, "b"), cin=cin)
            total = a + b + cin
            self.assertEqual(word(r, 4, "s"), total & 15)
            self.assertEqual(r["cout"], str(total >> 4))

    def test_ripple_adder_wide_random(self):
        rng = random.Random(20261206)
        for n, trials in ((8, 150), (32, 30), (64, 10)):
            c = B.ripple_adder(n)
            for _ in range(trials):
                a, b, cin = rng.getrandbits(n), rng.getrandbits(n), rng.getrandbits(1)
                r = evaluate(c, **bits(a, n, "a"), **bits(b, n, "b"), cin=cin)
                total = a + b + cin
                self.assertEqual(word(r, n, "s"), total & ((1 << n) - 1), (n, a, b, cin))
                self.assertEqual(r["cout"], str(total >> n))

    def test_carry_chain_extremes(self):
        n = 64
        c = B.ripple_adder(n)
        full = (1 << n) - 1
        r = evaluate(c, **bits(full, n, "a"), **bits(0, n, "b"), cin=1)
        self.assertEqual(word(r, n, "s"), 0)
        self.assertEqual(r["cout"], "1")


class AluTests(unittest.TestCase):
    OPS = {0: lambda a, b, ci, n: a & b,
           1: lambda a, b, ci, n: a | b,
           2: lambda a, b, ci, n: a ^ b,
           3: lambda a, b, ci, n: (a + b + ci) & ((1 << n) - 1)}

    def test_counts(self):
        self.assertEqual(B.alu_decoder().count, 20)
        self.assertEqual(B.alu_slice().count, 72)
        for n in (8, 32, 64):
            self.assertEqual(B.alu(n).count, 20 + 72 * n)

    def test_slice_exhaustive(self):
        c = B.alu_slice()
        for op in range(4):
            d = {f"d{i}": int(i == op) for i in range(4)}
            for a, b, ci in itertools.product((0, 1), repeat=3):
                r = evaluate(c, a=a, b=b, cin=ci, **d)
                self.assertEqual(r["y"], str(self.OPS[op](a, b, ci, 1) & 1), (op, a, b, ci))
                self.assertEqual(r["cout"], str((a + b + ci) >> 1))

    def test_decoder_one_hot(self):
        c = B.alu_decoder()
        for s1, s0 in itertools.product((0, 1), repeat=2):
            r = evaluate(c, s1=s1, s0=s0)
            hot = [i for i in range(4) if r[f"d{i}"] == "1"]
            self.assertEqual(hot, [2 * s1 + s0])

    def test_alu_8bit_random(self):
        rng = random.Random(7)
        c = B.alu(8)
        for _ in range(200):
            op, a, b, ci = rng.randrange(4), rng.getrandbits(8), rng.getrandbits(8), rng.getrandbits(1)
            r = evaluate(c, **bits(a, 8, "a"), **bits(b, 8, "b"), cin=ci, s1=op >> 1, s0=op & 1)
            self.assertEqual(word(r, 8, "y"), self.OPS[op](a, b, ci, 8), (op, a, b, ci))

    def test_alu_64bit_random(self):
        rng = random.Random(8)
        c = B.alu(64)
        for _ in range(8):
            op, a, b, ci = rng.randrange(4), rng.getrandbits(64), rng.getrandbits(64), rng.getrandbits(1)
            r = evaluate(c, **bits(a, 64, "a"), **bits(b, 64, "b"), cin=ci, s1=op >> 1, s0=op & 1)
            self.assertEqual(word(r, 64, "y"), self.OPS[op](a, b, ci, 64), (op, a, b, ci))


class SequentialTests(unittest.TestCase):
    def test_latch_transparent_and_hold(self):
        c = B.tg_latch()
        self.assertEqual(c.count, 8)
        s = Simulator(c)
        s.set(d=1, en=1, en_b=0)
        self.assertTrue(s.settle())
        self.assertEqual(s.read("q"), "1")
        s.set(en=0, en_b=1)                    # close
        self.assertTrue(s.settle())
        s.set(d=0)                             # data changes while opaque
        self.assertTrue(s.settle())
        self.assertEqual(s.read("q"), "1")
        s.set(en=1, en_b=0)                    # open again
        self.assertTrue(s.settle())
        self.assertEqual(s.read("q"), "0")

    def test_latch_powers_up_unknown(self):
        s = Simulator(B.tg_latch())
        s.set(d=1, en=0, en_b=1)
        s.settle()
        self.assertEqual(s.read("q"), "X")

    def test_dff_captures_on_rising_edge_only(self):
        c = B.tg_dff()
        self.assertEqual(c.count, 18)
        s = Simulator(c)

        def step(**pins):
            s.set(**pins)
            self.assertTrue(s.settle())
            return s.read("q")

        step(clk=0, d=1)
        self.assertEqual(step(clk=1), "1")      # rising edge captures 1
        self.assertEqual(step(d=0), "1")         # change while high: ignored
        self.assertEqual(step(clk=0), "1")       # falling edge: holds
        self.assertEqual(step(d=1), "1")
        self.assertEqual(step(d=0), "1")
        self.assertEqual(step(clk=1), "0")       # next rising edge captures 0

    def test_dff_random_sequence_matches_reference(self):
        rng = random.Random(99)
        s = Simulator(B.tg_dff())
        s.set(clk=0, d=0)
        s.settle()
        s.set(clk=1)
        s.settle()                                # initialise state to 0
        ref = 0
        for _ in range(60):
            d = rng.getrandbits(1)
            s.set(clk=0, d=d)
            s.settle()
            s.set(clk=1)
            s.settle()
            ref = d
            self.assertEqual(s.read("q"), str(ref))

    def test_clock_gate_no_glitch(self):
        c = B.clock_gate()
        self.assertEqual(c.count, 16)
        s = Simulator(c)

        def step(**pins):
            s.set(**pins)
            self.assertTrue(s.settle())
            return s.read("gclk")

        self.assertEqual(step(clk=0, en=1), "0")
        self.assertEqual(step(clk=1), "1")        # enabled: clock passes
        self.assertEqual(step(en=0), "1")         # enable drops while high: no glitch
        self.assertEqual(step(clk=0), "0")
        self.assertEqual(step(clk=1), "0")        # now gated off
        self.assertEqual(step(clk=0, en=1), "0")
        self.assertEqual(step(clk=1), "1")        # enabled again


class StorageCellCountTests(unittest.TestCase):
    def test_cell_transistor_counts(self):
        self.assertEqual(B.sram_6t().count, 6)
        self.assertEqual(B.sram_6t().count_by_kind(), (4, 2))
        self.assertEqual(B.rf_8t().count, 8)
        self.assertEqual(B.rom_1t().count, 1)

    def test_sram_cell_cross_coupled(self):
        c = B.sram_6t()
        gates = {(t.kind, t.gate, t.a) for t in c.transistors}
        self.assertIn(("n", "q", "qb"), gates)     # inverter q -> qb
        self.assertIn(("n", "qb", "q"), gates)     # inverter qb -> q
        self.assertEqual(sum(1 for t in c.transistors if t.gate == "wl"), 2)


class SpiceExportTests(unittest.TestCase):
    def test_export_structure(self):
        c = B.full_adder()
        text = c.to_spice()
        self.assertEqual(text.count("sky130_fd_pr__nfet_01v8"), 14)
        self.assertEqual(text.count("sky130_fd_pr__pfet_01v8"), 14)
        self.assertIn(".subckt full_adder a b cin sum cout VDD GND", text)
        self.assertTrue(text.rstrip().endswith(".ends full_adder"))
        self.assertIn("PLACEHOLDERS", c.to_spice.__doc__)


class GeneralBlockTests(unittest.TestCase):
    def test_decoder_exhaustive(self):
        for n in (1, 2, 3):
            c = B.decoder(n)
            for v in range(1 << n):
                r = evaluate(c, **bits(v, n, "a"))
                self.assertEqual([k for k in range(1 << n) if r[f"y{k}"] == "1"], [v])
                self.assertTrue(all(r[f"y{k}"] in "01" for k in range(1 << n)))

    def test_mux_tree_exhaustive(self):
        c = B.mux_tree(3)
        rng = random.Random(3)
        for _ in range(60):
            d, s = rng.getrandbits(8), rng.randrange(8)
            r = evaluate(c, **bits(d, 8, "d"), **bits(s, 3, "s"))
            self.assertEqual(r["y"], str((d >> s) & 1))

    def test_barrel_shifter(self):
        rng = random.Random(4)
        for n in (8, 16):
            c, k = B.barrel_shift_left(n), n.bit_length() - 1
            for _ in range(40):
                x, sh = rng.getrandbits(n), rng.randrange(n)
                r = evaluate(c, **bits(x, n, "x"), **bits(sh, k, "sh"))
                self.assertEqual(word(r, n, "y"), (x << sh) & ((1 << n) - 1), (n, x, sh))

    def test_equal_comparator(self):
        rng = random.Random(5)
        for n in (1, 4, 8, 10):
            c = B.equal_comparator(n)
            for _ in range(80):
                a = rng.getrandbits(n)
                b = a if rng.random() < 0.5 else rng.getrandbits(n)
                r = evaluate(c, **bits(a, n, "a"), **bits(b, n, "b"))
                self.assertEqual(r["eq"], str(int(a == b)), (n, a, b))

    def _clock(self, s, **pins):
        s.set(clk=0, **pins)
        self.assertTrue(s.settle())
        s.set(clk=1)
        self.assertTrue(s.settle())

    def test_enable_register(self):
        s = Simulator(B.enable_register(4))
        self._clock(s, d0=1, d1=0, d2=1, d3=1, load=1)
        self.assertEqual(word({f"q{i}": s.read(f"q{i}") for i in range(4)}, 4, "q"), 0b1101)
        self._clock(s, d0=0, d1=1, d2=0, d3=0, load=0)       # hold
        self.assertEqual(word({f"q{i}": s.read(f"q{i}") for i in range(4)}, 4, "q"), 0b1101)
        self._clock(s, d0=0, d1=1, d2=0, d3=0, load=1)
        self.assertEqual(word({f"q{i}": s.read(f"q{i}") for i in range(4)}, 4, "q"), 0b0010)

    def test_register_file_against_reference(self):
        words, w = 4, 3
        c = B.register_file(words, w)
        s = Simulator(c)
        ref = [None] * words
        rng = random.Random(6)
        # initialise every word so no X remains
        for k in range(words):
            self._clock(s, **bits(k, 2, "wa"), **bits(0, w, "wd"), we=1, **bits(0, 2, "ra"))
            ref[k] = 0
        for _ in range(25):
            k, d, ra = rng.randrange(words), rng.getrandbits(w), rng.randrange(words)
            we = rng.getrandbits(1)
            self._clock(s, **bits(k, 2, "wa"), **bits(d, w, "wd"), we=we, **bits(ra, 2, "ra"))
            if we:
                ref[k] = d
            s.set(clk=0, **bits(ra, 2, "ra"), we=0)
            self.assertTrue(s.settle())
            self.assertEqual(word({f"rd{i}": s.read(f"rd{i}") for i in range(w)}, w, "rd"),
                             ref[ra], (k, d, ra, we))

    def test_counts_are_formulaic(self):
        self.assertEqual(B.decoder(3).count, 6 + 8 * 6)          # 3 inv + 8 NOR3
        self.assertEqual(B.mux_tree(3).count, 7 * 12)
        self.assertEqual(B.enable_register(8).count, 8 * (12 + 18))

    def test_verilog_export(self):
        v = cmos_to_verilog(B.full_adder())
        self.assertIn("module full_adder(", v)
        self.assertEqual(v.count("nmos "), 14)
        self.assertEqual(v.count("pmos "), 14)
        self.assertIn("supply1 VDD;", v)


class FastArithmeticTests(unittest.TestCase):
    def test_prefix_adder(self):
        rng = random.Random(11)
        for n, trials in ((1, 8), (2, 30), (4, 60), (8, 80), (16, 25), (32, 6)):
            c = B.prefix_adder(n)
            for _ in range(trials):
                a, b, ci = rng.getrandbits(n), rng.getrandbits(n), rng.getrandbits(1)
                r = evaluate(c, **bits(a, n, "a"), **bits(b, n, "b"), cin=ci)
                self.assertEqual(word(r, n, "s") | (int(r["cout"]) << n), a + b + ci, (n, a, b, ci))

    def test_prefix_adder_carry_extremes(self):
        n = 32
        c = B.prefix_adder(n)
        r = evaluate(c, **bits((1 << n) - 1, n, "a"), **bits(0, n, "b"), cin=1)
        self.assertEqual((word(r, n, "s"), r["cout"]), (0, "1"))

    def test_prefix_is_larger_than_ripple(self):
        self.assertGreater(B.prefix_adder(32).count, B.ripple_adder(32).count)

    def test_multiplier_exhaustive_small(self):
        for n in (2, 3):
            c = B.array_multiplier(n)
            for a, b in itertools.product(range(1 << n), repeat=2):
                r = evaluate(c, **bits(a, n, "a"), **bits(b, n, "b"))
                self.assertEqual(word(r, 2 * n, "p"), a * b, (n, a, b))

    def test_multiplier_random(self):
        rng = random.Random(12)
        for n, trials in ((4, 60), (8, 40), (12, 6)):
            c = B.array_multiplier(n)
            for _ in range(trials):
                a, b = rng.getrandbits(n), rng.getrandbits(n)
                r = evaluate(c, **bits(a, n, "a"), **bits(b, n, "b"))
                self.assertEqual(word(r, 2 * n, "p"), a * b, (n, a, b))
        c = B.array_multiplier(8)
        r = evaluate(c, **bits(255, 8, "a"), **bits(255, 8, "b"))
        self.assertEqual(word(r, 16, "p"), 255 * 255)


if __name__ == "__main__":
    unittest.main()
