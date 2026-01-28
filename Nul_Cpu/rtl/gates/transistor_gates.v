// ============================================================================
// Glacier CPU - Transistor-Level CMOS Gates
// Foundation: Building blocks from individual transistors
// Process: 3nm CMOS (TSMC N3E)
// ============================================================================

// ============================================================================
// NMOS and PMOS Transistor Behavioral Models
// Simplified behavioral models for simulation
// ============================================================================

// NMOS transistor (N-channel MOSFET)
// When gate=1, conducts (passes source to drain)
// When gate=0, high impedance
module nmos_transistor(drain, source, gate);
    output drain;
    input source, gate;
    
    assign drain = gate ? source : 1'bz;
endmodule

// PMOS transistor (P-channel MOSFET)
// When gate=0, conducts (passes source to drain)
// When gate=1, high impedance
module pmos_transistor(drain, source, gate);
    output drain;
    input source, gate;
    
    assign drain = gate ? 1'bz : source;
endmodule


// ============================================================================
// INVERTER (NOT Gate) - Most Basic CMOS Gate
// ============================================================================

module inverter_cmos (
    input  wire a,
    output wire y
);
    // CMOS inverter: PMOS pull-up + NMOS pull-down
    // When a=0: PMOS on, NMOS off -> y=1
    // When a=1: PMOS off, NMOS on -> y=0
    
    wire vdd = 1'b1;
    wire gnd = 1'b0;
    
    pmos_transistor pmos_pullup(y, vdd, a);
    nmos_transistor nmos_pulldown(y, gnd, a);
    
endmodule


// ============================================================================
// NAND Gate (2-input) - Universal Gate
// ============================================================================

module nand2_cmos (
    input  wire a,
    input  wire b,
    output wire y
);
    // CMOS NAND: 2 PMOS in parallel + 2 NMOS in series
    // y = ~(a & b)
    
    wire vdd = 1'b1;
    wire gnd = 1'b0;
    wire nmos_intermediate;
    
    // PMOS pull-up network (parallel)
    pmos_transistor pmos_a(y, vdd, a);
    pmos_transistor pmos_b(y, vdd, b);
    
    // NMOS pull-down network (series)
    nmos_transistor nmos_a(nmos_intermediate, gnd, a);
    nmos_transistor nmos_b(y, nmos_intermediate, b);
    
endmodule


// ============================================================================
// NOR Gate (2-input)
// ============================================================================

module nor2_cmos (
    input  wire a,
    input  wire b,
    output wire y
);
    // CMOS NOR: 2 PMOS in series + 2 NMOS in parallel
    // y = ~(a | b)
    
    wire vdd = 1'b1;
    wire gnd = 1'b0;
    wire pmos_intermediate;
    
    // PMOS pull-up network (series)
    pmos_transistor pmos_a(pmos_intermediate, vdd, a);
    pmos_transistor pmos_b(y, pmos_intermediate, b);
    
    // NMOS pull-down network (parallel)
    nmos_transistor nmos_a(y, gnd, a);
    nmos_transistor nmos_b(y, gnd, b);
    
endmodule


// ============================================================================
// 3-Input NAND Gate
// ============================================================================

module nand3_cmos (
    input  wire a,
    input  wire b,
    input  wire c,
    output wire y
);
    wire vdd = 1'b1;
    wire gnd = 1'b0;
    wire nmos_int1, nmos_int2;
    
    // PMOS pull-up (3 in parallel)
    pmos_transistor pmos_a(y, vdd, a);
    pmos_transistor pmos_b(y, vdd, b);
    pmos_transistor pmos_c(y, vdd, c);
    
    // NMOS pull-down (3 in series)
    nmos_transistor nmos_a(nmos_int1, gnd, a);
    nmos_transistor nmos_b(nmos_int2, nmos_int1, b);
    nmos_transistor nmos_c(y, nmos_int2, c);
    
endmodule


// ============================================================================
// 4-Input NAND Gate
// ============================================================================

module nand4_cmos (
    input  wire a,
    input  wire b,
    input  wire c,
    input  wire d,
    output wire y
);
    wire vdd = 1'b1;
    wire gnd = 1'b0;
    wire nmos_int1, nmos_int2, nmos_int3;
    
    // PMOS pull-up (4 in parallel)
    pmos_transistor pmos_a(y, vdd, a);
    pmos_transistor pmos_b(y, vdd, b);
    pmos_transistor pmos_c(y, vdd, c);
    pmos_transistor pmos_d(y, vdd, d);
    
    // NMOS pull-down (4 in series)
    nmos_transistor nmos_a(nmos_int1, gnd, a);
    nmos_transistor nmos_b(nmos_int2, nmos_int1, b);
    nmos_transistor nmos_c(nmos_int3, nmos_int2, c);
    nmos_transistor nmos_d(y, nmos_int3, d);
    
endmodule


// ============================================================================
// Transmission Gate (CMOS Pass Gate)
// ============================================================================

module transmission_gate (
    input  wire data_in,
    input  wire enable,
    output wire data_out
);
    // CMOS transmission gate: NMOS + PMOS in parallel
    // When enable=1, both conduct -> data passes through
    // When enable=0, both off -> high impedance
    
    wire enable_n;
    inverter_cmos inv(enable, enable_n);
    
    nmos_transistor nmos_pass(data_out, data_in, enable);
    pmos_transistor pmos_pass(data_out, data_in, enable_n);
    
endmodule


// ============================================================================
// Tri-State Buffer
// ============================================================================

module tristate_buffer (
    input  wire data_in,
    input  wire enable,
    output wire data_out
);
    // Tri-state buffer using transmission gate
    transmission_gate tg(data_in, enable, data_out);
endmodule


// ============================================================================
// 2:1 Multiplexer (Transmission Gate Based)
// ============================================================================

module mux2_tg (
    input  wire a,
    input  wire b,
    input  wire sel,
    output wire y
);
    // When sel=0, pass a
    // When sel=1, pass b
    
    wire sel_n;
    wire out_a, out_b;
    
    inverter_cmos inv(sel, sel_n);
    
    transmission_gate tg_a(a, sel_n, out_a);
    transmission_gate tg_b(b, sel, out_b);
    
    // Wire-OR the outputs (only one active at a time)
    assign y = out_a | out_b;
    
endmodule


// ============================================================================
// 4:1 Multiplexer
// ============================================================================

module mux4_tg (
    input  wire [3:0] data,
    input  wire [1:0] sel,
    output wire y
);
    wire mux0_out, mux1_out;
    
    // First level: 2× 2:1 muxes
    mux2_tg mux0(data[0], data[1], sel[0], mux0_out);
    mux2_tg mux1(data[2], data[3], sel[0], mux1_out);
    
    // Second level: 1× 2:1 mux
    mux2_tg mux2(mux0_out, mux1_out, sel[1], y);
    
endmodule


// ============================================================================
// 8:1 Multiplexer
// ============================================================================

module mux8_tg (
    input  wire [7:0] data,
    input  wire [2:0] sel,
    output wire y
);
    wire mux0_out, mux1_out;
    
    // First level: 2× 4:1 muxes
    mux4_tg mux0(data[3:0], sel[1:0], mux0_out);
    mux4_tg mux1(data[7:4], sel[1:0], mux1_out);
    
    // Second level: 1× 2:1 mux
    mux2_tg mux2(mux0_out, mux1_out, sel[2], y);
    
endmodule


// ============================================================================
// Testbench for Transistor-Level Gates
// ============================================================================

module tb_transistor_gates;
    reg a, b, c, d;
    wire inv_out, nand2_out, nor2_out, nand3_out, nand4_out;
    wire tg_out, mux2_out, mux4_out;
    reg enable, sel;
    reg [1:0] sel2;
    reg [3:0] data4;
    
    // Instantiate gates
    inverter_cmos inv(a, inv_out);
    nand2_cmos nand2(a, b, nand2_out);
    nor2_cmos nor2(a, b, nor2_out);
    nand3_cmos nand3(a, b, c, nand3_out);
    nand4_cmos nand4(a, b, c, d, nand4_out);
    transmission_gate tg(a, enable, tg_out);
    mux2_tg mux2(a, b, sel, mux2_out);
    mux4_tg mux4(data4, sel2, mux4_out);
    
    initial begin
        $display("\n=== Transistor-Level CMOS Gates Test ===\n");
        
        // Test inverter
        $display("Testing INVERTER:");
        a = 0; #10; $display("  a=%b -> y=%b (expect 1)", a, inv_out);
        a = 1; #10; $display("  a=%b -> y=%b (expect 0)", a, inv_out);
        
        // Test NAND2
        $display("\nTesting NAND2:");
        a = 0; b = 0; #10; $display("  a=%b b=%b -> y=%b (expect 1)", a, b, nand2_out);
        a = 0; b = 1; #10; $display("  a=%b b=%b -> y=%b (expect 1)", a, b, nand2_out);
        a = 1; b = 0; #10; $display("  a=%b b=%b -> y=%b (expect 1)", a, b, nand2_out);
        a = 1; b = 1; #10; $display("  a=%b b=%b -> y=%b (expect 0)", a, b, nand2_out);
        
        // Test NOR2
        $display("\nTesting NOR2:");
        a = 0; b = 0; #10; $display("  a=%b b=%b -> y=%b (expect 1)", a, b, nor2_out);
        a = 0; b = 1; #10; $display("  a=%b b=%b -> y=%b (expect 0)", a, b, nor2_out);
        a = 1; b = 0; #10; $display("  a=%b b=%b -> y=%b (expect 0)", a, b, nor2_out);
        a = 1; b = 1; #10; $display("  a=%b b=%b -> y=%b (expect 0)", a, b, nor2_out);
        
        // Test transmission gate
        $display("\nTesting TRANSMISSION GATE:");
        a = 1; enable = 0; #10; $display("  data=%b enable=%b -> out=%b (expect Z)", a, enable, tg_out);
        a = 1; enable = 1; #10; $display("  data=%b enable=%b -> out=%b (expect 1)", a, enable, tg_out);
        
        // Test MUX2
        $display("\nTesting MUX2:");
        a = 0; b = 1; sel = 0; #10; $display("  a=%b b=%b sel=%b -> y=%b (expect 0)", a, b, sel, mux2_out);
        a = 0; b = 1; sel = 1; #10; $display("  a=%b b=%b sel=%b -> y=%b (expect 1)", a, b, sel, mux2_out);
        
        $display("\n=== All transistor-level tests complete! ===\n");
        $finish;
    end
    
endmodule
