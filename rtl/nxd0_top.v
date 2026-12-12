// NXD-0 prototype top: NUL-mini core + 64x32 boot ROM + 32-word data RAM +
// memory-mapped GPIO output and free-running cycle counter + debug port.
//
// Data address map (byte addresses; address bits 1:0 ignored, word access):
//   0x00-0x7F  data RAM, 32 words   (addr[7] == 0)
//   0x80       GPIO_OUT  read/write (drives gpio_out pins)
//   0x84       CYCLE     read-only  (counts clocks since reset, wraps at XLEN)
//   other 0x8x..0xFx addresses read as 0 and ignore writes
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
    reg [XLEN-1:0] ram [0:31];
    reg [XLEN-1:0] gpio, cyc;
    wire [31:0] inst = rom[pc[7:2]];
    wire [XLEN-1:0] daddr, dwdata, drdata;
    wire dwe;
    wire mmio = daddr[7];
    wire [XLEN-1:0] mmio_rd = (daddr[3:2] == 2'd0) ? gpio :
                              (daddr[3:2] == 2'd1) ? cyc : {XLEN{1'b0}};
    assign drdata = mmio ? mmio_rd : ram[daddr[6:2]];
    assign gpio_out = gpio;
    always @(posedge clk) begin
        cyc <= rst ? {XLEN{1'b0}} : cyc + 1'b1;
        if (rst) gpio <= {XLEN{1'b0}};
        else if (dwe && mmio && daddr[3:2] == 2'd0) gpio <= dwdata;
        if (dwe && !mmio) ram[daddr[6:2]] <= dwdata;
    end
    nulmini #(.XLEN(XLEN)) core (.clk(clk), .rst(rst), .inst(inst), .pc(pc),
        .dmem_addr(daddr), .dmem_wdata(dwdata), .dmem_we(dwe), .dmem_rdata(drdata),
        .dbg_sel(dbg_sel), .dbg_reg(dbg_reg));
endmodule
