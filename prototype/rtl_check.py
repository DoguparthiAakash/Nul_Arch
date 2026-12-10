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
from test_core import F3, beq, i_type, r_type, ref_step  # noqa: E402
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
  unsigned rom[64] = {0};
  { std::ifstream f("prog.hex"); for (int i = 0; i < 64 && (f >> std::hex >> rom[i]); i++) {} }
  cxxrtl_design::p_nulmini top;
  auto drive = [&]() { top.p_inst.set<unsigned>(rom[(top.p_pc.get<unsigned>() >> 2) & 63]); top.step(); };
  auto tick = [&]() { top.p_clk.set<bool>(false); drive(); top.p_clk.set<bool>(true); top.step(); drive(); };
  top.p_clk.set<bool>(false); top.p_rst.set<bool>(true); drive();
  tick(); top.p_rst.set<bool>(false); drive();
  for (int c = 0; c < cycles; c++) {
    tick();
    printf("%u", top.p_pc.get<unsigned>());
    for (int r = 1; r < 8; r++) { top.p_dbg__sel.set<unsigned>(r); top.step(); printf(" %u", top.p_dbg__reg.get<unsigned>()); }
    printf("\n");
  }
  return 0;
}
'''


def make_program(rng):
    prog = []
    for r in range(1, 8):
        prog.append(i_type("addi", r, 0, rng.randrange(256)))
    while len(prog) < 64:
        kind, rd, a, b = rng.randrange(3), rng.randrange(8), rng.randrange(8), rng.randrange(8)
        if kind == 0:
            prog.append(r_type(rng.choice(list(F3)), rd, a, b))
        elif kind == 1:
            prog.append(i_type(rng.choice(["addi", "andi", "ori", "xori"]), rd, a, rng.randrange(-128, 128)))
        else:
            prog.append(beq(a, b, rng.choice([4, 8, 12, 16, 60, -8])))
    return prog


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    prog = make_program(random.Random(seed))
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
        ys = (f"read_verilog cells.v; read_verilog {ROOT}/prototype/synth_nulmini_8.v; "
              f"hierarchy -top nulmini; proc; flatten; opt; write_cxxrtl -header nxd0.cc")
    else:
        ys = (f"read_verilog {ROOT}/rtl/nulmini.v; hierarchy -top nulmini; "
              f"proc; flatten; write_cxxrtl -header nxd0.cc")
    r = subprocess.run(["yowasp-yosys", "-p", ys], cwd=tmp, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    subprocess.run(["g++", "-std=c++17", "-O1", f"-I{INC}", f"-I{tmp}", f"{tmp}/drv.cc", "-o", f"{tmp}/sim"], check=True)
    out = subprocess.run([f"{tmp}/sim", str(cycles)], capture_output=True, text=True, check=True, cwd=tmp).stdout
    regs, pc, bad = [0] * 8, 0, 0
    for n, line in enumerate(out.strip().splitlines()):
        regs, pc = ref_step(regs, pc, prog[(pc >> 2) & 63])
        got = list(map(int, line.split()))
        if got != [pc] + regs[1:]:
            bad += 1
            if bad < 4:
                print("MISMATCH cycle", n, "rtl", got, "ref", [pc] + regs[1:])
    print(f"{mode} seed {seed}: {cycles} cycles, {bad} mismatches")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
