// Hysteresis: demand dips shorter than SLEEP_HOLD must not power a core down and up again.
`timescale 1ns/1ps
module tb_nul_phm_hyst;
    localparam N = 2;
    reg clk = 0, rst_n = 0; reg [3:0] demand = 0; reg [N-1:0] hot = 0;
    wire [N-1:0] p0, i0, c0, h0, m0, f0, p1, i1, c1, h1, m1, f1; wire [3:0] l0, l1; wire v0, v1;
    wire [N-1:0] hb = c0 | c1;   // heartbeat while clocked (each DUT sees its own clk_en)
    reg [2*N-1:0] cls = {2'd2, 2'd3};
    nul_phm #(.N(N), .HB_TIMEOUT(64), .WAKE_CYCLES(2), .SLEEP_HOLD(0)) a(.clk(clk), .rst_n(rst_n), .core_class(cls), .hb(c0), .fault_in(2'b0), .hot(hot), .keep(2'b0), .demand(demand), .pwr_en(p0), .iso(i0), .clk_en(c0), .healthy(h0), .on_mask(m0), .failed(f0), .leader(l0), .leader_valid(v0));
    nul_phm #(.N(N), .HB_TIMEOUT(64), .WAKE_CYCLES(2), .SLEEP_HOLD(8)) b(.clk(clk), .rst_n(rst_n), .core_class(cls), .hb(c1), .fault_in(2'b0), .hot(hot), .keep(2'b0), .demand(demand), .pwr_en(p1), .iso(i1), .clk_en(c1), .healthy(h1), .on_mask(m1), .failed(f1), .leader(l1), .leader_valid(v1));
    always #5 clk = ~clk;
    integer wa = 0, wb = 0, k, errs = 0; reg pa = 0, pb = 0;
    always @(posedge clk) begin pa <= p0[0]; pb <= p1[0]; if (p0[0] && !pa) wa = wa + 1; if (p1[0] && !pb) wb = wb + 1; end
    initial begin
        repeat (3) @(posedge clk); rst_n = 1; repeat (3) @(posedge clk);
        for (k = 0; k < 4; k = k + 1) begin demand = 2; repeat (12) @(posedge clk); demand = 1; repeat (4) @(posedge clk); end
        demand = 0; repeat (30) @(posedge clk);
        $display("power-up events for the second core: no hold %0d, hold 8 cycles %0d", wa, wb);
        if (!(wb < wa && wb >= 1)) begin errs = errs + 1; $display("FAIL hysteresis did not reduce wake events"); end
        if (p1 !== 2'b00 && p1[0]) begin errs = errs + 1; $display("FAIL core did not finally sleep"); end
        // thermal: hot high core is not chosen for extra work
        hot = 2'b01; demand = 2; repeat (20) @(posedge clk);
        if (m1[0]) begin errs = errs + 1; $display("FAIL hot core was powered for new work"); end
        if (errs == 0) $display("PASS nul_phm hysteresis and thermal"); else $display("FAIL nul_phm hysteresis: %0d", errs);
        $finish;
    end
endmodule
