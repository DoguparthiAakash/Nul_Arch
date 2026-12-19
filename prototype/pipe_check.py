"""Check the pipelined core rtl/nulp1.v against the sequential reference (rtl_check.ref_step).
Compares every committed instruction (pc, register write value) and the store sequence; reports CPI.
Usage: XLEN=8|32 python3 prototype/pipe_check.py <seed> <commits> [rtl]   (seed 0 = directed branch test)"""
import os, random, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "prototype"))
import rtl_check as R  # noqa: E402
XLEN = R.XLEN; M = R.M
DRV = r'''
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include "p1.cc"
int main(int argc, char** argv) {
  int want = atoi(argv[1]), maxc = atoi(argv[2]);
  unsigned rom[64] = {0}, ram[64] = {0};
  { std::ifstream f("prog.hex"); for (int i = 0; i < 64 && (f >> std::hex >> rom[i]); i++) {} }
  cxxrtl_design::p_nulp1 t;
  auto drive = [&]() {
    t.p_inst__f.set<unsigned>(rom[(t.p_pc__f.get<unsigned>() >> 2) & 63]); t.step();
    t.p_dmem__rdata.set<unsigned>(ram[(t.p_dmem__addr.get<unsigned>() >> 2) & 63]); t.step();
  };
  t.p_clk.set<bool>(false); t.p_rst.set<bool>(true); drive();
  t.p_clk.set<bool>(true); t.step(); t.p_clk.set<bool>(false); drive();
  t.p_rst.set<bool>(false); drive();
  int commits = 0;
  for (int c = 0; c < maxc && commits < want; c++) {
    t.p_clk.set<bool>(false); drive();
    if (t.p_commit__valid.get<bool>()) {
      printf("C %u %u %u %u\n", t.p_commit__pc.get<unsigned>(), t.p_commit__rd.get<unsigned>(), (unsigned)t.p_commit__we.get<bool>(), t.p_commit__val.get<unsigned>());
      commits++;
    }
    bool we = t.p_dmem__we.get<bool>();
    unsigned a = (t.p_dmem__addr.get<unsigned>() >> 2) & 63, d = t.p_dmem__wdata.get<unsigned>();
    if (we) printf("S %u %u\n", a, d);
    t.p_clk.set<bool>(true); t.step();
    if (we) ram[a] = d;
    drive();
    if (c == maxc - 1 || commits == want) printf("CYC %d\n", c + 1);
  }
  return 0;
}
'''


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    prog = R.directed_branches() if seed == 0 else R.directed_predictor() if seed == 7 else R.make_program(random.Random(seed))
    tmp = tempfile.mkdtemp(prefix="p1_")
    open(f"{tmp}/prog.hex", "w").write("\n".join(f"{w:08x}" for w in prog) + "\n")
    open(f"{tmp}/drv.cc", "w").write(DRV)
    ys = (f"read_verilog {ROOT}/rtl/nulp1.v; chparam -set XLEN {XLEN} nulp1; hierarchy -top nulp1; proc; flatten; write_cxxrtl -header p1.cc")
    r = subprocess.run(["yowasp-yosys", "-p", ys], cwd=tmp, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    subprocess.run(["g++", "-std=c++17", "-O1", f"-I{R.INC}", f"-I{tmp}", f"{tmp}/drv.cc", "-o", f"{tmp}/sim"], check=True)
    out = subprocess.run([f"{tmp}/sim", str(n), str(n * 8)], capture_output=True, text=True, check=True, cwd=tmp).stdout.splitlines()
    commits = [l.split() for l in out if l[0] == "C" and l[1] == " "]
    stores = [tuple(map(int, l.split()[1:])) for l in out if l.startswith("S ")]
    cyc = int(out[-1].split()[1])
    regs, pc, mem, bad, ref_stores = [0] * 8, 0, [0] * 64, 0, []
    for i, (_, cpc, rd, we, val) in enumerate(commits):
        cpc, rd, we, val = int(cpc), int(rd), int(we), int(val)
        ins = prog[(pc >> 2) & 63]
        if cpc != pc:
            bad += 1; print(f"PC MISMATCH commit {i}: dut {cpc} ref {pc}")
            break
        if (ins & 0x7F) == 0x23:
            nregs, npc, nmem = R.ref_step(regs, pc, ins, mem)
            idx = [j for j in range(64) if nmem[j] != mem[j]]
            ref_stores.append(("store", ins))
        nregs, npc, nmem = R.ref_step(regs, pc, ins, mem)
        if we and nregs[rd] != val:
            bad += 1; print(f"VALUE MISMATCH commit {i} pc {pc}: dut x{rd}={val} ref {nregs[rd]}")
            if bad > 3: break
        if not we and nregs != regs:
            bad += 1; print(f"MISSED WRITE commit {i} pc {pc}")
            if bad > 3: break
        regs, pc, mem = nregs, npc, nmem
    # store sequence: replay reference further and collect (word index, data) per store instruction
    regs2, pc2, mem2, evs = [0] * 8, 0, [0] * 64, []
    for _ in range(len(commits) + 6):
        ins = prog[(pc2 >> 2) & 63]
        nregs, npc, nmem = R.ref_step(regs2, pc2, ins, mem2)
        if (ins & 0x7F) == 0x23:
            imm_s = R.sx(((ins >> 25) << 5) | ((ins >> 7) & 0x1F), 12) & M
            rs1, rs2 = (ins >> 15) & 7, (ins >> 20) & 7
            a = ((0 if rs1 == 0 else regs2[rs1]) + imm_s) & M
            evs.append(((a >> 2) & 63, (0 if rs2 == 0 else regs2[rs2])))
        regs2, pc2, mem2 = nregs, npc, nmem
    if stores != evs[:len(stores)] or len(stores) < sum(1 for c in commits if prog[(int(c[1]) >> 2) & 63] & 0x7F == 0x23):
        bad += 1; print("STORE SEQUENCE MISMATCH", stores[:5], evs[:5])
    print(f"p1 XLEN={XLEN} seed {seed}: {len(commits)} commits in {cyc} cycles (CPI {cyc / max(1, len(commits)):.2f}), {bad} mismatches, {len(stores)} stores")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
