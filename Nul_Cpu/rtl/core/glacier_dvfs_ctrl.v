/*
 * Module: glacier_dvfs_ctrl
 * Description: Dynamic Voltage & Frequency Scaling Controller
 *
 * Implements the P-Mode ↔ E-Mode switching described in glacier_arch_spec.md.
 * Guarantees a transition in < 500 cycles.
 *
 * FSM States:
 *   FULL_PERF      — All units active, high voltage, 6.4 GHz target
 *   TRANS_TO_EFF   — Ramping-down in progress (draining pipeline)
 *   EFFICIENCY     — Half units power-gated, low voltage, 3.2-4.0 GHz
 *   TRANS_TO_PERF  — Ramping-up in progress (waking units)
 *
 * Triggers:
 *   Efficiency trigger: commit_rate < LOW_COMMIT_THRESH for IDLE_WINDOW cycles
 *                       OR temperature > TEMP_HOT_THRESH
 *   Performance trigger: commit_rate > HIGH_COMMIT_THRESH for BUSY_WINDOW cycles
 *                        OR temperature < TEMP_COOL_THRESH (while in E-mode)
 *
 * Outputs:
 *   dvfs_mode_o      — 1=P-Mode, 0=E-Mode (feeds glacier_ooo_core)
 *   pg_vector_unit_o — power-gate vector units signal
 *   pg_fpu_o         — power-gate FPU signal
 *   pg_alu_hi_o      — power-gate upper 2 ALUs (keep only 2 in E-Mode)
 *   freq_sel_o       — frequency selector (for PLL stub)
 *   vdd_level_o      — voltage level selector (2-bit)
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06
 */
module glacier_dvfs_ctrl #(
    parameter LOW_COMMIT_THRESH  = 8'd10,   // commits/100 cycles → trigger efficiency
    parameter HIGH_COMMIT_THRESH = 8'd60,   // commits/100 cycles → trigger performance
    parameter IDLE_WINDOW        = 10'd500, // cycles before efficiency transition
    parameter BUSY_WINDOW        = 10'd200, // cycles before performance transition
    parameter TEMP_HOT_THRESH    = 8'd85,   // degrees C → force E-mode
    parameter TEMP_COOL_THRESH   = 8'd70,   // degrees C → allow P-mode
    parameter TRANS_CYCLES       = 9'd480   // max transition duration (< 500)
)(
    input  wire       clk,
    input  wire       rst_n,

    // Performance monitoring inputs
    input  wire [7:0] commit_rate_i,    // commits per 100 cycles (from perf counters)
    input  wire [7:0] temperature_i,    // die temperature in degrees C (from thermal model)
    input  wire       core_active_i,    // 1 if any thread is runnable

    // Mode outputs
    output reg        dvfs_mode_o,       // 1=P-Mode, 0=E-Mode
    output reg        pg_vector_unit_o,  // 1=power gate (off)
    output reg        pg_fpu_o,          // 1=power gate (off)
    output reg        pg_alu_hi_o,       // 1=power gate upper 2 ALUs
    output reg [1:0]  freq_sel_o,        // 2'b11=6.4GHz, 2'b10=4.0GHz, 2'b01=3.2GHz
    output reg [1:0]  vdd_level_o,       // 2'b11=1.35V, 2'b10=1.1V, 2'b01=0.85V, 2'b00=0.65V

    // Status outputs
    output reg [1:0]  state_o,           // current FSM state (for debug/monitoring)
    output wire       in_transition_o    // 1 during transition
);

    // =========================================================================
    // FSM state encoding
    // =========================================================================
    localparam S_FULL_PERF    = 2'd0;
    localparam S_TRANS_TO_EFF = 2'd1;
    localparam S_EFFICIENCY   = 2'd2;
    localparam S_TRANS_TO_PERF= 2'd3;

    reg [1:0] state_r, state_next;
    reg [9:0] idle_cnt_r,  busy_cnt_r;
    reg [8:0] trans_cnt_r;  // transition cycle counter

    assign in_transition_o = (state_r == S_TRANS_TO_EFF) | (state_r == S_TRANS_TO_PERF);

    // =========================================================================
    // Trigger logic
    // =========================================================================
    wire trigger_efficiency = (commit_rate_i < LOW_COMMIT_THRESH && idle_cnt_r >= IDLE_WINDOW)
                            || (temperature_i > TEMP_HOT_THRESH);

    wire trigger_performance = (commit_rate_i > HIGH_COMMIT_THRESH && busy_cnt_r >= BUSY_WINDOW)
                             || (temperature_i < TEMP_COOL_THRESH && state_r == S_EFFICIENCY);

    wire trans_done = (trans_cnt_r >= TRANS_CYCLES);

    // =========================================================================
    // Idle / Busy window counters
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            idle_cnt_r <= 10'd0;
            busy_cnt_r <= 10'd0;
        end else begin
            // Idle counter: counts up when commit rate is low
            if (commit_rate_i < LOW_COMMIT_THRESH)
                idle_cnt_r <= (idle_cnt_r == IDLE_WINDOW) ? idle_cnt_r : idle_cnt_r + 1'b1;
            else
                idle_cnt_r <= 10'd0;

            // Busy counter: counts up when commit rate is high
            if (commit_rate_i > HIGH_COMMIT_THRESH)
                busy_cnt_r <= (busy_cnt_r == BUSY_WINDOW) ? busy_cnt_r : busy_cnt_r + 1'b1;
            else
                busy_cnt_r <= 10'd0;
        end
    end

    // =========================================================================
    // Transition counter
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            trans_cnt_r <= 9'd0;
        else if (in_transition_o)
            trans_cnt_r <= trans_cnt_r + 1'b1;
        else
            trans_cnt_r <= 9'd0;
    end

    // =========================================================================
    // FSM Next-State Logic
    // =========================================================================
    always @(*) begin
        state_next = state_r;
        case (state_r)
            S_FULL_PERF:
                if (trigger_efficiency) state_next = S_TRANS_TO_EFF;

            S_TRANS_TO_EFF:
                if (trans_done) state_next = S_EFFICIENCY;

            S_EFFICIENCY:
                if (trigger_performance) state_next = S_TRANS_TO_PERF;

            S_TRANS_TO_PERF:
                if (trans_done) state_next = S_FULL_PERF;

            default: state_next = S_FULL_PERF;
        endcase
    end

    // =========================================================================
    // FSM State Register
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) state_r <= S_FULL_PERF;
        else        state_r <= state_next;
    end

    // =========================================================================
    // Output Logic (Moore machine — outputs based on current state)
    // =========================================================================
    always @(*) begin
        case (state_r)
            S_FULL_PERF: begin
                dvfs_mode_o      = 1'b1;   // P-Mode
                pg_vector_unit_o = 1'b0;   // VPU on
                pg_fpu_o         = 1'b0;   // FPU on
                pg_alu_hi_o      = 1'b0;   // all 4 ALUs on
                freq_sel_o       = 2'b11;  // 6.4 GHz
                vdd_level_o      = 2'b11;  // 1.35V (max perf)
                state_o          = S_FULL_PERF;
            end

            S_TRANS_TO_EFF: begin
                // Ramp down voltage gradually, keep mode = P during transition
                dvfs_mode_o      = 1'b1;
                pg_vector_unit_o = 1'b0;
                pg_fpu_o         = 1'b0;
                pg_alu_hi_o      = 1'b0;
                freq_sel_o       = 2'b10;  // reduce to 4.0 GHz during transition
                vdd_level_o      = 2'b10;  // 1.1V (intermediate)
                state_o          = S_TRANS_TO_EFF;
            end

            S_EFFICIENCY: begin
                dvfs_mode_o      = 1'b0;   // E-Mode
                pg_vector_unit_o = 1'b1;   // VPU power-gated
                pg_fpu_o         = 1'b0;   // FPU stays on (scalar FP needed)
                pg_alu_hi_o      = 1'b1;   // upper 2 ALUs power-gated → 2 active
                freq_sel_o       = 2'b01;  // 3.2 GHz
                vdd_level_o      = 2'b00;  // 0.65V (min power)
                state_o          = S_EFFICIENCY;
            end

            S_TRANS_TO_PERF: begin
                dvfs_mode_o      = 1'b0;
                pg_vector_unit_o = 1'b0;   // wake VPU first
                pg_fpu_o         = 1'b0;
                pg_alu_hi_o      = 1'b0;   // wake upper ALUs
                freq_sel_o       = 2'b10;  // ramp up: 4.0 GHz intermediate
                vdd_level_o      = 2'b10;  // 1.1V (intermediate)
                state_o          = S_TRANS_TO_PERF;
            end

            default: begin
                dvfs_mode_o      = 1'b1;
                pg_vector_unit_o = 1'b0;
                pg_fpu_o         = 1'b0;
                pg_alu_hi_o      = 1'b0;
                freq_sel_o       = 2'b11;
                vdd_level_o      = 2'b11;
                state_o          = S_FULL_PERF;
            end
        endcase
    end

    // =========================================================================
    // Simulation debug
    // =========================================================================
    `ifndef SYNTHESIS
    reg [63:0] clk_cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) clk_cnt <= 64'd0;
        else        clk_cnt <= clk_cnt + 1;
    end

    always @(posedge clk) begin
        if (rst_n && state_r != state_next)
            $display("[DVFS @ %0t] State transition: %s → %s | Temp:%0d°C | CommitRate:%0d",
                     $time,
                     state_r == S_FULL_PERF    ? "FULL_PERF"     :
                     state_r == S_TRANS_TO_EFF ? "TRANS_TO_EFF"  :
                     state_r == S_EFFICIENCY   ? "EFFICIENCY"    : "TRANS_TO_PERF",
                     state_next == S_FULL_PERF    ? "FULL_PERF"     :
                     state_next == S_TRANS_TO_EFF ? "TRANS_TO_EFF"  :
                     state_next == S_EFFICIENCY   ? "EFFICIENCY"    : "TRANS_TO_PERF",
                     temperature_i, commit_rate_i);
    end
    `endif

endmodule
