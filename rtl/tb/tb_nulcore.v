// Testbench for rtl/nulcore.v: 256 KiB unified memory at 0x80000000 loaded from a hex file; runs until halt;
// dumps retired count, loop-backs, trap, pc, 32 registers and every memory word for tools/cosim_nulcore.py.
module tb_nulcore;
    reg clk = 0, rst = 1;
    wire [31:0] ia, id, da, dw, dr; wire [3:0] we; wire halted, trap; wire [31:0] retired, lb;
    reg [31:0] mem [0:65535];
    integer i, f, maxc; reg [1023:0] memf, outf;
    assign id = mem[(ia - 32'h8000_0000) >> 2];
    assign dr = mem[(da - 32'h8000_0000) >> 2];
    nulcore dut(.clk(clk), .rst(rst), .imem_addr(ia), .imem_data(id), .dmem_addr(da), .dmem_wdata(dw), .dmem_we(we),
                .dmem_rdata(dr), .halted(halted), .trap(trap), .retired(retired), .loopbacks(lb));
    always @(posedge clk) if (!rst) begin
        if (we[0]) mem[(da - 32'h8000_0000) >> 2][7:0]   <= dw[7:0];
        if (we[1]) mem[(da - 32'h8000_0000) >> 2][15:8]  <= dw[15:8];
        if (we[2]) mem[(da - 32'h8000_0000) >> 2][23:16] <= dw[23:16];
        if (we[3]) mem[(da - 32'h8000_0000) >> 2][31:24] <= dw[31:24];
    end
    initial begin
        if (!$value$plusargs("mem=%s", memf)) $finish;
        if (!$value$plusargs("out=%s", outf)) $finish;
        if (!$value$plusargs("max=%d", maxc)) maxc = 2000000;
        $readmemh(memf, mem);
        for (i = 0; i < 32; i = i + 1) dut.rf[i] = 0;
        repeat (2) begin #1 clk = 1; #1 clk = 0; end
        rst = 0;
        i = 0;
        while (!halted && i < maxc) begin #1 clk = 1; #1 clk = 0; i = i + 1; end
        f = $fopen(outf, "w");
        $fdisplay(f, "%0d %0d %0d %0d %0d", retired, lb, trap, halted, dut.pc);
        for (i = 0; i < 32; i = i + 1) $fdisplay(f, "%h", dut.rf[i]);
        for (i = 0; i < 65536; i = i + 1) $fdisplay(f, "%h", mem[i]);
        $fclose(f); $finish;
    end
endmodule
