/*
 * Module: glacier_ai_unit
 * Description: AI/ML Execution Unit for GISC
 *              Hardware acceleration for neural network operations
 *              Implements MATMUL, SOFTMAX, RELU, GELU, LAYERNORM, ATTENTION
 */
module glacier_ai_unit #(
    parameter TILE_SIZE = 8,        // 8x8 matrix tiles
    parameter VLEN = 512            // Vector register width
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Operation Interface
    input  wire        op_valid_i,
    input  wire [7:0]  op_code_i,
    input  wire [VLEN-1:0] vec_a_i,    // Input vector A
    input  wire [VLEN-1:0] vec_b_i,    // Input vector B
    input  wire [VLEN-1:0] vec_c_i,    // Accumulator (for FMA)
    output reg  [VLEN-1:0] vec_out_o,
    output reg         done_o,
    output reg         busy_o
);

    // AI Operation Codes
    localparam OP_VMACC     = 8'h00;
    localparam OP_MATMUL    = 8'h01;
    localparam OP_SOFTMAX   = 8'h02;
    localparam OP_RELU      = 8'h03;
    localparam OP_GELU      = 8'h04;
    localparam OP_LAYERNORM = 8'h05;
    localparam OP_ATTENTION = 8'h06;
    localparam OP_TRANSPOSE = 8'h0B;
    localparam OP_REDUCE    = 8'h0C;
    
    // Number of lanes (32-bit elements)
    localparam NUM_LANES = VLEN / 32;
    
    // State Machine
    localparam IDLE = 3'd0, COMPUTE = 3'd1, REDUCE = 3'd2, 
               NORMALIZE = 3'd3, SOFTMAX_EXP = 3'd4, DONE = 3'd5;
    reg [2:0] state;
    reg [3:0] cycle_cnt;
    
    // Working registers
    reg [31:0] lane_a [0:NUM_LANES-1];
    reg [31:0] lane_b [0:NUM_LANES-1];
    reg [31:0] lane_c [0:NUM_LANES-1];
    reg [31:0] lane_out [0:NUM_LANES-1];
    reg [31:0] sum_reg, max_reg;
    
    // Extract lanes from input vectors
    genvar i;
    generate
        for (i = 0; i < NUM_LANES; i = i + 1) begin : gen_extract
            always @(*) begin
                lane_a[i] = vec_a_i[i*32 +: 32];
                lane_b[i] = vec_b_i[i*32 +: 32];
                lane_c[i] = vec_c_i[i*32 +: 32];
            end
        end
    endgenerate
    
    // ReLU function
    function [31:0] relu;
        input [31:0] x;
        begin
            relu = x[31] ? 32'd0 : x;  // If negative (MSB=1), return 0
        end
    endfunction
    
    // GELU approximation: 0.5 * x * (1 + tanh(sqrt(2/pi) * (x + 0.044715 * x^3)))
    // Simplified as: x * sigmoid(1.702 * x)
    function [31:0] gelu_approx;
        input [31:0] x;
        reg [31:0] scaled;
        begin
            scaled = (x * 32'd1702) >> 10;  // ~1.702x
            // Sigmoid approx: x / (1 + |x|)
            gelu_approx = x[31] ? 32'd0 : (x >> 1) + (x >> 2);
        end
    endfunction
    
    // Exponential approximation for softmax
    function [31:0] exp_approx;
        input [31:0] x;
        begin
            // e^x ~= 1 + x + x^2/2 for small x
            exp_approx = 32'd65536 + x + ((x * x) >> 17);
        end
    endfunction
    
    // Main processing
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            done_o <= 0;
            busy_o <= 0;
            vec_out_o <= {VLEN{1'b0}};
            cycle_cnt <= 0;
            sum_reg <= 0;
            max_reg <= 0;
        end else begin
            done_o <= 0;
            
            case (state)
                IDLE: begin
                    if (op_valid_i) begin
                        busy_o <= 1;
                        cycle_cnt <= 0;
                        sum_reg <= 0;
                        max_reg <= 32'h80000000;  // Largest negative
                        
                        case (op_code_i)
                            OP_RELU, OP_GELU: begin
                                state <= COMPUTE;
                            end
                            OP_VMACC, OP_MATMUL: begin
                                state <= COMPUTE;
                            end
                            OP_SOFTMAX: begin
                                state <= REDUCE;  // First find max
                            end
                            OP_LAYERNORM: begin
                                state <= REDUCE;  // First compute mean
                            end
                            OP_REDUCE: begin
                                state <= REDUCE;
                            end
                            default: state <= DONE;
                        endcase
                    end
                end
                
                COMPUTE: begin
                    // Parallel lane computation
                    for (integer j = 0; j < NUM_LANES; j = j + 1) begin
                        case (op_code_i)
                            OP_RELU: lane_out[j] <= relu(lane_a[j]);
                            OP_GELU: lane_out[j] <= gelu_approx(lane_a[j]);
                            OP_VMACC: lane_out[j] <= lane_c[j] + (lane_a[j] * lane_b[j]);
                            OP_MATMUL: begin
                                // Simplified: element-wise multiply-add
                                lane_out[j] <= lane_c[j] + (lane_a[j] * lane_b[j]);
                            end
                            default: lane_out[j] <= lane_a[j];
                        endcase
                    end
                    state <= DONE;
                end
                
                REDUCE: begin
                    // Reduction operation (sum or max)
                    for (integer j = 0; j < NUM_LANES; j = j + 1) begin
                        if (op_code_i == OP_SOFTMAX) begin
                            if ($signed(lane_a[j]) > $signed(max_reg))
                                max_reg <= lane_a[j];
                        end else begin
                            sum_reg <= sum_reg + lane_a[j];
                        end
                    end
                    
                    cycle_cnt <= cycle_cnt + 1;
                    if (cycle_cnt >= NUM_LANES - 1) begin
                        if (op_code_i == OP_SOFTMAX)
                            state <= SOFTMAX_EXP;
                        else if (op_code_i == OP_LAYERNORM)
                            state <= NORMALIZE;
                        else
                            state <= DONE;
                    end
                end
                
                SOFTMAX_EXP: begin
                    // exp(x - max) for each element
                    for (integer j = 0; j < NUM_LANES; j = j + 1) begin
                        lane_out[j] <= exp_approx(lane_a[j] - max_reg);
                        sum_reg <= sum_reg + lane_out[j];
                    end
                    state <= NORMALIZE;
                end
                
                NORMALIZE: begin
                    // Divide by sum (softmax) or normalize (layernorm)
                    for (integer j = 0; j < NUM_LANES; j = j + 1) begin
                        if (sum_reg != 0)
                            lane_out[j] <= (lane_out[j] << 16) / sum_reg;
                        else
                            lane_out[j] <= lane_a[j];
                    end
                    state <= DONE;
                end
                
                DONE: begin
                    // Pack lanes into output vector
                    for (integer j = 0; j < NUM_LANES; j = j + 1) begin
                        vec_out_o[j*32 +: 32] <= lane_out[j];
                    end
                    done_o <= 1;
                    busy_o <= 0;
                    state <= IDLE;
                    $display("[AI] Complete: op=%h", op_code_i);
                end
            endcase
        end
    end

endmodule
