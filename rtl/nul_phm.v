// NUL-PHM: Power and Health Manager for an N-core NUL-X cluster (Specified; behavioral, simulated only).
// Goals: (1) power only the cores the workload asks for, the rest are off and isolated; (2) every core reports
// health (heartbeat + fault flag); a silent or faulty core is removed from service, sticky, and its power is cut;
// (3) the manager always keeps a "leader" core alive: a healthy MEDIUM-class core is preferred, then HIGH, then LOW,
// lowest index first; if the leader fails the next one takes over; (4) extra cores are chosen high class first.
// Voltage regulation is NOT in this block (analog; see docs/architecture/NUL_RESILIENCE_POWER.md).
module nul_phm #(
    parameter N = 4,
    parameter HB_TIMEOUT = 32,     // cycles without a heartbeat before an ON core is declared failed
    parameter WAKE_CYCLES = 4,     // power-up settling time before clock/isolation release
    parameter SLEEP_HOLD = 0       // cycles a core stays ON after it stops being wanted (hysteresis, avoids wake thrash)
) (
    input              clk,
    input              rst_n,
    input  [2*N-1:0]   core_class,   // per core: 2'd1 low, 2'd2 medium, 2'd3 high (fused/config), 2'd0 = absent
    input  [N-1:0]     hb,           // heartbeat pulse from each core (1 cycle) while it is alive
    input  [N-1:0]     fault_in,     // immediate fault from monitors (parity/ECC/thermal/voltage); sticky here
    input  [N-1:0]     hot,          // over-temperature warning per core: not chosen for new work; a running job may finish
    input  [N-1:0]     keep,         // cores that must stay powered (running a job); never drained while healthy
    input  [3:0]       demand,       // number of cores the workload wants active (0..N); leader always stays on if any healthy
    output reg [N-1:0] pwr_en,       // power switch (header) enable
    output reg [N-1:0] iso,          // isolation clamp asserted while a core is not fully ON
    output reg [N-1:0] clk_en,       // clock enable (only when ON)
    output [N-1:0]     healthy,      // cores still trusted
    output [N-1:0]     on_mask,      // cores fully ON and released
    output [N-1:0]     failed,       // sticky failed
    output [3:0]       leader,       // index of leader core
    output             leader_valid
);
    localparam IDW = 4;
    reg [N-1:0] fail_q;
    assign failed = fail_q;
    function [1:0] cls(input [2*N-1:0] c, input integer i); cls = c[2*i +: 2]; endfunction

    wire [N-1:0] present_r;
    genvar pi;
    generate for (pi = 0; pi < N; pi = pi + 1) begin : pres
        assign present_r[pi] = (core_class[2*pi +: 2] != 2'd0);
    end endgenerate
    assign healthy = ~fail_q & present_r;

    // ---- leader: medium > high > low, lowest index first, healthy only
    reg [IDW-1:0] lead; reg lead_v;
    integer i, k;
    always @* begin
        lead = 0; lead_v = 0;
        for (k = 0; k < 3; k = k + 1)          // k=0 medium, 1 high, 2 low
            for (i = 0; i < N; i = i + 1)
                if (!lead_v && healthy[i] && cls(core_class, i) == (k == 0 ? 2'd2 : k == 1 ? 2'd3 : 2'd1)) begin
                    lead = i; lead_v = 1;
                end
    end
    assign leader = lead; assign leader_valid = lead_v;

    // ---- target set: leader + best other healthy cores (high, then medium, then low) up to demand
    reg [N-1:0] target; reg [N-1:0] picked; integer n, best, sc, bsc, cnt;
    always @* begin
        target = 0; picked = 0;
        if (lead_v) begin target[lead] = 1; picked[lead] = 1; end
        target = target | (keep & healthy); picked = picked | (keep & healthy);
        for (n = 1; n < N; n = n + 1) begin
            cnt = 0; for (i = 0; i < N; i = i + 1) cnt = cnt + picked[i];
            best = -1; bsc = 0;
            for (i = 0; i < N; i = i + 1) begin
                sc = !healthy[i] || picked[i] || hot[i] ? 0 : (cls(core_class, i) == 2'd3 ? 3 : cls(core_class, i) == 2'd2 ? 2 : 1);
                if (sc > bsc) begin bsc = sc; best = i; end
            end
            if (best >= 0 && cnt < demand) begin target[best] = 1; picked[best] = 1; end
        end
    end

    // ---- per-core power sequencing and health monitor
    localparam OFF = 2'd0, WAKE = 2'd1, ON = 2'd2, DRAIN = 2'd3;
    reg [1:0] st [0:N-1];
    reg [3:0] wcnt [0:N-1];
    reg [7:0] hcnt [0:N-1];
    reg [N-1:0] on_q; reg [7:0] sh [0:N-1];
    assign on_mask = on_q;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            fail_q <= 0; pwr_en <= 0; iso <= {N{1'b1}}; clk_en <= 0; on_q <= 0;
            for (i = 0; i < N; i = i + 1) begin st[i] <= OFF; wcnt[i] <= 0; hcnt[i] <= 0; sh[i] <= 0; end
        end else begin
            for (i = 0; i < N; i = i + 1) begin
                // health: sticky failure from fault flag or heartbeat timeout while ON
                if (fault_in[i] || (st[i] == ON && hcnt[i] >= HB_TIMEOUT)) fail_q[i] <= 1'b1;
                if (st[i] == ON) hcnt[i] <= hb[i] ? 8'd0 : hcnt[i] + 8'd1; else hcnt[i] <= 8'd0;
                if (fail_q[i] || !healthy[i]) begin                       // removed: cut clock, clamp, then power
                    clk_en[i] <= 0; iso[i] <= 1; pwr_en[i] <= 0; on_q[i] <= 0; st[i] <= OFF;
                end else case (st[i])
                    OFF:   if (target[i]) begin pwr_en[i] <= 1; iso[i] <= 1; wcnt[i] <= 0; st[i] <= WAKE; end
                    WAKE:  begin
                               if (!target[i]) begin pwr_en[i] <= 0; st[i] <= OFF; end
                               else if (wcnt[i] == WAKE_CYCLES) begin iso[i] <= 0; clk_en[i] <= 1; on_q[i] <= 1; st[i] <= ON; end
                               else wcnt[i] <= wcnt[i] + 1;
                           end
                    ON:    if (target[i]) sh[i] <= 0;
                           else if (sh[i] >= SLEEP_HOLD) begin clk_en[i] <= 0; on_q[i] <= 0; iso[i] <= 1; st[i] <= DRAIN; sh[i] <= 0; end
                           else sh[i] <= sh[i] + 8'd1;
                    DRAIN: begin pwr_en[i] <= 0; st[i] <= OFF; end
                endcase
            end
        end
    end
endmodule
