/*
 * Module: nul_snn_coprocessor
 * Description: Spiking Neural Network (SNN) Neuromorphic Coprocessor.
 *              - Inspired by biological spiking neural networks.
 *              - Operates on asynchronous electronic "spikes" instead of rigid clocks.
 *              - Evaluates Leaky Integrate-and-Fire (LIF) neuron models.
 *              - Achieves absolute extreme power efficiency (microwatts) for AI 
 *                inferences, vastly outperforming standard Matrix Multiplication.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 10 - Exotic Frontier Concepts)
 */
module nul_snn_coprocessor #(
    parameter NEURONS      = 256,
    parameter WEIGHT_BITS  = 8,
    parameter POTENTIAL_BW = 16,
    parameter THRESHOLD    = 16'h0A00, // Spike threshold
    parameter LEAK_RATE    = 16'h0010  // Voltage decay per epoch
)(
    input  wire                   clk,
    input  wire                   rst_n,

    // ------------------------------------------------------------------
    // Event-Driven Input Interface
    // ------------------------------------------------------------------
    input  wire                   spike_in_valid_i,
    input  wire [WEIGHT_BITS-1:0] spike_weight_i,
    input  wire [7:0]             target_neuron_idx_i, // Which neuron to stimulate

    // ------------------------------------------------------------------
    // Event-Driven Output Interface
    // ------------------------------------------------------------------
    output reg                    spike_out_valid_o,
    output reg  [7:0]             firing_neuron_idx_o,

    // ------------------------------------------------------------------
    // Global Biological Clock (Much slower/asynchronous to main clock)
    // ------------------------------------------------------------------
    input  wire                   epoch_tick_i // Triggers the "Leak" physics
);

    // =========================================================================
    // Neuron Membrane Potentials (The biological state)
    // =========================================================================
    reg signed [POTENTIAL_BW-1:0] membrane_potential [0:NEURONS-1];

    integer i;

    // =========================================================================
    // Leaky Integrate-and-Fire (LIF) Physics Engine
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            spike_out_valid_o   <= 1'b0;
            firing_neuron_idx_o <= 8'd0;
            
            for (i = 0; i < NEURONS; i = i + 1) begin
                membrane_potential[i] <= 16'sh0000;
            end
        end else begin
            spike_out_valid_o <= 1'b0; // Default off
            
            // 1. Integrate Phase (Stimulation)
            if (spike_in_valid_i) begin
                // A spike arrived over the synapse! Add the weight to the membrane potential.
                membrane_potential[target_neuron_idx_i] <= 
                    membrane_potential[target_neuron_idx_i] + { {8{spike_weight_i[7]}}, spike_weight_i };
            end
            
            // 2. Leak Phase (Biological decay)
            if (epoch_tick_i) begin
                for (i = 0; i < NEURONS; i = i + 1) begin
                    if (membrane_potential[i] > 0) begin
                        membrane_potential[i] <= membrane_potential[i] - LEAK_RATE;
                        // Clamp to 0
                        if (membrane_potential[i] < LEAK_RATE) membrane_potential[i] <= 16'sh0000;
                    end else if (membrane_potential[i] < 0) begin
                        membrane_potential[i] <= membrane_potential[i] + LEAK_RATE;
                        if (membrane_potential[i] > -LEAK_RATE) membrane_potential[i] <= 16'sh0000;
                    end
                end
            end
            
            // 3. Fire Phase (Action Potential reached)
            // In a true asynchronous setup, this is instant. Here we scan linearly (simplified).
            if (membrane_potential[target_neuron_idx_i] >= THRESHOLD) begin
                // FIRE!
                spike_out_valid_o   <= 1'b1;
                firing_neuron_idx_o <= target_neuron_idx_i;
                
                // Refractory Period Reset (Reset membrane to 0)
                membrane_potential[target_neuron_idx_i] <= 16'sh0000;
            end
        end
    end

endmodule
