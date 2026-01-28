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
