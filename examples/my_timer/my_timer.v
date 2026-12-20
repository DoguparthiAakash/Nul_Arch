// Example block for the "Build your own chip" guide: a loadable down-counter with a one-cycle "done" pulse.
// Style rules used across NUL RTL: one clock, synchronous active-high reset, no latches, parameters for widths.
module my_timer #(parameter W = 8) (
    input              clk,
    input              rst,
    input              load,        // load `value` and start counting
    input      [W-1:0] value,
    output reg [W-1:0] count,
    output reg         done         // high for one cycle when the count reaches 0
);
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            count <= {W{1'b0}};
        end else if (load) begin
            count <= value;
        end else if (count != {W{1'b0}}) begin
            count <= count - 1'b1;
            if (count == {{(W-1){1'b0}}, 1'b1}) done <= 1'b1;
        end
    end
endmodule
