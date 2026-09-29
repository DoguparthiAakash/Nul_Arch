// NUL RV32 core wrapper with an external ready/valid memory interface.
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

    output wire        halted_o,
    output wire        illegal_instr_o,
    output wire [31:0] load_use_stall_count_o
);
    wire [31:0] core_imem_addr;
    wire        core_imem_req;
    wire [31:0] core_dmem_addr;
    wire [31:0] core_dmem_wdata;
    wire        core_dmem_we;
    wire        core_dmem_req;
    wire [3:0]  core_dmem_be;

    glacier_xt_core core (
        .clk       (clk),
        .rst_n     (rst_n),
        .imem_addr (core_imem_addr),
        .imem_req  (core_imem_req),
        .imem_ready(imem_ready_i),
        .imem_data (imem_rdata_i),
        .dmem_addr (core_dmem_addr),
        .dmem_wdata(core_dmem_wdata),
        .dmem_rdata(dmem_rdata_i),
        .dmem_we   (core_dmem_we),
        .dmem_req  (core_dmem_req),
        .dmem_ready(dmem_ready_i),
        .dmem_be   (core_dmem_be),
        .halted_o  (halted_o),
        .illegal_instr_o(illegal_instr_o),
        .load_use_stall_count_o(load_use_stall_count_o)
    );

    assign imem_valid_o = core_imem_req;
    assign imem_addr_o  = core_imem_addr;
    assign dmem_valid_o = core_dmem_req;
    assign dmem_we_o    = core_dmem_we;
    assign dmem_be_o    = core_dmem_be;
    assign dmem_addr_o  = core_dmem_addr;
    assign dmem_wdata_o = core_dmem_wdata;
endmodule
