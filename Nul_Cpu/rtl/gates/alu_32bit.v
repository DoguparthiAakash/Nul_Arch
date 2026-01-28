// 32-bit ALU - Complete Arithmetic Logic Unit
// Glacier/Nul CPU - Hardware Implementation
// Supports: ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT


module alu_32bit (
    input [31:0] a,             // Operand A
    input [31:0] b,             // Operand B
    input [3:0] alu_op,         // Operation select
    input [4:0] shift_amount,   // Shift amount (for shift operations)
    output reg [31:0] result,   // ALU result
    output zero,                // Zero flag
    output carry,               // Carry flag
    output overflow             // Overflow flag
);
    // Operation encoding (matches ISA specification)
    localparam OP_ADD  = 4'b0000;  // Add
    localparam OP_SUB  = 4'b0001;  // Subtract
    localparam OP_AND  = 4'b0010;  // Bitwise AND
    localparam OP_OR   = 4'b0011;  // Bitwise OR
    localparam OP_XOR  = 4'b0100;  // Bitwise XOR
    localparam OP_SLL  = 4'b0101;  // Shift left logical
    localparam OP_SRL  = 4'b0110;  // Shift right logical
    localparam OP_SRA  = 4'b0111;  // Shift right arithmetic
    localparam OP_SLT  = 4'b1000;  // Set less than (signed)
    
    // Internal wires for each functional unit
    wire [31:0] arith_result, logic_result, shift_result;
    wire arith_carry, arith_overflow;
    
    // Arithmetic unit (ADD/SUB)
    // Subtraction needed for SUB (0001) and SLT (1000)
    // sub = alu_op[0] | alu_op[3]
    wire is_sub;
    or_gate sub_ctrl(is_sub, alu_op[0], alu_op[3]);
    
    alu_arithmetic_unit arith (
        .a(a),
        .b(b),
        .sub(is_sub),           // SUB logic
        .result(arith_result),
        .carry_out(arith_carry),
        .overflow(arith_overflow)
    );
    
    // Logic unit (AND/OR/XOR)
    alu_logic_unit logic_unit (
        .a(a),
        .b(b),
        .op(alu_op[2:0]),       // Pass 3 bits: [2] selects XOR, [0] selects AND/OR
        .result(logic_result)
    );
    
    // Barrel shifter (SLL/SRL/SRA)
    barrel_shifter_32bit shifter (
        .data_in(a),
        .shift_amount(shift_amount),
        .shift_type(alu_op[1:0]),
        .data_out(shift_result)
    );
    
    // Result multiplexer - select output based on operation
    always @(*) begin
        case (alu_op)
            OP_ADD, OP_SUB: 
                result = arith_result;
            
            OP_AND, OP_OR, OP_XOR: 
                result = logic_result;
            
            OP_SLL, OP_SRL, OP_SRA: 
                result = shift_result;
            
            OP_SLT: 
                // Set less than: result = (a < b) ? 1 : 0
                // Use sign of subtraction result XOR overflow
                result = {31'b0, arith_result[31] ^ arith_overflow};
            
            default: 
                result = 32'b0;
        endcase
    end
    
    // Status flags
    assign zero = (result == 32'b0);        // Zero flag: result is zero
    assign carry = arith_carry;              // Carry flag: from arithmetic unit
    assign overflow = arith_overflow;        // Overflow flag: from arithmetic unit
    
endmodule
