// 64-bit ALU for Glacier/Nul CPU
// Supports 64-bit Native and 32-bit Compat operations

`ifndef ALU_64BIT_V
`define ALU_64BIT_V


module alu_arithmetic_unit_64 (
    input [63:0] a,
    input [63:0] b,
    input sub,
    output [63:0] result,
    output carry_out,
    output overflow
);
    // Simple behavioral wrapper for now to verify logic flow,
    // in real gate synthesis "adders.v" would have 64-bit ripple/lookahead
    wire [63:0] b_op = sub ? ~b : b;
    wire cin = sub;
    
    assign {carry_out, result} = a + b_op + cin;
    
    // Overflow: (a and b have same sign) AND (result has diff sign)
    // For SUB, b is already inverted, so standard adder overflow logic applies to a+b_op
    assign overflow = (a[63] == b_op[63]) && (result[63] != a[63]);
    
endmodule

module alu_logic_unit_64 (
    input [63:0] a,
    input [63:0] b,
    input [1:0] op,
    output [63:0] result
);
    assign result = (op == 2'b00) ? (a & b) :
                    (op == 2'b01) ? (a | b) :
                    (op == 2'b10) ? (a ^ b) : 64'b0;
endmodule

module alu_64bit (
    input [63:0] a,
    input [63:0] b,
    input [3:0] alu_op,         // Operation select
    input is_32bit,             // 32-bit Compatibility Mode (W-ext)
    output reg [63:0] result,
    output zero,
    output carry,
    output overflow
);
    // Operation encoding
    localparam OP_ADD  = 4'b0000;
    localparam OP_SUB  = 4'b0001;
    localparam OP_AND  = 4'b0010;
    localparam OP_OR   = 4'b0011;
    localparam OP_XOR  = 4'b0100;
    localparam OP_SLL  = 4'b0101;
    localparam OP_SRL  = 4'b0110;
    localparam OP_SRA  = 4'b0111;
    localparam OP_SLT  = 4'b1000;
    
    // Internal Modules
    wire [63:0] arith_res, logic_res, shift_res;
    wire arith_cout, arith_ovf;
    
    // 1. Arithmetic
    alu_arithmetic_unit_64 arith (
        .a(a), .b(b), .sub(alu_op[0]),
        .result(arith_res), .carry_out(arith_cout), .overflow(arith_ovf)
    );
    
    // 2. Logic
    alu_logic_unit_64 logic_inst (
        .a(a), .b(b), .op(alu_op[1:0]),
        .result(logic_res)
    );
    
    // 3. Shifter
    // Shift Op Mapping:
    // ALU_OP_SLL (0101) -> Shifter 00
    // ALU_OP_SRL (0110) -> Shifter 01
    // ALU_OP_SRA (0111) -> Shifter 10
    // Formula: shift_type = alu_op[1:0] - 1
    wire [1:0] shift_type_mapped;
    assign shift_type_mapped = alu_op[1:0] - 2'b01;

    // Shift amount comes from 'b' register (lower 6 bits)
    barrel_shifter_64bit shifter (
        .data_in(a),
        .shift_amount(b[5:0]),
        .shift_type(shift_type_mapped),
        .is_32bit(is_32bit),
        .data_out(shift_res)
    );
    
    // 4. Output Mux
    reg [63:0] raw_result;
    
    always @(*) begin
        case (alu_op)
            OP_ADD, OP_SUB: raw_result = arith_res;
            OP_AND, OP_OR, OP_XOR: raw_result = logic_res;
            OP_SLL, OP_SRL, OP_SRA: raw_result = shift_res;
            OP_SLT: raw_result = {63'b0, arith_res[63] ^ arith_ovf}; // Signed comparison
            default: raw_result = 64'b0;
        endcase
    end
    
    // 5. Compatibility Output Processing
    // If is_32bit, result must be sign-extended from bit 31
    // Exception: Logic operations usually are not sign extended in RISC-V, but
    // arithmetic ones (ADDW, SUBW, SLLW) are.
    // Nul Arch defines W-ops as sign-extending results.
    
    always @(*) begin
        if (is_32bit) begin
            // Sign extend lower 32 bits
            result = {{32{raw_result[31]}}, raw_result[31:0]};
        end else begin
            result = raw_result;
        end
    end
    
    // Flags
    assign zero = (result == 64'b0);
    assign carry = arith_cout;
    assign overflow = arith_ovf;
    
endmodule

`endif // ALU_64BIT_V
