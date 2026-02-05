/*
 * Module: mac_unit
 * Description: Fundamental building block for NPU systolic array
 */
module mac_unit #(
    parameter DATA_WIDTH = 16
)(
    input  wire                  clk,
    input  wire                  rst_n,
    input  wire [DATA_WIDTH-1:0] a_in,
    input  wire [DATA_WIDTH-1:0] b_in,
    output reg  [DATA_WIDTH-1:0] a_out,
    output reg  [DATA_WIDTH-1:0] b_out,
    output reg  [DATA_WIDTH-1:0] c_out,  // Accumulator
    input  wire                  clear
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            a_out <= 0;
            b_out <= 0;
            c_out <= 0;
        end else begin
            // Shift inputs
            a_out <= a_in;
            b_out <= b_in;
            
            // Multiply and Accumulate
            if (clear)
                c_out <= a_in * b_in;
            else
                c_out <= c_out + (a_in * b_in);
        end
    end

endmodule
