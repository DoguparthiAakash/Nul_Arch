#!/bin/sh
# Stage 1: RTL simulation with Icarus Verilog and Verilator, plus Verilator lint.
# Needs: iverilog, verilator. Usage: flow/stage1_sim.sh
set -e
cd "$(dirname "$0")/.."
SRC="rtl/nulmini.v rtl/nxd0_soc.v rtl/nxd0_rom.v rtl/nxd0_chip.v"
OUT=$(mktemp -d)
echo "== verilator lint (-Wall)"; verilator --lint-only -Wall -Wno-DECLFILENAME -Wno-UNUSEDSIGNAL -Wno-UNUSEDPARAM --top-module nxd0_chip $SRC && echo "lint: no errors"
for X in 8 32; do
  echo "== iverilog XLEN=$X"
  iverilog -g2012 -P tb_nxd0_chip.XLEN=$X -o $OUT/iv$X rtl/tb/tb_nxd0_chip.v $SRC && vvp $OUT/iv$X | grep -E "PASS|FAIL|MISMATCH"
  echo "== verilator XLEN=$X"
  verilator --binary --timing -Wno-fatal -Wno-lint -GXLEN=$X --top-module tb_nxd0_chip -Mdir $OUT/vl$X rtl/tb/tb_nxd0_chip.v $SRC >/dev/null 2>&1 && $OUT/vl$X/Vtb_nxd0_chip | grep -E "PASS|FAIL|MISMATCH"
done
