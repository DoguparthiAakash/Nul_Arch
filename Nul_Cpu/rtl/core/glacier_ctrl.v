/*
 * Module: glacier_ctrl
 * Project: Glacier Architecture (Level 2 RTL)
 * Description: 
 *   The "Cryo-Scheduler" Hardware Controller.
 *   Monitors thermal sensors and performance counters to dictate P/E mode.
 */

module glacier_ctrl (
    input  wire         clk,
    input  wire         rst_n,
    input  wire [7:0]   temp_sensor_i,  // 8-bit Temp (Deg C)
    input  wire [3:0]   perf_demand_i,  // 0-15 Load indicator
    output reg          mode_o,         // 1=P, 0=E
    output reg [1:0]    p_state_o       // ACPI-like P-state
);

    // Thresholds
    localparam TEMP_CRITICAL = 8'd85;
    localparam TEMP_SAFE     = 8'd60;
    
    localparam LOAD_HIGH     = 4'd12;
    localparam LOAD_LOW      = 4'd4;

    // FSM States for Mode Switching
    localparam ST_STABLE_P = 2'd0;
    localparam ST_STABLE_E = 2'd1;
    localparam ST_TRANS_P2E = 2'd2; // Transitioning
    localparam ST_TRANS_E2P = 2'd3;

    reg [1:0] state, next_state;
    reg [3:0] trans_timer; // Simulate transition latency

    // FSM: State Transition
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= ST_STABLE_E; // Boot in efficient mode
            trans_timer <= 0;
        end else begin
            state <= next_state;
            if (state == ST_TRANS_P2E || state == ST_TRANS_E2P)
                trans_timer <= trans_timer + 1;
            else
                trans_timer <= 0;
        end
    end

    // FSM: Next State Logic
    always @(*) begin
        next_state = state;
        
        case (state)
            ST_STABLE_P: begin
                // Thermal Emergency -> Immediate Throttle
                if (temp_sensor_i >= TEMP_CRITICAL)
                    next_state = ST_TRANS_P2E;
                // Low Load -> Save Power
                else if (perf_demand_i <= LOAD_LOW)
                    next_state = ST_TRANS_P2E;
            end
            
            ST_STABLE_E: begin
                // High Load AND Safe Temp -> Boost
                if (perf_demand_i >= LOAD_HIGH && temp_sensor_i < TEMP_SAFE)
                    next_state = ST_TRANS_E2P;
            end
            
            ST_TRANS_P2E: begin
                // Wait for transition (pipeline drain, voltage ramp down)
                if (trans_timer == 4'd10)
                    next_state = ST_STABLE_E;
            end
            
            ST_TRANS_E2P: begin
                // Wait for transition (voltage ramp up)
                if (trans_timer == 4'd10)
                    next_state = ST_STABLE_P;
            end
        endcase
    end

    // Output Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mode_o <= 0;
            p_state_o <= 2'b10; // Low power
        end else begin
            case (state)
                ST_STABLE_P: begin
                    mode_o <= 1;
                    p_state_o <= 2'b00; // P0 state
                end
                ST_STABLE_E: begin
                    mode_o <= 0;
                    p_state_o <= 2'b11; // Pn state
                end
                // Hold previous mode during transition logic (simplified)
            endcase
        end
    end

endmodule
