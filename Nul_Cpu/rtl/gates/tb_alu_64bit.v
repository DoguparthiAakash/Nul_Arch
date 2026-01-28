// Testbench for Glacier/Nul 64-bit ALU
// Verifies 64-bit Native and 32-bit Compat operations

`timescale 1ns/1ps

module tb_alu_64bit;
    reg [63:0] a, b;
    reg [3:0] alu_op;
    reg is_32bit;
    wire [63:0] result;
    wire zero, carry, overflow;
    
    // Instantiate ALU
    alu_64bit uut (
        .a(a), .b(b), .alu_op(alu_op), .is_32bit(is_32bit),
        .result(result), .zero(zero), .carry(carry), .overflow(overflow)
    );
    
    // Ops
    localparam OP_ADD = 4'b0000;
    localparam OP_SUB = 4'b0001;
    localparam OP_SLL = 4'b0101;
    
    integer passed = 0;
    integer failed = 0;
    
    initial begin
        $dumpfile("alu_64bit.vcd");
        $dumpvars(0, tb_alu_64bit);
        
        $display("\n╔════════════════════════════════════════════════════════════╗");
        $display("║       Glacier/Nul CPU - 64-bit ALU Test                    ║");
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        // Test 1: 64-bit ADD
        $display("Test 1: 64-bit ADD");
        is_32bit = 0;
        a = 64'h1000000000000000;
        b = 64'h2000000000000000;
        alu_op = OP_ADD;
        #10;
        if (result == 64'h3000000000000000) begin
            $display("  ✅ PASS: 1 + 2 = 3 (High words)"); passed++;
        end else begin
            $display("  ❌ FAIL: Got %h", result); failed++;
        end
        
        // Test 2: 32-bit ADDW (Sign Extension Check)
        $display("Test 2: 32-bit ADDW (Sign Extension)");
        is_32bit = 1;
        // -1 + -1 = -2 (in 32-bit)
        // 0xFFFFFFFF + 0xFFFFFFFF = 0xFFFFFFFE (overflow 32b)
        // extended to 64b: 0xFFFFFFFFFFFFFFFE
        a = 64'h00000000FFFFFFFF; // -1 (32-bit)
        b = 64'h00000000FFFFFFFF; // -1 (32-bit)
        alu_op = OP_ADD;
        #10;
        if (result == 64'hFFFFFFFFFFFFFFFE) begin
            $display("  ✅ PASS: -1 + -1 = -2 (Sign Extended)"); passed++;
        end else begin
            $display("  ❌ FAIL: Got %h", result); failed++;
        end

        // Test 3: 32-bit SLLW (Result Clipping)
        $display("Test 3: 32-bit SLLW");
        is_32bit = 1;
        a = 64'h00000000FFFFFFFF; // All 1s in lower 32
        b = 64'd1;                // Shift left by 1
        // 0xFFFFFFFF << 1 = 0xFFFFFFFE (32-bit)
        // Sign extended: 0xFFFFFFFFFFFFFFFE
        alu_op = OP_SLL;
        #10;
        if (result == 64'hFFFFFFFFFFFFFFFE) begin
            $display("  ✅ PASS: SLLW Correctly clipped & extended"); passed++;
        end else begin
            $display("  ❌ FAIL: Got %h", result); failed++;
        end
        
        // Summary
        $display("╔════════════════════════════════════════════════════════════╗");
        $display("║  Passed: %2d                                                ║", passed);
        $display("║  Failed: %2d                                                ║", failed);
        $display("╚════════════════════════════════════════════════════════════╝");
        $finish;
    end

endmodule
