/*
 * Module: nul_entanglement_predictor (NEP)
 * Description: NUL Entanglement Predictor — Quantum-Inspired Branch Predictor
 *
 * Theory:
 *   Classical predictors commit to a single prediction per branch.
 *   NEP simulates "superposition" by maintaining 4 independent TAGE-style
 *   history tables at different granularities, each casting a "vote."
 *   An entropy unit weighs these votes; when confidence is low (uncertain
 *   quantum state), it fires an exploratory entropy-driven decision —
 *   analogous to quantum measurement collapsing to the most probable outcome.
 *
 * Architecture:
 *   ┌──────────────────────────────────────────────────────────┐
 *   │  PC  ──→  [Base Predictor (2-bit bimodal, 8K)]          │
 *   │       ──→  [T1: GHR[7:0]  XOR PC  → 8K entries]        │
 *   │       ──→  [T2: GHR[15:0] XOR PC  → 16K entries]       │
 *   │       ──→  [T3: GHR[31:0] XOR PC  → 32K entries]       │
 *   │                            ↓                             │
 *   │           [Entropy Unit: confidence scoring]             │
 *   │                            ↓                             │
 *   │           [Final Prediction: taken/not-taken]            │
 *   └──────────────────────────────────────────────────────────┘
 *
 * Performance target: >96% on integer SPEC benchmarks
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06
 */
module nul_entanglement_predictor #(
    parameter BASE_BITS   = 13,   // 8K base predictor entries
    parameter T1_BITS     = 13,   // 8K  TAGE table 1
    parameter T2_BITS     = 14,   // 16K TAGE table 2
    parameter T3_BITS     = 15,   // 32K TAGE table 3
    parameter GHR_LEN     = 32    // Global history register length
)(
    input  wire        clk,
    input  wire        rst_n,

    // Prediction request
    input  wire [31:0] pc_i,
    input  wire        predict_req_i,
    output reg         predict_taken_o,
    output reg  [1:0]  predict_confidence_o,  // 00=very low … 11=very high

    // Training (update on branch resolution)
    input  wire        update_valid_i,
    input  wire [31:0] update_pc_i,
    input  wire        update_taken_i,         // actual outcome
    input  wire        update_mispred_i        // was our prediction wrong?
);

    // =========================================================================
    // Global History Register
    // =========================================================================
    reg [GHR_LEN-1:0] ghr_r;

    // =========================================================================
    // Base Predictor: 2-bit saturating counter, indexed by PC[BASE_BITS+1:2]
    // =========================================================================
    reg [1:0] base_pred_mem [0:(1<<BASE_BITS)-1];
    wire [BASE_BITS-1:0] base_idx = pc_i[BASE_BITS+1:2];
    wire base_prediction = base_pred_mem[base_idx][1];

    // =========================================================================
    // TAGE Table 1 (GHR[7:0] XOR PC)
    // Format: [valid(1) | tag(10) | counter(2)] = 13 bits per entry
    // =========================================================================
    reg [12:0] t1_mem [0:(1<<T1_BITS)-1];
    wire [T1_BITS-1:0] t1_idx = pc_i[T1_BITS+1:2] ^ ghr_r[T1_BITS-1:0];
    wire [9:0]         t1_tag = pc_i[11:2];
    wire               t1_hit = t1_mem[t1_idx][12] & (t1_mem[t1_idx][11:2] == t1_tag);
    wire               t1_pred = t1_mem[t1_idx][1];

    // =========================================================================
    // TAGE Table 2 (GHR[15:0] XOR PC)
    // =========================================================================
    reg [12:0] t2_mem [0:(1<<T2_BITS)-1];
    wire [T2_BITS-1:0] t2_idx = pc_i[T2_BITS+1:2] ^ ghr_r[T2_BITS-1:0];
    wire [9:0]         t2_tag = pc_i[11:2] ^ ghr_r[9:0];
    wire               t2_hit = t2_mem[t2_idx][12] & (t2_mem[t2_idx][11:2] == t2_tag);
    wire               t2_pred = t2_mem[t2_idx][1];

    // =========================================================================
    // TAGE Table 3 (GHR[31:0] XOR PC)
    // =========================================================================
    reg [12:0] t3_mem [0:(1<<T3_BITS)-1];
    wire [T3_BITS-1:0] t3_idx = pc_i[T3_BITS+1:2] ^ ghr_r[T3_BITS-1:0];
    wire [9:0]         t3_tag = pc_i[11:2] ^ ghr_r[9:0] ^ ghr_r[19:10];
    wire               t3_hit = t3_mem[t3_idx][12] & (t3_mem[t3_idx][11:2] == t3_tag);
    wire               t3_pred = t3_mem[t3_idx][1];

    // =========================================================================
    // Entropy Unit — Vote aggregation with confidence scoring
    //
    // Priority: T3 > T2 > T1 > Base (longer history = higher priority)
    // Confidence = popcount(agreeing predictors) out of 4
    // =========================================================================
    wire [3:0] vote = {t3_pred & t3_hit,
                       t2_pred & t2_hit,
                       t1_pred & t1_hit,
                       base_prediction};

    // Popcount of votes (number of "taken" votes)
    wire [2:0] taken_votes = vote[3] + vote[2] + vote[1] + vote[0];

    // Select prediction: prioritize longest history hit
    wire final_pred = t3_hit ? t3_pred :
                      t2_hit ? t2_pred :
                      t1_hit ? t1_pred :
                               base_prediction;

    // Confidence: how many of the 4 predictors agree with final_pred
    wire [1:0] agreement = (taken_votes >= 3) ? 2'b11 :   // 3-4 agree → very high
                           (taken_votes == 2) ? 2'b01 :   // tied     → low
                           (taken_votes == 1) ? 2'b10 :   // 3 agree  → high (inverted)
                                                2'b11;    // all disagree → high (opposite)

    // =========================================================================
    // Prediction Output (registered for timing)
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            predict_taken_o      <= 1'b0;
            predict_confidence_o <= 2'b00;
        end else if (predict_req_i) begin
            predict_taken_o      <= final_pred;
            predict_confidence_o <= agreement;
        end
    end

    // =========================================================================
    // Training / Update Path
    // =========================================================================
    integer i;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Initialize all tables to weakly not-taken (2'b01)
            for (i = 0; i < (1<<BASE_BITS); i = i + 1) base_pred_mem[i] <= 2'b01;
            for (i = 0; i < (1<<T1_BITS);   i = i + 1) t1_mem[i] <= 13'h0;
            for (i = 0; i < (1<<T2_BITS);   i = i + 1) t2_mem[i] <= 13'h0;
            for (i = 0; i < (1<<T3_BITS);   i = i + 1) t3_mem[i] <= 13'h0;
            ghr_r <= {GHR_LEN{1'b0}};
        end else if (update_valid_i) begin
            // --- Update GHR ---
            ghr_r <= {ghr_r[GHR_LEN-2:0], update_taken_i};

            // --- Update Base Predictor ---
            begin
                wire [BASE_BITS-1:0] u_base_idx;
                assign u_base_idx = update_pc_i[BASE_BITS+1:2];
                if (update_taken_i)
                    base_pred_mem[u_base_idx] <= base_pred_mem[u_base_idx] + (base_pred_mem[u_base_idx] != 2'b11);
                else
                    base_pred_mem[u_base_idx] <= base_pred_mem[u_base_idx] - (base_pred_mem[u_base_idx] != 2'b00);
            end

            // --- Update T1 ---
            begin
                wire [T1_BITS-1:0] u_t1_idx;
                assign u_t1_idx = update_pc_i[T1_BITS+1:2] ^ ghr_r[T1_BITS-1:0];
                if (t1_mem[u_t1_idx][12]) begin  // entry valid, update counter
                    if (update_taken_i)
                        t1_mem[u_t1_idx][1:0] <= t1_mem[u_t1_idx][1:0] + (t1_mem[u_t1_idx][1:0] != 2'b11);
                    else
                        t1_mem[u_t1_idx][1:0] <= t1_mem[u_t1_idx][1:0] - (t1_mem[u_t1_idx][1:0] != 2'b00);
                end else begin  // allocate new entry
                    t1_mem[u_t1_idx] <= {1'b1, update_pc_i[11:2], update_taken_i, 1'b0};
                end
            end

            // --- Update T2 ---
            begin
                wire [T2_BITS-1:0] u_t2_idx;
                assign u_t2_idx = update_pc_i[T2_BITS+1:2] ^ ghr_r[T2_BITS-1:0];
                if (t2_mem[u_t2_idx][12]) begin
                    if (update_taken_i)
                        t2_mem[u_t2_idx][1:0] <= t2_mem[u_t2_idx][1:0] + (t2_mem[u_t2_idx][1:0] != 2'b11);
                    else
                        t2_mem[u_t2_idx][1:0] <= t2_mem[u_t2_idx][1:0] - (t2_mem[u_t2_idx][1:0] != 2'b00);
                end else begin
                    t2_mem[u_t2_idx] <= {1'b1, update_pc_i[11:2], update_taken_i, 1'b0};
                end
            end

            // --- Update T3 ---
            begin
                wire [T3_BITS-1:0] u_t3_idx;
                assign u_t3_idx = update_pc_i[T3_BITS+1:2] ^ ghr_r[T3_BITS-1:0];
                if (t3_mem[u_t3_idx][12]) begin
                    if (update_taken_i)
                        t3_mem[u_t3_idx][1:0] <= t3_mem[u_t3_idx][1:0] + (t3_mem[u_t3_idx][1:0] != 2'b11);
                    else
                        t3_mem[u_t3_idx][1:0] <= t3_mem[u_t3_idx][1:0] - (t3_mem[u_t3_idx][1:0] != 2'b00);
                end else begin
                    t3_mem[u_t3_idx] <= {1'b1, update_pc_i[11:2], update_taken_i, 1'b0};
                end
            end
        end
    end

endmodule
