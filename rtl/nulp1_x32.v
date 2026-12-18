// Hardening wrapper: NUL-P1 at XLEN=32 (OpenLane takes the top-level module with fixed parameters).
module nulp1_x32 (
    input clk, input rst,
    output [31:0] pc_f, input [31:0] inst_f,
    output [31:0] dmem_addr, output [31:0] dmem_wdata, output dmem_we, input [31:0] dmem_rdata,
    output commit_valid, output [31:0] commit_pc, output [2:0] commit_rd, output commit_we, output [31:0] commit_val,
    input [2:0] dbg_sel, output [31:0] dbg_reg);
    nulp1 #(.XLEN(32)) u (.*);
endmodule
