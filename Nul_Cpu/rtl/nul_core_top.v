// NUL RV32 core wrapper with an external ready/valid memory interface.
// The initial wrapper preserves the legacy core's immediate-response behavior;
// the core consumes the ready inputs once the memory-stall fix is applied.
module nul_core_top (
    input  wire        clk,
    input  wire        rst_n,

    output wire        imem_valid_o,
    output wire [31:0] imem_addr_o,
    input  wire        imem_ready_i,
    input  wire [31:0] imem_rdata_i,

    output wire        dmem_valid_o,
    output wire        dmem_we_o,
    output wire [3:0]  dmem_be_o,
    output wire [31:0] dmem_addr_o,
    output wire [31:0] dmem_wdata_o,
    input  wire        dmem_ready_i,
    input  wire [31:0] dmem_rdata_i,

    output wire        halted_o
);
    wire [31:0] core_imem_addr;
    wire [31:0] core_dmem_addr;
    wire [31:0] core_dmem_wdata;
    wire        core_dmem_we;
    wire        core_dmem_req;

    glacier_xt_core core (
        .clk       (clk),
        .rst_n     (rst_n),
        .imem_addr (core_imem_addr),
        .imem_data (imem_rdata_i),
        .dmem_addr (core_dmem_addr),
        .dmem_wdata(core_dmem_wdata),
        .dmem_rdata(dmem_rdata_i),
        .dmem_we   (core_dmem_we),
        .dmem_req  (core_dmem_req)
    );

    assign imem_valid_o = rst_n;
    assign imem_addr_o  = core_imem_addr;
    assign dmem_valid_o = core_dmem_req;
    assign dmem_we_o    = core_dmem_we;
    assign dmem_be_o    = 4'b1111;
    assign dmem_addr_o  = core_dmem_addr;
    assign dmem_wdata_o = core_dmem_wdata;
    assign halted_o     = 1'b0;

    // Ready inputs are part of the public protocol. The legacy core does not
    // stall on them yet; that behavior is covered by the memory-handshake fix.
    wire unused_ready = imem_ready_i ^ dmem_ready_i;
endmodule
