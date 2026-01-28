// ============================================================================
// Glacier CPU - Sequential Logic (Behavioral for Testing)
// Memory elements: SR Latch, D Flip-Flop, Registers
// ============================================================================

// ============================================================================
// SR Latch - Behavioral Model
// ============================================================================
module sr_latch (
    input  wire s,    // Set (active low)
    input  wire r,    // Reset (active low)
    output reg  q,    // Output
    output wire q_n   // Inverted output
);
    assign q_n = ~q;
    
    always @(s, r) begin
        case ({s, r})
            2'b00: q = 1'bx;  // Invalid state
            2'b01: q = 1'b1;  // Set
            2'b10: q = 1'b0;  // Reset
            2'b11: q = q;     // Hold
        endcase
    end
endmodule

// ============================================================================
// D Latch - Behavioral Model
// ============================================================================
module d_latch (
    input  wire d,      // Data input
    input  wire en,     // Enable
    output reg  q,      // Output
    output wire q_n     // Inverted output
);
    assign q_n = ~q;
    
    always @(d, en) begin
        if (en)
            q = d;
    end
endmodule

// ============================================================================
// D Flip-Flop - Behavioral Model
// ============================================================================
module d_flipflop (
    input  wire d,      // Data input
    input  wire clk,    // Clock
    input  wire rst,    // Reset (active high, synchronous)
    output reg  q,      // Output
    output wire q_n     // Inverted output
);
    assign q_n = ~q;
    
    always @(posedge clk) begin
        if (rst)
            q <= 1'b0;
        else
            q <= d;
    end
endmodule

// ============================================================================
// 1-bit Register with Write Enable
// ============================================================================
module register_1bit (
    input  wire d,      // Data input
    input  wire clk,    // Clock
    input  wire we,     // Write enable
    input  wire rst,    // Reset
    output reg  q       // Data output
);
    always @(posedge clk) begin
        if (rst)
            q <= 1'b0;
        else if (we)
            q <= d;
    end
endmodule

// ============================================================================
// 8-bit Register
// ============================================================================
module register_8bit (
    input  wire [7:0] d,      // Data input
    input  wire       clk,    // Clock
    input  wire       we,     // Write enable
    input  wire       rst,    // Reset
    output reg  [7:0] q       // Data output
);
    always @(posedge clk) begin
        if (rst)
            q <= 8'h00;
        else if (we)
            q <= d;
    end
endmodule

// ============================================================================
// 32-bit Register
// ============================================================================
module register_32bit (
    input  wire [31:0] d,      // Data input
    input  wire        clk,    // Clock
    input  wire        we,     // Write enable
    input  wire        rst,    // Reset
    output reg  [31:0] q       // Data output
);
    always @(posedge clk) begin
        if (rst)
            q <= 32'h00000000;
        else if (we)
            q <= d;
    end
endmodule
