// 64-bit Program Counter
// Resets to a specific boot address
// Writes on positive clock edge if enabled

`ifndef PROGRAM_COUNTER_V
`define PROGRAM_COUNTER_V

module program_counter (
    input clk,
    input rst,
    input write_enable,
    input [63:0] next_pc,
    output reg [63:0] pc
);
    // Boot Address (Standard Nul/RISC-V entry point)
    parameter RESET_VECTOR = 64'h0000000080000000;

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            pc <= RESET_VECTOR;
        end else if (write_enable) begin
            pc <= next_pc;
        end
    end

endmodule

`endif // PROGRAM_COUNTER_V
