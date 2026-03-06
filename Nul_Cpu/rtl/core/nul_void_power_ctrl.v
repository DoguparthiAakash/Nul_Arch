/*
 * Module: nul_void_power_ctrl
 * Description: Void-State Power Controller for 3D stacks.
 *              Manages sub-nanowatt leakage and thermal zones
 *              within the vertical Wafer-on-Wafer monolith.
 */
module nul_void_power_ctrl (
    input  wire        clk,
    input  wire        rst_n,
    
    // Layer Thermal Telemetry
    input  wire [7:0]  layer_temp_i [0:7],
    
    // Power Gate Control
    output reg  [7:0]  layer_power_gate_o,
    output reg         emergency_void_strobe_o
);

    integer i;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            layer_power_gate_o      <= 8'hFF; // All on
            emergency_void_strobe_o <= 1'b0;
        end else begin
            for (i=0; i<8; i=i+1) begin
                // If a layer exceeds thermal budget, enter "Void State" (Absolute Power Gate)
                if (layer_temp_i[i] > 8'hC8) begin // 200 units threshold
                    layer_power_gate_o[i] <= 1'b0;
                end else begin
                    layer_power_gate_o[i] <= 1'b1;
                end
            end
            
            // Global emergency shutdown
            emergency_void_strobe_o <= & (~layer_power_gate_o);
        end
    end

endmodule
