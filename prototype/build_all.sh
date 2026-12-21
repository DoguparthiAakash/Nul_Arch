#!/bin/sh
# Rebuild and re-check everything for NXD-0. Usage: prototype/build_all.sh <sky130 liberty file>
# Needs: python3, g++, pip install yowasp-yosys; mmdc (optional, for SVG diagrams).
set -e
cd "$(dirname "$0")/.."
LIB=${1:?usage: build_all.sh <sky130_fd_sc_hd__tt_025C_1v80.lib>}
echo "== transistor-level tests"; python3 -m unittest discover -s circuits -p "test_*.py" 2>&1 | tail -3
for X in 8 32; do
  echo "== XLEN=$X: RTL vs reference";   for S in 0 1 2 3; do XLEN=$X python3 prototype/rtl_check.py $S 500 rtl | tail -1; done
  echo "== XLEN=$X: synthesize";         ./prototype/synth_sky130.sh nulmini $X "$LIB" && grep "Chip area" prototype/synth_nulmini_$X.stat
  echo "== XLEN=$X: gate-level sim";     for S in 0 1; do XLEN=$X python3 prototype/rtl_check.py $S 500 gate "$LIB" | tail -1; done
  echo "== XLEN=$X: formal equivalence"; sh prototype/equiv.sh "$LIB" $X | tail -1
done
echo "== NUL-P1 pipeline vs reference"; for X in 8 32; do for S in 0 1 2 3 7; do XLEN=$X python3 prototype/pipe_check.py $S 500 | tail -1; done; done
echo "== Icarus/Verilator stage"; sh flow/stage1_sim.sh | grep -E "PASS|FAIL|lint"
echo "== top-level MMIO test"; for X in 8 32; do XLEN=$X python3 prototype/top_check.py | tail -1; done
echo "== NUL-PHM power/health manager"; iverilog -g2012 -o /tmp/phm.vvp rtl/nul_phm.v rtl/tb/tb_nul_phm.v && vvp /tmp/phm.vvp | tail -2
echo "== NUL-PHM hysteresis and thermal"; iverilog -g2012 -o /tmp/ph2.vvp rtl/nul_phm.v rtl/tb/tb_nul_phm_hyst.v && vvp /tmp/ph2.vvp | grep -E "PASS|FAIL"
echo "== NUL-cluster (core loss, demand-driven power)"; iverilog -g2012 -o /tmp/cl.vvp rtl/nul_phm.v rtl/nulmini.v rtl/nul_cluster.v rtl/tb/tb_nul_cluster.v && vvp /tmp/cl.vvp | grep -E "PASS|FAIL"
echo "== NUL assembler tests and NUL-ISA cross-check against QEMU"; python3 isa/test_nulasm.py | tail -1; python3 isa/cosim.py | tail -1
echo "== browser simulator (JS) against the Python simulator"; python3 site/test_nulcore.py | tail -1
echo "== gate-level chip viewer: cell table proven vs RTL, JS model vs Icarus RTL, assembler vs clang"; python3 tools/check_cell_models.py | tail -1 && python3 tools/gen_chip_view.py && python3 tools/test_chipcore.py | tail -1
echo "== reference manual: generated ISA pages and documented code"; python3 tools/gen_isa_reference.py && python3 tools/check_doc_code.py | tail -1
echo "== architecture docs"; python3 tools/gen_arch_docs.py
