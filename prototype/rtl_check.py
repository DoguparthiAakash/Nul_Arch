"""Cross-check rtl/ (via Yosys CXXRTL) against the Python reference semantics
and, transitively, the transistor-level model. Needs: pip install yowasp-yosys, g++.
Usage: python3 prototype/rtl_check.py [seed] [cycles] [rtl|gate] [liberty]
  rtl  : simulate rtl/nulmini.v
  gate : simulate prototype/synth_nulmini_8.v with SKY130 cell functions read from
         the liberty file (gate-level, zero delay: function only, no timing)
"""
import os, random, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "circuits"))
from test_core import F3, beq, i_type, r_type  # noqa: E402

XLEN = int(os.environ.get("XLEN", "8"))
M = (1 << XLEN) - 1


def sx(v, bits):
    return v - (1 << bits) if (v >> (bits - 1)) & 1 else v


def lw(rd, rs1, imm):
    return (imm & 0xFFF) << 20 | rs1 << 15 | 2 << 12 | rd << 7 | 0x03


def sw(rs2, rs1, imm):
    return ((imm >> 5) & 0x7F) << 25 | rs2 << 20 | rs1 << 15 | 2 << 12 | (imm & 0x1F) << 7 | 0x23


def lui(rd, imm20):
    return (imm20 & 0xFFFFF) << 12 | rd << 7 | 0x37


def jal(rd, off):
    o = off & 0x1FFFFF
    return ((o >> 20) & 1) << 31 | ((o >> 1) & 0x3FF) << 21 | ((o >> 11) & 1) << 20 | \
        ((o >> 12) & 0xFF) << 12 | rd << 7 | 0x6F


def bcc(op, rs1, rs2, off):
    f3 = {"beq": 0, "bne": 1, "blt": 4, "bge": 5, "bltu": 6, "bgeu": 7}[op]
    o = off & 0x1FFF
    return ((o >> 12) & 1) << 31 | ((o >> 5) & 0x3F) << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | \
        ((o >> 1) & 0xF) << 8 | ((o >> 11) & 1) << 7 | 0x63


def jalr(rd, rs1, imm):
    return (imm & 0xFFF) << 20 | rs1 << 15 | rd << 7 | 0x67


def ref_step(regs, pc, ins, mem):
    """Reference semantics of NUL-mini rev 3 for the current XLEN."""
    opc, rd, f3 = ins & 0x7F, (ins >> 7) & 7, (ins >> 12) & 7
    rs1, rs2 = (ins >> 15) & 7, (ins >> 20) & 7
    rv = lambda r: 0 if r == 0 else regs[r]
    imm_i = sx(ins >> 20, 12) & M
    nxt, regs = (pc + 4) & M, regs[:]
    def wr(v):
        if rd:
            regs[rd] = v & M
    if opc in (0x33, 0x13):
        a, b = rv(rs1), (rv(rs2) if opc == 0x33 else imm_i)
        sub = opc == 0x33 and (ins >> 30) & 1 and f3 == 0
        s1, s0 = 1 - ((f3 >> 2) & (f3 >> 1) & 1), (1 - (f3 >> 2)) | (((f3 >> 1) & 1) & (1 - (f3 & 1)))
        bx = b ^ (M if sub else 0)
        wr({0: a & bx, 1: a | bx, 2: a ^ bx, 3: a + bx + (1 if sub else 0)}[2 * s1 + s0])
    elif opc == 0x03:
        wr(mem[((rv(rs1) + imm_i) & M) >> 2 & 63])
    elif opc == 0x23:
        imm_s = sx(((ins >> 25) << 5) | ((ins >> 7) & 0x1F), 12) & M
        mem = mem[:]
        mem[((rv(rs1) + imm_s) & M) >> 2 & 63] = rv(rs2)
    elif opc == 0x37:
        wr(ins & 0xFFFFF000)
    elif opc == 0x6F:
        imm_j = sx(((ins >> 31) & 1) << 20 | ((ins >> 12) & 0xFF) << 12 | ((ins >> 20) & 1) << 11 |
                   ((ins >> 21) & 0x3FF) << 1, 21) & M
        wr(nxt)
        nxt = (pc + imm_j) & M
    elif opc == 0x67 and f3 == 0:
        t = (rv(rs1) + imm_i) & M & ~1
        wr(nxt)
        nxt = t
    elif opc == 0x63:
        a, b = rv(rs1), rv(rs2)
        c = {0: a == b, 1: a != b, 4: sx(a, XLEN) < sx(b, XLEN), 5: sx(a, XLEN) >= sx(b, XLEN),
             6: a < b, 7: a >= b}.get(f3, False)
        if not c:
            return regs, nxt, mem
        imm_b = sx(((ins >> 31) & 1) << 12 | ((ins >> 7) & 1) << 11 | ((ins >> 25) & 0x3F) << 5 |
                   ((ins >> 8) & 0xF) << 1, 13) & M
        nxt = (pc + imm_b) & M
    return regs, nxt, mem

import yowasp_yosys  # noqa: E402

INC = os.path.join(os.path.dirname(yowasp_yosys.__file__), "share/include/backends/cxxrtl/runtime")
DRIVER_TOP = r'''
#include <cstdio>
#include <cstdlib>
#include "nxd0.cc"
#include <fstream>
int main(int argc, char** argv) {
  int cycles = atoi(argv[1]);
  cxxrtl_design::p_nxd0__top top;
  auto tick = [&]() { top.p_clk.set<bool>(false); top.step(); top.p_clk.set<bool>(true); top.step(); };
  top.p_rst.set<bool>(true); tick(); top.p_rst.set<bool>(false);
  for (int c = 0; c < cycles; c++) {
    tick();
    top.step();
    printf("%u", top.p_pc.get<unsigned>());
    for (int r = 1; r < 8; r++) { top.p_dbg__sel.set<unsigned>(r); top.step(); printf(" %u", top.p_dbg__reg.get<unsigned>()); }
    printf("\n");
  }
  return 0;
}
'''


DRIVER = r'''
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include "nxd0.cc"
int main(int argc, char** argv) {
  int cycles = atoi(argv[1]);
  unsigned rom[64] = {0}, ram[64] = {0};
  { std::ifstream f("prog.hex"); for (int i = 0; i < 64 && (f >> std::hex >> rom[i]); i++) {} }
  cxxrtl_design::p_nulmini top;
  auto drive = [&]() {
    top.p_inst.set<unsigned>(rom[(top.p_pc.get<unsigned>() >> 2) & 63]); top.step();
    top.p_dmem__rdata.set<unsigned>(ram[(top.p_dmem__addr.get<unsigned>() >> 2) & 63]); top.step();
  };
  auto tick = [&]() {
    top.p_clk.set<bool>(false); drive();
    bool we = top.p_dmem__we.get<bool>();
    unsigned a = (top.p_dmem__addr.get<unsigned>() >> 2) & 63, d = top.p_dmem__wdata.get<unsigned>();
    top.p_clk.set<bool>(true); top.step();
    if (we) ram[a] = d;
    drive();
  };
  top.p_clk.set<bool>(false); top.p_rst.set<bool>(true); drive();
  tick(); top.p_rst.set<bool>(false); drive();
  for (int c = 0; c < cycles; c++) {
    tick();
    printf("%u", top.p_pc.get<unsigned>());
    for (int r = 1; r < 8; r++) { top.p_dbg__sel.set<unsigned>(r); top.step(); printf(" %u", top.p_dbg__reg.get<unsigned>()); }
    printf("\n");
  }
  printf("MEM");
  for (int i = 0; i < 64; i++) printf(" %u", ram[i]);
  printf("\n");
  return 0;
}
'''


def directed_branches():
    """Seed 0: every branch op on operand pairs that separate signed/unsigned/eq/ne.
    Each op adds a distinct power of two to x3 only when taken, so any op that
    decides wrongly changes the signature."""
    prog = []
    for a, b in [(-1, 1), (1, -1), (5, 5), (1, 2)]:
        prog += [i_type("addi", 1, 0, a), i_type("addi", 2, 0, b)]
        for k, op in enumerate(["beq", "bne", "blt", "bge", "bltu", "bgeu"]):
            prog += [bcc(op, 1, 2, 8), i_type("addi", 3, 3, 1 << k)]
        prog.append(sw(3, 0, 4 * len(prog) % 256))
    prog += [jalr(4, 0, 4 * len(prog) + 8), i_type("addi", 5, 0, 99)]   # jalr skips the addi
    prog += [jal(0, 0)] * (64 - len(prog))
    return prog


def directed_predictor():
    """Seed 7: backward/forward branches taken and not taken, nested loops, backward and forward jal."""
    A = lambda rd, rs, imm: i_type("addi", rd, rs, imm)
    prog = [
        A(1, 0, 3),                       # 0  outer count
        A(2, 2, 1),                       # 1  loop: x2++
        A(5, 0, 2),                       # 2  inner count
        A(4, 4, 3),                       # 3  inner: x4 += 3
        A(5, 5, -1),                      # 4
        bcc("bne", 5, 0, -8),             # 5  backward: taken once, then not taken (mispredict)
        A(1, 1, -1),                      # 6
        bcc("bne", 1, 0, -24),            # 7  backward: taken twice, then not taken
        A(3, 0, 1),                       # 8
        bcc("beq", 3, 0, 8),              # 9  forward not taken
        A(6, 6, 1),                       # 10
        bcc("bne", 3, 0, 8),              # 11 forward taken
        A(6, 6, 16),                      # 12 skipped
        bcc("bge", 0, 3, -4),             # 13 backward, not taken (0 >= 1 is false)
        jal(7, 8),                        # 14 forward jal
        A(6, 6, 32),                      # 15 skipped
        sw(2, 0, 0), sw(4, 0, 4), sw(6, 0, 8),   # 16-18
        jal(0, -4 * 5),                   # 19 backward jal to 14 (loops with the forward jal)
    ]
    return prog + [jal(0, 0)] * (64 - len(prog))


def make_program(rng):
    prog = []
    for r in range(1, 8):          # seed registers (lui+addi gives full-width values at XLEN=32)
        prog.append(lui(r, rng.getrandbits(20)) if r % 2 == 0 else i_type("addi", r, 0, rng.randrange(-2048, 2048)))
    # directed: odd offsets that carry into the word index (address bits 1:0 are dropped)
    prog += [i_type("addi", 1, 0, 3), sw(2, 1, 1), lw(3, 1, 1), sw(3, 1, 5), lw(4, 1, 2), sw(4, 1, 7)]
    while len(prog) < 64:
        kind, rd, a, b = rng.randrange(8), rng.randrange(8), rng.randrange(8), rng.randrange(8)
        if kind == 0:
            prog.append(r_type(rng.choice(list(F3)), rd, a, b))
        elif kind == 1:
            prog.append(i_type(rng.choice(["addi", "andi", "ori", "xori"]), rd, a, rng.randrange(-2048, 2048)))
        elif kind == 2:
            prog.append(bcc(rng.choice(["beq", "bne", "blt", "bge", "bltu", "bgeu"]), a, b, rng.choice([4, 8, 12, 16, 60, -8])))
        elif kind == 3:
            prog.append(sw(b, 0, 4 * rng.randrange(64)))
        elif kind == 4:
            prog.append(lw(rd, 0, 4 * rng.randrange(64)))
        elif kind == 5:
            prog.append(sw(b, a, rng.randrange(-2048, 2048)))
        elif kind == 6:
            prog.append(lw(rd, a, rng.randrange(-2048, 2048)))
        else:
            x = rng.random()
            prog.append(jal(rd, rng.choice([4, 8, 12, 20, -8, -16, 40])) if x < .35
                        else jalr(rd, a, rng.choice([0, 4, 8, 13, -4, 36])) if x < .6
                        else lui(rd, rng.getrandbits(20)))
    return prog


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    prog = directed_branches() if seed == 0 else directed_predictor() if seed == 7 else make_program(random.Random(seed))
    tmp = tempfile.mkdtemp(prefix="nxd0_")
    with open(f"{tmp}/prog.hex", "w") as f:
        f.write("\n".join(f"{w:08x}" for w in prog) + "\n")
    open(f"{tmp}/drv.cc", "w").write(DRIVER)
    mode = sys.argv[3] if len(sys.argv) > 3 else "rtl"
    if mode == "gate":
        lib = sys.argv[4]
        shutil.copy(lib, f"{tmp}/cells.lib")
        # liberty -> behavioural Verilog cell models (coarse cells), then the netlist
        subprocess.run(["yowasp-yosys", "-q", "-p",
                        "read_liberty -ignore_miss_func cells.lib; proc; write_verilog -noattr cells.v"],
                       cwd=tmp, check=True)
        ys = (f"read_verilog cells.v; read_verilog {ROOT}/prototype/synth_nulmini_{XLEN}.v; "
              f"hierarchy -top nulmini; proc; flatten; opt; write_cxxrtl -header nxd0.cc")
    else:
        ys = (f"read_verilog {ROOT}/rtl/nulmini.v; chparam -set XLEN {XLEN} nulmini; hierarchy -top nulmini; "
              f"proc; flatten; write_cxxrtl -header nxd0.cc")
    r = subprocess.run(["yowasp-yosys", "-p", ys], cwd=tmp, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    subprocess.run(["g++", "-std=c++17", "-O1", f"-I{INC}", f"-I{tmp}", f"{tmp}/drv.cc", "-o", f"{tmp}/sim"], check=True)
    out = subprocess.run([f"{tmp}/sim", str(cycles)], capture_output=True, text=True, check=True, cwd=tmp).stdout
    lines = out.strip().splitlines()
    mem_line = lines.pop().split()[1:]
    regs, pc, bad, mem = [0] * 8, 0, 0, [0] * 64
    for n, line in enumerate(lines):
        regs, pc, mem = ref_step(regs, pc, prog[(pc >> 2) & 63], mem)
        got = list(map(int, line.split()))
        if got != [pc] + regs[1:]:
            bad += 1
            if bad < 4:
                print("MISMATCH cycle", n, "dut", got, "ref", [pc] + regs[1:])
    if list(map(int, mem_line)) != mem:
        bad += 1
        print("MEMORY MISMATCH")
    stores = sum(1 for w in mem if w)
    print(f"{mode} XLEN={XLEN} seed {seed}: {cycles} cycles, {bad} mismatches, {stores} nonzero mem words")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
