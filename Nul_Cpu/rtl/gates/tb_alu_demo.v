// ============================================================================
// Glacier CPU - ALU Testbench with Waveform Output
// Demonstrates Verilog simulation workflow
// ============================================================================

// Simple 4-bit ALU for demonstration
module simple_alu_4bit (
    input  [3:0] a,
    input  [3:0] b,
    input  [1:0] op,  // 00=ADD, 01=SUB, 10=AND, 11=OR
    output [3:0] result,
    output       carry
);
    wire [3:0] add_result, sub_result, and_result, or_result;
    wire add_carry, sub_carry;
    
    // ADD operation using ripple carry adder
    wire c0, c1, c2;
    full_adder fa0(a[0], b[0], 1'b0, add_result[0], c0);
    full_adder fa1(a[1], b[1], c0,   add_result[1], c1);
    full_adder fa2(a[2], b[2], c1,   add_result[2], c2);
    full_adder fa3(a[3], b[3], c2,   add_result[3], add_carry);
    
    // SUB operation (a - b = a + ~b + 1)
    wire [3:0] b_inv;
    wire s0, s1, s2;
    inverter_cmos inv0(b[0], b_inv[0]);
    inverter_cmos inv1(b[1], b_inv[1]);
    inverter_cmos inv2(b[2], b_inv[2]);
    inverter_cmos inv3(b[3], b_inv[3]);
    
    full_adder fs0(a[0], b_inv[0], 1'b1, sub_result[0], s0);
    full_adder fs1(a[1], b_inv[1], s0,   sub_result[1], s1);
    full_adder fs2(a[2], b_inv[2], s1,   sub_result[2], s2);
    full_adder fs3(a[3], b_inv[3], s2,   sub_result[3], sub_carry);
    
    // AND operation
    and2_gate and0(a[0], b[0], and_result[0]);
    and2_gate and1(a[1], b[1], and_result[1]);
    and2_gate and2(a[2], b[2], and_result[2]);
    and2_gate and3(a[3], b[3], and_result[3]);
    
    // OR operation
    or2_gate or0(a[0], b[0], or_result[0]);
    or2_gate or1(a[1], b[1], or_result[1]);
    or2_gate or2(a[2], b[2], or_result[2]);
    or2_gate or3(a[3], b[3], or_result[3]);
    
    // MUX to select result based on operation
    wire [3:0] mux_stage1_0, mux_stage1_1;
    wire [3:0] mux_stage2;
    
    // Stage 1: Select between ADD/SUB and AND/OR
    mux2_gate mux0_0(add_result[0], sub_result[0], op[0], mux_stage1_0[0]);
    mux2_gate mux0_1(add_result[1], sub_result[1], op[0], mux_stage1_0[1]);
    mux2_gate mux0_2(add_result[2], sub_result[2], op[0], mux_stage1_0[2]);
    mux2_gate mux0_3(add_result[3], sub_result[3], op[0], mux_stage1_0[3]);
    
    mux2_gate mux1_0(and_result[0], or_result[0], op[0], mux_stage1_1[0]);
    mux2_gate mux1_1(and_result[1], or_result[1], op[0], mux_stage1_1[1]);
    mux2_gate mux1_2(and_result[2], or_result[2], op[0], mux_stage1_1[2]);
    mux2_gate mux1_3(and_result[3], or_result[3], op[0], mux_stage1_1[3]);
    
    // Stage 2: Final selection
    mux2_gate mux2_0(mux_stage1_0[0], mux_stage1_1[0], op[1], result[0]);
    mux2_gate mux2_1(mux_stage1_0[1], mux_stage1_1[1], op[1], result[1]);
    mux2_gate mux2_2(mux_stage1_0[2], mux_stage1_1[2], op[1], result[2]);
    mux2_gate mux2_3(mux_stage1_0[3], mux_stage1_1[3], op[1], result[3]);
    
    // Carry output (only valid for ADD/SUB)
    mux2_gate carry_mux(add_carry, sub_carry, op[0], carry);
    
endmodule


// ============================================================================
// Testbench
// ============================================================================

module tb_simple_alu;
    reg  [3:0] a, b;
    reg  [1:0] op;
    wire [3:0] result;
    wire       carry;
    
    // Instantiate ALU
    simple_alu_4bit alu (
        .a(a),
        .b(b),
        .op(op),
        .result(result),
        .carry(carry)
    );
    
    // Test stimulus
    initial begin
        // Setup waveform dump
        $dumpfile("alu_demo.vcd");
        $dumpvars(0, tb_simple_alu);
        
        $display("\n=== Glacier CPU - 4-bit ALU Simulation Demo ===\n");
        $display("Time\tA\tB\tOP\tResult\tCarry\tOperation");
        $display("----\t--\t--\t--\t------\t-----\t---------");
        
        // Test ADD operations
        op = 2'b00;  // ADD
        a = 4'd3; b = 4'd5; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tADD", $time, a, b, op, result, carry);
        
        a = 4'd7; b = 4'd8; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tADD (overflow)", $time, a, b, op, result, carry);
        
        a = 4'd15; b = 4'd1; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tADD (max+1)", $time, a, b, op, result, carry);
        
        // Test SUB operations
        op = 2'b01;  // SUB
        a = 4'd10; b = 4'd3; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tSUB", $time, a, b, op, result, carry);
        
        a = 4'd5; b = 4'd5; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tSUB (zero)", $time, a, b, op, result, carry);
        
        a = 4'd2; b = 4'd8; #10;
        $display("%0t\t%d\t%d\t%b\t%d\t%b\tSUB (underflow)", $time, a, b, op, result, carry);
        
        // Test AND operations
        op = 2'b10;  // AND
        a = 4'b1100; b = 4'b1010; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\tAND", $time, a, b, op, result, carry);
        
        a = 4'b1111; b = 4'b0101; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\tAND", $time, a, b, op, result, carry);
        
        // Test OR operations
        op = 2'b11;  // OR
        a = 4'b1100; b = 4'b1010; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\tOR", $time, a, b, op, result, carry);
        
        a = 4'b0011; b = 4'b0101; #10;
        $display("%0t\t%b\t%b\t%b\t%b\t%b\tOR", $time, a, b, op, result, carry);
        
        #10;
        $display("\n=== Simulation Complete! ===");
        $display("✅ Waveform saved to: alu_demo.vcd");
        $display("📊 View with: gtkwave alu_demo.vcd\n");
        
        $finish;
    end
    
endmodule
