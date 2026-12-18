// Self-checking testbench for nxd0_chip: the ROM program writes Fibonacci numbers to GPIO.
`timescale 1ns/1ps
module tb_nxd0_chip;
    parameter XLEN = 32;
    reg clk = 0, rst = 1;
    reg  [2:0] dbg_sel = 0;
    wire [XLEN-1:0] pc, dbg_reg, gpio_out;
    nxd0_chip #(.XLEN(XLEN)) dut (.clk(clk), .rst(rst), .dbg_sel(dbg_sel), .pc(pc), .dbg_reg(dbg_reg), .gpio_out(gpio_out));
    always #5 clk = ~clk;

    reg [XLEN-1:0] a, b, e, last;
    integer n, errs, cyc;
    initial begin
        a = 1; b = 1; last = 0; n = 0; errs = 0; cyc = 0;
        repeat (2) @(posedge clk);
        rst <= 0;
    end
    always @(posedge clk) if (!rst) begin
        cyc = cyc + 1;
        #1;
        if (gpio_out !== last) begin
            e = a + b;
            if (gpio_out !== e) begin errs = errs + 1; $display("MISMATCH change %0d: got %0d expected %0d", n, gpio_out, e); end
            a = b; b = e; last = gpio_out; n = n + 1;
        end
        if (n == 12 || cyc > 3000) begin
            if (errs == 0 && n == 12) $display("PASS XLEN=%0d: 12 Fibonacci GPIO updates, last=%0d, %0d cycles", XLEN, last, cyc);
            else $display("FAIL XLEN=%0d: %0d updates, %0d errors", XLEN, n, errs);
            $finish;
        end
    end
endmodule
