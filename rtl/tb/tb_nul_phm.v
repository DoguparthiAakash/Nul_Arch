// Self-checking scenarios for nul_phm: demand scaling, core failure, leader failure, total failure.
`timescale 1ns/1ps
module tb_nul_phm;
    localparam N = 4;
    reg clk = 0, rst_n = 0;
    reg [2*N-1:0] classes;
    reg [N-1:0] hb_en = 0, fault_in = 0;      // hb_en[i]=1: core i sends heartbeats while powered
    reg [N-1:0] hb;
    reg [3:0] demand = 0;
    wire [N-1:0] pwr, iso, cen, healthy, on_mask, failed; wire [3:0] leader; wire lv;
    nul_phm #(.N(N), .HB_TIMEOUT(16), .WAKE_CYCLES(3)) dut (.clk(clk), .rst_n(rst_n), .core_class(classes), .hb(hb), .fault_in(fault_in),
        .hot({N{1'b0}}), .keep({N{1'b0}}), .demand(demand), .pwr_en(pwr), .iso(iso), .clk_en(cen), .healthy(healthy), .on_mask(on_mask), .failed(failed),
        .leader(leader), .leader_valid(lv));
    always #5 clk = ~clk;
    integer cyc = 0, errs = 0, i;
    always @(posedge clk) begin
        cyc <= cyc + 1;
        for (i = 0; i < N; i = i + 1) hb[i] <= hb_en[i] && cen[i] && (cyc % 4 == 0);
    end
    task check(input [N-1:0] want_on, input [3:0] want_leader, input want_valid, input [511:0] name);
        begin
            repeat (60) @(posedge clk);
            if (on_mask !== want_on || (want_valid && leader !== want_leader) || lv !== want_valid) begin
                errs = errs + 1; $display("FAIL %0s: on=%b leader=%0d valid=%b (want on=%b leader=%0d valid=%b)", name, on_mask, leader, lv, want_on, want_leader, want_valid);
            end else $display("ok   %0s: on=%b leader=%0d", name, on_mask, leader);
            // invariants: ON cores are powered, unisolated, clocked; others are isolated and unclocked
            for (i = 0; i < N; i = i + 1) begin
                if (on_mask[i] && !(pwr[i] && !iso[i] && cen[i])) begin errs = errs + 1; $display("FAIL invariant: core %0d on but not powered/clocked", i); end
                if (!on_mask[i] && (cen[i] || !iso[i])) begin errs = errs + 1; $display("FAIL invariant: core %0d off but clock/iso wrong", i); end
            end
        end
    endtask
    initial begin
        classes = {2'd1, 2'd2, 2'd2, 2'd3};          // core0 high, core1 medium, core2 medium, core3 low
        hb_en = 4'b1111; hb = 0;
        repeat (3) @(posedge clk); rst_n = 1;
        demand = 1;  check(4'b0010, 1, 1, "demand 1: only the medium leader");
        demand = 3;  check(4'b0111, 1, 1, "demand 3: leader + high + medium");
        demand = 0;  check(4'b0010, 1, 1, "demand 0: leader only, rest asleep");
        demand = 4;  check(4'b1111, 1, 1, "demand 4: everything on");
        hb_en[0] = 0;                              // core 0 goes silent
        check(4'b1110, 1, 1, "core 0 silent -> removed, others keep running");
        fault_in[1] = 1; #1; fault_in[1] = 0;      // leader reports a fault
        check(4'b1100, 2, 1, "leader fault -> core 2 becomes leader");
        fault_in[2] = 1; #1; fault_in[2] = 0;
        check(4'b1000, 3, 1, "only the low core left -> it leads");
        fault_in[3] = 1; #1; fault_in[3] = 0;
        check(4'b0000, 0, 0, "all failed -> nothing on, no leader");
        if (errs == 0) $display("PASS nul_phm: all scenarios"); else $display("FAIL nul_phm: %0d errors", errs);
        $finish;
    end
endmodule
