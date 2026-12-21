"""Formal check: the cell-function table (tools/sky130_cells.py) plus the committed SKY130 netlist is equivalent to rtl/nulmini.v.
Same method as prototype/equiv.sh, but uses our own cell models instead of the PDK liberty file, so it runs without the PDK.
Run: python3 tools/check_cell_models.py   (needs yowasp-yosys)"""
import pathlib, shutil, subprocess, sys, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sky130_cells as C
def run(netlist=None, quiet=False):
    netlist = pathlib.Path(netlist) if netlist else ROOT / "prototype/synth_nulmini_8.v"
    work = ROOT / "tools/.equiv_work"; work.mkdir(exist_ok=True)           # the Yosys WebAssembly build only sees the current directory tree
    try:
        (work / "cells.v").write_text(C.verilog_library()); (work / "netlist.v").write_text(netlist.read_text()); (work / "nulmini.v").write_text((ROOT / "rtl/nulmini.v").read_text())
        script = (ROOT / "prototype/equiv.ys").read_text().replace("${XLEN}", "8").replace("read_verilog ../rtl/nulmini.v", "read_verilog nulmini.v")
        script = script.replace("read_verilog synth_nulmini_8.v", "read_verilog netlist.v")
        (work / "run.ys").write_text(script)
        r = subprocess.run(["yowasp-yosys", "run.ys"], capture_output=True, text=True, cwd=work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    txt = r.stdout + r.stderr
    ok = r.returncode == 0 and bool(re.search(r"Equivalence successfully proven", txt))
    if not quiet: print("\n".join(l for l in txt.splitlines() if re.search(r"Equivalence|unproven|ERROR|Found a total", l)))
    return ok, txt
if __name__ == "__main__":
    ok, _ = run(); print("cell models equivalent to RTL" if ok else "NOT EQUIVALENT"); sys.exit(0 if ok else 1)
