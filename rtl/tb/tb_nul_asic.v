// Testbench for the task-specific engines: DMA copy, CRC-32 (check value of "123456789" = CBF43926), watchdog expiry and kick.
`timescale 1ns/1ps
module tb_nul_asic;
    reg clk = 0, rst = 1; always #5 clk = ~clk;
    reg sel_c = 0, sel_w = 0, sel_d = 0, we = 0; reg [3:0] addr = 0; reg [31:0] wdata = 0;
    wire [31:0] rd_c, rd_w, rd_d; wire wd_reset;
    wire m_req, m_we, irq; wire [31:0] m_addr, m_wdata; reg [31:0] mem [0:63]; wire [31:0] m_rdata = mem[m_addr[7:2]];
    nul_crc32 crc (.clk(clk), .rst(rst), .sel(sel_c), .we(we), .addr(addr), .wdata(wdata), .rdata(rd_c));
    nul_wdt   wdt (.clk(clk), .rst(rst), .sel(sel_w), .we(we), .addr(addr), .wdata(wdata), .rdata(rd_w), .reset_req(wd_reset));
    nul_dma   dma (.clk(clk), .rst(rst), .sel(sel_d), .we(we), .addr(addr), .wdata(wdata), .rdata(rd_d),
                   .m_req(m_req), .m_addr(m_addr), .m_we(m_we), .m_wdata(m_wdata), .m_rdata(m_rdata), .irq(irq));
    always @(posedge clk) if (m_we) mem[m_addr[7:2]] <= m_wdata;
    integer i, fails = 0;
    task wr(input [2:0] dev, input [3:0] a, input [31:0] d); begin
        @(negedge clk); sel_c = dev[0]; sel_w = dev[1]; sel_d = dev[2]; we = 1; addr = a; wdata = d; @(negedge clk); sel_c = 0; sel_w = 0; sel_d = 0; we = 0; end endtask
    task check(input ok, input [8*40-1:0] what); begin if (!ok) begin fails = fails + 1; $display("FAIL: %0s", what); end end endtask
    initial begin
        for (i = 0; i < 64; i = i + 1) mem[i] = 32'h1000 + i * 7;
        repeat (3) @(negedge clk); rst = 0;
        // DMA: copy 10 words from word 2 to word 30
        wr(3'b100, 4'h0, 32'h8); wr(3'b100, 4'h4, 32'h78); wr(3'b100, 4'h8, 10); wr(3'b100, 4'hC, 1);
        @(negedge clk); check(m_req, "dma busy after start");
        wait (irq); @(negedge clk);
        for (i = 0; i < 10; i = i + 1) check(mem[30 + i] == 32'h1000 + (2 + i) * 7, "dma data");
        check(mem[29] == 32'h1000 + 29 * 7 && mem[40] == 32'h1000 + 40 * 7, "dma did not write outside the range");
        // CRC-32 of "123456789", byte by byte, then the same text as 2 words + 1 byte
        wr(3'b001, 4'h0, 1);
        for (i = 0; i < 9; i = i + 1) wr(3'b001, 4'hC, 8'h31 + i);
        addr = 4'h8; #1; check(rd_c == 32'hCBF43926, "crc32 check value"); addr = 0;
        wr(3'b001, 4'h0, 1); wr(3'b001, 4'h4, 32'h34333231); wr(3'b001, 4'h4, 32'h38373635); wr(3'b001, 4'hC, 8'h39);
        addr = 4'h8; #1; check(rd_c == 32'hCBF43926, "crc32 word path"); addr = 0;
        // watchdog: expires without kicks, survives with kicks
        wr(3'b010, 4'h4, 20); wr(3'b010, 4'h0, 1);
        for (i = 0; i < 10; i = i + 1) begin repeat (8) @(negedge clk); wr(3'b010, 4'h8, 1); end
        check(!wd_reset, "watchdog kicked, no reset");
        repeat (40) @(negedge clk); check(wd_reset, "watchdog expired, reset requested");
        wr(3'b010, 4'hC, 1); @(negedge clk); check(!wd_reset, "watchdog cleared");
        if (fails == 0) $display("PASS nul_asic: dma, crc32, watchdog"); else $display("FAIL nul_asic: %0d", fails);
        $finish;
    end
endmodule
