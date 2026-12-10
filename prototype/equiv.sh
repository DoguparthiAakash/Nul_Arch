#!/bin/sh
# Formal equivalence: rtl/nulmini.v (XLEN=8) vs prototype/synth_nulmini_8.v.
# Usage: prototype/equiv.sh <sky130 liberty file>. Needs yowasp-yosys.
cd "$(dirname "$0")" || exit 1
cp "$1" cells.lib
yowasp-yosys -q -p "read_liberty -ignore_miss_func cells.lib; proc; write_verilog -noattr cells.v" || exit 1
yowasp-yosys equiv.ys | grep -E "Equivalence|unproven|ERROR"
rc=$?
rm -f cells.lib cells.v
exit $rc
