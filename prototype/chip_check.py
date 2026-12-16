"""Chip-level test: nxd0_chip (ROM compiled into logic) runs the Fibonacci demo
(prototype/prog.hex) and the GPIO register shows the sequence.
Usage: XLEN=8|32 python3 prototype/chip_check.py   (needs yowasp-yosys, g++)"""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "prototype"))
os.environ.setdefault("XLEN", "8")
from rtl_check import INC  # noqa: E402
XLEN = int(os.environ["XLEN"]); M = (1 << XLEN) - 1
DRV = r'''
#include <cstdio>
#include "chip.cc"
int main() {
  cxxrtl_design::p_nxd0__chip t;
  auto tick = [&]() { t.p_clk.set<bool>(false); t.step(); t.p_clk.set<bool>(true); t.step(); };
  t.p_rst.set<bool>(true); tick(); t.p_rst.set<bool>(false);
  unsigned last = 0xFFFFFFFFu;
  for (int i = 0; i < 400; i++) { tick(); unsigned g = t.p_gpio__out.get<unsigned>();
    if (g != last) { printf("%u\n", g); last = g; } }
}
'''
tmp = tempfile.mkdtemp(prefix="chip_")
open(f"{tmp}/drv.cc", "w").write(DRV)
ys = (f"read_verilog {ROOT}/rtl/nulmini.v {ROOT}/rtl/nxd0_soc.v {ROOT}/rtl/nxd0_rom.v {ROOT}/rtl/nxd0_chip.v; "
      f"chparam -set XLEN {XLEN} nxd0_chip; hierarchy -top nxd0_chip; proc; flatten; write_cxxrtl -header chip.cc")
r = subprocess.run(["yowasp-yosys", "-p", ys], cwd=tmp, capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout[-1200:] + r.stderr[-800:])
subprocess.run(["g++", "-std=c++17", "-O1", f"-I{INC}", f"-I{tmp}", f"{tmp}/drv.cc", "-o", f"{tmp}/sim"], check=True)
seen = [int(x) for x in subprocess.run([f"{tmp}/sim"], capture_output=True, text=True, check=True).stdout.split()]
a, b, exp = 1, 1, [0]
for _ in range(60):
    a, b = b, (a + b) & M; exp.append(b)
ok = seen[:len(exp)] == exp[:len(seen)] and len(seen) >= 12
print(f"XLEN={XLEN}: gpio sequence {seen[:12]}... {'PASS' if ok else 'FAIL'} (expected {exp[:12]})")
sys.exit(0 if ok else 1)
