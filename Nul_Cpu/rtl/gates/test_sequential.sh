#!/bin/bash
# Compile and test sequential logic

cd /home/aakash/Downloads/Nul\ Cpu/rtl/gates

echo "=== Compiling Sequential Logic ==="

# Create a compilation script that only includes needed modules
cat > compile_sequential.v << 'EOF'
// Minimal gate primitives for sequential logic compilation

// Transistor primitives
module nmos_transistor(drain, source, gate);
    output drain;
    input source, gate;
    assign drain = gate ? source : 1'bz;
endmodule

module pmos_transistor(drain, source, gate);
    output drain;
    input source, gate;
    assign drain = gate ? 1'bz : source;
endmodule

// Basic CMOS gates
module inverter_cmos (input wire a, output wire y);
    wire vdd = 1'b1, gnd = 1'b0;
    pmos_transistor pmos_pullup(y, vdd, a);
    nmos_transistor nmos_pulldown(y, gnd, a);
endmodule

module nand2_cmos (input wire a, input wire b, output wire y);
    wire vdd = 1'b1, gnd = 1'b0, nmos_intermediate;
    pmos_transistor pmos_a(y, vdd, a);
    pmos_transistor pmos_b(y, vdd, b);
    nmos_transistor nmos_a(nmos_intermediate, gnd, a);
    nmos_transistor nmos_b(y, nmos_intermediate, b);
endmodule

// Standard cells
module and2_gate (input wire a, input wire b, output wire y);
    wire nand_out;
    nand2_cmos nand_inst(a, b, nand_out);
    inverter_cmos inv_inst(nand_out, y);
endmodule

module or2_gate (input wire a, input wire b, output wire y);
    wire a_n, b_n, nor_out;
    inverter_cmos inv_a(a, a_n);
    inverter_cmos inv_b(b, b_n);
    nand2_cmos nand1(a_n, a_n, nor_out);  // NOR using NANDs
    nand2_cmos nand2(b_n, b_n, nor_out);
    inverter_cmos inv_out(nor_out, y);
endmodule
EOF

# Compile
echo "Compiling..."
iverilog -g2005-sv -o sequential_test.vvp \
    compile_sequential.v \
    sequential_logic.v \
    tb_sequential_logic.v

if [ $? -eq 0 ]; then
    echo "✅ Compilation successful!"
    echo ""
    echo "Running simulation..."
    vvp sequential_test.vvp
    
    if [ -f sequential_logic.vcd ]; then
        echo ""
        echo "✅ Simulation complete!"
        echo "📊 Waveform: sequential_logic.vcd"
        echo "🔍 View with: gtkwave sequential_logic.vcd"
    fi
else
    echo "❌ Compilation failed"
    exit 1
fi
EOF

chmod +x /home/aakash/Downloads/Nul\ Cpu/rtl/gates/test_sequential.sh
bash /home/aakash/Downloads/Nul\ Cpu/rtl/gates/test_sequential.sh
