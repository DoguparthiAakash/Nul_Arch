#!/bin/bash
# Compile and test Glacier/Nul 64-bit ALU

echo "🔧 Compiling 64-bit ALU..."


cd rtl/gates

iverilog -g2012 -o alu64_test \
    gates_simple.v \
    decoders.v \
    muxes.v \
    barrel_shifter_64.v \
    alu_64bit.v \
    tb_alu_64bit.v \
    2>&1

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed!"
    exit 1
fi

echo "✅ Compilation successful!"
echo "🚀 Running Testbench..."
./alu64_test
