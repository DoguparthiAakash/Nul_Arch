/*
 * Module: nul_cryo_director
 * Description: Hardware Thread Director (generic hardware thread-scheduling hint unit)
 *              Analyzes running thread behavior over 1ms (or defined cycle) windows.
 *              Emits a 4-bit Workload Class ID to guide the OS scheduler safely
 *              between P-Cores and E-Cores (or P-Mode and E-Mode within the same core).
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 6 Advanced Industry Features)
 */
module nul_cryo_director #(
    parameter WINDOW_CYCLES = 32'd1000000 // Configurable window (e.g. at 1GHz = 1ms)
)(
    input  wire        clk,
    input  wire        rst_n,

    // Instruction commit interface
    input  wire        commit_valid_i,
    input  wire        commit_is_branch_i,
    input  wire        branch_miss_i,
    input  wire        commit_is_vector_i,
    
    // Memory Subsystem interface
    input  wire        l1d_miss_i,
    input  wire        l2_miss_i,

    // OS CSR Read interface
    input  wire        os_read_req_i,
    output reg  [31:0] os_csr_rdata_o
);

    // =========================================================================
    // Workload Class Definitions
    // =========================================================================
    localparam CLASS_IDLE       = 4'd0;
    localparam CLASS_INT_HEAVY  = 4'd1;  // High IPC, mostly scalar ops
    localparam CLASS_BRANCHY    = 4'd2;  // High branch misses, unpredictable
    localparam CLASS_MEM_BOUND  = 4'd3;  // High L1/L2 miss rates (Stalled often)
    localparam CLASS_VEC_HEAVY  = 4'd4;  // Dominant vector/SIMD compute (Power hungry)
    localparam CLASS_MIXED      = 4'd5;

    // =========================================================================
    // Counters (Reset every WINDOW_CYCLES)
    // =========================================================================
    reg [31:0] cycle_ctr_q;
    reg [31:0] commit_ctr_q;
    reg [31:0] branch_miss_ctr_q;
    reg [31:0] vector_op_ctr_q;
    reg [31:0] l1d_miss_ctr_q;
    reg [31:0] l2_miss_ctr_q;

    // =========================================================================
    // Current Classified State
    // =========================================================================
    reg [3:0]  current_class_q;
    reg [31:0] last_window_ipc_q;

    // =========================================================================
    // Analytics & FSM
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cycle_ctr_q       <= 32'd0;
            commit_ctr_q      <= 32'd0;
            branch_miss_ctr_q <= 32'd0;
            vector_op_ctr_q   <= 32'd0;
            l1d_miss_ctr_q    <= 32'd0;
            l2_miss_ctr_q     <= 32'd0;
            current_class_q   <= CLASS_IDLE;
            last_window_ipc_q <= 32'd0;
        end else begin
            if (cycle_ctr_q >= WINDOW_CYCLES) begin
                // End of window, calculate classification
                
                // Extremely simple hardware heuristics logic:
                // 1. If very low commits -> IDLE
                // 2. If L2 misses are very high relative to commits -> MEM_BOUND
                // 3. If Vector operations > 30% of commits -> VEC_HEAVY
                // 4. If Branch misses > 5% of commits -> BRANCHY
                // 5. Else -> INT_HEAVY
                
                last_window_ipc_q <= commit_ctr_q; // simplified relative IPC tracker
                
                if (commit_ctr_q < (WINDOW_CYCLES >> 4)) begin
                    current_class_q <= CLASS_IDLE;
                end else if (l2_miss_ctr_q > (commit_ctr_q >> 3)) begin
                    current_class_q <= CLASS_MEM_BOUND; // Significant off-chip stalls
                end else if (vector_op_ctr_q > (commit_ctr_q >> 2)) begin
                    current_class_q <= CLASS_VEC_HEAVY; // Power virus / dense compute
                end else if (branch_miss_ctr_q > (commit_ctr_q >> 4)) begin
                    current_class_q <= CLASS_BRANCHY;   // Branch-predict unpredictable
                end else begin
                    current_class_q <= CLASS_INT_HEAVY; // Good predictability, scalar code
                end

                // Reset Window
                cycle_ctr_q       <= 32'd0;
                commit_ctr_q      <= 32'd0;
                branch_miss_ctr_q <= 32'd0;
                vector_op_ctr_q   <= 32'd0;
                l1d_miss_ctr_q    <= 32'd0;
                l2_miss_ctr_q     <= 32'd0;
                
            end else begin
                cycle_ctr_q <= cycle_ctr_q + 1'b1;
                
                if (commit_valid_i) begin
                    commit_ctr_q <= commit_ctr_q + 1'b1;
                    if (commit_is_vector_i) vector_op_ctr_q <= vector_op_ctr_q + 1'b1;
                end
                
                if (branch_miss_i) branch_miss_ctr_q <= branch_miss_ctr_q + 1'b1;
                if (l1d_miss_i)    l1d_miss_ctr_q    <= l1d_miss_ctr_q + 1'b1;
                if (l2_miss_i)     l2_miss_ctr_q     <= l2_miss_ctr_q + 1'b1;
            end
        end
    end

    // =========================================================================
    // OS CSR Read (Packing class + raw IPC relative metric)
    // =========================================================================
    always @(*) begin
        if (os_read_req_i) begin
            os_csr_rdata_o = { 12'd0, current_class_q, 2'd0, last_window_ipc_q[13:0] };
        end else begin
            os_csr_rdata_o = 32'd0;
        end
    end

endmodule
