// RV32I decoder for the in-order Glacier core.
module glacier_decode (
    input  wire [31:0] instr_i,
    output reg         reg_write_o,
    output reg         mem_write_o,
    output reg         mem_read_o,
    output reg         alu_src_o,
    output reg         mem_to_reg_o,
    output reg         branch_o,
    output reg         alu_src_a_pc_o,
    output reg         alu_src_a_zero_o,
    output reg         link_o,
    output reg         jalr_o,
    output reg         ebreak_o,
    output reg         illegal_instr_o,
    output reg [3:0]   alu_op_o,
    output reg [31:0]  imm_o,
    output reg         uses_rs1_o,
    output reg         uses_rs2_o,
    output wire [4:0]  rs1_addr_o,
    output wire [4:0]  rs2_addr_o,
    output wire [4:0]  rd_addr_o,
    output reg [2:0]   funct3_o
);
    localparam [6:0] OP_R      = 7'b0110011;
    localparam [6:0] OP_I      = 7'b0010011;
    localparam [6:0] OP_LOAD   = 7'b0000011;
    localparam [6:0] OP_STORE  = 7'b0100011;
    localparam [6:0] OP_BRANCH = 7'b1100011;
    localparam [6:0] OP_JALR   = 7'b1100111;
    localparam [6:0] OP_JAL    = 7'b1101111;
    localparam [6:0] OP_LUI    = 7'b0110111;
    localparam [6:0] OP_AUIPC  = 7'b0010111;
    localparam [6:0] OP_MISC   = 7'b0001111;
    localparam [6:0] OP_SYSTEM = 7'b1110011;

    localparam [3:0] ALU_ADD  = 4'd0;
    localparam [3:0] ALU_SUB  = 4'd1;
    localparam [3:0] ALU_AND  = 4'd2;
    localparam [3:0] ALU_OR   = 4'd3;
    localparam [3:0] ALU_XOR  = 4'd4;
    localparam [3:0] ALU_SLL  = 4'd5;
    localparam [3:0] ALU_SRL  = 4'd6;
    localparam [3:0] ALU_SRA  = 4'd7;
    localparam [3:0] ALU_SLT  = 4'd8;
    localparam [3:0] ALU_SLTU = 4'd9;

    wire [6:0] opcode = instr_i[6:0];
    wire [2:0] funct3 = instr_i[14:12];
    wire [6:0] funct7 = instr_i[31:25];

    assign rs1_addr_o = instr_i[19:15];
    assign rs2_addr_o = instr_i[24:20];
    assign rd_addr_o  = instr_i[11:7];

    always @(*) begin
        reg_write_o       = 1'b0;
        mem_write_o       = 1'b0;
        mem_read_o        = 1'b0;
        alu_src_o         = 1'b0;
        mem_to_reg_o      = 1'b0;
        branch_o          = 1'b0;
        alu_src_a_pc_o    = 1'b0;
        alu_src_a_zero_o  = 1'b0;
        link_o            = 1'b0;
        jalr_o            = 1'b0;
        ebreak_o          = 1'b0;
        illegal_instr_o   = 1'b1;
        alu_op_o          = ALU_ADD;
        imm_o             = 32'b0;
        uses_rs1_o        = 1'b0;
        uses_rs2_o        = 1'b0;
        funct3_o          = funct3;

        case (opcode)
            OP_R: begin
                case (funct3)
                    3'b000: begin
                        if (funct7 == 7'b0000000) begin
                            illegal_instr_o = 1'b0; alu_op_o = ALU_ADD;
                        end else if (funct7 == 7'b0100000) begin
                            illegal_instr_o = 1'b0; alu_op_o = ALU_SUB;
                        end
                    end
                    3'b001: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_SLL; end
                    3'b010: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_SLT; end
                    3'b011: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_SLTU; end
                    3'b100: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_XOR; end
                    3'b101: begin
                        if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_SRL; end
                        else if (funct7 == 7'b0100000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_SRA; end
                    end
                    3'b110: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_OR; end
                    3'b111: if (funct7 == 7'b0000000) begin illegal_instr_o = 1'b0; alu_op_o = ALU_AND; end
                    default: begin end
                endcase
                if (!illegal_instr_o) begin
                    reg_write_o = 1'b1; uses_rs1_o = 1'b1; uses_rs2_o = 1'b1;
                end
            end

            OP_I: begin
                illegal_instr_o = 1'b0;
                uses_rs1_o = 1'b1;
                alu_src_o = 1'b1;
                imm_o = {{20{instr_i[31]}}, instr_i[31:20]};
                case (funct3)
                    3'b000: alu_op_o = ALU_ADD;
                    3'b010: alu_op_o = ALU_SLT;
                    3'b011: alu_op_o = ALU_SLTU;
                    3'b100: alu_op_o = ALU_XOR;
                    3'b110: alu_op_o = ALU_OR;
                    3'b111: alu_op_o = ALU_AND;
                    3'b001: begin
                        if (funct7 == 7'b0000000) alu_op_o = ALU_SLL;
                        else illegal_instr_o = 1'b1;
                    end
                    3'b101: begin
                        if (funct7 == 7'b0000000) alu_op_o = ALU_SRL;
                        else if (funct7 == 7'b0100000) alu_op_o = ALU_SRA;
                        else illegal_instr_o = 1'b1;
                    end
                    default: illegal_instr_o = 1'b1;
                endcase
                if (!illegal_instr_o) reg_write_o = 1'b1;
                else begin uses_rs1_o = 1'b0; alu_src_o = 1'b0; imm_o = 32'b0; end
            end

            OP_LOAD: begin
                if ((funct3 == 3'b000) || (funct3 == 3'b001) || (funct3 == 3'b010) ||
                    (funct3 == 3'b100) || (funct3 == 3'b101)) begin
                    illegal_instr_o = 1'b0; reg_write_o = 1'b1; mem_read_o = 1'b1;
                    mem_to_reg_o = 1'b1; alu_src_o = 1'b1; uses_rs1_o = 1'b1;
                    imm_o = {{20{instr_i[31]}}, instr_i[31:20]};
                end
            end

            OP_STORE: begin
                if ((funct3 == 3'b000) || (funct3 == 3'b001) || (funct3 == 3'b010)) begin
                    illegal_instr_o = 1'b0; mem_write_o = 1'b1; alu_src_o = 1'b1;
                    uses_rs1_o = 1'b1; uses_rs2_o = 1'b1;
                    imm_o = {{20{instr_i[31]}}, instr_i[31:25], instr_i[11:7]};
                end
            end

            OP_BRANCH: begin
                if ((funct3 == 3'b000) || (funct3 == 3'b001) || (funct3 == 3'b100) ||
                    (funct3 == 3'b101) || (funct3 == 3'b110) || (funct3 == 3'b111)) begin
                    illegal_instr_o = 1'b0; branch_o = 1'b1; uses_rs1_o = 1'b1; uses_rs2_o = 1'b1;
                    imm_o = {{19{instr_i[31]}}, instr_i[31], instr_i[7], instr_i[30:25], instr_i[11:8], 1'b0};
                    case (funct3)
                        3'b000, 3'b001: alu_op_o = ALU_SUB;
                        3'b100, 3'b101: alu_op_o = ALU_SLT;
                        default: alu_op_o = ALU_SLTU;
                    endcase
                end
            end

            OP_JAL: begin
                illegal_instr_o = 1'b0; reg_write_o = 1'b1; branch_o = 1'b1; link_o = 1'b1;
                imm_o = {{11{instr_i[31]}}, instr_i[31], instr_i[19:12], instr_i[20], instr_i[30:21], 1'b0};
            end

            OP_JALR: begin
                if (funct3 == 3'b000) begin
                    illegal_instr_o = 1'b0; reg_write_o = 1'b1; branch_o = 1'b1; link_o = 1'b1; jalr_o = 1'b1;
                    alu_src_o = 1'b1; uses_rs1_o = 1'b1;
                    imm_o = {{20{instr_i[31]}}, instr_i[31:20]};
                end
            end

            OP_LUI: begin
                illegal_instr_o = 1'b0; reg_write_o = 1'b1; alu_src_o = 1'b1; alu_src_a_zero_o = 1'b1;
                imm_o = {instr_i[31:12], 12'b0};
            end

            OP_AUIPC: begin
                illegal_instr_o = 1'b0; reg_write_o = 1'b1; alu_src_o = 1'b1; alu_src_a_pc_o = 1'b1;
                imm_o = {instr_i[31:12], 12'b0};
            end

            OP_MISC: begin
                // Base RV32I FENCE is a no-op in this single-master core.
                if (funct3 == 3'b000) illegal_instr_o = 1'b0;
            end

            OP_SYSTEM: begin
                if (instr_i == 32'h0010_0073) begin
                    illegal_instr_o = 1'b0; ebreak_o = 1'b1;
                end
            end

            default: begin end
        endcase
    end
endmodule
