/*
 * Module: nul_univ_seed_gen
 * Description: Universal Seed Generator.
 *              Synthesizes packets of logic ("Seeds") that initiate
 *              new logical universes with custom physics and constants.
 */
module nul_univ_seed_gen (
    input  wire         clk,
    input  wire         rst_n,
    
    input  wire [127:0] target_physics_params_i,
    input  wire         ignite_seed_i,
    
    output reg  [511:0] logical_singularity_seed_o,
    output reg          seed_ready_o
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            logical_singularity_seed_o <= 512'h0;
            seed_ready_o               <= 1'b0;
        end else if (ignite_seed_i) begin
            // Synthesize the seed vector
            logical_singularity_seed_o <= {target_physics_params_i, target_physics_params_i, target_physics_params_i, target_physics_params_i};
            seed_ready_o               <= 1'b1;
        end else begin
            seed_ready_o               <= 1'b0;
        end
    end

endmodule
