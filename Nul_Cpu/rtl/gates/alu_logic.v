// ALU Logic Unit - AND/OR/XOR operations
// Implements bitwise logic operations using basic gates

`ifndef ALU_LOGIC_V
`define ALU_LOGIC_V


module alu_logic_unit (
    input [31:0] a,
    input [31:0] b,
    input [2:0] op,         // [2]=XOR, [0]=OR/AND selection. Matches alu_op[2:0]
    output [31:0] result
);
    wire [31:0] and_result, or_result, xor_result;
    
    // Perform all operations in parallel (combinational logic)
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : logic_ops
            and_gate and_op (and_result[i], a[i], b[i]);
            or_gate or_op (or_result[i], a[i], b[i]);
            xor_gate xor_op (xor_result[i], a[i], b[i]);
        end
    endgenerate
    
    // Select result based on operation
    // OP_AND (010): op[2]=0, op[0]=0 -> AND
    // OP_OR  (011): op[2]=0, op[0]=1 -> OR
    // OP_XOR (100): op[2]=1, op[0]=0 -> XOR
    
    wire [31:0] mux1_out;
    generate
        for (i = 0; i < 32; i = i + 1) begin : mux_stages
            // Stage 1: Select between AND and OR using op[0]
            mux2to1 m1 (mux1_out[i], and_result[i], or_result[i], op[0]);
            
            // Stage 2: Select between (AND/OR) and XOR using op[2]
            mux2to1 m2 (result[i], mux1_out[i], xor_result[i], op[2]);
        end
    endgenerate
    
endmodule

// 2-to-1 Multiplexer built from basic gates
// out = sel ? in1 : in0
module mux2to1 (
    output out,
    input in0,
    input in1,
    input sel
);
    wire not_sel, and0, and1;
    not_gate inv (not_sel, sel);
    and_gate a0 (and0, in0, not_sel);
    and_gate a1 (and1, in1, sel);
    or_gate o (out, and0, and1);
endmodule

`endif // ALU_LOGIC_V

