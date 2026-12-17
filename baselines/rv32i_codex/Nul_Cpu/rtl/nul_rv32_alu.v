// Small combinational ALU for the in-order RV32I core.
module nul_rv32_alu (
    input  wire [3:0]  op_i,
    input  wire [31:0] a_i,
    input  wire [31:0] b_i,
    output reg  [31:0] result_o
);
    localparam [3:0] OP_ADD  = 4'd0;
    localparam [3:0] OP_SUB  = 4'd1;
    localparam [3:0] OP_AND  = 4'd2;
    localparam [3:0] OP_OR   = 4'd3;
    localparam [3:0] OP_XOR  = 4'd4;
    localparam [3:0] OP_SLL  = 4'd5;
    localparam [3:0] OP_SRL  = 4'd6;
    localparam [3:0] OP_SRA  = 4'd7;
    localparam [3:0] OP_SLT  = 4'd8;
    localparam [3:0] OP_SLTU = 4'd9;

    always @(*) begin
        result_o = 32'b0;
        case (op_i)
            OP_ADD:  result_o = a_i + b_i;
            OP_SUB:  result_o = a_i - b_i;
            OP_AND:  result_o = a_i & b_i;
            OP_OR:   result_o = a_i | b_i;
            OP_XOR:  result_o = a_i ^ b_i;
            OP_SLL:  result_o = a_i << b_i[4:0];
            OP_SRL:  result_o = a_i >> b_i[4:0];
            OP_SRA:  result_o = $signed(a_i) >>> b_i[4:0];
            OP_SLT:  result_o = {31'b0, ($signed(a_i) < $signed(b_i))};
            OP_SLTU: result_o = {31'b0, (a_i < b_i)};
            default: result_o = 32'b0;
        endcase
    end
endmodule
