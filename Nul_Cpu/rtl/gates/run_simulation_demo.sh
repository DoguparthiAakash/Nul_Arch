#!/bin/bash
# ============================================================================
# Glacier CPU - Simulation Demo Script
# Demonstrates Verilog simulation workflow with Icarus Verilog + GTKWave
# ============================================================================

echo "=== Glacier CPU Simulation Demo ==="
echo ""

# Step 1: Run existing gate tests to generate waveforms
echo "Step 1: Running transistor gate tests..."
cd /home/aakash/Downloads/Nul\ Cpu/rtl/gates

# Create a simple test with waveform output
cat > test_with_waveform.v << 'EOF'
// Simple gate test with waveform output
module test_gates_waveform;
    reg a, b;
    wire and_out, or_out, xor_out, nand_out;
    
    // We'll use behavioral models for this demo
    assign and_out = a & b;
    assign or_out = a | b;
    assign xor_out = a ^ b;
    assign nand_out = ~(a & b);
    
    initial begin
        // Setup waveform dump
        $dumpfile("gates_demo.vcd");
        $dumpvars(0, test_gates_waveform);
        
        $display("\n=== Gate Functionality Test ===\n");
        $display("Time\tA\tB\tAND\tOR\tXOR\tNAND");
        $display("----\t-\t-\t---\t--\t---\t----");
        
        // Test all combinations
        a = 0; b = 0; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\t%b", $time, a, b, and_out, or_out, xor_out, nand_out);
        
        a = 0; b = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\t%b", $time, a, b, and_out, or_out, xor_out, nand_out);
        
        a = 1; b = 0; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\t%b", $time, a, b, and_out, or_out, xor_out, nand_out);
        
        a = 1; b = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\t%b", $time, a, b, and_out, or_out, xor_out, nand_out);
        
        #10;
        $display("\n✅ Simulation complete!");
        $display("📊 Waveform saved to: gates_demo.vcd");
        $display("🔍 View with: gtkwave gates_demo.vcd\n");
        
        $finish;
    end
endmodule
EOF

echo "Compiling testbench..."
iverilog -o gates_demo.vvp test_with_waveform.v

if [ $? -eq 0 ]; then
    echo "✅ Compilation successful!"
    echo ""
    echo "Step 2: Running simulation..."
    vvp gates_demo.vvp
    
    if [ -f gates_demo.vcd ]; then
        echo ""
        echo "=== Simulation Results ==="
        echo "✅ Waveform file created: gates_demo.vcd"
        echo "📊 File size: $(ls -lh gates_demo.vcd | awk '{print $5}')"
        echo ""
        echo "=== How to View Waveforms ==="
        echo "Run this command:"
        echo "  gtkwave rtl/gates/gates_demo.vcd"
        echo ""
        echo "In GTKWave:"
        echo "  1. Expand 'test_gates_waveform' in the left panel"
        echo "  2. Select signals (a, b, and_out, or_out, xor_out, nand_out)"
        echo "  3. Click 'Insert' or drag them to the waveform viewer"
        echo "  4. Use Zoom buttons to see signal transitions"
        echo ""
        echo "=== Next Steps ==="
        echo "1. View the waveforms in GTKWave"
        echo "2. Modify test_with_waveform.v to test different logic"
        echo "3. Build more complex testbenches for ALU, registers, etc."
        echo ""
    else
        echo "❌ Waveform file not created"
    fi
else
    echo "❌ Compilation failed"
    exit 1
fi

echo "=== Demo Complete! ==="
EOF

chmod +x /home/aakash/Downloads/Nul\ Cpu/rtl/gates/run_simulation_demo.sh
echo "✅ Created simulation demo script"
