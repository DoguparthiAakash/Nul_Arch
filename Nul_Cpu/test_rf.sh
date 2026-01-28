#!/bin/bash
# Compile and test Glacier/Nul Register File

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         Glacier/Nul CPU - Register File Test               ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd rtl/gates

echo "🔧 Compiling Register File..."

# Compile all files in correct order
if ! iverilog -g2012 -o rf_test \
    gates_simple.v \
    decoders.v \
    muxes.v \
    sequential_logic.v \
    register_file.v \
    tb_register_file.v \
    2>&1
    
if [ $? -ne 0 ]; then
    echo "❌ Compilation failed!"
    exit 1
fi

echo "✅ Compilation successful!"
echo ""
echo "🚀 Running Testbench..."
echo ""
./rf_test

if [ -f register_file.vcd ]; then
    echo ""
    echo "📊 Waveform: rtl/gates/register_file.vcd"
fi
