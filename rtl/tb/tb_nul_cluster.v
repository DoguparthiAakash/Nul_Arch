// Cluster scenarios: demand-driven power, core loss (incl. leader), multi-loss. Prints PASS/FAIL.
`timescale 1ns/1ps
module tb_nul_cluster;
    localparam N = 4, NJ = 6, XLEN = 32;
    reg clk = 0, rst_n = 0, start = 0;
    reg [2*N-1:0] classes = {2'd1, 2'd2, 2'd2, 2'd3};   // core0 high, core1 medium, core2 medium, core3 low
    reg [N-1:0] dead = 0, hot = 0;
    reg [NJ*XLEN-1:0] job_n;
    wire [NJ*XLEN-1:0] res; wire [NJ-1:0] jd; wire all_done; wire [N-1:0] pwr, on_mask, failed, busy; wire [3:0] leader; wire lv;
    nul_cluster #(.N(N), .XLEN(XLEN), .NJ(NJ)) dut(.clk(clk), .rst_n(rst_n), .classes(classes), .dead(dead), .hot(hot), .job_n(job_n),
        .start(start), .job_res(res), .job_done(jd), .all_done(all_done), .pwr_en(pwr), .on_mask(on_mask), .failed(failed),
        .leader(leader), .leader_valid(lv), .busy_o(busy));
    always #5 clk = ~clk;
    reg hotbusy = 0; always @(posedge clk) if (|(hot & busy)) hotbusy = 1;
    integer errs = 0, cyc, pcyc, t, j, n, exp;
    reg [N-1:0] lead_seen;
    task reset_all; begin rst_n = 0; start = 0; dead = 0; hot = 0; repeat (3) @(posedge clk); rst_n = 1; repeat (2) @(posedge clk); end endtask
    task run(input integer maxc, input integer kill_at, input [N-1:0] kmask); begin
        cyc = 0; pcyc = 0; start = 1;
        while (!all_done && cyc < maxc) begin
            @(posedge clk); cyc = cyc + 1;
            pcyc = pcyc + pwr[0] + pwr[1] + pwr[2] + pwr[3];
            if (cyc == kill_at) dead = kmask;
        end
    end endtask
    task verify(input [127:0] name, input integer expect_failed_cnt); begin
        for (j = 0; j < NJ; j = j + 1) begin
            n = job_n[j*XLEN +: XLEN]; exp = n*(n+1)/2;
            if (res[j*XLEN +: XLEN] !== exp) begin errs = errs + 1; $display("FAIL %0s job%0d got %0d exp %0d", name, j, res[j*XLEN +: XLEN], exp); end
        end
        if (!all_done) begin errs = errs + 1; $display("FAIL %0s not all done in time", name); end
        t = failed[0] + failed[1] + failed[2] + failed[3];
        if (t != expect_failed_cnt) begin errs = errs + 1; $display("FAIL %0s failed cores %0d exp %0d", name, t, expect_failed_cnt); end
        $display("%0s: cycles=%0d powered_core_cycles=%0d (always-on baseline %0d) failed=%b leader=%0d", name, cyc, pcyc, N*cyc, failed, leader);
    end endtask
    initial begin
        job_n = {32'd15, 32'd12, 32'd8, 32'd5, 32'd20, 32'd10};
        reset_all; run(4000, -1, 0); verify("normal      ", 0);
        reset_all; run(4000, 40, 4'b0001); verify("kill high   ", 1);
        reset_all; run(4000, 20, 4'b0010); if (leader == 1) begin errs = errs + 1; $display("FAIL dead medium core still leader"); end
        verify("kill leader  ", 1);
        reset_all; run(8000, 40, 4'b0111); verify("kill 3 of 4  ", 3);
        reset_all; hot = 4'b0001; run(4000, -1, 0); verify("core0 hot   ", 0);
        reset_all; hot = 4'b0010; run(4000, -1, 0); verify("leader hot  ", 0);
        if (hotbusy) begin errs = errs + 1; $display("FAIL a hot core was given a job"); end
        reset_all; job_n = {32'd1, 32'd1, 32'd1, 32'd1, 32'd1, 32'd1}; run(4000, -1, 0);
        $display("light load: powered_core_cycles=%0d vs always-on %0d", pcyc, N*cyc);
        if (errs == 0) $display("PASS nul_cluster: all scenarios"); else $display("FAIL nul_cluster: %0d errors", errs);
        $finish;
    end
endmodule
