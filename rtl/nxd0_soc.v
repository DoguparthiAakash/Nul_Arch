// NXD-0 SoC body: NUL-mini core + 32-word data RAM + MMIO (GPIO, cycle counter) + debug.
// Instruction fetch is an interface (pc out, inst in) so the ROM can be swapped:
//   nxd0_top  : ROM loaded with $readmemh (simulation, any program)
//   nxd0_chip : ROM compiled into logic from prototype/prog.hex (synthesis / P&R)
// Data address map (byte addresses, word access, bits 1:0 ignored):
//   0x00-0x7F data RAM (32 words) | 0x80 GPIO_OUT r/w | 0x84 CYCLE r/o | other 0x8x-0xFx reads 0
module nxd0_soc #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input  [2:0]       dbg_sel,
    input  [31:0]      inst,
    output [XLEN-1:0]  pc,
    output [XLEN-1:0]  dbg_reg,
    output [XLEN-1:0]  gpio_out
);
    reg [XLEN-1:0] ram [0:31];
    reg [XLEN-1:0] gpio, cyc;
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
