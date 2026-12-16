// NXD-0 simulation top: SoC + 64x32 boot ROM loaded from prog.hex ($readmemh).
module nxd0_top #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input  [2:0]       dbg_sel,
    output [XLEN-1:0]  pc,
    output [XLEN-1:0]  dbg_reg,
    output [XLEN-1:0]  gpio_out
);
    reg [31:0] rom [0:63];
    initial $readmemh("prog.hex", rom);
    wire [31:0] inst = rom[pc[7:2]];
    nxd0_soc #(.XLEN(XLEN)) soc (.clk(clk), .rst(rst), .dbg_sel(dbg_sel), .inst(inst),
        .pc(pc), .dbg_reg(dbg_reg), .gpio_out(gpio_out));
endmodule
