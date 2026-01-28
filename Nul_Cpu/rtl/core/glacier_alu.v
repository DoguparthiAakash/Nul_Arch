/*
 * Module: glacier_alu
 * Project: Glacier Architecture (Level 2 RTL)
 * Description: 
 *   A configurable Arithmetic Logic Unit that supports Dynamic Asymmetry.
 *   In P-MODE (mode_i = 1), all units are active for max throughput/complexity.
 *   In E-MODE (mode_i = 0), complex units (Multiplier) are power-gated 
 *   or bypassed to save energy.
 */

module glacier_alu (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         mode_i,       // 1 = P-Mode (Perf), 0 = E-Mode (Eff)
    input  wire [3:0]   op_i,         // Operation Selector
    input  wire [63:0]  op_a_i,       // Operand A
    input  wire [63:0]  op_b_i,       // Operand B
    output reg  [63:0]  res_o,        // Result
    output reg          done_o        // Completion signal
);

    // Operation Codes
    localparam OP_ADD = 4'b0000;
    localparam OP_SUB = 4'b0001;
    localparam OP_AND = 4'b0010;
    localparam OP_OR  = 4'b0011;
    localparam OP_MUL = 4'b1000; // Complex Op

    // Internal Signals
    reg [63:0] mul_result;
    reg        mul_active;
    
    // -------------------------------------------------------------------------
    // Power Gating Logic: "Dark Silicon" Strategy
    // -------------------------------------------------------------------------
    // In E-Mode, we prevent the multiplier logic from toggling to save dynamic power.
    // If a MUL is requested in E-Mode, we might either stall, trap, or use a slow
    // interactive adder loop (not shown here for brevity, assuming trap/slow-path).
    
    wire mul_enable = (op_i == OP_MUL) && mode_i; // Only enable MUL in P-Mode

    // -------------------------------------------------------------------------
    // Execution Logic
    // -------------------------------------------------------------------------
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            res_o  <= 64'd0;
            done_o <= 1'b0;
            mul_result <= 64'd0;
        end else begin
            // Default output
            done_o <= 1'b1; // Simple ops are single-cycle

            case (op_i)
                OP_ADD: res_o <= op_a_i + op_b_i;
                OP_SUB: res_o <= op_a_i - op_b_i;
                OP_AND: res_o <= op_a_i & op_b_i;
                OP_OR : res_o <= op_a_i | op_b_i;
                
                OP_MUL: begin
                    if (mode_i) begin
                        // P-Mode: Fast Hardware Multiply
                        // Latency: 2 cycles (simulated)
                         res_o <= op_a_i * op_b_i;
                    end else begin
                        // E-Mode: Multiplier is POWER GATED.
                        // For this simple RTL, we output 0 or an error flag.
                        // In real silicon, this path would logically not exist 
                        // or be handled by microcode.
                        res_o <= 64'hDEAD_BEEF; 
                    end
                end
                
                default: res_o <= 64'd0;
            endcase
            
            // Power Gating Monitoring (Simulation purpose)
            if (!mode_i && op_i == OP_MUL) begin
                 // Logic to signal "Instruction Illegal in Current Power Mode"
                 // This would trigger a mode switch request to the controller.
            end
        end
    end

endmodule
