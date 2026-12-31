// Testbench for the full chip rtl/nxd1_soc.v: runs the compiled demo (rtl/soc/nxd1_demo.c) from ROM, decodes the console serial line,
// and checks every printed word, the GPIO pins, the watchdog reset and the final halt.
module tb_nxd1_soc;
    localparam DIV = 4;
    reg clk = 0, rst = 1; reg [7:0] gin = 8'h3C; wire [7:0] gout; wire sl, tx, halted, trap, ovf, ddone;
    nxd1_soc #(.UART_DIV(DIV))
        dut (.clk(clk), .rst(rst), .gpio_in(gin), .gpio_out(gout), .uart_tx(tx), .halted(halted), .trap(trap), .sleeping(sl), .con_overflow(ovf), .dma_done(ddone));
    always #5 clk = ~clk;
    integer slept_cycles = 0; always @(posedge clk) if (sl) slept_cycles = slept_cycles + 1;
    // serial receiver
    reg [7:0] ch; integer n = 0, errs = 0, lines = 0, pos = 0; reg [8*9-1:0] line;
    reg [31:0] want [0:13]; reg [31:0] got;
    initial begin
        want[0] = 32'h4e584431; want[1] = 1; want[2] = 0; want[3] = 32'h2a; want[4] = 32'h8e; want[5] = 32'h6; want[6] = 32'hcbf43926; want[7] = 32'h94; want[8] = 1; want[9] = 32'h3c;
        want[10] = 32'h4e584431; want[11] = 1; want[12] = 0; want[13] = 32'h57445421;   // banner, self-test, demo, watchdog reset, banner again, self-test, WDT message
        #100 rst = 0;
    end
    function [3:0] hexv(input [7:0] c); hexv = (c >= 8'h61) ? c - 8'h57 : c - 8'h30; endfunction
    initial begin : rx
        integer b;
        forever begin
            @(negedge tx);
            repeat (DIV + DIV/2) @(posedge clk);
            ch = 0;
            for (b = 0; b < 8; b = b + 1) begin ch[b] = tx; repeat (DIV) @(posedge clk); end
            if (ch == 8'h0A) begin
                if (lines < 14) begin
                    if (got !== want[lines]) begin errs = errs + 1; $display("FAIL line %0d: got %h want %h", lines, got, want[lines]); end
                end
                lines = lines + 1; pos = 0; got = 0;
            end else begin got = {got[27:0], hexv(ch)}; pos = pos + 1; end
        end
    end
    initial begin
        #4000000;
        if (lines < 14 || errs || !halted || trap || ovf) begin
            $display("FAIL nxd1_soc: lines=%0d errs=%0d halted=%b trap=%b overflow=%b gpio=%h", lines, errs, halted, trap, ovf, gout); $finish;
        end
    end
    always @(posedge clk) if (halted && lines >= 14 && !rst) begin
        if (errs == 0 && gout == 8'hA5 && !trap && !ovf && dut.wd_seen && slept_cycles > 100) $display("PASS nxd1_soc: firmware self-test, banner, demo (crc32, dma, mac4, gpio), watchdog reset and reboot, wfi sleep, halt");
        else $display("FAIL nxd1_soc: errs=%0d gpio=%h wd=%b ovf=%b trap=%b", errs, gout, dut.wd_seen, ovf, trap);
        $finish;
    end
endmodule
