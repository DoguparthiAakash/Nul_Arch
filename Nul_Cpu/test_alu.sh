#!/bin/bash
# Compile and test Glacier/Nul CPU ALU

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         Glacier/Nul CPU - 32-bit ALU Test                  ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd rtl/gates

echo "🔧 Compiling ALU..."

# Compile all files in correct order (dependencies first)
if ! iverilog -g2012 -o alu_test \
    gates_simple.v \
    adders.v \
    alu_logic.v \
    alu_arithmetic.v \
    barrel_shifter.v \
    alu_32bit.v \
    tb_alu_32bit.v \
    2>&1 | grep -v "warning:"; then
    echo "❌ Compilation failed!"
    exit 1
fi
    echo "✅ Compilation successful!"
    echo ""
    echo "🚀 Running ALU tests..."
    echo ""
    ./alu_test
    
    if [ -f alu_32bit.vcd ]; then
        echo ""
        echo "📊 Waveform saved: rtl/gates/alu_32bit.vcd"
        echo "   View with: cd rtl/gates && gtkwave alu_32bit.vcd"
    fi

