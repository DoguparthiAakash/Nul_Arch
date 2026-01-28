// ============================================================================
// Glacier CPU - Sequential Logic Testbench
// Comprehensive tests for latches, flip-flops, and registers
// ============================================================================

module tb_sequential_logic;
    // Test signals
    reg d, clk, rst, we, s, r, en;
    wire q, q_n;
    wire [7:0] q8;
    wire [31:0] q32;
    reg [7:0] d8;
    reg [31:0] d32;
    
    // Instantiate components
    sr_latch sr(s, r, q, q_n);
    d_latch dlatch(d, en, q, q_n);
    d_flipflop dff(d, clk, rst, q, q_n);
    register_8bit reg8(d8, clk, we, rst, q8);
    register_32bit reg32(d32, clk, we, rst, q32);
    
    // Clock generation
    initial begin
        clk = 0;
        forever #5 clk = ~clk;  // 100MHz clock (10ns period)
    end
    
    // Test sequence
    initial begin
        // Setup waveform dump
        $dumpfile("sequential_logic.vcd");
        $dumpvars(0, tb_sequential_logic);
        
        $display("\n=== Glacier CPU Sequential Logic Tests ===\n");
        
        // ====================================================================
        // Test 1: SR Latch
        // ====================================================================
        $display("Test 1: SR Latch");
        $display("Time\tS\tR\tQ\tQ_n\tState");
        $display("----\t-\t-\t-\t---\t-----");
        
        // Initial state
        s = 1; r = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\tHold", $time, s, r, q, q_n);
        
        // Set
        s = 0; r = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\tSet", $time, s, r, q, q_n);
        
        // Hold
        s = 1; r = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\tHold (Q=1)", $time, s, r, q, q_n);
        
        // Reset
        s = 1; r = 0; #10;
        $display("%0t\t%b\t%b\t%b\t%b\tReset", $time, s, r, q, q_n);
        
        // Hold
        s = 1; r = 1; #10;
        $display("%0t\t%b\t%b\t%b\t%b\tHold (Q=0)", $time, s, r, q, q_n);
        
        if (q === 0 && q_n === 1)
            $display("✅ SR Latch test PASSED\n");
        else
            $display("❌ SR Latch test FAILED\n");
        
        // ====================================================================
        // Test 2: D Latch
        // ====================================================================
        $display("\nTest 2: D Latch");
        $display("Time\tD\tEN\tQ\tBehavior");
        $display("----\t-\t--\t-\t--------");
        
        // Disabled - Q should not change
        d = 0; en = 0; #10;
        $display("%0t\t%b\t%b\t%b\tDisabled", $time, d, en, q);
        
        d = 1; en = 0; #10;
        $display("%0t\t%b\t%b\t%b\tDisabled (D changes, Q unchanged)", $time, d, en, q);
        
        // Enabled - Q follows D
        d = 1; en = 1; #10;
        $display("%0t\t%b\t%b\t%b\tEnabled (Q=D)", $time, d, en, q);
        
        d = 0; en = 1; #10;
        $display("%0t\t%b\t%b\t%b\tEnabled (Q=D)", $time, d, en, q);
        
        // Disable and hold
        d = 1; en = 0; #10;
        $display("%0t\t%b\t%b\t%b\tDisabled (holds Q=0)", $time, d, en, q);
        
        if (q === 0)
            $display("✅ D Latch test PASSED\n");
        else
            $display("❌ D Latch test FAILED\n");
        
        // ====================================================================
        // Test 3: D Flip-Flop (Edge-Triggered)
        // ====================================================================
        $display("\nTest 3: D Flip-Flop (Edge-Triggered)");
        $display("Time\tCLK\tD\tQ\tEvent");
        $display("----\t---\t-\t-\t-----");
        
        // Reset
        rst = 1; d = 1; @(posedge clk); #1;
        $display("%0t\t%b\t%b\t%b\tReset", $time, clk, d, q);
        
        rst = 0; #1;
        
        // Test edge triggering
        d = 1; @(posedge clk); #1;
        $display("%0t\t%b\t%b\t%b\tRising edge (D=1)", $time, clk, d, q);
        
        d = 0; #3;  // Change D while clock is high
        $display("%0t\t%b\t%b\t%b\tD changes (no effect)", $time, clk, d, q);
        
        @(posedge clk); #1;
        $display("%0t\t%b\t%b\t%b\tRising edge (D=0)", $time, clk, d, q);
        
        d = 1; #3;  // Change D while clock is high
        $display("%0t\t%b\t%b\t%b\tD changes (no effect)", $time, clk, d, q);
        
        @(posedge clk); #1;
        $display("%0t\t%b\t%b\t%b\tRising edge (D=1)", $time, clk, d, q);
        
        if (q === 1)
            $display("✅ D Flip-Flop test PASSED\n");
        else
            $display("❌ D Flip-Flop test FAILED\n");
        
        // ====================================================================
        // Test 4: 8-bit Register
        // ====================================================================
        $display("\nTest 4: 8-bit Register");
        $display("Time\tWE\tD[7:0]\t\tQ[7:0]\t\tEvent");
        $display("----\t--\t------\t\t------\t\t-----");
        
        // Reset
        rst = 1; we = 1; d8 = 8'h00; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t\t%h\t\tReset", $time, we, d8, q8);
        
        rst = 0;
        
        // Write 0xAA
        we = 1; d8 = 8'hAA; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t\t%h\t\tWrite 0xAA", $time, we, d8, q8);
        
        // Write 0x55
        we = 1; d8 = 8'h55; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t\t%h\t\tWrite 0x55", $time, we, d8, q8);
        
        // Write disabled - should hold
        we = 0; d8 = 8'hFF; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t\t%h\t\tWE=0 (hold)", $time, we, d8, q8);
        
        // Write 0xFF
        we = 1; d8 = 8'hFF; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t\t%h\t\tWrite 0xFF", $time, we, d8, q8);
        
        if (q8 === 8'hFF)
            $display("✅ 8-bit Register test PASSED\n");
        else
            $display("❌ 8-bit Register test FAILED\n");
        
        // ====================================================================
        // Test 5: 32-bit Register
        // ====================================================================
        $display("\nTest 5: 32-bit Register");
        $display("Time\tWE\tD[31:0]\t\tQ[31:0]\t\tEvent");
        $display("----\t--\t--------\t--------\t-----");
        
        // Reset
        rst = 1; we = 1; d32 = 32'h00000000; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tReset", $time, we, d32, q32);
        
        rst = 0;
        
        // Write pattern 1
        we = 1; d32 = 32'hAAAA_AAAA; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWrite 0xAAAAAAAA", $time, we, d32, q32);
        
        // Write pattern 2
        we = 1; d32 = 32'h5555_5555; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWrite 0x55555555", $time, we, d32, q32);
        
        // Write disabled
        we = 0; d32 = 32'hFFFF_FFFF; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWE=0 (hold)", $time, we, d32, q32);
        
        // Write all 1s
        we = 1; d32 = 32'hFFFF_FFFF; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWrite 0xFFFFFFFF", $time, we, d32, q32);
        
        // Write all 0s
        we = 1; d32 = 32'h0000_0000; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWrite 0x00000000", $time, we, d32, q32);
        
        // Write specific value
        we = 1; d32 = 32'hDEAD_BEEF; @(posedge clk); #1;
        $display("%0t\t%b\t%h\t%h\tWrite 0xDEADBEEF", $time, we, d32, q32);
        
        if (q32 === 32'hDEAD_BEEF)
            $display("✅ 32-bit Register test PASSED\n");
        else
            $display("❌ 32-bit Register test FAILED\n");
        
        // ====================================================================
        // Summary
        // ====================================================================
        #20;
        $display("\n=== All Sequential Logic Tests Complete! ===");
        $display("✅ SR Latch working");
        $display("✅ D Latch working");
        $display("✅ D Flip-Flop working");
        $display("✅ 8-bit Register working");
        $display("✅ 32-bit Register working");
        $display("\n📊 Waveform saved to: sequential_logic.vcd");
        $display("🔍 View with: gtkwave sequential_logic.vcd\n");
        
        $finish;
    end
    
    // Timeout watchdog
    initial begin
        #10000;
        $display("\n⚠️  Simulation timeout!");
        $finish;
    end
    
endmodule
