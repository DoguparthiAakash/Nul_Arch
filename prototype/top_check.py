"""Top-level test: MMIO GPIO + cycle counter + RAM via the full nxd0_top (CXXRTL).
Usage: XLEN=8|32 python3 prototype/top_check.py"""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "circuits")); sys.path.insert(0, os.path.join(ROOT, "prototype"))
os.environ.setdefault("XLEN", "8")
from rtl_check import INC, lw, sw  # noqa: E402
from test_core import beq, i_type  # noqa: E402
XLEN = int(os.environ["XLEN"])

PROG = [i_type("addi", 1, 0, 5), sw(1, 0, 0x80), lw(2, 0, 0x80), lw(3, 0, 0x84), lw(4, 0, 0x84),
        sw(2, 0, 8), lw(5, 0, 8), lw(6, 0, 0x88), beq(0, 0, 0)]
DRV = r'''
#include <cstdio>
#include "nxd0.cc"
int main() {
  cxxrtl_design::p_nxd0__top t;
  auto tick = [&]() { t.p_clk.set<bool>(false); t.step(); t.p_clk.set<bool>(true); t.step(); };
  t.p_rst.set<bool>(true); tick(); t.p_rst.set<bool>(false);
  for (int i = 0; i < 20; i++) tick();
  printf("gpio %u\n", t.p_gpio__out.get<unsigned>());
  for (int r = 1; r < 8; r++) { t.p_dbg__sel.set<unsigned>(r); t.step(); printf("x%d %u\n", r, t.p_dbg__reg.get<unsigned>()); }
}
'''
tmp = tempfile.mkdtemp(prefix="top_")
open(f"{tmp}/prog.hex", "w").write("\n".join(f"{w:08x}" for w in PROG + [0] * (64 - len(PROG))) + "\n")
open(f"{tmp}/drv.cc", "w").write(DRV)
ys = (f"read_verilog {ROOT}/rtl/nulmini.v {ROOT}/rtl/nxd0_soc.v {ROOT}/rtl/nxd0_top.v; chparam -set XLEN {XLEN} nxd0_top; "
      f"hierarchy -top nxd0_top; proc; flatten; write_cxxrtl -header nxd0.cc")
r = subprocess.run(["yowasp-yosys", "-p", ys], cwd=tmp, capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout[-1200:] + r.stderr[-800:])
subprocess.run(["g++", "-std=c++17", "-O1", f"-I{INC}", f"-I{tmp}", f"{tmp}/drv.cc", "-o", f"{tmp}/sim"], check=True)
out = dict(l.split() for l in subprocess.run([f"{tmp}/sim"], capture_output=True, text=True, check=True).stdout.splitlines())
v = {k: int(x) for k, x in out.items()}
checks = [("gpio_out == 5 (store to 0x80)", v["gpio"] == 5), ("x2 == 5 (readback of GPIO)", v["x2"] == 5),
          ("x4 == x3 + 1 (cycle counter ticks once per instruction)", v["x4"] == v["x3"] + 1),
          ("x5 == 5 (RAM store/load)", v["x5"] == 5), ("x6 == 0 (unmapped MMIO reads 0)", v["x6"] == 0)]
for name, ok in checks: print("PASS" if ok else "FAIL", name)
print(f"XLEN={XLEN}:", "all passed" if all(ok for _, ok in checks) else "FAILED", v)
sys.exit(0 if all(ok for _, ok in checks) else 1)
