#!/bin/sh
# Hierarchical (not flattened) SKY130 synthesis of NUL-P1 so each block can be sized and drawn.
# Usage: prototype/synth_hier.sh <xlen> <liberty>   -> prototype/synth_nulp1_hier_<xlen>.{v,stat}
XLEN=${1:-32}; LIB=${2:?liberty}
cd "$(dirname "$0")" || exit 1
cp "$LIB" ./_lib.lib
yowasp-yosys -q -p "
read_verilog ../rtl/nulp1.v
chparam -set XLEN $XLEN nulp1
hierarchy -top nulp1
synth -top nulp1
dfflibmap -liberty _lib.lib
abc -liberty _lib.lib -dont_use "*lpflow*" -dont_use "*probe*" -dont_use "*lapwr*" -dont_use "*clkdlybuf*"
opt_clean -purge
tee -o synth_nulp1_hier_${XLEN}.stat stat -liberty _lib.lib
write_verilog -noattr synth_nulp1_hier_${XLEN}.v
"
rm -f _lib.lib
