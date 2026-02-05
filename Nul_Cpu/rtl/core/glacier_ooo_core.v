/*
 * Module: glacier_ooo_core
 * Description: Out-of-Order Superscalar RISC-V Core
 *              Integrates ROB, Issue Queue, Physical Register File
 *              8-wide issue, 512-entry ROB, 96-entry IQ
 */
module glacier_ooo_core #(
    parameter CORE_ID = 0
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Instruction Memory Interface (256-bit for 8-wide fetch)
    output wire [31:0] imem_addr,
    input  wire [255:0] imem_data,  // 8 instructions per fetch
    
    // Data Memory Interface (dual-port for OoO memory)
    output wire [31:0] dmem_addr,
    output wire [31:0] dmem_wdata,
    input  wire [31:0] dmem_rdata,
    output wire        dmem_we,
    output wire        dmem_req
);

    // Parameters
    localparam ROB_SIZE = 512;
    localparam ROB_ADDR_WIDTH = 9;
    localparam IQ_SIZE = 96;
    localparam NUM_PHYS_REGS = 256;
    localparam PHYS_REG_ADDR_WIDTH = 8;
    localparam FETCH_WIDTH = 8;

    // =========================================================================
    // Pipeline Registers & Control
    // =========================================================================
    
    reg [31:0] pc;
    wire [31:0] pc_next;
    wire flush;
    wire [31:0] flush_target;
    
    // Frontend stall
    wire rob_full, iq_full, rename_stall;
    wire frontend_stall = rob_full || iq_full || rename_stall;
    
    assign imem_addr = pc;
    assign pc_next = flush ? flush_target :
                     frontend_stall ? pc :
                     (pc + 32);  // 8 instructions * 4 bytes
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) pc <= 32'h0;
        else pc <= pc_next;
    end
    
    // =========================================================================
    // Stage 1: FETCH (8-wide)
    // =========================================================================
    
    wire [31:0] fetched_instr [0:FETCH_WIDTH-1];
    genvar gi;
    generate
        for (gi = 0; gi < FETCH_WIDTH; gi = gi + 1) begin : gen_fetch
            assign fetched_instr[gi] = imem_data[gi*32 +: 32];
        end
    endgenerate
    
    // =========================================================================
    // Stage 2: DECODE & RENAME (8 parallel decoders)
    // =========================================================================
    
    // Decode outputs for each slot
    wire [7:0] dec_reg_write, dec_mem_write, dec_mem_read;
    wire [7:0] dec_alu_src, dec_branch;
    wire [3:0] dec_alu_op [0:FETCH_WIDTH-1];
    wire [31:0] dec_imm [0:FETCH_WIDTH-1];
    wire [4:0] dec_rs1_addr [0:FETCH_WIDTH-1];
    wire [4:0] dec_rs2_addr [0:FETCH_WIDTH-1];
    wire [4:0] dec_rd_addr [0:FETCH_WIDTH-1];
    
    generate
        for (gi = 0; gi < FETCH_WIDTH; gi = gi + 1) begin : gen_decode
            glacier_decode decoder_inst (
                .instr_i(fetched_instr[gi]),
                .reg_write_o(dec_reg_write[gi]),
                .mem_write_o(dec_mem_write[gi]),
                .mem_read_o(dec_mem_read[gi]),
                .alu_src_o(dec_alu_src[gi]),
                .mem_to_reg_o(),
                .branch_o(dec_branch[gi]),
                .alu_op_o(dec_alu_op[gi]),
                .imm_o(dec_imm[gi]),
                .rs1_addr_o(dec_rs1_addr[gi]),
                .rs2_addr_o(dec_rs2_addr[gi]),
                .rd_addr_o(dec_rd_addr[gi]),
                .funct3_o()
            );
        end
    endgenerate
    
    // =========================================================================
    // Reorder Buffer Instance
    // =========================================================================
    
    wire rob_dispatch_valid = !frontend_stall && !flush;
    wire rob_dispatch_ready;
    wire [ROB_ADDR_WIDTH-1:0] rob_dispatch_id;
    wire rob_commit_valid;
    wire [4:0] rob_commit_rd;
    wire [31:0] rob_commit_result;
    
    glacier_reorder_buffer #(
        .ROB_SIZE(ROB_SIZE),
        .ROB_ADDR_WIDTH(ROB_ADDR_WIDTH)
    ) rob_inst (
        .clk(clk),
        .rst_n(rst_n),
        .dispatch_valid_i(rob_dispatch_valid),
        .dispatch_rd_i(dec_rd_addr[0]),  // Simplified: only slot 0
        .dispatch_pc_i(pc),
        .dispatch_op_type_i(4'b0001),     // ALU
        .dispatch_ready_o(rob_dispatch_ready),
        .dispatch_rob_id_o(rob_dispatch_id),
        .complete_valid_i(1'b0),          // Connect to ALU completion
        .complete_rob_id_i({ROB_ADDR_WIDTH{1'b0}}),
        .complete_result_i(32'h0),
        .complete_exception_i(1'b0),
        .commit_valid_o(rob_commit_valid),
        .commit_rd_o(rob_commit_rd),
        .commit_result_o(rob_commit_result),
        .commit_rob_id_o(),
        .flush_i(flush),
        .empty_o(),
        .full_o(rob_full)
    );
    
    // =========================================================================
    // Physical Register File Instance
    // =========================================================================
    
    wire prf_rename_ready;
    wire [PHYS_REG_ADDR_WIDTH-1:0] prf_phys_rd;
    wire [PHYS_REG_ADDR_WIDTH-1:0] prf_rs1_phys, prf_rs2_phys;
    wire prf_rs1_ready, prf_rs2_ready;
    wire [31:0] prf_rs1_data, prf_rs2_data;
    
    glacier_physical_regfile #(
        .NUM_PHYS_REGS(NUM_PHYS_REGS),
        .PHYS_REG_ADDR_WIDTH(PHYS_REG_ADDR_WIDTH)
    ) prf_inst (
        .clk(clk),
        .rst_n(rst_n),
        .rename_valid_i(rob_dispatch_valid && dec_reg_write[0]),
        .rename_rd_i(dec_rd_addr[0]),
        .rename_phys_rd_o(prf_phys_rd),
        .rename_ready_o(prf_rename_ready),
        .read_rs1_arch_i(dec_rs1_addr[0]),
        .read_rs2_arch_i(dec_rs2_addr[0]),
        .read_rs1_phys_o(prf_rs1_phys),
        .read_rs2_phys_o(prf_rs2_phys),
        .read_rs1_ready_o(prf_rs1_ready),
        .read_rs2_ready_o(prf_rs2_ready),
        .read_rs1_data_o(prf_rs1_data),
        .read_rs2_data_o(prf_rs2_data),
        .commit_valid_i(rob_commit_valid),
        .commit_rd_arch_i(rob_commit_rd),
        .commit_phys_rd_i(prf_phys_rd),  // Simplified
        .commit_data_i(rob_commit_result),
        .writeback_valid_i(1'b0),        // Connect to ALU output
        .writeback_phys_rd_i({PHYS_REG_ADDR_WIDTH{1'b0}}),
        .writeback_data_i(32'h0),
        .flush_i(flush)
    );
    
    assign rename_stall = !prf_rename_ready;
    
    // =========================================================================
    // Issue Queue Instance
    // =========================================================================
    
    wire iq_dispatch_ready;
    wire iq_issue_valid;
    wire [ROB_ADDR_WIDTH-1:0] iq_issue_rob_id;
    wire [3:0] iq_issue_alu_op;
    wire [31:0] iq_issue_src1, iq_issue_src2;
    
    glacier_issue_queue #(
        .IQ_SIZE(IQ_SIZE),
        .ROB_ADDR_WIDTH(ROB_ADDR_WIDTH)
    ) iq_inst (
        .clk(clk),
        .rst_n(rst_n),
        .dispatch_valid_i(rob_dispatch_valid),
        .dispatch_rob_id_i(rob_dispatch_id),
        .dispatch_alu_op_i(dec_alu_op[0]),
        .dispatch_src1_i(prf_rs1_phys[5:0]),
        .dispatch_src1_ready_i(prf_rs1_ready),
        .dispatch_src1_data_i(prf_rs1_data),
        .dispatch_src2_i(prf_rs2_phys[5:0]),
        .dispatch_src2_ready_i(dec_alu_src[0] ? 1'b1 : prf_rs2_ready),  // Imm is always ready
        .dispatch_src2_data_i(dec_alu_src[0] ? dec_imm[0] : prf_rs2_data),
        .dispatch_ready_o(iq_dispatch_ready),
        .wakeup_valid_i(1'b0),           // Connect to ALU output
        .wakeup_tag_i(6'b0),
        .wakeup_data_i(32'h0),
        .issue_valid_o(iq_issue_valid),
        .issue_rob_id_o(iq_issue_rob_id),
        .issue_alu_op_o(iq_issue_alu_op),
        .issue_src1_data_o(iq_issue_src1),
        .issue_src2_data_o(iq_issue_src2),
        .issue_ack_i(iq_issue_valid),    // Always accept
        .flush_i(flush)
    );
    
    assign iq_full = !iq_dispatch_ready;
    
    // =========================================================================
    // Execution (Simplified: 4 ALUs, 1 shared for demo)
    // =========================================================================
    
    wire [63:0] alu_result_64;
    wire [31:0] alu_result = alu_result_64[31:0];
    
    glacier_alu alu_exec (
        .clk(clk),
        .rst_n(rst_n),
        .mode_i(1'b1),
        .op_i(iq_issue_alu_op),
        .op_a_i({{32{iq_issue_src1[31]}}, iq_issue_src1}),
        .op_b_i({{32{iq_issue_src2[31]}}, iq_issue_src2}),
        .res_o(alu_result_64),
        .done_o()
    );
    
    // =========================================================================
    // Memory Stage (Simplified - single port)
    // =========================================================================
    
    assign dmem_addr = 32'h0;
    assign dmem_wdata = 32'h0;
    assign dmem_we = 1'b0;
    assign dmem_req = 1'b0;
    
    // Flush logic (simplified)
    assign flush = 1'b0;
    assign flush_target = 32'h0;
    
    // =========================================================================
    // Performance Counters
    // =========================================================================
    
    reg [31:0] cycle_count, dispatch_count, issue_count, commit_count;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cycle_count <= 0;
            dispatch_count <= 0;
            issue_count <= 0;
            commit_count <= 0;
        end else begin
            cycle_count <= cycle_count + 1;
            if (rob_dispatch_valid && rob_dispatch_ready) dispatch_count <= dispatch_count + 1;
            if (iq_issue_valid) issue_count <= issue_count + 1;
            if (rob_commit_valid) commit_count <= commit_count + 1;
        end
    end
    
    // Periodic IPC display
    always @(posedge clk) begin
        if (rst_n && (cycle_count % 100 == 0) && cycle_count > 0)
            $display("[OoO] Cycle %0d | Dispatch: %0d | Issue: %0d | Commit: %0d | IPC: %0.2f",
                     cycle_count, dispatch_count, issue_count, commit_count,
                     $itor(commit_count) / $itor(cycle_count));
    end

endmodule
