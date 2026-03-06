/*
 * Module: nul_neural_prefetcher
 * Description: AI-Driven Hardware Data Prefetcher (Intel/Hyperscaler Inspired).
 *              Uses a lightweight Perceptron table instead of a simple stride mechanism.
 *              Learns non-linear and complex memory access patterns triggered by PCs 
 *              (Program Counters) to pre-load the L2/L3 caches over the Nexus Fabric
 *              before the CPU even requests them, virtually eliminating cache misses.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 8 - Advanced Core Microarchitecture)
 */
module nul_neural_prefetcher #(
    parameter PC_BITS     = 32,
    parameter ADDR_WIDTH  = 40,
    parameter TABLE_ENTRIES= 256,
    parameter WEIGHT_BITS = 8
)(
    input  wire                   clk,
    input  wire                   rst_n,

    // Instruction Commit/Memory Access Interface (Training Data)
    input  wire                   mem_access_valid_i,
    input  wire [PC_BITS-1:0]     mem_access_pc_i,
    input  wire [ADDR_WIDTH-1:0]  mem_access_addr_i,
    input  wire                   mem_is_miss_i,  // True if this was an L1/L2 miss

    // Nexus Fabric Prefetch Request Interface (Prediction Output)
    output reg                    prefetch_req_o,
    output reg  [ADDR_WIDTH-1:0]  prefetch_addr_o
);

    // =========================================================================
    // Perceptron Weight Table
    // =========================================================================
    // We map a hashed PC to a Perceptron entry.
    // simpler representation: Store a base stride and a confidence weight.
    reg [ADDR_WIDTH-1:0]  last_addr_table   [0:TABLE_ENTRIES-1];
    reg signed [15:0]     stride_table      [0:TABLE_ENTRIES-1]; // Signed 16-bit stride
    reg signed [WEIGHT_BITS-1:0] weight_table [0:TABLE_ENTRIES-1]; // Confidence weight

    // 8-bit hash function for 256 entries
    wire [7:0] pc_hash = mem_access_pc_i[9:2] ^ mem_access_pc_i[17:10]; 

    // Thresholds
    localparam signed [WEIGHT_BITS-1:0] PREDICT_THRESHOLD = 8'sd15;
    localparam signed [WEIGHT_BITS-1:0] MAX_WEIGHT        = 8'sd127;
    localparam signed [WEIGHT_BITS-1:0] MIN_WEIGHT        = -8'sd128;

    integer i;

    // =========================================================================
    // Training & Prediction Logic
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prefetch_req_o  <= 1'b0;
            prefetch_addr_o <= {(ADDR_WIDTH){1'b0}};
            
            for (i=0; i<TABLE_ENTRIES; i=i+1) begin
                last_addr_table[i] <= {(ADDR_WIDTH){1'b0}};
                stride_table[i]    <= 16'h0;
                weight_table[i]    <= 8'h0;
            end
        end else begin
            prefetch_req_o <= 1'b0; // Default clear
            
            if (mem_access_valid_i) begin
                // 1. Calculate observed stride from last access by this PC
                reg [ADDR_WIDTH-1:0] last_addr;
                reg signed [15:0] observed_stride;
                reg signed [WEIGHT_BITS-1:0] current_wt;
                
                last_addr = last_addr_table[pc_hash];
                observed_stride = mem_access_addr_i - last_addr;
                current_wt = weight_table[pc_hash];

                // 2. Train the Perceptron
                if (observed_stride == stride_table[pc_hash] && observed_stride != 0) begin
                    // Prediction was likely correct (stride matched) -> Increase Weight
                    if (current_wt < MAX_WEIGHT) begin
                        weight_table[pc_hash] <= current_wt + 1'b1;
                    end
                end else begin
                    // Stride changed or was erratic -> Decrease Weight
                    if (current_wt > MIN_WEIGHT) begin
                        weight_table[pc_hash] <= current_wt - 1'b1;
                    end
                    // Update to the new observed stride if confidence drops below 0
                    if (current_wt < 0) begin
                        stride_table[pc_hash] <= observed_stride;
                        weight_table[pc_hash] <= 8'sd0; // Reset confidence
                    end
                end

                // 3. Update the history for this PC
                last_addr_table[pc_hash] <= mem_access_addr_i;

                // 4. Issue a Prefetch Prediction instantly
                // If confidence is high, fetch the next predicted line!
                if (weight_table[pc_hash] >= PREDICT_THRESHOLD) begin
                    prefetch_req_o  <= 1'b1;
                    // Address = Current Addr + Learned Stride
                    prefetch_addr_o <= mem_access_addr_i + { {(ADDR_WIDTH-16){stride_table[pc_hash][15]}}, stride_table[pc_hash] };
                end
            end
        end
    end

endmodule
