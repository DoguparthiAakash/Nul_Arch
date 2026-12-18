#!/bin/sh
# Synthesize to SKY130 HD (pre-layout, unplaced). Usage: prototype/synth_sky130.sh <top> <xlen> <liberty>
# Needs: pip install yowasp-yosys. Output: yosys stat with cell counts and area.
TOP=${1:-nxd0_top}; XLEN=${2:-8}; LIB=${3:-sky130_hd_tt.lib}
cd "$(dirname "$0")" || exit 1
cp "$LIB" ./_lib.lib 2>/dev/null || true
yowasp-yosys -q -l synth_${TOP}_${XLEN}.log -p "
read_verilog -DXLEN=$XLEN ${SRC:-../rtl/nulmini.v ../rtl/nxd0_top.v}
chparam -set XLEN $XLEN ${CHP:-nulmini}
hierarchy -top $TOP
synth -top $TOP -flatten
dfflibmap -liberty _lib.lib
abc -liberty _lib.lib -dont_use "*lpflow*" -dont_use "*probe*" -dont_use "*lapwr*" -dont_use "*clkdlybuf*"
opt_clean -purge
tee -o synth_${TOP}_${XLEN}.stat stat -liberty _lib.lib
write_verilog -noattr synth_${TOP}_${XLEN}.v
"
rm -f _lib.lib
