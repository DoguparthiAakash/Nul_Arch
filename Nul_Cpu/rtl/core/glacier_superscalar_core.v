/*
 * Module: glacier_superscalar_core
 * Description: Dual-Issue Superscalar RISC-V Core for Glacier Fusion
 *              2 instructions per cycle (2-wide fetch, decode, execute)
 */
module glacier_superscalar_core #(
    parameter CORE_ID = 0
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Instruction Memory Interface (64-bit wide for dual-fetch)
    output wire [31:0] imem_addr,
    input  wire [63:0] imem_data,  // Fetches 2 instructions at once
    
    // Data Memory Interface
    output wire [31:0] dmem_addr,
    output wire [31:0] dmem_wdata,
    input  wire [31:0] dmem_rdata,
    output wire        dmem_we,
    output wire        dmem_req
);

    // =========================================================================
    // DUAL-ISSUE PIPELINE REGISTERS
    // =========================================================================
    
    // IF Stage
    reg  [31:0] pc;
    wire [31:0] pc_next;
    wire        mispredict_flush;
    wire [31:0] correct_pc;
    
    // IF/ID: Dual instruction slots
    reg [31:0] if_id_pc_0, if_id_pc_1;
    reg [31:0] if_id_instr_0, if_id_instr_1;
    reg        if_id_valid_0, if_id_valid_1;
    
    // ID/EX: Dual issue slots  
    reg [31:0] id_ex_pc_0, id_ex_pc_1;
    reg [31:0] id_ex_rs1_0, id_ex_rs2_0, id_ex_imm_0;
    reg [31:0] id_ex_rs1_1, id_ex_rs2_1, id_ex_imm_1;
    reg [4:0]  id_ex_rd_0, id_ex_rd_1;
    reg [4:0]  id_ex_rs1_addr_0, id_ex_rs2_addr_0;
    reg [4:0]  id_ex_rs1_addr_1, id_ex_rs2_addr_1;
    reg [3:0]  id_ex_alu_op_0, id_ex_alu_op_1;
    reg [2:0]  id_ex_funct3_0, id_ex_funct3_1;
    reg        id_ex_reg_write_0, id_ex_reg_write_1;
    reg        id_ex_mem_write_0, id_ex_mem_read_0;
    reg        id_ex_alu_src_0, id_ex_alu_src_1;
    reg        id_ex_mem_to_reg_0;
    reg        id_ex_branch_0;
    reg        id_ex_valid_0, id_ex_valid_1;
    
    // EX/MEM and MEM/WB: Keep single-issue for memory simplicity
    reg [31:0] ex_mem_pc, ex_mem_alu_res_0, ex_mem_alu_res_1;
    reg [31:0] ex_mem_dmem_data;
    reg [4:0]  ex_mem_rd_0, ex_mem_rd_1;
    reg        ex_mem_reg_write_0, ex_mem_reg_write_1;
    reg        ex_mem_mem_write, ex_mem_mem_read, ex_mem_mem_to_reg;
    reg        ex_mem_branch, ex_mem_zero;
    reg [31:0] ex_mem_branch_target;
    reg [2:0]  ex_mem_funct3;
    reg        ex_mem_valid_0, ex_mem_valid_1;
    
    reg [31:0] mem_wb_alu_res_0, mem_wb_alu_res_1, mem_wb_mem_data;
    reg [4:0]  mem_wb_rd_0, mem_wb_rd_1;
    reg        mem_wb_reg_write_0, mem_wb_reg_write_1, mem_wb_mem_to_reg;
    
    // =========================================================================
    // STAGE 1: INSTRUCTION FETCH (Dual-Fetch)
    // =========================================================================
    
    assign imem_addr = pc;
    
    // Fetch 2 instructions: [31:0] = instr_0, [63:32] = instr_1
    wire [31:0] fetched_instr_0 = imem_data[31:0];
    wire [31:0] fetched_instr_1 = imem_data[63:32];
    
    // Simple stall logic for dual-issue (robust against X)
    wire is_stalling = (ex_mem_mem_read === 1'b1) || (ex_mem_mem_write === 1'b1);
    
    // PC increment by 8 for dual-fetch
    assign pc_next = mispredict_flush ? correct_pc :
                     is_stalling ? pc :
                     (pc + 8);
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) pc <= 32'h0;
        else begin
            pc <= pc_next;
            if (CORE_ID == 0)
                $display("[SS] Cycle | PC: %h | NextPC: %h | Stall: %b | Flush: %b", 
                         pc, pc_next, is_stalling, mispredict_flush);
        end
    end
    
    // IF/ID Pipeline Register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            if_id_pc_0 <= 0; if_id_pc_1 <= 0;
            if_id_instr_0 <= 0; if_id_instr_1 <= 0;
            if_id_valid_0 <= 0; if_id_valid_1 <= 0;
        end else if (!is_stalling) begin
            if_id_pc_0 <= pc;
            if_id_pc_1 <= pc + 4;
            if_id_instr_0 <= fetched_instr_0;
            if_id_instr_1 <= fetched_instr_1;
            if_id_valid_0 <= 1'b1;
            if_id_valid_1 <= 1'b1;
        end
    end
    
    // =========================================================================
    // STAGE 2: INSTRUCTION DECODE (Dual Decoders)
    // =========================================================================
    
    // Decoder 0 outputs
    wire       dec0_reg_write, dec0_mem_write, dec0_mem_read;
    wire       dec0_alu_src, dec0_mem_to_reg, dec0_branch;
    wire [3:0] dec0_alu_op;
    wire [31:0] dec0_imm;
    wire [2:0] dec0_funct3;
    wire [4:0] dec0_rs1_addr, dec0_rs2_addr, dec0_rd_addr;
    
    glacier_decode decoder_0 (
        .instr_i(if_id_instr_0),
        .reg_write_o(dec0_reg_write),
        .mem_write_o(dec0_mem_write),
        .mem_read_o(dec0_mem_read),
        .alu_src_o(dec0_alu_src),
        .mem_to_reg_o(dec0_mem_to_reg),
        .branch_o(dec0_branch),
        .alu_op_o(dec0_alu_op),
        .imm_o(dec0_imm),
        .rs1_addr_o(dec0_rs1_addr),
        .rs2_addr_o(dec0_rs2_addr),
        .rd_addr_o(dec0_rd_addr),
        .funct3_o(dec0_funct3)
    );
    
    // Decoder 1 outputs
    wire       dec1_reg_write, dec1_mem_write, dec1_mem_read;
    wire       dec1_alu_src, dec1_mem_to_reg, dec1_branch;
    wire [3:0] dec1_alu_op;
    wire [31:0] dec1_imm;
    wire [2:0] dec1_funct3;
    wire [4:0] dec1_rs1_addr, dec1_rs2_addr, dec1_rd_addr;
    
    glacier_decode decoder_1 (
        .instr_i(if_id_instr_1),
        .reg_write_o(dec1_reg_write),
        .mem_write_o(dec1_mem_write),
        .mem_read_o(dec1_mem_read),
        .alu_src_o(dec1_alu_src),
        .mem_to_reg_o(dec1_mem_to_reg),
        .branch_o(dec1_branch),
        .alu_op_o(dec1_alu_op),
        .imm_o(dec1_imm),
        .rs1_addr_o(dec1_rs1_addr),
        .rs2_addr_o(dec1_rs2_addr),
        .rd_addr_o(dec1_rd_addr),
        .funct3_o(dec1_funct3)
    );
    
    // -------------------------------------------------------------------------
    // Dependency Check: Can we issue both instructions?
    // -------------------------------------------------------------------------
    // Stall slot 1 if it depends on slot 0's result (RAW hazard)
    wire slot1_depends_on_slot0 = 
        (dec0_reg_write && dec0_rd_addr != 0) && 
        ((dec1_rs1_addr == dec0_rd_addr) || (dec1_rs2_addr == dec0_rd_addr));
    
    // Only one memory operation per cycle
    wire slot1_mem_conflict = (dec0_mem_write || dec0_mem_read) && 
                               (dec1_mem_write || dec1_mem_read);
    
    // Only one branch per cycle
    wire slot1_branch_conflict = dec0_branch && dec1_branch;
    
    wire issue_slot_1 = if_id_valid_1 && !slot1_depends_on_slot0 && 
                        !slot1_mem_conflict && !slot1_branch_conflict;
    
    // -------------------------------------------------------------------------
    // Register File (32 registers, 4 read ports, 2 write ports)
    // -------------------------------------------------------------------------
    reg [31:0] reg_file [0:31];
    initial begin
        for (integer k=0; k<32; k=k+1) reg_file[k] = 32'h0;
    end
    
    // Writeback signals (from WB stage)
    wire [4:0]  wb_rd_addr_0, wb_rd_addr_1;
    wire [31:0] wb_write_data_0, wb_write_data_1;
    wire        wb_reg_write_0, wb_reg_write_1;
    
    // Read ports with forwarding
    wire [31:0] rs1_data_0 = (dec0_rs1_addr == 0) ? 32'h0 :
                             (wb_reg_write_0 && wb_rd_addr_0 == dec0_rs1_addr) ? wb_write_data_0 :
                             (wb_reg_write_1 && wb_rd_addr_1 == dec0_rs1_addr) ? wb_write_data_1 :
                             reg_file[dec0_rs1_addr];
    wire [31:0] rs2_data_0 = (dec0_rs2_addr == 0) ? 32'h0 :
                             (wb_reg_write_0 && wb_rd_addr_0 == dec0_rs2_addr) ? wb_write_data_0 :
                             (wb_reg_write_1 && wb_rd_addr_1 == dec0_rs2_addr) ? wb_write_data_1 :
                             reg_file[dec0_rs2_addr];
    wire [31:0] rs1_data_1 = (dec1_rs1_addr == 0) ? 32'h0 :
                             (wb_reg_write_0 && wb_rd_addr_0 == dec1_rs1_addr) ? wb_write_data_0 :
                             (wb_reg_write_1 && wb_rd_addr_1 == dec1_rs1_addr) ? wb_write_data_1 :
                             reg_file[dec1_rs1_addr];
    wire [31:0] rs2_data_1 = (dec1_rs2_addr == 0) ? 32'h0 :
                             (wb_reg_write_0 && wb_rd_addr_0 == dec1_rs2_addr) ? wb_write_data_0 :
                             (wb_reg_write_1 && wb_rd_addr_1 == dec1_rs2_addr) ? wb_write_data_1 :
                             reg_file[dec1_rs2_addr];
    
    // Write ports
    always @(posedge clk) begin
        if (wb_reg_write_0 && wb_rd_addr_0 != 0)
            reg_file[wb_rd_addr_0] <= wb_write_data_0;
        if (wb_reg_write_1 && wb_rd_addr_1 != 0)
            reg_file[wb_rd_addr_1] <= wb_write_data_1;
    end
    
    // ID/EX Pipeline Register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            id_ex_valid_0 <= 0; id_ex_valid_1 <= 0;
            id_ex_rd_0 <= 0; id_ex_rd_1 <= 0;
            id_ex_reg_write_0 <= 0; id_ex_reg_write_1 <= 0;
        end else if (!is_stalling) begin
            // Slot 0: Always issue if valid
            id_ex_valid_0 <= if_id_valid_0;
            id_ex_pc_0 <= if_id_pc_0;
            id_ex_rs1_0 <= rs1_data_0;
            id_ex_rs2_0 <= rs2_data_0;
            id_ex_imm_0 <= dec0_imm;
            id_ex_rd_0 <= dec0_rd_addr;
            id_ex_rs1_addr_0 <= dec0_rs1_addr;
            id_ex_rs2_addr_0 <= dec0_rs2_addr;
            id_ex_alu_op_0 <= dec0_alu_op;
            id_ex_funct3_0 <= dec0_funct3;
            id_ex_reg_write_0 <= dec0_reg_write;
            id_ex_mem_write_0 <= dec0_mem_write;
            id_ex_mem_read_0 <= dec0_mem_read;
            id_ex_alu_src_0 <= dec0_alu_src;
            id_ex_mem_to_reg_0 <= dec0_mem_to_reg;
            id_ex_branch_0 <= dec0_branch;
            
            // Slot 1: Issue only if no hazards
            id_ex_valid_1 <= issue_slot_1;
            id_ex_pc_1 <= if_id_pc_1;
            id_ex_rs1_1 <= rs1_data_1;
            id_ex_rs2_1 <= rs2_data_1;
            id_ex_imm_1 <= dec1_imm;
            id_ex_rd_1 <= dec1_rd_addr;
            id_ex_rs1_addr_1 <= dec1_rs1_addr;
            id_ex_rs2_addr_1 <= dec1_rs2_addr;
            id_ex_alu_op_1 <= dec1_alu_op;
            id_ex_funct3_1 <= dec1_funct3;
            id_ex_reg_write_1 <= issue_slot_1 ? dec1_reg_write : 1'b0;
            id_ex_alu_src_1 <= dec1_alu_src;
        end
    end
    
    // =========================================================================
    // STAGE 3: EXECUTE (Dual ALUs)
    // =========================================================================
    
    // ALU 0
    wire [31:0] alu_in_a_0 = id_ex_rs1_0;
    wire [31:0] alu_in_b_0 = id_ex_alu_src_0 ? id_ex_imm_0 : id_ex_rs2_0;
    wire [63:0] alu_res_64_0;
    wire [31:0] alu_res_0 = alu_res_64_0[31:0];
    wire        alu_zero_0 = (alu_res_0 == 0);
    
    glacier_alu alu_0 (
        .clk(clk), .rst_n(rst_n), .mode_i(1'b1),
        .op_i(id_ex_alu_op_0),
        .op_a_i({{32{alu_in_a_0[31]}}, alu_in_a_0}),
        .op_b_i({{32{alu_in_b_0[31]}}, alu_in_b_0}),
        .res_o(alu_res_64_0), .done_o()
    );
    
    // ALU 1
    wire [31:0] alu_in_a_1 = id_ex_rs1_1;
    wire [31:0] alu_in_b_1 = id_ex_alu_src_1 ? id_ex_imm_1 : id_ex_rs2_1;
    wire [63:0] alu_res_64_1;
    wire [31:0] alu_res_1 = alu_res_64_1[31:0];
    
    glacier_alu alu_1 (
        .clk(clk), .rst_n(rst_n), .mode_i(1'b1),
        .op_i(id_ex_alu_op_1),
        .op_a_i({{32{alu_in_a_1[31]}}, alu_in_a_1}),
        .op_b_i({{32{alu_in_b_1[31]}}, alu_in_b_1}),
        .res_o(alu_res_64_1), .done_o()
    );
    
    // Branch Target
    wire [31:0] branch_target = id_ex_pc_0 + id_ex_imm_0;
    
    // EX/MEM Pipeline Register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            ex_mem_valid_0 <= 0; ex_mem_valid_1 <= 0;
            ex_mem_reg_write_0 <= 0; ex_mem_reg_write_1 <= 0;
        end else if (!is_stalling) begin
            ex_mem_valid_0 <= id_ex_valid_0;
            ex_mem_valid_1 <= id_ex_valid_1;
            ex_mem_pc <= id_ex_pc_0;
            ex_mem_alu_res_0 <= alu_res_0;
            ex_mem_alu_res_1 <= alu_res_1;
            ex_mem_dmem_data <= id_ex_rs2_0;
            ex_mem_rd_0 <= id_ex_rd_0;
            ex_mem_rd_1 <= id_ex_rd_1;
            ex_mem_funct3 <= id_ex_funct3_0;
            ex_mem_reg_write_0 <= id_ex_reg_write_0;
            ex_mem_reg_write_1 <= id_ex_reg_write_1;
            ex_mem_mem_write <= id_ex_mem_write_0;
            ex_mem_mem_read <= id_ex_mem_read_0;
            ex_mem_mem_to_reg <= id_ex_mem_to_reg_0;
            ex_mem_branch <= id_ex_branch_0;
            ex_mem_zero <= alu_zero_0;
            ex_mem_branch_target <= branch_target;
        end
    end
    
    // =========================================================================
    // STAGE 4: MEMORY ACCESS
    // =========================================================================
    
    assign dmem_addr  = ex_mem_alu_res_0;
    assign dmem_wdata = ex_mem_dmem_data;
    assign dmem_we    = ex_mem_mem_write;
    assign dmem_req   = ex_mem_mem_write || ex_mem_mem_read;
    
    // Branch Resolution
    wire [2:0] br_f3 = (ex_mem_funct3 === 3'bXXX) ? 3'b000 : ex_mem_funct3;
    wire br_zero = (ex_mem_zero === 1'bX) ? 1'b0 : ex_mem_zero;
    wire pc_branch_qual = (br_f3 == 3'b000) ? br_zero :
                          (br_f3 == 3'b001) ? !br_zero :
                          1'b0;
    wire pc_branch = (ex_mem_branch === 1'b1) && pc_branch_qual;
    
    // Misprediction (simplified for dual-issue)
    assign mispredict_flush = ex_mem_branch && pc_branch;
    assign correct_pc = ex_mem_branch_target;
    
    // MEM/WB Pipeline Register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mem_wb_reg_write_0 <= 0; mem_wb_reg_write_1 <= 0;
        end else begin
            mem_wb_alu_res_0 <= ex_mem_alu_res_0;
            mem_wb_alu_res_1 <= ex_mem_alu_res_1;
            mem_wb_mem_data <= dmem_rdata;
            mem_wb_rd_0 <= ex_mem_rd_0;
            mem_wb_rd_1 <= ex_mem_rd_1;
            mem_wb_reg_write_0 <= ex_mem_valid_0 && ex_mem_reg_write_0;
            mem_wb_reg_write_1 <= ex_mem_valid_1 && ex_mem_reg_write_1;
            mem_wb_mem_to_reg <= ex_mem_mem_to_reg;
        end
    end
    
    // =========================================================================
    // STAGE 5: WRITEBACK (Dual Writeback)
    // =========================================================================
    
    assign wb_reg_write_0 = mem_wb_reg_write_0;
    assign wb_rd_addr_0   = mem_wb_rd_0;
    assign wb_write_data_0 = mem_wb_mem_to_reg ? mem_wb_mem_data : mem_wb_alu_res_0;
    
    assign wb_reg_write_1 = mem_wb_reg_write_1;
    assign wb_rd_addr_1   = mem_wb_rd_1;
    assign wb_write_data_1 = mem_wb_alu_res_1;
    
    // Debug: IPC counter
    reg [31:0] cycle_count, instr_count;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cycle_count <= 0;
            instr_count <= 0;
        end else begin
            cycle_count <= cycle_count + 1;
            if (ex_mem_valid_0) instr_count <= instr_count + 1;
            if (ex_mem_valid_1) instr_count <= instr_count + 1;
        end
    end
    
    // Display IPC periodically
    always @(posedge clk) begin
        if (rst_n && (cycle_count % 100 == 0) && cycle_count > 0)
            $display("[SUPERSCALAR] Cycle %0d | Instructions: %0d | IPC: %0.2f", 
                     cycle_count, instr_count, $itor(instr_count) / $itor(cycle_count));
    end

endmodule
