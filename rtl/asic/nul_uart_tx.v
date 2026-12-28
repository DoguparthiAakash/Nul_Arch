// NUL-UART-TX: task-specific engine, one job: send bytes as 8N1 serial. Specified, simulated. Transmit only (no receiver yet).
// start with a byte while !busy; busy stays high until the stop bit has been sent. DIV = clocks per bit.
module nul_uart_tx #(parameter DIV = 16) (
    input clk, input rst, input start, input [7:0] data, output busy, output tx
);
    reg [9:0] sh; reg [3:0] bits; reg [15:0] bc;
    assign busy = bits != 0;
    assign tx = busy ? sh[0] : 1'b1;
    always @(posedge clk) begin
        if (rst) begin bits <= 0; bc <= 0; sh <= 10'h3FF; end
        else if (!busy) begin if (start) begin sh <= {1'b1, data, 1'b0}; bits <= 10; bc <= DIV - 1; end end
        else if (bc == 0) begin sh <= {1'b1, sh[9:1]}; bits <= bits - 1; bc <= DIV - 1; end
        else bc <= bc - 1;
    end
endmodule
