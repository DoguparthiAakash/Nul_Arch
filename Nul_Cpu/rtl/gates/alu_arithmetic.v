// ALU Arithmetic Unit - ADD/SUB operations
// Uses existing ripple carry adder for 32-bit arithmetic
// Supports 2's complement subtraction


module alu_arithmetic_unit (
    input [31:0] a,
    input [31:0] b,
    input sub,              // 1 for subtract, 0 for add
    output [31:0] result,
    output carry_out,
    output overflow
);
    wire [31:0] b_xor;
    wire cout;
    
    // For subtraction: invert B and set carry_in = 1 (2's complement)
    // b_xor = b XOR sub (if sub=1, inverts all bits of b)
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : xor_gen
            xor_gate xor_b (b_xor[i], b[i], sub);
        end
    endgenerate
    
    // Use existing 32-bit ripple carry adder
    // For ADD: a + b + 0
    // For SUB: a + (~b) + 1 = a - b
    ripple_carry_adder_32 adder (
        .a(a),
        .b(b_xor),
        .carry_in(sub),          // carry_in=1 for subtraction (adds 1 for 2's complement)
        .sum(result),
        .carry_out(cout)
    );
    
    assign carry_out = cout;
    
    // Overflow detection for signed arithmetic
    // Overflow occurs when:
    // - Adding two positive numbers gives negative result
    // - Adding two negative numbers gives positive result
    // - Subtracting negative from positive gives negative
    // - Subtracting positive from negative gives positive
    //
    // Formula: overflow = (a[31] == b_xor[31]) && (result[31] != a[31])
    wire same_sign, diff_result;
    xnor_gate check_sign (same_sign, a[31], b_xor[31]);
    xor_gate check_result (diff_result, result[31], a[31]);
    and_gate overflow_detect (overflow, same_sign, diff_result);
    
endmodule
