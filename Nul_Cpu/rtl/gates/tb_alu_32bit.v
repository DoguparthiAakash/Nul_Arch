// Testbench for 32-bit ALU
// Tests all operations: ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT

`timescale 1ns/1ps

module tb_alu_32bit;
    reg [31:0] a, b;
    reg [3:0] alu_op;
    reg [4:0] shift_amount;
    wire [31:0] result;
    wire zero, carry, overflow;
    
    // Instantiate ALU
    alu_32bit dut (
        .a(a),
        .b(b),
        .alu_op(alu_op),
        .shift_amount(shift_amount),
        .result(result),
        .zero(zero),
        .carry(carry),
        .overflow(overflow)
    );
    
    // Operation codes
    localparam OP_ADD  = 4'b0000;
    localparam OP_SUB  = 4'b0001;
    localparam OP_AND  = 4'b0010;
    localparam OP_OR   = 4'b0011;
    localparam OP_XOR  = 4'b0100;
    localparam OP_SLL  = 4'b0101;
    localparam OP_SRL  = 4'b0110;
    localparam OP_SRA  = 4'b0111;
    localparam OP_SLT  = 4'b1000;
    
    integer passed, failed;
    
    initial begin
        $dumpfile("alu_32bit.vcd");
        $dumpvars(0, tb_alu_32bit);
        
        passed = 0;
        failed = 0;
        
        $display("\n╔════════════════════════════════════════════════════════════╗");
        $display("║         Glacier/Nul CPU - 32-bit ALU Test                  ║");
        $display("║         Hardware Verification                              ║");
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        // ================================================================
        // Test 1: Arithmetic Operations
        // ================================================================
        $display("Test 1: Arithmetic Operations");
        $display("═══════════════════════════════\n");
        
        // ADD: 100 + 50 = 150
        a = 32'd100; b = 32'd50; alu_op = OP_ADD; #10;
        $display("ADD: %d + %d = %d (expected 150)", a, b, result);
        if (result == 32'd150 && zero == 0 && carry == 0) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // SUB: 100 - 50 = 50
        a = 32'd100; b = 32'd50; alu_op = OP_SUB; #10;
        $display("SUB: %d - %d = %d (expected 50)", a, b, result);
        if (result == 32'd50) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // ADD with overflow
        a = 32'h7FFFFFFF; b = 32'h00000001; alu_op = OP_ADD; #10;
        $display("ADD overflow: 0x%h + 0x%h = 0x%h", a, b, result);
        $display("Overflow flag: %b (expected 1)", overflow);
        if (overflow == 1) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // Zero flag test
        a = 32'd50; b = 32'd50; alu_op = OP_SUB; #10;
        $display("SUB zero: %d - %d = %d", a, b, result);
        $display("Zero flag: %b (expected 1)", zero);
        if (zero == 1) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // ================================================================
        // Test 2: Logic Operations
        // ================================================================
        $display("\nTest 2: Logic Operations");
        $display("═══════════════════════════\n");
        
        // AND
        a = 32'hAAAAAAAA; b = 32'h55555555; alu_op = OP_AND; #10;
        $display("AND: 0x%h & 0x%h = 0x%h (expected 0x00000000)", a, b, result);
        if (result == 32'h00000000) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // OR
        a = 32'hAAAAAAAA; b = 32'h55555555; alu_op = OP_OR; #10;
        $display("OR:  0x%h | 0x%h = 0x%h (expected 0xFFFFFFFF)", a, b, result);
        if (result == 32'hFFFFFFFF) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // XOR
        a = 32'hAAAAAAAA; b = 32'h55555555; alu_op = OP_XOR; #10;
        $display("XOR: 0x%h ^ 0x%h = 0x%h (expected 0xFFFFFFFF)", a, b, result);
        if (result == 32'hFFFFFFFF) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // ================================================================
        // Test 3: Shift Operations
        // ================================================================
        $display("\nTest 3: Shift Operations");
        $display("═══════════════════════════\n");
        
        // SLL: shift left by 8
        a = 32'h00000001; shift_amount = 5'd8; alu_op = OP_SLL; #10;
        $display("SLL: 0x%h << %d = 0x%h (expected 0x00000100)", a, shift_amount, result);
        if (result == 32'h00000100) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // SRL: shift right logical by 8
        a = 32'h80000000; shift_amount = 5'd8; alu_op = OP_SRL; #10;
        $display("SRL: 0x%h >> %d = 0x%h (expected 0x00800000)", a, shift_amount, result);
        if (result == 32'h00800000) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // SRA: shift right arithmetic by 8 (sign extend)
        a = 32'h80000000; shift_amount = 5'd8; alu_op = OP_SRA; #10;
        $display("SRA: 0x%h >>> %d = 0x%h (expected 0xFF800000)", a, shift_amount, result);
        if (result == 32'hFF800000) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // ================================================================
        // Test 4: Comparison (SLT)
        // ================================================================
        $display("\nTest 4: Set Less Than (SLT)");
        $display("═══════════════════════════════\n");
        
        // SLT: 10 < 20 = 1
        a = 32'd10; b = 32'd20; alu_op = OP_SLT; #10;
        $display("SLT: %d < %d = %d (expected 1)", a, b, result);
        if (result == 32'd1) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // SLT: 20 < 10 = 0
        a = 32'd20; b = 32'd10; alu_op = OP_SLT; #10;
        $display("SLT: %d < %d = %d (expected 0)", a, b, result);
        if (result == 32'd0) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // SLT: -5 < 5 = 1 (signed comparison)
        a = 32'hFFFFFFFB; b = 32'd5; alu_op = OP_SLT; #10;
        $display("SLT: -5 < 5 = %d (expected 1)", result);
        if (result == 32'd1) begin
            $display("✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("❌ FAIL\n"); failed = failed + 1;
        end
        
        // ================================================================
        // Summary
        // ================================================================
        $display("\n╔════════════════════════════════════════════════════════════╗");
        $display("║                    Test Summary                            ║");
        $display("╠════════════════════════════════════════════════════════════╣");
        $display("║  Total tests: %2d                                           ║", passed + failed);
        $display("║  Passed: %2d                                                ║", passed);
        $display("║  Failed: %2d                                                ║", failed);
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        if (failed == 0) begin
            $display("🎉 ALL TESTS PASSED! ALU is working correctly!");
            $display("\n✅ Your Glacier/Nul CPU ALU is ready for hardware!");
            $display("   - Arithmetic: ADD, SUB");
            $display("   - Logic: AND, OR, XOR");
            $display("   - Shifts: SLL, SRL, SRA");
            $display("   - Comparison: SLT");
            $display("   - Flags: Zero, Carry, Overflow\n");
        end else begin
            $display("❌ SOME TESTS FAILED - Debug required\n");
        end
        
        #100;
        $finish;
    end
    
endmodule
