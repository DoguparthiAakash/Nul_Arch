// ============================================================================
// Glacier Fusion SoC - Top Level Integration
// Unified CPU + GPU + NPU System-on-Chip
// ============================================================================

module glacier_fusion_soc #(
    parameter NUM_P_CORES = 2,      // Performance cores
    parameter NUM_E_CORES = 2,      // Efficiency cores
    parameter NUM_GPU_CORES = 4,    // GPU shader cores
    parameter NUM_NPU_CORES = 4,    // NPU tensor cores
    parameter MEM_SIZE = 8192       // 8GB unified memory (in MB)
)(
    input  wire        clk_cpu,     // 3.5 GHz for P-cores
    input  wire        clk_gpu,     // 1.5 GHz for GPU
    input  wire        clk_npu,     // 2.0 GHz for NPU
    input  wire        clk_fabric,  // 2.0 GHz for interconnect
    input  wire        rst_n,
    
    // External memory interface (LPDDR5)
    output wire [31:0] mem_addr,
    output wire [511:0] mem_wdata,
    input  wire [511:0] mem_rdata,
    output wire        mem_we,
    output wire        mem_req,
    input  wire        mem_ack,
    
    // I/O interfaces
    input  wire [31:0] io_in,
    output wire [31:0] io_out,
    
    // Debug/monitoring
    output wire [31:0] perf_counters [0:15],
    output wire [7:0]  temperature,
    output wire [15:0] power_watts
);

    // ========================================================================
    // CPU Cluster - Glacier XT Cores
    // ========================================================================
    
    // P-Core interfaces
    wire [31:0] p_core_addr [0:NUM_P_CORES-1];
    wire [31:0] p_core_wdata [0:NUM_P_CORES-1];
    wire [31:0] p_core_rdata [0:NUM_P_CORES-1];
    wire        p_core_req [0:NUM_P_CORES-1];
    wire        p_core_we [0:NUM_P_CORES-1];
    wire        p_core_ack [0:NUM_P_CORES-1];
    
    genvar i;
    generate
        for (i = 0; i < NUM_P_CORES; i = i + 1) begin : p_cores
            glacier_xt_core #(
                .CORE_ID(i),
                .MODE("PERFORMANCE")
            ) p_core (
                .clk(clk_cpu),
                .rst_n(rst_n),
                .mem_addr(p_core_addr[i]),
                .mem_wdata(p_core_wdata[i]),
                .mem_rdata(p_core_rdata[i]),
                .mem_req(p_core_req[i]),
                .mem_we(p_core_we[i]),
                .mem_ack(p_core_ack[i])
            );
        end
    endgenerate
    
    // E-Core interfaces
    wire [31:0] e_core_addr [0:NUM_E_CORES-1];
    wire [31:0] e_core_wdata [0:NUM_E_CORES-1];
    wire [31:0] e_core_rdata [0:NUM_E_CORES-1];
    wire        e_core_req [0:NUM_E_CORES-1];
    wire        e_core_we [0:NUM_E_CORES-1];
    wire        e_core_ack [0:NUM_E_CORES-1];
    
    generate
        for (i = 0; i < NUM_E_CORES; i = i + 1) begin : e_cores
            glacier_xt_core #(
                .CORE_ID(NUM_P_CORES + i),
                .MODE("EFFICIENCY")
            ) e_core (
                .clk(clk_cpu),
                .rst_n(rst_n),
                .mem_addr(e_core_addr[i]),
                .mem_wdata(e_core_wdata[i]),
                .mem_rdata(e_core_rdata[i]),
                .mem_req(e_core_req[i]),
                .mem_we(e_core_we[i]),
                .mem_ack(e_core_ack[i])
            );
        end
    endgenerate
    
    // ========================================================================
    // GPU Cluster - Aurora Vector Processor
    // ========================================================================
    
    wire [31:0] gpu_cmd_addr [0:NUM_GPU_CORES-1];
    wire [31:0] gpu_cmd_data [0:NUM_GPU_CORES-1];
    wire        gpu_cmd_valid [0:NUM_GPU_CORES-1];
    wire        gpu_cmd_ready [0:NUM_GPU_CORES-1];
    
    generate
        for (i = 0; i < NUM_GPU_CORES; i = i + 1) begin : gpu_cores
            aurora_shader_core #(
                .CORE_ID(i),
                .NUM_ALUS(128)
            ) gpu_core (
                .clk(clk_gpu),
                .rst_n(rst_n),
                .cmd_addr(gpu_cmd_addr[i]),
                .cmd_data(gpu_cmd_data[i]),
                .cmd_valid(gpu_cmd_valid[i]),
                .cmd_ready(gpu_cmd_ready[i])
            );
        end
    endgenerate
    
    // ========================================================================
    // NPU Cluster - Tensor Accelerator
    // ========================================================================
    
    wire [31:0] npu_cmd_addr [0:NUM_NPU_CORES-1];
    wire [31:0] npu_cmd_data [0:NUM_NPU_CORES-1];
    wire        npu_cmd_valid [0:NUM_NPU_CORES-1];
    wire        npu_cmd_ready [0:NUM_NPU_CORES-1];
    
    generate
        for (i = 0; i < NUM_NPU_CORES; i = i + 1) begin : npu_cores
            npu_cluster npu_core (
                .clk(clk_npu),
                .rst_n(rst_n),
                .cmd_addr(npu_cmd_addr[i]),
                .cmd_data(npu_cmd_data[i]),
                .cmd_valid(npu_cmd_valid[i]),
                .cmd_ready(npu_cmd_ready[i])
            );
        end
    endgenerate
    
    // ========================================================================
    // Memory Hierarchy
    // ========================================================================
    
    // L2 Cache (4MB, shared between CPU/GPU/NPU)
    wire [31:0] l2_addr;
    wire [511:0] l2_wdata;
    wire [511:0] l2_rdata;
    wire        l2_req;
    wire        l2_we;
    wire        l2_hit;
    
    cache_l2 #(
        .SIZE_KB(4096),
        .LINE_SIZE(64),
        .ASSOCIATIVITY(16)
    ) l2_cache (
        .clk(clk_fabric),
        .rst_n(rst_n),
        .addr(l2_addr),
        .wdata(l2_wdata),
        .rdata(l2_rdata),
        .req(l2_req),
        .we(l2_we),
        .hit(l2_hit)
    );
    
    // L3 Cache (16MB, system-level)
    wire [31:0] l3_addr;
    wire [511:0] l3_wdata;
    wire [511:0] l3_rdata;
    wire        l3_req;
    wire        l3_we;
    wire        l3_hit;
    
    cache_l3 #(
        .SIZE_KB(16384),
        .LINE_SIZE(128),
        .ASSOCIATIVITY(32)
    ) l3_cache (
        .clk(clk_fabric),
        .rst_n(rst_n),
        .addr(l3_addr),
        .wdata(l3_wdata),
        .rdata(l3_rdata),
        .req(l3_req),
        .we(l3_we),
        .hit(l3_hit),
        // Connect to external memory
        .mem_addr(mem_addr),
        .mem_wdata(mem_wdata),
        .mem_rdata(mem_rdata),
        .mem_req(mem_req),
        .mem_we(mem_we),
        .mem_ack(mem_ack)
    );
    
    // ========================================================================
    // System Fabric - Ring Bus Interconnect
    // ========================================================================
    
    system_fabric #(
        .NUM_MASTERS(NUM_P_CORES + NUM_E_CORES + NUM_GPU_CORES + NUM_NPU_CORES),
        .DATA_WIDTH(512),
        .ADDR_WIDTH(32)
    ) fabric (
        .clk(clk_fabric),
        .rst_n(rst_n),
        
        // Connect all masters (CPU/GPU/NPU)
        // ... master port connections ...
        
        // Connect to L2 cache
        .slave_addr(l2_addr),
        .slave_wdata(l2_wdata),
        .slave_rdata(l2_rdata),
        .slave_req(l2_req),
        .slave_we(l2_we)
    );
    
    // ========================================================================
    // Power Management Unit
    // ========================================================================
    
    wire [1:0] p_core_freq [0:NUM_P_CORES-1];  // Frequency scaling
    wire [1:0] e_core_freq [0:NUM_E_CORES-1];
    wire       gpu_power_gate;
    wire       npu_power_gate;
    
    power_management_unit pmu (
        .clk(clk_fabric),
        .rst_n(rst_n),
        .temperature(temperature),
        .workload_cpu(/* CPU utilization */),
        .workload_gpu(/* GPU utilization */),
        .workload_npu(/* NPU utilization */),
        .p_core_freq(p_core_freq),
        .e_core_freq(e_core_freq),
        .gpu_power_gate(gpu_power_gate),
        .npu_power_gate(npu_power_gate),
        .total_power(power_watts)
    );
    
    // ========================================================================
    // Performance Monitoring
    // ========================================================================
    
    performance_counters perf_mon (
        .clk(clk_fabric),
        .rst_n(rst_n),
        .cpu_instructions(/* ... */),
        .gpu_operations(/* ... */),
        .npu_operations(/* ... */),
        .cache_hits(l2_hit),
        .cache_misses(~l2_hit),
        .counters(perf_counters)
    );

endmodule


// ============================================================================
// Glacier XT CPU Core (Simplified Interface)
// ============================================================================

module glacier_xt_core #(
    parameter CORE_ID = 0,
    parameter MODE = "PERFORMANCE"  // or "EFFICIENCY"
)(
    input  wire        clk,
    input  wire        rst_n,
    output wire [31:0] mem_addr,
    output wire [31:0] mem_wdata,
    input  wire [31:0] mem_rdata,
    output wire        mem_req,
    output wire        mem_we,
    input  wire        mem_ack
);

    // CPU core implementation
    // Uses existing Glacier XT RTL modules
    
    // Registers
    reg [31:0] registers [0:31];
    reg [31:0] pc;
    
    // ALU
    wire [31:0] alu_result;
    wire [3:0]  alu_flags;
    
    // Instruction decoder
    // ... existing implementation ...

endmodule


// ============================================================================
// Aurora GPU Shader Core (Simplified)
// ============================================================================

module aurora_shader_core #(
    parameter CORE_ID = 0,
    parameter NUM_ALUS = 128
)(
    input  wire        clk,
    input  wire        rst_n,
    input  wire [31:0] cmd_addr,
    input  wire [31:0] cmd_data,
    input  wire        cmd_valid,
    output reg         cmd_ready
);

    // GPU shader implementation
    // Based on tiny-gpu matrix operations
    
    // Vector ALUs
    wire [31:0] alu_out [0:NUM_ALUS-1];
    
    // Texture units
    // Rasterizer
    // ... GPU pipeline ...

endmodule
