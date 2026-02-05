// ============================================================================
// Glacier Fusion SoC - Phase 2: High-Performance AI & Scaling
// ============================================================================

module glacier_fusion_soc (
    input  wire        clk,
    input  wire        rst_n,
    
    // External Interface for Instruction Memory
    output wire [31:0] imem_addr,
    input  wire [31:0] imem_data,
    
    // External Interface for Data Memory (Unified RAM)
    output wire [31:0] dmem_addr_ext,
    output wire [31:0] dmem_wdata_ext,
    input  wire [31:0] dmem_rdata_ext,
    output wire        dmem_we_ext,
    
    // Status
    output wire [31:0] perf_stat
);

    // --- CCX: Compute Complex (4-Core Scaling Placeholder) ---
    // For this prototype, we'll continue with one primary core and plan for multi-core
    wire [31:0] core_addr, core_wdata, core_rdata;
    wire        core_we, core_req, core_ack;

    glacier_xt_core core_inst (
        .clk(clk), .rst_n(rst_n),
        .imem_addr(imem_addr), .imem_data(imem_data),
        .dmem_addr(core_addr), .dmem_wdata(core_wdata), .dmem_rdata(core_rdata),
        .dmem_we(core_we), .dmem_req(core_req)
    );

    // --- Ring Bus Interconnect ---
    wire [31:0] tpu_addr, tpu_wdata, tpu_rdata;
    wire        tpu_we, tpu_req;
    
    wire [31:0] sparse_addr, sparse_wdata, sparse_rdata;
    wire        sparse_we, sparse_req;

    ring_bus ring_inst (
        .clk(clk), .rst_n(rst_n),
        
        // Stop 0: CPU
        .s0_addr_i(core_addr), .s0_wdata_i(core_wdata), .s0_rdata_o(core_rdata),
        .s0_we_i(core_we), .s0_req_i(core_req), .s0_ack_o(core_ack),
        
        // Stop 1: TPU/NPU (0x8xxx_xxxx)
        .s1_addr_o(tpu_addr), .s1_wdata_o(tpu_wdata), .s1_rdata_i(tpu_rdata),
        .s1_we_o(tpu_we), .s1_req_o(tpu_req),
        
        // Stop 2: Sparse Core (0x9xxx_xxxx)
        .s2_addr_o(sparse_addr), .s2_wdata_o(sparse_wdata), .s2_rdata_i(sparse_rdata),
        .s2_we_o(sparse_we), .s2_req_o(sparse_req),
        
        // Stop 3: Memory (Default)
        .s3_addr_o(dmem_addr_ext), .s3_wdata_o(dmem_wdata_ext), .s3_rdata_i(dmem_rdata_ext),
        .s3_we_o(dmem_we_ext), .s3_req_o()
    );

    // ========================================================================
    // NPU Cluster Integration (MMIO)
    // ========================================================================
    wire npu_resp_valid;
    wire [31:0] npu_resp_data;

    npu_cluster npu_inst (
        .clk(clk), .rst_n(rst_n),
        .cmd_addr(tpu_addr), .cmd_data(tpu_wdata), .cmd_valid(tpu_req && tpu_we),
        .cmd_ready(), .resp_data(npu_resp_data), .resp_valid(npu_resp_valid),
        .dma_addr(), .dma_len(), .dma_req(), .dma_ack(1'b0)
    );
    
    assign tpu_rdata = npu_resp_valid ? npu_resp_data : 32'h0;

    // ========================================================================
    // Sparse Tensor Core Integration
    // ========================================================================
    // TODO: Connect Sparse Matrix streaming ports to DMA or L3 Cache logic
    // For now, mapping control registers via MMIO
    
    assign sparse_rdata = 32'hCAFE_BABE; // Placeholder for Sparse readback

    assign perf_stat = npu_resp_data; // NPU op counter

endmodule


