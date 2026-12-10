// NXD-0 early prototype top: NUL-mini core + 64x32 on-chip boot ROM + debug port.
// Pins: clk, rst, dbg_sel[2:0] (in); pc[7:0], dbg_reg[7:0] (out).
module nxd0_top (
    input        clk,
    input        rst,
    input  [2:0] dbg_sel,
    output [7:0] pc,
    output [7:0] dbg_reg
);
    reg [31:0] rom [0:63];
    initial $readmemh("prog.hex", rom);
    wire [31:0] inst = rom[pc[7:2]];
    nulmini #(.XLEN(8)) core (.clk(clk), .rst(rst), .inst(inst), .pc(pc),
                              .dbg_sel(dbg_sel), .dbg_reg(dbg_reg));
endmodule
