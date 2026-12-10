// NXD-0 prototype top: NUL-mini core + 64x32 boot ROM + 64-word data RAM + debug port.
module nxd0_top #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input  [2:0]       dbg_sel,
    output [XLEN-1:0]  pc,
    output [XLEN-1:0]  dbg_reg
);
    reg [31:0] rom [0:63];
    initial $readmemh("prog.hex", rom);
    reg [XLEN-1:0] ram [0:63];
    wire [31:0] inst = rom[pc[7:2]];
    wire [XLEN-1:0] daddr, dwdata, drdata;
    wire dwe;
    assign drdata = ram[daddr[7:2]];
    always @(posedge clk) if (dwe) ram[daddr[7:2]] <= dwdata;
    nulmini #(.XLEN(XLEN)) core (.clk(clk), .rst(rst), .inst(inst), .pc(pc),
        .dmem_addr(daddr), .dmem_wdata(dwdata), .dmem_we(dwe), .dmem_rdata(drdata),
        .dbg_sel(dbg_sel), .dbg_reg(dbg_reg));
endmodule
