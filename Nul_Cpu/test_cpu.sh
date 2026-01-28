#!/bin/bash
# Compile and test Glacier/Nul CPU Core

echo "🔧 Compiling CPU Core..."
cd rtl/gates

iverilog -g2012 -o cpu_test \
    gates_simple.v \
    decoders.v \
    muxes.v \
    sequential_logic.v \
    barrel_shifter_64.v \
    adders.v \
    alu_64bit.v \
    program_counter.v \
    register_file_64.v \
    immediate_generator.v \
    control_unit.v \
    datapath.v \
    cpu_core.v \
    tb_cpu_core.v \
    2>&1

if [ $? -ne 0 ]; then
    echo "❌ Compilation failed!"
    exit 1
fi

echo "✅ Compilation successful!"
echo "🚀 Running Testbench..."
./cpu_test
