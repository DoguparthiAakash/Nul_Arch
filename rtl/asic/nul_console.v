// NUL-CONSOLE: task-specific engine, one job: print 32-bit words as text. Each word written becomes 8 hex digits and a newline on a serial line.
// NULCC's print() is swp r, [r28], 4: a store, so the core never waits. A small FIFO absorbs bursts; if it is full the word is dropped and
// overflow stays set until reset (the core has no stall input yet). Specified, simulated.
module nul_console #(parameter DIV = 16, parameter AW = 3) (
    input clk, input rst, input wr, input [31:0] wdata, output tx, output reg overflow
);
    reg [31:0] q [0:(1<<AW)-1]; reg [AW:0] rp, wp; reg [31:0] cur; reg [3:0] idx; reg act;
    wire full = (wp - rp) == (1 << AW), empty = wp == rp;
    wire ubusy; reg ustart; reg [7:0] ud;
    wire [3:0] nib = cur[31 - 4*idx -: 4];
    nul_uart_tx #(.DIV(DIV)) u (.clk(clk), .rst(rst), .start(ustart), .data(ud), .busy(ubusy), .tx(tx));
    always @* begin
        ustart = act && !ubusy;
        ud = (idx == 8) ? 8'h0A : (nib < 10) ? 8'h30 + nib : 8'h57 + nib;   // '0'.. or 'a'..
    end
    always @(posedge clk) begin
        if (rst) begin rp <= 0; wp <= 0; act <= 0; idx <= 0; cur <= 0; overflow <= 0; end
        else begin
            if (wr) begin if (full) overflow <= 1; else begin q[wp[AW-1:0]] <= wdata; wp <= wp + 1; end end
            if (!act) begin if (!empty) begin cur <= q[rp[AW-1:0]]; rp <= rp + 1; idx <= 0; act <= 1; end end
            else if (ustart) begin if (idx == 8) act <= 0; else idx <= idx + 1; end
        end
    end
endmodule
