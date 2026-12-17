/*
 * Module: nul_htm_tracker
 * Description: Hardware Transactional Memory (HTM) Subsystem (generic transactional-memory concept).
 *              - Tracks speculative Read and Write sets for a hardware thread.
 *              - Listens to the Nexus coherent bus for cache invalidations from other cores.
 *              - If another core writes to a cache line in our Read/Write set,
 *                the HTM transaction is ABORTED instantly and rolled back.
 *              - Enables extreme multi-threading performance natively without SW mutex locks.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 9 - Elite Enterprise Concepts)
 */
module nul_htm_tracker #(
    parameter ADDR_WIDTH = 40,
    parameter TRACK_SET_W= 64  // Can track 64 cache lines simultaneously per transaction 
)(
    input  wire                   clk,
    input  wire                   rst_n,

    // ------------------------------------------------------------------
    // Thread Execution Interface
    // ------------------------------------------------------------------
    input  wire                   txn_start_i,   // XBEGIN instruction
    input  wire                   txn_commit_i,  // XEND instruction
    input  wire                   txn_abort_i,   // XABORT instruction (from SW)
    
    input  wire                   core_read_i,
    input  wire                   core_write_i,
    input  wire [ADDR_WIDTH-1:0]  core_addr_i,
    
    output reg                    txn_active_o,
    output reg                    txn_failed_o,  // Signals the core to jump to fallback handler

    // ------------------------------------------------------------------
    // Nexus SMP Coherence Snoop Interface
    // ------------------------------------------------------------------
    input  wire                   snoop_invalidate_req_i, // Another core is writing to this line!
    input  wire [ADDR_WIDTH-1:0]  snoop_addr_i
);

    // =========================================================================
    // The Speculative Read & Write Sets
    // =========================================================================
    // Storing tags (cache line addresses). Assuming 64-byte cache lines (drop bottom 6 bits).
    localparam TAG_WIDTH = ADDR_WIDTH - 6;
    
    reg [TAG_WIDTH-1:0] read_set_tags  [0:TRACK_SET_W-1];
    reg [TAG_WIDTH-1:0] write_set_tags [0:TRACK_SET_W-1];
    
    reg [TRACK_SET_W-1:0] read_set_valid;
    reg [TRACK_SET_W-1:0] write_set_valid;

    // Pointers for naive linear insertion
    reg [5:0] rs_ptr;
    reg [5:0] ws_ptr;

    integer i;

    // =========================================================================
    // HTM Transaction Logic
    // =========================================================================
    wire [TAG_WIDTH-1:0] core_tag = core_addr_i[ADDR_WIDTH-1:6];
    wire [TAG_WIDTH-1:0] snoop_tag = snoop_addr_i[ADDR_WIDTH-1:6];

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            txn_active_o    <= 1'b0;
            txn_failed_o    <= 1'b0;
            read_set_valid  <= {(TRACK_SET_W){1'b0}};
            write_set_valid <= {(TRACK_SET_W){1'b0}};
            rs_ptr <= 6'd0;
            ws_ptr <= 6'd0;
        end else begin
            // 1. Transaction Boundaries
            if (txn_start_i && !txn_active_o) begin
                txn_active_o    <= 1'b1;
                txn_failed_o    <= 1'b0;
                read_set_valid  <= {(TRACK_SET_W){1'b0}};
                write_set_valid <= {(TRACK_SET_W){1'b0}};
                rs_ptr <= 6'd0;
                ws_ptr <= 6'd0;
            end else if (txn_commit_i && txn_active_o) begin
                // Success! The speculative writes actually dump to L2 Cache. 
                // Hardware handles the transparent commit.
                txn_active_o <= 1'b0;
            end else if (txn_abort_i && txn_active_o) begin
                // Explicit software abort
                txn_active_o <= 1'b0;
                txn_failed_o <= 1'b1;
            end
            
            // 2. Add to sets during active transaction
            if (txn_active_o && !txn_failed_o) begin
                if (core_read_i && !read_set_valid[rs_ptr]) begin
                    read_set_tags[rs_ptr] <= core_tag;
                    read_set_valid[rs_ptr] <= 1'b1;
                    rs_ptr <= rs_ptr + 1'b1;
                    
                    // Capacity abort trap: Track set is full!
                    if (rs_ptr == TRACK_SET_W - 1) begin
                        txn_active_o <= 1'b0;
                        txn_failed_o <= 1'b1;
                    end
                end
                
                if (core_write_i && !write_set_valid[ws_ptr]) begin
                    write_set_tags[ws_ptr] <= core_tag;
                    write_set_valid[ws_ptr] <= 1'b1;
                    ws_ptr <= ws_ptr + 1'b1;
                    
                    if (ws_ptr == TRACK_SET_W - 1) begin
                        txn_active_o <= 1'b0;
                        txn_failed_o <= 1'b1;
                    end
                end
            end

            // 3. Coherence Snoop (The critical collision check)
            // If another core writes to an address we have read from or written to, WE MUST ABORT.
            if (txn_active_o && snoop_invalidate_req_i) begin
                for (i = 0; i < TRACK_SET_W; i = i + 1) begin
                    if ((read_set_valid[i] && (read_set_tags[i] == snoop_tag)) ||
                        (write_set_valid[i] && (write_set_tags[i] == snoop_tag))) begin
                        // FATAL COLLISION WITH ANOTHER THREAD
                        txn_active_o <= 1'b0;
                        txn_failed_o <= 1'b1;
                    end
                end
            end
            
        end
    end

endmodule
