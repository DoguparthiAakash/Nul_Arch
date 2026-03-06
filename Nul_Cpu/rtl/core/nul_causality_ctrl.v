/*
 * Module: nul_causality_ctrl
 * Description: Causality-Aware Scheduler.
 *              Ensures that Many-Worlds computation and Spacetime-Folding
 *              do not result in temporal paradoxes or logical recursion.
 */
module nul_causality_ctrl (
    input  wire        clk,
    input  wire        rst_n,
    
    // Entanglement and Timeline Telemetry
    input  wire [63:0] timeline_hash_i,
    input  wire        temporal_drift_i,
    
    // Scheduling Constraints
    output reg         causal_guard_o,
    output reg         paradox_strobe_o
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            causal_guard_o   <= 1'b1;
            paradox_strobe_o <= 1'b0;
        end else begin
            // If temporal drift exceeds stability, halt timeline harvesting
            if (temporal_drift_i) begin
                causal_guard_o   <= 1'b0;
                paradox_strobe_o <= 1'b1;
            end else begin
                causal_guard_o   <= 1'b1;
                paradox_strobe_o <= 1'b0;
            end
        end
    end

endmodule
