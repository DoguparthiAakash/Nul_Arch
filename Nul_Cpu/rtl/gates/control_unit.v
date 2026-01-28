// Glacier/Nul CPU - Control Unit (Hardwired)
// Decodes Instructions -> Control Signals for Datapath Muxes

`ifndef CONTROL_UNIT_V
`define CONTROL_UNIT_V

module control_unit (
    input [6:0] opcode,
    input [2:0] funct3,
    input [6:0] funct7,
    
    // Datapath Controls
    output reg [1:0] pc_src_sel,
    output reg alu_src_a_sel,
    output reg alu_src_b_sel,
    output reg [1:0] rf_wdata_sel,
    output reg rf_write_enable,
    output reg [3:0] alu_op,
    output reg is_32bit_alu,
    
    // Memory Controls
    output reg mem_read,
    output reg mem_write
);

    // Opcodes (RISC-V Standard)
    localparam OP_R_TYPE    = 7'b0110011; // ADD, SUB, etc.
    localparam OP_R_TYPE_32 = 7'b0111011; // ADDW, SUBW, etc.
    localparam OP_I_TYPE    = 7'b0010011; // ADDI, etc.
    localparam OP_I_TYPE_32 = 7'b0011011; // ADDIW, etc.
    localparam OP_LOAD      = 7'b0000011; // LB, LH, LW, LD
    localparam OP_STORE     = 7'b0100011; // SB, SH, SW, SD
    localparam OP_BRANCH    = 7'b1100011; // BEQ, BNE...
    localparam OP_JAL       = 7'b1101111; // JAL
    localparam OP_JALR      = 7'b1100111; // JALR
    localparam OP_LUI       = 7'b0110111; // LUI
    localparam OP_AUIPC     = 7'b0010111; // AUIPC
    
    // ALU Ops (Matches ALU module)
    localparam ALU_ADD = 4'b0000;
    localparam ALU_SUB = 4'b0001;
    localparam ALU_AND = 4'b0010;
    localparam ALU_OR  = 4'b0011;
    localparam ALU_XOR = 4'b0100;
    localparam ALU_SLL = 4'b0101;
    localparam ALU_SRL = 4'b0110;
    localparam ALU_SRA = 4'b0111;
    localparam ALU_SLT = 4'b1000;

    always @(*) begin
        // Defaults (Safety)
        pc_src_sel = 2'b00;    // Next PC+4
        alu_src_a_sel = 1'b0;  // Rs1
        alu_src_b_sel = 1'b0;  // Rs2
        rf_wdata_sel = 2'b00;  // ALU Result
        rf_write_enable = 1'b0;
        alu_op = ALU_ADD;
        is_32bit_alu = 1'b0;
        mem_read = 1'b0;
        mem_write = 1'b0;
        
        case (opcode)
            OP_R_TYPE: begin
                rf_write_enable = 1'b1;
                // Decode specific ALU op from funct3/7
                case (funct3)
                    3'b000: alu_op = (funct7[5]) ? ALU_SUB : ALU_ADD; // ADD/SUB
                    3'b001: alu_op = ALU_SLL;
                    3'b010: alu_op = ALU_SLT;
                    3'b100: alu_op = ALU_XOR;
                    3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL;
                    3'b110: alu_op = ALU_OR;
                    3'b111: alu_op = ALU_AND;
                    default: alu_op = ALU_ADD;
                endcase
            end
            
            OP_R_TYPE_32: begin
                rf_write_enable = 1'b1;
                is_32bit_alu = 1'b1;
                case (funct3)
                    3'b000: alu_op = (funct7[5]) ? ALU_SUB : ALU_ADD;
                    3'b001: alu_op = ALU_SLL;
                    3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL;
                    default: alu_op = ALU_ADD;
                endcase
            end
            
            OP_I_TYPE: begin
                rf_write_enable = 1'b1;
                alu_src_b_sel = 1'b1; // Use Immediate
                case (funct3)
                    3'b000: alu_op = ALU_ADD; // ADDI
                    3'b100: alu_op = ALU_XOR; // XORI
                    3'b110: alu_op = ALU_OR;  // ORI
                    3'b111: alu_op = ALU_AND; // ANDI
                    3'b001: alu_op = ALU_SLL; // SLLI
                    3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL; // SRAI/SRLI
                    default: alu_op = ALU_ADD;
                endcase
            end
            
            OP_I_TYPE_32: begin // ADDIW, etc.
                rf_write_enable = 1'b1;
                alu_src_b_sel = 1'b1;
                is_32bit_alu = 1'b1;
                case (funct3)
                    3'b000: alu_op = ALU_ADD;
                    3'b001: alu_op = ALU_SLL;
                    3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL;
                    default: alu_op = ALU_ADD;
                endcase
            end
            
            OP_LOAD: begin
                rf_write_enable = 1'b1;
                alu_src_b_sel = 1'b1;  // Addr = Rs1 + Imm
                alu_op = ALU_ADD;
                mem_read = 1'b1;
                rf_wdata_sel = 2'b01;  // Write back from Memory
                // Note: Logic for LB/LH/LW sign extension happens in Load Store Unit (outside core scope for now, usually part of trimming memory data)
                // For now, assuming 64-bit native loads.
            end
            
            OP_STORE: begin
                alu_src_b_sel = 1'b1;  // Addr = Rs1 + Imm
                alu_op = ALU_ADD;
                mem_write = 1'b1;
            end
            
            OP_BRANCH: begin
                alu_src_b_sel = 1'b0; // Compare Rs1 vs Rs2
                // Branch Logic needs to check ALU flags (Zero)
                // For explicit DPCO, the decoder sets logic "mode".
                // In actual hardware, we'd have a separate branch comparator or reuse ALU.
                // Here we reuse ALU for SUB, check Zero.
                alu_op = ALU_SUB; 
                // Note: This block combinatorially decides pc_src_sel based on Zero flag.
                // However, zero flag is an output of Datapath.
                // To keep Control Unit pure, it shouldn't see 'zero'.
                // Ideally, there's a "Branch Unit" that takes Control Signals + Flags -> PC_Sel.
            end
            
            OP_JAL: begin
                rf_write_enable = 1'b1;
                rf_wdata_sel = 2'b10; // PC+4
                pc_src_sel = 2'b01;   // Branch Target (PC + Imm)
            end
            
            OP_JALR: begin
                rf_write_enable = 1'b1;
                rf_wdata_sel = 2'b10;  // PC+4
                alu_src_b_sel = 1'b1;  // Rs1 + Imm
                pc_src_sel = 2'b10;    // ALU Result
            end
            
            OP_LUI: begin
                rf_write_enable = 1'b1;
                alu_src_b_sel = 1'b1; // Imm
                // Need a way to pass 0 as A input? Or special ALU op?
                // Or LUI is just B-input passthrough?
                // Ideally Alu OP_ADD with A=0.
                // We'll trust imm_generator to formatted correctly? 
                // Usually LUI loads imm<<12.
                // Let's assume ALU_A_SEL can pick Zero? Or we just add to x0.
                // Since x0 is 0, if instruction uses x0 as rs1, it works.
                // LUI encoding has rd, imm. Doesn't have rs1 field.
                // Decoder should force Rs1 to 0 (x0).
            end

        endcase
    end

endmodule

`endif // CONTROL_UNIT_V
