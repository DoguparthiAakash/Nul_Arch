/*
 * Module: glacier_l1_cache
 * Description: 64KB, 8-Way Set Associative L1 Cache
 *              Supports both I-Cache and D-Cache modes
 *              VIPT (Virtually Indexed, Physically Tagged) for D-Cache
 */
module glacier_l1_cache #(
    parameter CACHE_SIZE_KB = 64,
    parameter LINE_SIZE = 64,       // 64 bytes per cache line
    parameter NUM_WAYS = 8,         // 8-way set associative
    parameter IS_ICACHE = 0         // 0 = D-Cache, 1 = I-Cache
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // CPU Interface
    input  wire [31:0] cpu_addr_i,
    input  wire [31:0] cpu_wdata_i,
    input  wire        cpu_we_i,
    input  wire        cpu_req_i,
    input  wire [3:0]  cpu_be_i,    // Byte enables
    output reg  [31:0] cpu_rdata_o,
    output reg         cpu_ready_o,
    
    // Memory Interface (to L2 or Main Memory)
    output reg  [31:0] mem_addr_o,
    output reg  [511:0] mem_wdata_o,  // Full cache line (64 bytes = 512 bits)
    input  wire [511:0] mem_rdata_i,
    output reg         mem_req_o,
    output reg         mem_we_o,
    input  wire        mem_ready_i,
    
    // Flush/Invalidate
    input  wire        flush_i,
    input  wire        invalidate_i
);

    // Cache Parameters
    localparam NUM_SETS = (CACHE_SIZE_KB * 1024) / (LINE_SIZE * NUM_WAYS);
    localparam SET_BITS = $clog2(NUM_SETS);            // 7 bits for 128 sets
    localparam LINE_BITS = $clog2(LINE_SIZE);          // 6 bits for 64B line
    localparam TAG_BITS = 32 - SET_BITS - LINE_BITS;   // Remaining bits
    
    // Cache State Machine
    localparam IDLE = 3'd0, COMPARE_TAG = 3'd1, ALLOCATE = 3'd2, 
               WRITE_BACK = 3'd3, REFILL = 3'd4, FLUSH = 3'd5;
    reg [2:0] state;

    // Cache Arrays (8 ways)
    reg [TAG_BITS-1:0] tag_array   [0:NUM_SETS-1][0:NUM_WAYS-1];
    reg                valid_array [0:NUM_SETS-1][0:NUM_WAYS-1];
    reg                dirty_array [0:NUM_SETS-1][0:NUM_WAYS-1];
    reg [511:0]        data_array  [0:NUM_SETS-1][0:NUM_WAYS-1];
    reg [2:0]          lru_array   [0:NUM_SETS-1][0:NUM_WAYS-1];  // Pseudo-LRU
    
    // Address Decomposition
    wire [LINE_BITS-1:0] offset = cpu_addr_i[LINE_BITS-1:0];
    wire [SET_BITS-1:0]  set    = cpu_addr_i[LINE_BITS +: SET_BITS];
    wire [TAG_BITS-1:0]  tag    = cpu_addr_i[31 -: TAG_BITS];
    
    // Hit Detection
    reg hit;
    reg [2:0] hit_way;
    reg [2:0] victim_way;
    
    always @(*) begin
        hit = 0;
        hit_way = 0;
        victim_way = 0;
        for (integer w = 0; w < NUM_WAYS; w = w + 1) begin
            if (valid_array[set][w] && tag_array[set][w] == tag) begin
                hit = 1;
                hit_way = w[2:0];
            end
            // Find LRU way for victim selection
            if (lru_array[set][w] == 3'd0) begin
                victim_way = w[2:0];
            end
        end
    end
    
    // Data Selection (word within cache line)
    wire [3:0] word_offset = offset[5:2];  // Which 32-bit word
    wire [31:0] hit_data = data_array[set][hit_way][word_offset*32 +: 32];
    
    // Initialization
    initial begin
        for (integer s = 0; s < NUM_SETS; s = s + 1) begin
            for (integer w = 0; w < NUM_WAYS; w = w + 1) begin
                valid_array[s][w] = 0;
                dirty_array[s][w] = 0;
                lru_array[s][w] = w[2:0];  // Initial LRU ordering
            end
        end
    end
    
    // State Machine
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            cpu_ready_o <= 0;
            mem_req_o <= 0;
        end else begin
            case (state)
                IDLE: begin
                    cpu_ready_o <= 0;
                    mem_req_o <= 0;
                    if (cpu_req_i)
                        state <= COMPARE_TAG;
                end
                
                COMPARE_TAG: begin
                    if (hit) begin
                        // Cache Hit
                        if (cpu_we_i && !IS_ICACHE) begin
                            // Write hit - update cache line
                            data_array[set][hit_way][word_offset*32 +: 32] <= cpu_wdata_i;
                            dirty_array[set][hit_way] <= 1;
                        end
                        cpu_rdata_o <= hit_data;
                        cpu_ready_o <= 1;
                        // Update LRU
                        for (integer w = 0; w < NUM_WAYS; w = w + 1) begin
                            if (lru_array[set][w] > lru_array[set][hit_way])
                                lru_array[set][w] <= lru_array[set][w] - 1;
                        end
                        lru_array[set][hit_way] <= NUM_WAYS - 1;
                        state <= IDLE;
                    end else begin
                        // Cache Miss
                        if (dirty_array[set][victim_way])
                            state <= WRITE_BACK;
                        else
                            state <= ALLOCATE;
                    end
                end
                
                WRITE_BACK: begin
                    // Write dirty line to memory
                    mem_addr_o <= {tag_array[set][victim_way], set, {LINE_BITS{1'b0}}};
                    mem_wdata_o <= data_array[set][victim_way];
                    mem_we_o <= 1;
                    mem_req_o <= 1;
                    if (mem_ready_i) begin
                        mem_req_o <= 0;
                        mem_we_o <= 0;
                        dirty_array[set][victim_way] <= 0;
                        state <= ALLOCATE;
                    end
                end
                
                ALLOCATE: begin
                    // Fetch new line from memory
                    mem_addr_o <= {tag, set, {LINE_BITS{1'b0}}};
                    mem_we_o <= 0;
                    mem_req_o <= 1;
                    if (mem_ready_i) begin
                        mem_req_o <= 0;
                        state <= REFILL;
                    end
                end
                
                REFILL: begin
                    // Install new line in cache
                    tag_array[set][victim_way] <= tag;
                    valid_array[set][victim_way] <= 1;
                    data_array[set][victim_way] <= mem_rdata_i;
                    dirty_array[set][victim_way] <= 0;
                    // Handle original request
                    cpu_rdata_o <= mem_rdata_i[word_offset*32 +: 32];
                    if (cpu_we_i && !IS_ICACHE) begin
                        data_array[set][victim_way][word_offset*32 +: 32] <= cpu_wdata_i;
                        dirty_array[set][victim_way] <= 1;
                    end
                    cpu_ready_o <= 1;
                    state <= IDLE;
                end
                
                default: state <= IDLE;
            endcase
            
            // Flush handling
            if (flush_i) begin
                for (integer s = 0; s < NUM_SETS; s = s + 1) begin
                    for (integer w = 0; w < NUM_WAYS; w = w + 1) begin
                        valid_array[s][w] <= 0;
                        dirty_array[s][w] <= 0;
                    end
                end
                state <= IDLE;
            end
        end
    end
    
    // Debug
    always @(posedge clk) begin
        if (rst_n && cpu_req_i && state == COMPARE_TAG) begin
            if (hit)
                $display("[L1$] HIT:  addr=%h, way=%0d, data=%h", cpu_addr_i, hit_way, hit_data);
            else
                $display("[L1$] MISS: addr=%h, victim_way=%0d", cpu_addr_i, victim_way);
        end
    end

endmodule
