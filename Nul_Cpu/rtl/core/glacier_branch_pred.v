/*
 * Module: glacier_branch_pred
 * Description: Bimodal Branch Predictor (Standard 2-bit Saturating Counters)
 */
module glacier_branch_pred #(
    parameter TABLE_SIZE = 256,
    parameter ADDR_WIDTH = 32
)(
    input  wire clk,
    input  wire rst_n,

    // Prediction Interface (IF Stage)
    input  wire [ADDR_WIDTH-1:0] fetch_pc_i,
    output wire                  predict_taken_o,
    output wire [ADDR_WIDTH-1:0] predict_target_o,

    // Update Interface (EX Stage - Resolution)
    input  wire                  update_en_i,
    input  wire [ADDR_WIDTH-1:0] update_pc_i,
    input  wire                  actual_taken_i,
    input  wire [ADDR_WIDTH-1:0] actual_target_i
);
    // 2-bit counter states... (as before)
    reg [1:0] bht [0:TABLE_SIZE-1];
    reg [ADDR_WIDTH-1:0] btb [0:TABLE_SIZE-1]; // Branch Target Buffer
    reg [ADDR_WIDTH-1:0] tags [0:TABLE_SIZE-1]; // Tag to verify PC match

    integer reset_index;

    wire [$clog2(TABLE_SIZE)-1:0] fetch_idx  = fetch_pc_i[$clog2(TABLE_SIZE)+1:2];
    wire [$clog2(TABLE_SIZE)-1:0] update_idx = update_pc_i[$clog2(TABLE_SIZE)+1:2];

    // Hit logic - ensure non-X propagation
    wire btb_hit = (tags[fetch_idx] == fetch_pc_i) && (fetch_pc_i !== 32'hXXXXXXXX);
    assign predict_taken_o = (btb_hit === 1'b1) ? bht[fetch_idx][1] : 1'b0;
    assign predict_target_o = btb_hit ? btb[fetch_idx] : {ADDR_WIDTH{1'b0}};

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            for (reset_index = 0; reset_index < TABLE_SIZE; reset_index = reset_index + 1) begin
                bht[reset_index] <= 2'b01;
                btb[reset_index] <= {ADDR_WIDTH{1'b0}};
                tags[reset_index] <= {ADDR_WIDTH{1'b1}};
            end
        end else if (update_en_i) begin
            // Update direction
            case (bht[update_idx])
                2'b00: bht[update_idx] <= actual_taken_i ? 2'b01 : 2'b00;
                2'b01: bht[update_idx] <= actual_taken_i ? 2'b10 : 2'b00;
                2'b10: bht[update_idx] <= actual_taken_i ? 2'b11 : 2'b01;
                2'b11: bht[update_idx] <= actual_taken_i ? 2'b11 : 2'b10;
            endcase
            // Update target and tag
            if (actual_taken_i) begin
                btb[update_idx] <= actual_target_i;
                tags[update_idx] <= update_pc_i;
            end
        end
    end

endmodule
