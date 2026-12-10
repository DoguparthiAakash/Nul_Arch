#!/bin/sh
# Formal equivalence: rtl/nulmini.v (XLEN) vs prototype/synth_nulmini_<XLEN>.v.
# Usage: prototype/equiv.sh <sky130 liberty file> [XLEN=8]. Needs yowasp-yosys.
cd "$(dirname "$0")" || exit 1
X=${2:-8}
cp "$1" cells.lib
yowasp-yosys -q -p "read_liberty -ignore_miss_func cells.lib; proc; write_verilog -noattr cells.v" || exit 1
sed "s/\${XLEN}/$X/g" equiv.ys > _equiv_run.ys
yowasp-yosys _equiv_run.ys | grep -E "Equivalence|unproven|ERROR"
rm -f cells.lib cells.v _equiv_run.ys
