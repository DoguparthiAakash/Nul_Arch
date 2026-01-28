#!/bin/bash
# Compile and test Glacier/Nul 64-bit Register File

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Glacier/Nul CPU - 64-bit Register File Test          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd rtl/gates

echo "🔧 Compiling Register File..."

iverilog -g2012 -o rf64_test \
    gates_simple.v \
    decoders.v \
    muxes.v \
    sequential_logic.v \
    register_file_64.v \
    tb_register_file_64.v \
    2>&1

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed!"
    exit 1
fi

echo "✅ Compilation successful!"
echo ""
echo "🚀 Running Testbench..."
echo ""
./rf64_test

if [ -f register_file_64.vcd ]; then
    echo ""
    echo "📊 Waveform: rtl/gates/register_file_64.vcd"
fi
