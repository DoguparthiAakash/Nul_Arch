"""NUL-mini: a small single-cycle RV-lite core built from transistors (Modeled).

NOT full RISC-V. Subset: OP (add, sub, and, or, xor), OP-IMM (addi, andi,
ori, xori) and BEQ. 8 registers (low 3 bits of each 5-bit field; x0 reads 0),
XLEN and PC width = n (default 8), immediates truncated to n bits, no
loads/stores/jumps/CSRs. Instruction memory is external: drive `inst0..31`
with the instruction at `pc`. Clock is supplied as complementary pins clk and clk_b,
switched together (zero-delay model; clock skew is not modeled).
"""
from blocks import (GND, VDD, Circuit, alu, decoder, embed, equal_comparator,
                    inc_nets, mux2, mux_tree, ripple_adder, tg_dff, and2, xor2)


def and_of(c, out, nets, inv_cache):
    """out = AND of literals; a literal 'n:x' means NOT x (shared inverters)."""
    lits = []
    for n in nets:
        if n.startswith("n:"):
            base = n[2:]
            if base not in inv_cache:
                inv_cache[base] = f"inv_{base}"
                c.inv(base, inv_cache[base])
            lits.append(inv_cache[base])
        else:
            lits.append(n)
    level, k = lits, 0
    while len(level) > 1:
        nxt = []
        for j in range(0, len(level), 3):
            g = level[j:j + 3]
            if len(g) == 1:
                nxt.append(g[0])
                continue
            o = f"{out}_t{k}_{j // 3}"
            c.nand(o + "n", *g)
            c.inv(o + "n", o)
            nxt.append(o)
        level, k = nxt, k + 1
    return level[0]


def build_core(n=8, regs=8):
    a = (regs - 1).bit_length()
    inst = [f"inst{i}" for i in range(32)]
    c = Circuit(f"nulmini{n}", inst + ["rst", "clk", "clk_b"], inc_nets("pc", n))
    ic = {}

    def lit(bits, pattern, out):
        """match instruction bits against a 0/1 pattern string, MSB first."""
        nets = [(f"inst{b}" if ch == "1" else f"n:inst{b}") for b, ch in zip(bits, pattern)]
        return and_of(c, out, nets, ic)

    op_bits = [6, 5, 4, 3, 2, 1, 0]
    f3 = [14, 13, 12]
    is_op = lit(op_bits, "0110011", "is_op")
    is_imm = lit(op_bits, "0010011", "is_imm")
    is_br = lit(op_bits, "1100011", "is_br")
    f3_zero = lit(f3, "000", "f3z")
    # ALU select from funct3: s1 = ~(f2&f1), s0 = ~f2 | (f1 & ~f0)
    c.nand("s1", "inst14", "inst13")
    c.inv("inst12", "f0n")
    c.nand("s0a_n", "inst13", "f0n")                    # ~(f1 & ~f0)
    c.nand("s0", "inst14", "s0a_n")                      # ~(f2 & ~(f1&~f0)) = ~f2 | (f1&~f0)
    # sub = is_op & inst30 & f3==0
    sub = and_of(c, "sub", [is_op, "inst30", f3_zero], ic)
    # write enable = (is_op | is_imm) & (rd != 0)
    c.nor("wr_n", is_op, is_imm)
    c.inv("wr_n", "wr_any")
    c.nor("rdz", "inst7", "inst8", "inst9") if a == 3 else None
    c.inv("rdz", "rd_nz")
    we = and_of(c, "we", ["wr_any", "rd_nz"], ic)
    # operand fetch: two read ports, x0 reads as zero
    q = lambda k, b: f"q{k}_{b}"
    embed(c, decoder(a), **{f"a{i}": f"inst{7 + i}" for i in range(a)},
          **{f"y{k}": f"wsel{k}" for k in range(regs)})
    for k in range(regs):
        c.nand(f"ld{k}_n", f"wsel{k}", we)
        c.inv(f"ld{k}_n", f"ld{k}")
        for b in range(n):
            embed(c, mux2(), a=q(k, b), b=f"wb{b}", s=f"ld{k}", y=f"nx{k}_{b}")
            embed(c, tg_dff(True), d=f"nx{k}_{b}", clk="clk", clk_b="clk_b", q=q(k, b))
    for port, base in (("1", 15), ("2", 20)):
        c.nor(f"z{port}", *[f"inst{base + i}" for i in range(a)])   # address == 0
        c.inv(f"z{port}", f"nz{port}")
        for b in range(n):
            embed(c, mux_tree(a), **{f"d{k}": q(k, b) for k in range(regs)},
                  **{f"s{i}": f"inst{base + i}" for i in range(a)}, y=f"rraw{port}_{b}")
            embed(c, and2(), a=f"rraw{port}_{b}", b=f"nz{port}", y=f"r{port}_{b}")
    # operand B: imm (inst[27:20] truncated) for OP-IMM, else rs2
    for b in range(n):
        imm = f"inst{20 + b}" if b < 12 else "inst31"
        embed(c, mux2(), a=f"r2_{b}", b=imm, s=is_imm, y=f"opb_{b}")
        embed(c, xor2(), a=f"opb_{b}", b=sub, y=f"opbx_{b}")
    embed(c, alu(n), **{f"a{i}": f"r1_{i}" for i in range(n)},
          **{f"b{i}": f"opbx_{i}" for i in range(n)}, cin=sub, s1="s1", s0="s0",
          **{f"y{i}": f"wb{i}" for i in range(n)}, cout="alu_cout")
    # branch: eq = (rs1 == rs2); taken = is_br & f3==0 & eq
    embed(c, equal_comparator(n), **{f"a{i}": f"r1_{i}" for i in range(n)},
          **{f"b{i}": f"r2_{i}" for i in range(n)}, eq="eq")
    taken = and_of(c, "taken", [is_br, f3_zero, "eq"], ic)
    # next pc = taken ? pc + off : pc + 4 ; off = {i27,i26,i25,i11,i10,i9,i8,0}
    off_bits = [GND, "inst8", "inst9", "inst10", "inst11", "inst25", "inst26", "inst27"]   # bit0 first
    four = [GND, GND, VDD] + [GND] * (n - 3)
    off = (off_bits + ["inst31"] * n)[:n]
    embed(c, ripple_adder(n), **{f"a{i}": f"pc{i}" for i in range(n)},
          **{f"b{i}": four[i] for i in range(n)}, cin=GND,
          **{f"s{i}": f"pc4_{i}" for i in range(n)}, cout="pc4_c")
    embed(c, ripple_adder(n), **{f"a{i}": f"pc{i}" for i in range(n)},
          **{f"b{i}": off[i] for i in range(n)}, cin=GND,
          **{f"s{i}": f"pcb_{i}" for i in range(n)}, cout="pcb_c")
    c.inv("rst", "rst_n")
    for b in range(n):
        embed(c, mux2(), a=f"pc4_{b}", b=f"pcb_{b}", s=taken, y=f"pcn_{b}")
        embed(c, and2(), a=f"pcn_{b}", b="rst_n", y=f"pcd_{b}")
        embed(c, tg_dff(True), d=f"pcd_{b}", clk="clk", clk_b="clk_b", q=f"pc{b}")
    return c
