"""CPU datapath and storage blocks built from transistors (Modeled).

Every function returns a `cmos.Circuit`. Combinational and latch/flop blocks
are verified by `circuits/test_circuits.py` with the switch-level simulator.
SRAM, register-file and ROM bit cells are structural only (their write path
relies on ratioed fights that the simulator does not model).
"""
from cmos import Circuit, GND, VDD

_embed_uid = [0]


def embed(parent, child, **pins):
    """Copy `child` into `parent`. `pins` maps each child pin to a parent net;
    child internal nets get a unique prefix. VDD/GND are shared."""
    _embed_uid[0] += 1
    prefix = f"{child.name}{_embed_uid[0]}_"
    shared = {VDD, GND}
    mapping = dict(pins)

    def m(net):
        if net in shared:
            return net
        if net in mapping:
            return mapping[net]
        return prefix + net

    for t in child.transistors:
        (parent.nmos if t.kind == "n" else parent.pmos)(m(t.gate), m(t.a), m(t.b))
    return parent


# ------------------------------------------------------------------ gates
def inverter():
    c = Circuit("inv", ["a"], ["y"])
    c.inv("a", "y")
    return c


def nand2():
    c = Circuit("nand2", ["a", "b"], ["y"])
    c.nand("y", "a", "b")
    return c


def nor2():
    c = Circuit("nor2", ["a", "b"], ["y"])
    c.nor("y", "a", "b")
    return c


def and2():
    c = Circuit("and2", ["a", "b"], ["y"])
    c.nand("n", "a", "b")
    c.inv("n", "y")
    return c


def or2():
    c = Circuit("or2", ["a", "b"], ["y"])
    c.nor("n", "a", "b")
    c.inv("n", "y")
    return c


def xor2():
    """y = a ^ b as AOI22(a, b, ~a, ~b); 12 transistors."""
    c = Circuit("xor2", ["a", "b"], ["y"])
    c.inv("a", "an")
    c.inv("b", "bn")
    c.gate_expr("y", ("or", ("and", "a", "b"), ("and", "an", "bn")))
    return c


def mux2():
    """y = s ? b : a ; 12 transistors (inverter for s, AOI22, output inverter)."""
    c = Circuit("mux2", ["a", "b", "s"], ["y"])
    c.inv("s", "sn")
    c.gate_expr("yn", ("or", ("and", "a", "sn"), ("and", "b", "s")))
    c.inv("yn", "y")
    return c


# ---------------------------------------------------------------- arithmetic
def full_adder():
    """28-transistor static CMOS mirror full adder."""
    c = Circuit("full_adder", ["a", "b", "cin"], ["sum", "cout"])
    c.gate_expr("cout_n", ("or", ("and", "a", "b"), ("and", "cin", ("or", "a", "b"))))
    c.gate_expr("sum_n", ("or", ("and", "a", "b", "cin"),
                          ("and", "cout_n", ("or", "a", "b", "cin"))))
    c.inv("sum_n", "sum")
    c.inv("cout_n", "cout")
    return c


def ripple_adder(n):
    c = Circuit(f"ripple_adder{n}",
                [f"a{i}" for i in range(n)] + [f"b{i}" for i in range(n)] + ["cin"],
                [f"s{i}" for i in range(n)] + ["cout"])
    fa = full_adder()
    carry = "cin"
    for i in range(n):
        nxt = "cout" if i == n - 1 else f"c{i + 1}"
        embed(c, fa, a=f"a{i}", b=f"b{i}", cin=carry, sum=f"s{i}", cout=nxt)
        carry = nxt
    return c


def alu_slice():
    """One bit of an ALU: AND / OR / XOR / ADD selected by one-hot decode lines
    d0..d3 (decoded once per word, not per bit). 72 transistors per slice."""
    c = Circuit("alu_slice", ["a", "b", "cin", "d0", "d1", "d2", "d3"], ["y", "cout"])
    embed(c, and2(), a="a", b="b", y="r_and")
    embed(c, or2(), a="a", b="b", y="r_or")
    embed(c, xor2(), a="a", b="b", y="r_xor")
    embed(c, full_adder(), a="a", b="b", cin="cin", sum="r_add", cout="cout")
    c.gate_expr("m01", ("or", ("and", "r_and", "d0"), ("and", "r_or", "d1")))
    c.gate_expr("m23", ("or", ("and", "r_xor", "d2"), ("and", "r_add", "d3")))
    c.nand("y", "m01", "m23")
    return c


def alu_decoder():
    """2-bit op -> one-hot d0..d3 (00 AND, 01 OR, 10 XOR, 11 ADD); 20 transistors."""
    c = Circuit("alu_decoder", ["s1", "s0"], ["d0", "d1", "d2", "d3"])
    c.inv("s1", "s1n")
    c.inv("s0", "s0n")
    c.nor("d0", "s1", "s0")
    c.nor("d1", "s1", "s0n")
    c.nor("d2", "s1n", "s0")
    c.nor("d3", "s1n", "s0n")
    return c


def alu(n):
    """n-bit ALU (ripple carry): shared decoder plus n slices."""
    c = Circuit(f"alu{n}",
                [f"a{i}" for i in range(n)] + [f"b{i}" for i in range(n)] + ["cin", "s1", "s0"],
                [f"y{i}" for i in range(n)] + ["cout"])
    embed(c, alu_decoder(), s1="s1", s0="s0", d0="d0", d1="d1", d2="d2", d3="d3")
    carry = "cin"
    for i in range(n):
        nxt = "cout" if i == n - 1 else f"c{i + 1}"
        embed(c, alu_slice(), a=f"a{i}", b=f"b{i}", cin=carry, d0="d0", d1="d1",
              d2="d2", d3="d3", y=f"y{i}", cout=nxt)
        carry = nxt
    return c


# ------------------------------------------------------------- state elements
def tg_latch():
    """Level-sensitive latch, transparent when en=1 (en_b = ~en supplied).
    8 transistors: input transmission gate, two inverters, feedback gate.
    q follows d while transparent and holds otherwise."""
    c = Circuit("tg_latch", ["d", "en", "en_b"], ["q"])
    c.tgate("d", "x", "en", "en_b")
    c.inv("x", "y")
    c.inv("y", "q")
    c.tgate("q", "x", "en_b", "en")   # feedback closed when en=0
    return c


def tg_dff(two_phase=False):
    """Rising-edge D flip-flop: master transparent when clk=0, slave when clk=1.
    18 transistors with a local clock inverter. With two_phase=True the
    complement clock is a pin (clk_b) and the flop is 16 transistors; the
    caller must switch clk and clk_b together as complements (skew not modeled)."""
    pins = ["d", "clk", "clk_b"] if two_phase else ["d", "clk"]
    c = Circuit("tg_dff2p" if two_phase else "tg_dff", pins, ["q"])
    if not two_phase:
        c.inv("clk", "clk_b")
    embed(c, tg_latch(), d="d", en="clk_b", en_b="clk", q="m")
    embed(c, tg_latch(), d="m", en="clk", en_b="clk_b", q="q")
    return c


def clock_gate():
    """Integrated clock gate: enable latched while clk=0, gclk = clk & latched.
    16 transistors (latch 8, local clk inverter 2, NAND 4, inverter 2)."""
    c = Circuit("clock_gate", ["clk", "en"], ["gclk"])
    c.inv("clk", "clk_b")
    embed(c, tg_latch(), d="en", en="clk_b", en_b="clk", q="en_l")
    c.nand("gn", "clk", "en_l")
    c.inv("gn", "gclk")
    return c


# ------------------------------------------- structural-only storage cells
def sram_6t():
    """Standard 6T bit cell: two cross-coupled inverters + two access NMOS."""
    c = Circuit("sram_6t", ["wl", "bl", "blb"], [])
    c.inv("q", "qb")
    c.inv("qb", "q")
    c.nmos("wl", "bl", "q")
    c.nmos("wl", "blb", "qb")
    return c


def rf_8t():
    """8T register-file bit cell: 6T core plus a decoupled two-NMOS read stack."""
    c = Circuit("rf_8t", ["wwl", "wbl", "wblb", "rwl", "rbl"], [])
    c.inv("q", "qb")
    c.inv("qb", "q")
    c.nmos("wwl", "wbl", "q")
    c.nmos("wwl", "wblb", "qb")
    c.nmos("qb", "rbl", "rs")
    c.nmos("rwl", "rs", GND)
    return c


def rom_1t():
    """NOR-ROM bit programmed as '1': one NMOS per bit (a '0' omits it)."""
    c = Circuit("rom_1t", ["wl", "bl"], [])
    c.nmos("wl", "bl", GND)
    return c


# ------------------------------------------------- general datapath blocks
def inc_nets(prefix, n):
    return [f"{prefix}{i}" for i in range(n)]


def decoder(n):
    """n-to-2^n one-hot decoder (NOR of true/complement address bits per line)."""
    c = Circuit(f"decoder{n}", inc_nets("a", n), inc_nets("y", 1 << n))
    for i in range(n):
        c.inv(f"a{i}", f"an{i}")
    for k in range(1 << n):
        # line k is high when every address bit matches: NOR of the mismatching literals
        lits = [f"an{i}" if (k >> i) & 1 else f"a{i}" for i in range(n)]
        if len(lits) == 1:
            c.inv(lits[0], f"y{k}")
        else:
            c.nor(f"y{k}", *lits)
    return c


def mux_tree(n):
    """2^n-way, 1-bit mux built from a tree of mux2 (select s0..s{n-1})."""
    w = 1 << n
    c = Circuit(f"mux{w}", inc_nets("d", w) + inc_nets("s", n), ["y"])
    level = inc_nets("d", w)
    for lv in range(n):
        nxt = []
        for j in range(0, len(level), 2):
            out = "y" if (lv == n - 1) else f"m{lv}_{j // 2}"
            embed(c, mux2(), a=level[j], b=level[j + 1], s=f"s{lv}", y=out)
            nxt.append(out)
        level = nxt
    return c


def barrel_shift_left(n):
    """Logical left barrel shifter, log2(n) mux2 stages; n must be a power of 2."""
    k = n.bit_length() - 1
    assert 1 << k == n
    c = Circuit(f"shl{n}", inc_nets("x", n) + inc_nets("sh", k), inc_nets("y", n))
    cur = inc_nets("x", n)
    for st in range(k):
        step, nxt = 1 << st, []
        for i in range(n):
            out = f"y{i}" if st == k - 1 else f"st{st}_{i}"
            lo = cur[i - step] if i >= step else GND
            embed(c, mux2(), a=cur[i], b=lo, s=f"sh{st}", y=out)
            nxt.append(out)
        cur = nxt
    return c


def equal_comparator(n):
    """eq = (a == b): n XNOR (xor + inverter folded into NOR tree), 2-level reduce."""
    c = Circuit(f"eq{n}", inc_nets("a", n) + inc_nets("b", n), ["eq"])
    diffs = []
    for i in range(n):
        embed(c, xor2(), a=f"a{i}", b=f"b{i}", y=f"d{i}")
        diffs.append(f"d{i}")
    # eq = NOR(all diffs): groups of up to 3 via NOR, combined by NAND, then invert
    groups = [diffs[i:i + 3] for i in range(0, n, 3)]
    gnets = []
    for gi, g in enumerate(groups):
        if len(g) == 1:
            c.inv(g[0], f"g{gi}")
        else:
            c.nor(f"g{gi}", *g)
        gnets.append(f"g{gi}")
    # AND-reduce group results with NAND(<=3) + INV stages
    level = gnets
    li = 0
    while len(level) > 1:
        nxt = []
        for j in range(0, len(level), 3):
            grp = level[j:j + 3]
            if len(grp) == 1:
                nxt.append(grp[0])
                continue
            out = f"r{li}_{j // 3}"
            c.nand(out + "n", *grp)
            c.inv(out + "n", out)
            nxt.append(out)
        level, li = nxt, li + 1
    c.inv(level[0], "eq_n")
    c.inv("eq_n", "eq")
    return c


def enable_register(n):
    """n-bit register with load enable: per bit a mux2 feeding a TG D flip-flop."""
    c = Circuit(f"reg{n}", inc_nets("d", n) + ["load", "clk"], inc_nets("q", n))
    for i in range(n):
        embed(c, mux2(), a=f"q{i}", b=f"d{i}", s="load", y=f"nx{i}")
        embed(c, tg_dff(), d=f"nx{i}", clk="clk", q=f"q{i}")
    return c


def register_file(words, bits):
    """words x bits flip-flop register file: one write port (address decoded,
    per-word load), one read port (mux tree per bit). Flop-based, so it is
    larger than an SRAM macro; this is the synthesizable-style baseline."""
    a = (words - 1).bit_length()
    c = Circuit(f"rf{words}x{bits}",
                inc_nets("wa", a) + inc_nets("wd", bits) + ["we", "clk"] + inc_nets("ra", a),
                inc_nets("rd", bits))
    embed(c, decoder(a), **{f"a{i}": f"wa{i}" for i in range(a)},
          **{f"y{k}": f"wsel{k}" for k in range(words)})
    for k in range(words):
        c.nand(f"ld{k}_n", f"wsel{k}", "we")
        c.inv(f"ld{k}_n", f"ld{k}")
        for b in range(bits):
            embed(c, mux2(), a=f"q{k}_{b}", b=f"wd{b}", s=f"ld{k}", y=f"nx{k}_{b}")
            embed(c, tg_dff(), d=f"nx{k}_{b}", clk="clk", q=f"q{k}_{b}")
    for b in range(bits):
        embed(c, mux_tree(a), **{f"d{k}": f"q{k}_{b}" for k in range(words)},
              **{f"s{i}": f"ra{i}" for i in range(a)}, y=f"rd{b}")
    return c


# ------------------------------------------------------- fast adder, multiplier
def prefix_adder(n):
    """Kogge-Stone parallel-prefix adder with carry-in. Log2(n) prefix levels
    (depth ~ log n instead of n), at the cost of many more transistors."""
    c = Circuit(f"ks_adder{n}",
                inc_nets("a", n) + inc_nets("b", n) + ["cin"],
                inc_nets("s", n) + ["cout"])
    for i in range(n):
        embed(c, xor2(), a=f"a{i}", b=f"b{i}", y=f"p{i}")
        embed(c, and2(), a=f"a{i}", b=f"b{i}", y=f"g{i}")
    # fold carry-in into bit 0: G0 = g0 | p0 & cin
    c.gate_expr("G0n_0", ("or", "g0", ("and", "p0", "cin")))
    c.inv("G0n_0", "G0_0")
    G = ["G0_0"] + [f"g{i}" for i in range(1, n)]
    P = [None] + [f"p{i}" for i in range(1, n)]
    d, lv = 1, 0
    while d < n:
        lv += 1
        nG, nP = list(G), list(P)
        for i in range(d, n):
            c.gate_expr(f"Gn{lv}_{i}", ("or", G[i], ("and", P[i], G[i - d])))
            c.inv(f"Gn{lv}_{i}", f"G{lv}_{i}")
            nG[i] = f"G{lv}_{i}"
            if i - d >= 1:               # P of a group containing bit 0 is never used
                embed(c, and2(), a=P[i], b=P[i - d], y=f"P{lv}_{i}")
                nP[i] = f"P{lv}_{i}"
        G, P, d = nG, nP, d * 2
    carries = ["cin"] + G[:-1]
    for i in range(n):
        embed(c, xor2(), a=f"p{i}", b=carries[i], y=f"s{i}")
    embed(c, and2(), a=G[-1], b=G[-1], y="cout")    # buffer onto the output pin
    return c


def array_multiplier(n):
    """Unsigned n x n -> 2n array multiplier: AND partial products, n-1 rows of
    n-bit ripple adders. Simple and regular, not fast."""
    c = Circuit(f"mul{n}", inc_nets("a", n) + inc_nets("b", n), inc_nets("p", 2 * n))
    pp = lambda i, j: f"pp{i}_{j}"
    for i in range(n):
        for j in range(n):
            embed(c, and2(), a=f"a{j}", b=f"b{i}", y=pp(i, j))
    if n == 1:
        embed(c, and2(), a="a0", b="b0", y="p0")
        return c
    embed(c, and2(), a=pp(0, 0), b=pp(0, 0), y="p0")     # buffer onto output pin
    acc = [pp(0, j) for j in range(1, n)] + [GND]        # row 0 shifted right by one
    for i in range(1, n):
        x = acc
        last = i == n - 1
        ad = ripple_adder(n)
        pins = {f"a{k}": x[k] for k in range(n)}
        pins.update({f"b{k}": pp(i, k) for k in range(n)})
        pins["cin"] = GND
        if last:
            outs = {"s0": f"p{i}", "cout": f"p{2 * n - 1}"}
            outs.update({f"s{k}": f"p{n + k - 1}" for k in range(1, n)})
        else:
            outs = {f"s{k}": f"r{i}_{k}" for k in range(n)}
            outs["cout"] = f"r{i}_c"
            outs["s0"] = f"p{i}"
        embed(c, ad, **pins, **outs)
        acc = [outs[f"s{k}"] for k in range(1, n)] + [outs["cout"]]
    return c
