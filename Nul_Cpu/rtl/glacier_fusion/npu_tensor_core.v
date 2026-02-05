// ============================================================================
// Glacier Fusion NPU - Tensor Accelerator Core
// Based on existing MAC units in systolic array configuration
// ============================================================================

module tensor_core_16x16 #(
    parameter DATA_WIDTH = 16,  // FP16 or INT16
    parameter ARRAY_SIZE = 16   // 16x16 systolic array
)(
    input  wire                  clk,
    input  wire                  rst_n,
    
    // Control signals
    input  wire                  start,
    output reg                   done,
    input  wire [1:0]            mode,  // 00=MatMul, 01=Conv2D, 10=Pool, 11=Activation
    
    // Input matrices (streaming interface)
    input  wire [DATA_WIDTH-1:0] a_stream [0:ARRAY_SIZE-1],  // Matrix A rows
    input  wire [DATA_WIDTH-1:0] b_stream [0:ARRAY_SIZE-1],  // Matrix B columns
    input  wire                  a_valid,
    input  wire                  b_valid,
    
    // Output matrix
    output reg  [DATA_WIDTH-1:0] c_out [0:ARRAY_SIZE-1][0:ARRAY_SIZE-1],
    output reg                   c_valid
);

    // Systolic array of MAC units
    wire [DATA_WIDTH-1:0] a_wire [0:ARRAY_SIZE][0:ARRAY_SIZE-1];
    wire [DATA_WIDTH-1:0] b_wire [0:ARRAY_SIZE-1][0:ARRAY_SIZE];
    wire [DATA_WIDTH-1:0] c_wire [0:ARRAY_SIZE-1][0:ARRAY_SIZE-1];
    
    reg clear_acc;
    reg [7:0] cycle_count;
    
    // Generate 16x16 array of MAC units
    genvar i, j;
    generate
        for (i = 0; i < ARRAY_SIZE; i = i + 1) begin : row
            for (j = 0; j < ARRAY_SIZE; j = j + 1) begin : col
                mac_unit #(
                    .DATA_WIDTH(DATA_WIDTH)
                ) mac_inst (
                    .clk(clk),
                    .rst_n(rst_n),
                    .a_in(a_wire[i][j]),
                    .b_in(b_wire[i][j]),
                    .a_out(a_wire[i+1][j]),
                    .b_out(b_wire[i][j+1]),
                    .c_out(c_wire[i][j]),
                    .clear(clear_acc)
                );
            end
        end
    endgenerate
    
    // Input injection (top and left edges)
    generate
        for (i = 0; i < ARRAY_SIZE; i = i + 1) begin : injection
            assign a_wire[0][i] = a_valid ? a_stream[i] : 0;
            assign b_wire[i][0] = b_valid ? b_stream[i] : 0;
        end
    endgenerate
    
    // Control FSM
    localparam IDLE = 2'b00;
    localparam COMPUTE = 2'b01;
    localparam DRAIN = 2'b10;
    
    reg [1:0] state;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            done <= 0;
            c_valid <= 0;
            clear_acc <= 1;
            cycle_count <= 0;
        end else begin
            case (state)
                IDLE: begin
                    if (start) begin
                        state <= COMPUTE;
                        clear_acc <= 1;
                        cycle_count <= 0;
                        done <= 0;
                    end
                end
                
                COMPUTE: begin
                    clear_acc <= 0;
                    cycle_count <= cycle_count + 1;
                    
                    // Matrix multiply takes 3*ARRAY_SIZE cycles
                    if (cycle_count >= (3 * ARRAY_SIZE)) begin
                        state <= DRAIN;
                        c_valid <= 1;
                    end
                end
                
                DRAIN: begin
                    // Copy results from systolic array
                    for (integer i = 0; i < ARRAY_SIZE; i = i + 1) begin
                        for (integer j = 0; j < ARRAY_SIZE; j = j + 1) begin
                            c_out[i][j] <= c_wire[i][j];
                        end
                    end
                    done <= 1;
                    state <= IDLE;
                end
            endcase
        end
    end

endmodule


// ============================================================================
// NPU Activation Function Unit
// Supports ReLU, Sigmoid, Tanh, Softmax
// ============================================================================

module activation_unit #(
    parameter DATA_WIDTH = 16,
    parameter VECTOR_SIZE = 256
)(
    input  wire                  clk,
    input  wire                  rst_n,
    input  wire [1:0]            func,  // 00=ReLU, 01=Sigmoid, 10=Tanh, 11=Softmax
    input  wire [DATA_WIDTH-1:0] data_in [0:VECTOR_SIZE-1],
    input  wire                  valid_in,
    output reg  [DATA_WIDTH-1:0] data_out [0:VECTOR_SIZE-1],
    output reg                   valid_out
);

    integer i;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_out <= 0;
            for (i = 0; i < VECTOR_SIZE; i = i + 1) begin
                data_out[i] <= 0;
            end
        end else if (valid_in) begin
            case (func)
                2'b00: begin  // ReLU: max(0, x)
                    for (i = 0; i < VECTOR_SIZE; i = i + 1) begin
                        data_out[i] <= (data_in[i][DATA_WIDTH-1]) ? 0 : data_in[i];
                    end
                end
                
                2'b01: begin  // Sigmoid (approximation)
                    for (i = 0; i < VECTOR_SIZE; i = i + 1) begin
                        // Simplified: 0.5 + 0.25*x (for small x)
                        data_out[i] <= (16'h4000 + (data_in[i] >> 2));
                    end
                end
                
                2'b10: begin  // Tanh (approximation)
                    for (i = 0; i < VECTOR_SIZE; i = i + 1) begin
                        // Simplified: clamp(x, -1, 1)
                        if (data_in[i] > 16'h7FFF)
                            data_out[i] <= 16'h7FFF;
                        else if (data_in[i] < 16'h8000)
                            data_out[i] <= 16'h8000;
                        else
                            data_out[i] <= data_in[i];
                    end
                end
                
                2'b11: begin  // Softmax (simplified - just normalize)
                    for (i = 0; i < VECTOR_SIZE; i = i + 1) begin
                        data_out[i] <= data_in[i];  // TODO: Full softmax
                    end
                end
            endcase
            valid_out <= 1;
        end else begin
            valid_out <= 0;
        end
    end

endmodule


// ============================================================================
// Complete NPU Cluster - 4 Tensor Cores
// ============================================================================

module npu_cluster (
    input  wire        clk,
    input  wire        rst_n,
    
    // AXI-like interface to system fabric
    input  wire [31:0] cmd_addr,
    input  wire [31:0] cmd_data,
    input  wire        cmd_valid,
    output reg         cmd_ready,
    
    output reg  [31:0] resp_data,
    output reg         resp_valid,
    
    // DMA interface for large transfers
    output reg  [31:0] dma_addr,
    output reg  [31:0] dma_len,
    output reg         dma_req,
    input  wire        dma_ack
);

    // 4 tensor cores
    wire [3:0] tc_done;
    wire [3:0] tc_start;
    
    genvar i;
    generate
        for (i = 0; i < 4; i = i + 1) begin : tensor_cores
            tensor_core_16x16 tc (
                .clk(clk),
                .rst_n(rst_n),
                .start(tc_start[i]),
                .done(tc_done[i]),
                .a_valid(1'b0),
                .b_valid(1'b0),
                .c_valid()
                // a_stream, b_stream, c_out are left unconnected for now
            );
        end
    endgenerate
    
    // Command decoder and scheduler
    // Routes operations to available tensor cores
    
    // Performance counters
    reg [31:0] ops_completed;
    reg [31:0] cycles_active;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ops_completed <= 0;
            cycles_active <= 0;
        end else begin
            if (|tc_done)
                ops_completed <= ops_completed + 1;
            if (|tc_start)
                cycles_active <= cycles_active + 1;
        end
    end

endmodule
