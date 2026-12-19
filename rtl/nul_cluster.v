// NUL-CLUSTER v0.1 (behavioral, simulation only): N cores + NUL-PHM + a hardware job scheduler.
// Demonstrates demand-driven power and survival of core loss. Each job computes sum(1..n) on a core.
// - demand = jobs not yet done (capped at N): PHM powers only that many cores (leader always on).
// - a core that dies (heartbeat stops) is marked failed by NUL-PHM; its job returns to the pool and is re-run on a survivor.
// Limits: heartbeat is modeled (hb = clock-enabled & not dead); scheduler is behavioral; per-core RAM is private;
// jobs restart from scratch (no checkpointing); leader has no extra duties yet.
module nul_icg(input clk, input en, output gclk);
    reg l; always @* if (!clk) l = en;
    assign gclk = clk & l;
endmodule

module nul_cluster #(parameter N = 4, XLEN = 32, NJ = 6) (
    input clk, input rst_n, input [2*N-1:0] classes, input [N-1:0] dead, input [N-1:0] hot,
    input [NJ*XLEN-1:0] job_n, input start,
    output [NJ*XLEN-1:0] job_res, output [NJ-1:0] job_done, output all_done,
    output [N-1:0] pwr_en, output [N-1:0] on_mask, output [N-1:0] failed, output [3:0] leader, output leader_valid,
    output [N-1:0] busy_o);
    function [31:0] rom(input [7:0] a);
        reg [31:0] w;
        begin
            case (a)
            0: w = 32'h00002083;
            1: w = 32'h00000113;
            2: w = 32'h00110133;
            3: w = 32'hfff08093;
            4: w = 32'hfe009ce3;
            5: w = 32'h00202223;
            6: w = 32'h00100193;
            7: w = 32'h00302423;
            8: w = 32'h0000006f;
            default: w = 32'h0000006f;
            endcase
            rom = w;
        end
    endfunction

    reg [NJ-1:0] js_done, js_run;           // pending = ~done & ~run
    reg [NJ*XLEN-1:0] res;
    reg [N-1:0] busy, rstc;
    reg [3:0] jid [0:N-1];
    reg [XLEN-1:0] ram [0:N*8-1];
    wire [N-1:0] hb, cen, iso, healthy; wire [N-1:0] gclk;
    wire [N-1:0] we; wire [XLEN-1:0] pc [0:N-1], da [0:N-1], dw [0:N-1], dr [0:N-1];
    reg [3:0] demand;
    integer c, j, i2;
    always @* begin
        c = 0; for (j = 0; j < NJ; j = j + 1) if (!js_done[j]) c = c + 1;
        demand = start ? (c > N ? N : c) : 0;
    end
    assign hb = cen & ~dead;
    nul_phm #(.N(N), .HB_TIMEOUT(24), .WAKE_CYCLES(3), .SLEEP_HOLD(4)) phm (.clk(clk), .rst_n(rst_n), .core_class(classes), .hb(hb),
        .fault_in({N{1'b0}}), .hot(hot), .keep(busy), .demand(demand), .pwr_en(pwr_en), .iso(iso), .clk_en(cen), .healthy(healthy),
        .on_mask(on_mask), .failed(failed), .leader(leader), .leader_valid(leader_valid));
    genvar g;
    generate for (g = 0; g < N; g = g + 1) begin : core
        nul_icg icg(.clk(clk), .en(cen[g] & ~dead[g]), .gclk(gclk[g]));
        wire [31:0] ins = rom(pc[g][9:2]);
        assign dr[g] = ram[g*8 + da[g][4:2]];
        nulmini #(.XLEN(XLEN)) cpu(.clk(gclk[g]), .rst(rstc[g]), .inst(ins), .pc(pc[g]), .dmem_addr(da[g]),
            .dmem_wdata(dw[g]), .dmem_we(we[g]), .dmem_rdata(dr[g]), .dbg_sel(3'd0), .dbg_reg());
    end endgenerate

    reg [NJ-1:0] dn, rn; integer k, i, jj; reg taken;
    always @(posedge clk) begin
        if (!rst_n) begin
            js_done <= 0; js_run <= 0; busy <= 0; rstc <= 0; res <= 0;
        end else begin
            dn = js_done; rn = js_run;
            for (i = 0; i < N; i = i + 1) begin
                rstc[i] <= 1'b0;
                if (busy[i]) begin
                    if (failed[i]) begin busy[i] <= 1'b0; rn[jid[i]] = 1'b0; end          // job returns to pool
                    else if (cen[i] && !dead[i] && !rstc[i]) begin
                        if (we[i]) ram[i*8 + da[i][4:2]] <= dw[i];
                        if (ram[i*8 + 2] == 1) begin
                            res[jid[i]*XLEN +: XLEN] <= ram[i*8 + 1];
                            dn[jid[i]] = 1'b1; rn[jid[i]] = 1'b0; busy[i] <= 1'b0;
                        end
                    end
                end else if (start && on_mask[i] && !failed[i] && !dead[i] && !hot[i]) begin
                    taken = 0;
                    for (jj = 0; jj < NJ; jj = jj + 1)
                        if (!taken && !dn[jj] && !rn[jj]) begin
                            taken = 1; rn[jj] = 1'b1; jid[i] <= jj;
                            ram[i*8 + 0] <= job_n[jj*XLEN +: XLEN]; ram[i*8 + 1] <= 0; ram[i*8 + 2] <= 0;
                            rstc[i] <= 1'b1; busy[i] <= 1'b1;
                        end
                end
            end
            js_done <= dn; js_run <= rn;
        end
    end
    assign job_res = res; assign job_done = js_done; assign all_done = &js_done; assign busy_o = busy;
endmodule
