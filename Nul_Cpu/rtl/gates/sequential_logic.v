// ============================================================================
// Glacier CPU - Sequential Logic Components
// Memory elements: SR Latch, D Flip-Flop, Registers
// Process: 3nm CMOS (TSMC N3E)
// ============================================================================

// ============================================================================
// SR Latch (Set-Reset Latch)
// Basic memory element using cross-coupled NAND gates
// ============================================================================

module sr_latch (
    input  wire s,    // Set (active low)
    input  wire r,    // Reset (active low)
    output wire q,    // Output
    output wire q_n   // Inverted output
);
    // Cross-coupled NAND gates create bistable circuit
    // When S=0, R=1: Q=1 (Set state)
    // When S=1, R=0: Q=0 (Reset state)
    // When S=1, R=1: Q holds previous value
    // When S=0, R=0: Invalid (both outputs go high)
    
    nand2_cmos nand1(s, q_n, q);
    nand2_cmos nand2(r, q, q_n);
    
endmodule


// ============================================================================
// D Latch (Data Latch with Enable)
// Transparent latch - output follows input when enabled
// ============================================================================

module d_latch (
    input  wire d,      // Data input
    input  wire en,     // Enable
    output wire q,      // Output
    output wire q_n     // Inverted output
);
    wire s, r, d_n;
    
    // Convert D input to S-R signals
    inverter_cmos inv_d(d, d_n);
    
    // Gate the S and R inputs with enable
    nand2_cmos nand_s(d, en, s);
    nand2_cmos nand_r(d_n, en, r);
    
    // SR latch stores the value
    sr_latch latch(s, r, q, q_n);
    
endmodule


// ============================================================================
// D Flip-Flop (Edge-Triggered)
// Master-slave design - captures data on rising clock edge
// ============================================================================

module d_flipflop (
    input  wire d,      // Data input
    input  wire clk,    // Clock
    input  wire rst,    // Reset (active high, synchronous)
    output wire q,      // Output
    output wire q_n     // Inverted output
);
    wire clk_n, master_q, master_q_n;
    wire d_gated;
    
    // Invert clock for master latch
    inverter_cmos inv_clk(clk, clk_n);
    
    // Synchronous reset: force D to 0 when rst=1
    wire rst_n;
    inverter_cmos inv_rst(rst, rst_n);
    and2_gate and_reset(d, rst_n, d_gated);
    
    // Master latch: captures when clk=0 (clk_n=1)
    d_latch master(d_gated, clk_n, master_q, master_q_n);
    
    // Slave latch: outputs when clk=1
    d_latch slave(master_q, clk, q, q_n);
    
    // Result: Data is captured on rising edge (clk 0→1 transition)
    // Master captures while clk=0, slave outputs when clk=1
    
endmodule


// ============================================================================
// D Flip-Flop with Asynchronous Reset
// For applications requiring immediate reset
// ============================================================================

module d_flipflop_async_rst (
    input  wire d,      // Data input
    input  wire clk,    // Clock
    input  wire rst,    // Reset (active high, asynchronous)
    output wire q,      // Output
    output wire q_n     // Inverted output
);
    wire clk_n, master_q, master_q_n;
    wire slave_q_internal, slave_q_n_internal;
    
    inverter_cmos inv_clk(clk, clk_n);
    
    // Master latch
    d_latch master(d, clk_n, master_q, master_q_n);
    
    // Slave latch
    d_latch slave(master_q, clk, slave_q_internal, slave_q_n_internal);
    
    // Asynchronous reset: override output when rst=1
    wire rst_n;
    inverter_cmos inv_rst(rst, rst_n);
    and2_gate and_q(slave_q_internal, rst_n, q);
    or2_gate or_q_n(slave_q_n_internal, rst, q_n);
    
endmodule


// ============================================================================
// 1-bit Register with Write Enable
// Stores one bit of data
// ============================================================================

module register_1bit (
    input  wire d,      // Data input
    input  wire clk,    // Clock
    input  wire we,     // Write enable
    input  wire rst,    // Reset
    output wire q       // Data output
);
    wire clk_gated, q_n;
    
    // Gate clock with write enable
    // Only allow clock through when we=1
    and2_gate and_clk(clk, we, clk_gated);
    
    // D flip-flop stores the bit
    d_flipflop dff(d, clk_gated, rst, q, q_n);
    
endmodule


// ============================================================================
// 8-bit Register
// Stores one byte of data
// ============================================================================

module register_8bit (
    input  wire [7:0] d,      // Data input
    input  wire       clk,    // Clock
    input  wire       we,     // Write enable
    input  wire       rst,    // Reset
    output wire [7:0] q       // Data output
);
    // Instantiate 8 1-bit registers
    genvar i;
    generate
        for (i = 0; i < 8; i = i + 1) begin : reg_bits
            register_1bit reg_bit(d[i], clk, we, rst, q[i]);
        end
    endgenerate
    
endmodule


// ============================================================================
// 32-bit Register
// Stores one word of data (primary CPU register size)
// ============================================================================

module register_32bit (
    input  wire [31:0] d,      // Data input
    input  wire        clk,    // Clock
    input  wire        we,     // Write enable
    input  wire        rst,    // Reset
    output wire [31:0] q       // Data output
);
    // Instantiate 32 1-bit registers
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : reg_bits
            register_1bit reg_bit(d[i], clk, we, rst, q[i]);
        end
    endgenerate
    
    
endmodule


// ============================================================================
// 64-bit Register
// Stores a double-word of data (Nul-64)
// ============================================================================

module register_64bit (
    input  wire [63:0] d,      // Data input
    input  wire        clk,    // Clock
    input  wire        we,     // Write enable
    input  wire        rst,    // Reset
    output wire [63:0] q       // Data output
);
    // Instantiate 2 32-bit registers
    register_32bit low  (.d(d[31:0]),  .clk(clk), .we(we), .rst(rst), .q(q[31:0]));
    register_32bit high (.d(d[63:32]), .clk(clk), .we(we), .rst(rst), .q(q[63:32]));
    
endmodule


// ============================================================================
// Summary of Sequential Logic Components
// ============================================================================

/*
GLACIER CPU SEQUENTIAL LOGIC LIBRARY

Basic Memory Elements:
- sr_latch              : Set-Reset latch (cross-coupled NANDs)
- d_latch               : Data latch with enable (transparent)

Edge-Triggered Storage:
- d_flipflop            : D flip-flop (synchronous reset)
- d_flipflop_async_rst  : D flip-flop (asynchronous reset)

Registers:
- register_1bit         : 1-bit register with write enable
- register_8bit         : 8-bit register (byte)
- register_32bit        : 32-bit register (word)

Timing Characteristics (3nm CMOS):
- SR Latch delay:       ~20ps (2× inverter delay)
- D Latch delay:        ~40ps (4× inverter delay)
- D Flip-Flop delay:    ~80ps (2× latch delay)
- Setup time:           ~15ps
- Hold time:            ~10ps
- Clock-to-Q:           ~60ps

Usage Example:
    wire [31:0] reg_data;
    register_32bit cpu_reg(
        .d(data_in),
        .clk(cpu_clk),
        .we(write_enable),
        .rst(reset),
        .q(reg_data)
    );
*/
