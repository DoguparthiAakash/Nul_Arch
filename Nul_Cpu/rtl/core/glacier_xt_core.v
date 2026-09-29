/*
 * Module: glacier_xt_core
 * Description: 5-Stage Pipelined RISC-V Core for Glacier Fusion
 */
module glacier_xt_core (
    input  wire        clk,
    input  wire        rst_n,
    
    // Instruction Memory Interface
    output wire [31:0] imem_addr,
    output wire        imem_req,
    input  wire        imem_ready,
    input  wire [31:0] imem_data,
    
    // Data Memory Interface...
    output wire [31:0] dmem_addr,
    output wire [31:0] dmem_wdata,
    input  wire [31:0] dmem_rdata,
    output wire        dmem_we,
    output wire        dmem_req,
    input  wire        dmem_ready,
    output wire [3:0]  dmem_be,

    output reg         halted_o,
    output wire        illegal_instr_o,

    output wire        commit_valid_o,
    output wire [31:0] commit_pc_o,
    output wire [31:0] commit_instr_o,
    output wire        commit_reg_write_o,
    output wire [4:0]  commit_rd_o,
    output wire [31:0] commit_rd_val_o,
    output wire        commit_mem_valid_o,
    output wire        commit_mem_write_o,
    output wire [3:0]  commit_mem_be_o,
    output wire [31:0] commit_mem_addr_o,
    output wire [31:0] commit_mem_data_o,

    output reg [31:0]  load_use_stall_count_o
);

    // --- Branch Prediction Signals ---
    wire        predict_taken;
    wire [31:0] predict_target;
    wire        mispredict_flush;
    wire [31:0] correct_pc;

    // --- Pipeline Registers ---
    reg [31:0] if_id_pc, if_id_instr;
    reg        if_id_valid, id_ex_valid;
    reg        if_id_predicted_taken;
    reg [31:0] if_id_predicted_target;

    reg [31:0] id_ex_pc, id_ex_rs1, id_ex_rs2, id_ex_imm;
    reg [31:0] id_ex_instr;
    reg [4:0]  id_ex_rd, id_ex_rs1_addr, id_ex_rs2_addr;
    reg [3:0]  id_ex_alu_op;
    reg [2:0]  id_ex_funct3;
    reg        id_ex_reg_write, id_ex_mem_write, id_ex_mem_read, id_ex_illegal;
    reg        id_ex_alu_src, id_ex_mem_to_reg, id_ex_branch;
    reg        id_ex_alu_src_a_pc, id_ex_alu_src_a_zero, id_ex_link, id_ex_jalr;
    reg        ebreak_seen;
    reg        id_ex_predicted_taken;
    reg [31:0] id_ex_predicted_target;

    reg [31:0] ex_mem_pc, ex_mem_alu_res, ex_mem_dmem_data;
    reg [31:0] ex_mem_instr;
    reg [4:0]  ex_mem_rd;
    reg [2:0]  ex_mem_funct3;
    reg        ex_mem_reg_write, ex_mem_mem_write, ex_mem_mem_read, ex_mem_mem_to_reg;
    reg        ex_mem_mem_done;
    reg        ex_mem_valid;
    reg        ex_mem_branch, ex_mem_zero;
    reg        ex_mem_uncond, ex_mem_link;
    reg [31:0] ex_mem_branch_target;
    reg        ex_mem_predicted_taken;
    reg [31:0] ex_mem_predicted_target;

    reg [31:0] mem_wb_alu_res, mem_wb_mem_data;
    reg [31:0] mem_wb_pc_plus4;
    reg [31:0] mem_wb_pc, mem_wb_instr;
    reg [31:0] mem_wb_mem_addr, mem_wb_trace_mem_data;
    reg [4:0]  mem_wb_rd;
    reg        mem_wb_reg_write, mem_wb_mem_to_reg, mem_wb_link;
    reg        mem_wb_valid, mem_wb_mem_valid, mem_wb_mem_write;
    reg [3:0]  mem_wb_mem_be;

    // ========================================================================
    // PIPELINE STAGES
    // ========================================================================
    
    // --- 1. IF: Instruction Fetch ---
    reg  [31:0] pc;
    wire [31:0] pc_next;
    wire        pc_branch; // From MEM stage (actual resolution)
    wire [31:0] branch_target;
    wire        load_use_stall;

    assign imem_addr = pc;
    assign imem_req = rst_n && !halted_o && !(if_id_valid && ebreak) &&
                      !load_use_stall && !(dmem_req && !dmem_ready);
    // pc_next priority (Defensive for simulation)
    assign pc_next = (mispredict_flush === 1'b1) ? correct_pc :
                     ((predict_taken === 1'b1)   ? predict_target :
                     (pc + 4));

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) pc <= 32'h0;
        else if (!halted_o && !is_stalling && !load_use_stall) begin
            pc <= pc_next;
        end
    end

    glacier_branch_pred bpred (
        .clk(clk),
        .rst_n(rst_n),
        .fetch_pc_i(pc),
        .predict_taken_o(predict_taken),
        .predict_target_o(predict_target),
        .update_en_i(ex_mem_branch && !is_stalling),
        .update_pc_i(ex_mem_pc),
        .actual_taken_i(pc_branch),
        .actual_target_i(ex_mem_branch_target)
    );

    // Freeze the in-order pipeline until both the current memory response and
    // the next instruction fetch are accepted. The MEM request remains stable
    // because EX/MEM is held throughout this stall.
    wire is_stalling = (imem_req && !imem_ready) || (dmem_req && !dmem_ready);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            load_use_stall_count_o <= 0;
        else if (load_use_stall)
            load_use_stall_count_o <= load_use_stall_count_o + 1'b1;
    end

    // IF/ID Pipeline Register Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            if_id_pc               <= 0;
            if_id_instr            <= 32'h0000_0013;
            if_id_valid            <= 1'b0;
            if_id_predicted_taken  <= 0;
            if_id_predicted_target <= 0;
        end else if (!halted_o && !is_stalling && !load_use_stall && imem_req && imem_ready) begin
            if_id_pc               <= pc;
            if_id_instr            <= imem_data;
            if_id_valid            <= 1'b1;
            if_id_predicted_taken  <= predict_taken;
            if_id_predicted_target <= predict_target;
        end
    end

    // --- 2. ID: Instruction Decode ---
    wire       reg_write;
    wire       mem_write, mem_read;
    wire       alu_src;
    wire       mem_to_reg;
    wire       branch;
    wire       alu_src_a_pc, alu_src_a_zero, link, jalr, ebreak, decoded_illegal;
    wire [3:0] alu_op;
    wire [31:0] imm;
    wire [2:0] funct3;
    wire [4:0] rs1_addr, rs2_addr, rd_addr;
    wire uses_rs1, uses_rs2;
    wire [31:0] rs1_data, rs2_data;

    glacier_decode decoder (
        .instr_i(if_id_instr),
        .reg_write_o(reg_write),
        .mem_write_o(mem_write),
        .mem_read_o(mem_read),
        .alu_src_o(alu_src),
        .mem_to_reg_o(mem_to_reg),
        .branch_o(branch),
        .alu_src_a_pc_o(alu_src_a_pc),
        .alu_src_a_zero_o(alu_src_a_zero),
        .link_o(link),
        .jalr_o(jalr),
        .ebreak_o(ebreak),
        .illegal_instr_o(decoded_illegal),
        .alu_op_o(alu_op),
        .imm_o(imm),
        .uses_rs1_o(uses_rs1),
        .uses_rs2_o(uses_rs2),
        .rs1_addr_o(rs1_addr),
        .rs2_addr_o(rs2_addr),
        .rd_addr_o(rd_addr),
        .funct3_o(funct3)
    );

    assign illegal_instr_o = id_ex_valid && id_ex_illegal && !is_stalling && !mispredict_flush;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) halted_o <= 1'b0;
        else if (ex_mem_valid && (ex_mem_instr == 32'h0010_0073) && !is_stalling)
            halted_o <= 1'b1;
    end

    assign load_use_stall = id_ex_mem_read && id_ex_reg_write && (id_ex_rd != 0) &&
        ((uses_rs1 && (rs1_addr == id_ex_rd)) ||
         (uses_rs2 && (rs2_addr == id_ex_rd)));

    // Register File...
    reg [31:0] reg_file [0:31];
    initial begin
        for (integer k=0; k<32; k=k+1) reg_file[k] = 32'h0;
    end
    
    // Writeback signal (from WB stage)
    wire [4:0]  wb_rd_addr;
    wire [31:0] wb_write_data;
    wire        wb_reg_write;

    // Register File with Internal Forwarding (Transparent RF)
    assign rs1_data = (rs1_addr == 5'd0) ? 32'h0 : 
                      ((wb_reg_write && (wb_rd_addr == rs1_addr)) ? wb_write_data : reg_file[rs1_addr]);
    assign rs2_data = (rs2_addr == 5'd0) ? 32'h0 : 
                      ((wb_reg_write && (wb_rd_addr == rs2_addr)) ? wb_write_data : reg_file[rs2_addr]);

    always @(posedge clk) begin
        if (wb_reg_write && (wb_rd_addr != 5'd0)) begin
            reg_file[wb_rd_addr] <= wb_write_data;
        end
    end

    // ID/EX Pipeline Register Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            id_ex_pc               <= 0; id_ex_rd <= 0;
            id_ex_valid            <= 1'b0;
            id_ex_instr            <= 32'h0000_0013;
            id_ex_reg_write        <= 0; id_ex_mem_write <= 0; id_ex_branch <= 0;
            id_ex_illegal          <= 1'b0;
            id_ex_alu_src_a_pc     <= 0; id_ex_alu_src_a_zero <= 0;
            id_ex_link             <= 0; id_ex_jalr <= 0;
            ebreak_seen            <= 1'b0;
            id_ex_predicted_taken  <= 0;
            id_ex_predicted_target <= 0;
            id_ex_rs1 <= 0; id_ex_rs2 <= 0; id_ex_imm <= 0;
            id_ex_alu_op <= 0; id_ex_mem_read <= 0; id_ex_alu_src <= 0; id_ex_mem_to_reg <= 0;
            id_ex_funct3 <= 0;
            id_ex_rs1_addr <= 0; id_ex_rs2_addr <= 0;
        end else if (is_stalling) begin
            // Hold control/PC, but refresh operands after WB commits while the
            // instruction is waiting in EX. Preserve the WB bypass on that edge.
            if (id_ex_rs1_addr == 5'd0)
                id_ex_rs1 <= 32'b0;
            else if (wb_reg_write && (wb_rd_addr == id_ex_rs1_addr))
                id_ex_rs1 <= wb_write_data;
            else
                id_ex_rs1 <= reg_file[id_ex_rs1_addr];
            if (id_ex_rs2_addr == 5'd0)
                id_ex_rs2 <= 32'b0;
            else if (wb_reg_write && (wb_rd_addr == id_ex_rs2_addr))
                id_ex_rs2 <= wb_write_data;
            else
                id_ex_rs2 <= reg_file[id_ex_rs2_addr];
        end else if (load_use_stall) begin
            // Let the load advance and inject a bubble behind it.
            id_ex_pc               <= 0;
            id_ex_valid            <= 1'b0;
            id_ex_instr            <= 32'h0000_0013;
            id_ex_rd               <= 0;
            id_ex_reg_write        <= 0;
            id_ex_mem_write        <= 0;
            id_ex_illegal          <= 1'b0;
            id_ex_mem_read         <= 0;
            id_ex_branch           <= 0;
            id_ex_alu_src_a_pc     <= 0;
            id_ex_alu_src_a_zero   <= 0;
            id_ex_link             <= 0;
            id_ex_jalr             <= 0;
            id_ex_alu_src          <= 0;
            id_ex_mem_to_reg       <= 0;
            id_ex_predicted_taken  <= 0;
            id_ex_predicted_target <= 0;
            id_ex_rs1              <= 0;
            id_ex_rs2              <= 0;
            id_ex_imm              <= 0;
            id_ex_alu_op           <= 0;
            id_ex_funct3           <= 0;
            id_ex_rs1_addr         <= 0;
            id_ex_rs2_addr         <= 0;
        end else if (ebreak_seen) begin
            id_ex_valid            <= 1'b0;
            id_ex_instr            <= 32'h0000_0013;
            id_ex_reg_write        <= 1'b0;
            id_ex_mem_write        <= 1'b0;
            id_ex_mem_read         <= 1'b0;
            id_ex_branch           <= 1'b0;
            id_ex_illegal          <= 1'b0;
        end else if (!halted_o) begin
            id_ex_pc <= if_id_pc;
            id_ex_valid <= if_id_valid;
            id_ex_instr <= if_id_instr;
            id_ex_rs1 <= rs1_data;
            id_ex_rs2 <= rs2_data;
            id_ex_imm <= imm;
            id_ex_rd <= rd_addr;
            id_ex_alu_op <= alu_op;
            id_ex_funct3 <= funct3;
            id_ex_reg_write <= reg_write;
            id_ex_illegal <= decoded_illegal && if_id_valid;
            id_ex_mem_write <= mem_write;
            id_ex_mem_read <= mem_read;
            id_ex_alu_src <= alu_src;
            id_ex_mem_to_reg <= mem_to_reg;
            id_ex_branch <= branch;
            id_ex_alu_src_a_pc <= alu_src_a_pc;
            id_ex_alu_src_a_zero <= alu_src_a_zero;
            id_ex_link <= link;
            id_ex_jalr <= jalr;
            if (ebreak && if_id_valid) ebreak_seen <= 1'b1;
            id_ex_predicted_taken <= if_id_predicted_taken;
            id_ex_predicted_target <= if_id_predicted_target;
            id_ex_rs1_addr <= rs1_addr;
            id_ex_rs2_addr <= rs2_addr;
        end
    end

    // --- 3. EX: Execute ---
    wire [1:0] forward_a, forward_b;
    
    // Forwarding Logic
    // Stage EX/MEM hazard
    assign forward_a = (ex_mem_reg_write && (ex_mem_rd != 0) && (ex_mem_rd == id_ex_rs1_addr)) ? 2'b10 :
                       // Stage MEM/WB hazard
                       (mem_wb_reg_write && (mem_wb_rd != 0) && (mem_wb_rd == id_ex_rs1_addr)) ? 2'b01 :
                       2'b00;

    assign forward_b = (ex_mem_reg_write && (ex_mem_rd != 0) && (ex_mem_rd == id_ex_rs2_addr)) ? 2'b10 :
                       (mem_wb_reg_write && (mem_wb_rd != 0) && (mem_wb_rd == id_ex_rs2_addr)) ? 2'b01 :
                       2'b00;

    wire [31:0] alu_fwd_a = (forward_a == 2'b10) ? ex_mem_alu_res :
                            (forward_a == 2'b01) ? wb_write_data :
                            id_ex_rs1;
    
    wire [31:0] alu_fwd_b_in = (forward_b == 2'b10) ? ex_mem_alu_res :
                               (forward_b == 2'b01) ? wb_write_data :
                               id_ex_rs2;

    wire [31:0] alu_in_a = id_ex_alu_src_a_pc ? id_ex_pc :
                           id_ex_alu_src_a_zero ? 32'b0 : alu_fwd_a;
    wire [31:0] alu_in_b = id_ex_alu_src ? id_ex_imm : alu_fwd_b_in;

    wire [31:0] alu_res;
    wire        alu_zero = (alu_res == 0);

    nul_rv32_alu alu (
        .op_i    (id_ex_alu_op),
        .a_i     (alu_in_a),
        .b_i     (alu_in_b),
        .result_o(alu_res)
    );

    // Branch Target Calculation
    wire [31:0] jalr_target = (alu_fwd_a + id_ex_imm) & 32'hffff_fffe;
    assign branch_target = id_ex_jalr ? jalr_target : id_ex_pc + id_ex_imm;

    // EX/MEM Pipeline Register Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || mispredict_flush) begin
            ex_mem_pc               <= 0;
            ex_mem_valid            <= 1'b0;
            ex_mem_instr            <= 32'h0000_0013;
            ex_mem_reg_write        <= 0; ex_mem_mem_write <= 0; ex_mem_branch <= 0;
            ex_mem_uncond           <= 0; ex_mem_link <= 0;
            ex_mem_mem_done         <= 0;
            ex_mem_predicted_taken  <= 0;
            ex_mem_predicted_target <= 0;
            ex_mem_alu_res <= 0; ex_mem_dmem_data <= 0; ex_mem_rd <= 0;
            ex_mem_mem_read <= 0; ex_mem_mem_to_reg <= 0; ex_mem_zero <= 0;
            ex_mem_branch_target <= 0;
            ex_mem_funct3 <= 0;
        end else if (is_stalling) begin
            if (dmem_req && dmem_ready)
                ex_mem_mem_done <= 1'b1;
        end else if (halted_o) begin
            // Stop younger instructions once EBREAK has drained to EX/MEM.
        end else begin
            ex_mem_pc <= id_ex_pc;
            ex_mem_valid <= id_ex_valid;
            ex_mem_instr <= id_ex_instr;
            ex_mem_mem_done <= 1'b0;
            ex_mem_alu_res <= alu_res;
            // Store data uses the same bypass network as the ALU's rs2 input.
            ex_mem_dmem_data <= alu_fwd_b_in;
            ex_mem_rd <= id_ex_rd;
            ex_mem_funct3 <= id_ex_funct3;
            ex_mem_reg_write <= id_ex_reg_write;
            ex_mem_mem_write <= id_ex_mem_write;
            ex_mem_mem_read <= id_ex_mem_read;
            ex_mem_mem_to_reg <= id_ex_mem_to_reg;
            ex_mem_branch <= id_ex_branch;
            ex_mem_uncond <= id_ex_link;
            ex_mem_link <= id_ex_link;
            ex_mem_zero <= alu_zero;
            ex_mem_branch_target <= branch_target;
            ex_mem_predicted_taken <= id_ex_predicted_taken;
            ex_mem_predicted_target <= id_ex_predicted_target;
        end
    end

    // --- 4. MEM: Memory Access ---
    assign dmem_addr  = ex_mem_alu_res;
    assign dmem_wdata = ex_mem_dmem_data << (ex_mem_alu_res[1:0] * 8);
    assign dmem_we    = ex_mem_mem_write;
    assign dmem_req   = (ex_mem_mem_write || ex_mem_mem_read) && !ex_mem_mem_done;
    assign dmem_be    = (ex_mem_funct3 == 3'b000) ? (4'b0001 << ex_mem_alu_res[1:0]) :
                        (ex_mem_funct3 == 3'b001) ? (ex_mem_alu_res[1] ? 4'b1100 : 4'b0011) :
                        4'b1111;

    reg [7:0] selected_load_byte;
    reg [15:0] selected_load_half;
    reg [31:0] formatted_load_data;
    always @(*) begin
        case (ex_mem_alu_res[1:0])
            2'b00: selected_load_byte = dmem_rdata[7:0];
            2'b01: selected_load_byte = dmem_rdata[15:8];
            2'b10: selected_load_byte = dmem_rdata[23:16];
            default: selected_load_byte = dmem_rdata[31:24];
        endcase
        selected_load_half = ex_mem_alu_res[1] ? dmem_rdata[31:16] : dmem_rdata[15:0];
        case (ex_mem_funct3)
            3'b000: formatted_load_data = {{24{selected_load_byte[7]}}, selected_load_byte};
            3'b001: formatted_load_data = {{16{selected_load_half[15]}}, selected_load_half};
            3'b100: formatted_load_data = {24'b0, selected_load_byte};
            3'b101: formatted_load_data = {16'b0, selected_load_half};
            default: formatted_load_data = dmem_rdata;
        endcase
    end
    
    // Branch Decision (Robust against X)
    wire [2:0] br_f3 = (ex_mem_funct3 === 3'bXXX) ? 3'b000 : ex_mem_funct3;
    wire br_zero = (ex_mem_zero === 1'bX) ? 1'b0 : ex_mem_zero;
    
    wire pc_branch_qual = ex_mem_uncond ? 1'b1 :
                          (br_f3 == 3'b000) ? br_zero :
                          (br_f3 == 3'b001) ? !br_zero :
                          (br_f3 == 3'b100) ? !br_zero :
                          (br_f3 == 3'b101) ? br_zero :
                          (br_f3 == 3'b110) ? !br_zero :
                          (br_f3 == 3'b111) ? br_zero : 1'b0;

    assign pc_branch = (ex_mem_branch === 1'b1) && pc_branch_qual;

    // Misprediction Detection
    // Case 1: Predicted Not Taken, but Actually Taken
    // Case 2: Predicted Taken, but Actually Not Taken
    // Case 3: Predicted Taken to WRONG target (rare with BTB but possible)
    assign mispredict_flush = !is_stalling && ex_mem_branch && ((pc_branch != ex_mem_predicted_taken) ||
                             (pc_branch && (ex_mem_branch_target != ex_mem_predicted_target)) );

    assign correct_pc = pc_branch ? ex_mem_branch_target : (ex_mem_pc + 4);

    // MEM/WB Pipeline Register Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mem_wb_valid <= 1'b0;
            mem_wb_pc <= 0;
            mem_wb_instr <= 32'h0000_0013;
            mem_wb_mem_valid <= 1'b0;
            mem_wb_mem_write <= 1'b0;
            mem_wb_mem_be <= 4'b0;
            mem_wb_mem_addr <= 0;
            mem_wb_trace_mem_data <= 0;
            mem_wb_reg_write <= 0;
            mem_wb_alu_res <= 0;
            mem_wb_mem_data <= 0;
            mem_wb_pc_plus4 <= 0;
            mem_wb_rd <= 0;
            mem_wb_mem_to_reg <= 0;
            mem_wb_link <= 0;
        end else if (dmem_req && dmem_ready) begin
            mem_wb_valid <= ex_mem_valid;
            mem_wb_pc <= ex_mem_pc;
            mem_wb_instr <= ex_mem_instr;
            mem_wb_mem_valid <= 1'b1;
            mem_wb_mem_write <= ex_mem_mem_write;
            mem_wb_mem_be <= dmem_be;
            mem_wb_mem_addr <= ex_mem_alu_res;
            mem_wb_trace_mem_data <= ex_mem_mem_write ? dmem_wdata : formatted_load_data;
            mem_wb_alu_res <= ex_mem_alu_res;
            mem_wb_mem_data <= formatted_load_data;
            mem_wb_pc_plus4 <= ex_mem_pc + 4;
            mem_wb_rd <= ex_mem_rd;
            mem_wb_reg_write <= ex_mem_reg_write;
            mem_wb_mem_to_reg <= ex_mem_mem_to_reg;
            mem_wb_link <= ex_mem_link;
        end else if (is_stalling || ex_mem_mem_done) begin
            // The previous WB entry is consumed on this edge; do not replay it
            // while the pipeline is held behind a memory request.
            mem_wb_reg_write <= 1'b0;
            mem_wb_valid <= 1'b0;
            mem_wb_mem_valid <= 1'b0;
        end else begin
            mem_wb_valid <= ex_mem_valid;
            mem_wb_pc <= ex_mem_pc;
            mem_wb_instr <= ex_mem_instr;
            mem_wb_mem_valid <= 1'b0;
            mem_wb_mem_write <= 1'b0;
            mem_wb_mem_be <= 4'b0;
            mem_wb_mem_addr <= 0;
            mem_wb_trace_mem_data <= 0;
            mem_wb_alu_res <= ex_mem_alu_res;
            mem_wb_mem_data <= dmem_rdata;
            mem_wb_pc_plus4 <= ex_mem_pc + 4;
            mem_wb_rd <= ex_mem_rd;
            mem_wb_reg_write <= ex_mem_reg_write;
            mem_wb_mem_to_reg <= ex_mem_mem_to_reg;
            mem_wb_link <= ex_mem_link;
        end
    end

    // --- 5. WB: Writeback ---
    assign wb_reg_write = mem_wb_reg_write;
    assign wb_rd_addr   = mem_wb_rd;
    assign wb_write_data = mem_wb_link ? mem_wb_pc_plus4 :
                           mem_wb_mem_to_reg ? mem_wb_mem_data : mem_wb_alu_res;

    assign commit_valid_o = mem_wb_valid;
    assign commit_pc_o = mem_wb_pc;
    assign commit_instr_o = mem_wb_instr;
    assign commit_reg_write_o = mem_wb_reg_write && (mem_wb_rd != 5'd0);
    assign commit_rd_o = commit_reg_write_o ? mem_wb_rd : 5'd0;
    assign commit_rd_val_o = commit_reg_write_o ? wb_write_data : 32'b0;
    assign commit_mem_valid_o = mem_wb_valid && mem_wb_mem_valid;
    assign commit_mem_write_o = mem_wb_mem_write;
    assign commit_mem_be_o = mem_wb_mem_be;
    assign commit_mem_addr_o = mem_wb_mem_addr;
    assign commit_mem_data_o = mem_wb_trace_mem_data;

endmodule
