module systolic_array_4x4 #(
    parameter DATA_WIDTH = 32
)(
    input  wire                      clk,
    input  wire                      rst_n,
    input  wire                      clear,
    
    // Inputs (4 rows of A, 4 cols of B)
    input  wire [DATA_WIDTH-1:0]     a0, a1, a2, a3,
    input  wire [DATA_WIDTH-1:0]     b0, b1, b2, b3,
    
    // Results (16 values)
    output wire [DATA_WIDTH-1:0]     c00, c01, c02, c03,
    output wire [DATA_WIDTH-1:0]     c10, c11, c12, c13,
    output wire [DATA_WIDTH-1:0]     c20, c21, c22, c23,
    output wire [DATA_WIDTH-1:0]     c30, c31, c32, c33
);

    // Internal wires for connecting PEs (Processing Elements)
    // A wires propagate horizontally (row to row)
    // B wires propagate vertically (col to col)
    
    // Row 0
    wire [DATA_WIDTH-1:0] a00_out, a01_out, a02_out, a03_out;
    wire [DATA_WIDTH-1:0] b00_out, b01_out, b02_out, b03_out; // From Row 0 to Row 1
    
    // Row 1
    wire [DATA_WIDTH-1:0] a10_out, a11_out, a12_out, a13_out;
    wire [DATA_WIDTH-1:0] b10_out, b11_out, b12_out, b13_out;
    
    // Row 2
    wire [DATA_WIDTH-1:0] a20_out, a21_out, a22_out, a23_out;
    wire [DATA_WIDTH-1:0] b20_out, b21_out, b22_out, b23_out;

    // --- ROW 0 ---
    mac_unit pe00 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a0),      .b_in(b0),      .a_out(a00_out), .b_out(b00_out), .c_out(c00));
    mac_unit pe01 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a00_out), .b_in(b1),      .a_out(a01_out), .b_out(b01_out), .c_out(c01));
    mac_unit pe02 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a01_out), .b_in(b2),      .a_out(a02_out), .b_out(b02_out), .c_out(c02));
    mac_unit pe03 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a02_out), .b_in(b3),      .a_out(a03_out), .b_out(b03_out), .c_out(c03));

    // --- ROW 1 ---
    mac_unit pe10 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a1),      .b_in(b00_out), .a_out(a10_out), .b_out(b10_out), .c_out(c10));
    mac_unit pe11 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a10_out), .b_in(b01_out), .a_out(a11_out), .b_out(b11_out), .c_out(c11));
    mac_unit pe12 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a11_out), .b_in(b02_out), .a_out(a12_out), .b_out(b12_out), .c_out(c12));
    mac_unit pe13 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a12_out), .b_in(b03_out), .a_out(a13_out), .b_out(b13_out), .c_out(c13));

    // --- ROW 2 ---
    mac_unit pe20 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a2),      .b_in(b10_out), .a_out(a20_out), .b_out(b20_out), .c_out(c20));
    mac_unit pe21 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a20_out), .b_in(b11_out), .a_out(a21_out), .b_out(b21_out), .c_out(c21));
    mac_unit pe22 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a21_out), .b_in(b12_out), .a_out(a22_out), .b_out(b22_out), .c_out(c22));
    mac_unit pe23 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a22_out), .b_in(b13_out), .a_out(a23_out), .b_out(b23_out), .c_out(c23));

    // --- ROW 3 ---
    wire [31:0] dc0, dc1, dc2, dc3; 
    mac_unit pe30 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(a3),      .b_in(b20_out), .a_out(dc0),     .b_out(),       .c_out(c30));
    mac_unit pe31 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(dc0),     .b_in(b21_out), .a_out(dc1),     .b_out(),       .c_out(c31));
    mac_unit pe32 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(dc1),     .b_in(b22_out), .a_out(dc2),     .b_out(),       .c_out(c32));
    mac_unit pe33 (.clk(clk), .rst_n(rst_n), .clear(clear), .a_in(dc2),     .b_in(b23_out), .a_out(),        .b_out(),       .c_out(c33));

endmodule
