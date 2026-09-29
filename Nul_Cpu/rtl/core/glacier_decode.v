/*
 * Module: glacier_decode
 * Description: Instruction Decoder for Glacier XT Core (RV32I Subset)
 */
module glacier_decode (
    input  wire [31:0] instr_i,
    
    // Control Signals
    output reg         reg_write_o,
    output reg         mem_write_o,
    output reg         mem_read_o,
    output reg         alu_src_o,    // 0: Rs2, 1: Imm
    output reg         mem_to_reg_o, // 0: ALU, 1: Mem
    output reg         branch_o,
    
    // ALU Control
    output reg [3:0]   alu_op_o,     // Maps to glacier_alu op codes
    
    // Immediate Generation
    output reg [31:0]  imm_o,

    // Operand use metadata for hazard detection.
    output reg         uses_rs1_o,
    output reg         uses_rs2_o,
    
    // Register Addresses
    output wire [4:0]  rs1_addr_o,
    output wire [4:0]  rs2_addr_o,
    output wire [4:0]  rd_addr_o,
    
    output reg [2:0]   funct3_o
);

    // RISC-V Opcodes
    localparam OP_R_TYPE = 7'b0110011;
    localparam OP_I_TYPE = 7'b0010011;
    localparam OP_LOAD   = 7'b0000011;
    localparam OP_STORE  = 7'b0100011;
    localparam OP_BRANCH = 7'b1100011;

    // ALU Operations (matching glacier_alu.v where possible)
    localparam ALU_ADD = 4'b0000;
    localparam ALU_SUB = 4'b0001;
    localparam ALU_AND = 4'b0010;
    localparam ALU_OR  = 4'b0011;
    assign rs1_addr_o = instr_i[19:15];
    assign rs2_addr_o = instr_i[24:20];
    assign rd_addr_o  = instr_i[11:7];
    
    wire [6:0] opcode = instr_i[6:0];
    wire [2:0] funct3 = instr_i[14:12];
    wire [6:0] funct7 = instr_i[31:25];

    always @(*) begin
        // Defaults
        reg_write_o  = 0;
        mem_write_o  = 0;
        mem_read_o   = 0;
        alu_src_o    = 0;
        mem_to_reg_o = 0;
        branch_o     = 0;
        alu_op_o     = ALU_ADD;
        imm_o        = 32'd0;
        funct3_o     = funct3;
        uses_rs1_o   = 0;
        uses_rs2_o   = 0;

        case (opcode)
            OP_R_TYPE: begin
                reg_write_o = 1;
                uses_rs1_o = 1;
                uses_rs2_o = 1;
                case (funct3)
                    3'b000: begin
                        if (funct7 == 7'b0100000)
                            alu_op_o = ALU_SUB;
                        else if (funct7 == 7'b0000000)
                            alu_op_o = ALU_ADD;
                    end
                    3'b111: alu_op_o = ALU_AND;
                    3'b110: alu_op_o = ALU_OR;
                    default: begin end
                endcase
            end

            OP_I_TYPE: begin
                reg_write_o = 1;
                alu_src_o   = 1;
                uses_rs1_o  = 1;
                imm_o       = {{20{instr_i[31]}}, instr_i[31:20]}; // Sign Extend
                case (funct3)
                   3'b000: alu_op_o = ALU_ADD; // ADDI
                   3'b111: alu_op_o = ALU_AND; // ANDI
                   3'b110: alu_op_o = ALU_OR;  // ORI
                   default: begin end
                endcase
            end

            OP_LOAD: begin // LW
                reg_write_o  = 1;
                mem_read_o   = 1;
                mem_to_reg_o = 1;
                alu_src_o    = 1;
                uses_rs1_o   = 1;
                alu_op_o     = ALU_ADD; // Addr calc
                imm_o        = {{20{instr_i[31]}}, instr_i[31:20]};
            end

            OP_STORE: begin // SW
                mem_write_o = 1;
                alu_src_o   = 1;
                uses_rs1_o  = 1;
                uses_rs2_o  = 1;
                alu_op_o    = ALU_ADD; // Addr calc
                imm_o       = {{20{instr_i[31]}}, instr_i[31:25], instr_i[11:7]};
            end

            OP_BRANCH: begin // BEQ
                branch_o = 1;
                uses_rs1_o = 1;
                uses_rs2_o = 1;
                alu_op_o = ALU_SUB; // Compare
                imm_o    = {{20{instr_i[31]}}, instr_i[7], instr_i[30:25], instr_i[11:8], 1'b0};
            end

            default: begin end
        endcase
    end

endmodule
