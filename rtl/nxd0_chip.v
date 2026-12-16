// NXD-0 chip top for synthesis and place-and-route: SoC + ROM compiled into logic.
// rtl/nxd0_rom.v is GENERATED from prototype/prog.hex by tools/gen_rom.py.
module nxd0_chip #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input  [2:0]       dbg_sel,
    output [XLEN-1:0]  pc,
    output [XLEN-1:0]  dbg_reg,
    output [XLEN-1:0]  gpio_out
);
    wire [31:0] inst;
    nxd0_rom rom (.addr(pc[7:2]), .data(inst));
    nxd0_soc #(.XLEN(XLEN)) soc (.clk(clk), .rst(rst), .dbg_sel(dbg_sel), .inst(inst),
        .pc(pc), .dbg_reg(dbg_reg), .gpio_out(gpio_out));
endmodule
