// Historical module name retained as a zero-wait-state port adapter.
// The active architecture is NUL CISC V0, implemented in nul_core_top.v.
module glacier_xt_core (
    input  wire        clk,
    input  wire        rst_n,
    output wire [31:0] imem_addr,
    input  wire [31:0] imem_data,
    output wire [31:0] dmem_addr,
    output wire [31:0] dmem_wdata,
    input  wire [31:0] dmem_rdata,
    output wire        dmem_we,
    output wire        dmem_req
);

    nul_core_top core (
        .clk(clk),
        .rst_n(rst_n),
        .imem_valid_o(),
        .imem_addr_o(imem_addr),
        .imem_ready_i(1'b1),
        .imem_rdata_i(imem_data),
        .dmem_valid_o(dmem_req),
        .dmem_write_o(dmem_we),
        .dmem_addr_o(dmem_addr),
        .dmem_wdata_o(dmem_wdata),
        .dmem_byte_en_o(),
        .dmem_ready_i(1'b1),
        .dmem_rdata_i(dmem_rdata),
        .halted_o(),
        .illegal_instr_o(),
        .retire_valid_o(),
        .retire_pc_o(),
        .retire_instr_o(),
        .retire_rd_we_o(),
        .retire_rd_o(),
        .retire_rd_val_o(),
        .retire_mem_valid_o(),
        .retire_mem_write_o(),
        .retire_mem_addr_o(),
        .retire_mem_data_o(),
        .retire_mem_mask_o()
    );

endmodule
