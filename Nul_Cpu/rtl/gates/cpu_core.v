// Glacier/Nul CPU - Top Level Core
// Instantiates Datapath and Control Unit

`ifndef CPU_CORE_V
`define CPU_CORE_V

`include "datapath.v"
`include "control_unit.v"

module cpu_core (
    input clk,
    input rst,
    input [31:0] instruction,
    input [63:0] mem_rdata,
    
    output [63:0] pc_out,
    output [63:0] alu_result,
    output [63:0] mem_wdata,
    output mem_read,
    output mem_write
);

    // Interconnect Signals
    wire [1:0] pc_src_sel;
    wire alu_src_a_sel;
    wire alu_src_b_sel;
    wire [1:0] rf_wdata_sel;
    wire rf_write_enable;
    wire [3:0] alu_op;
    wire is_32bit_alu;
    wire zero_flag;
    
    wire [6:0] opcode;
    wire [2:0] funct3;
    wire [6:0] funct7;
    
    // Branch Logic Helper (Should be its own module really)
    // Decides final PC Source based on Control + Flags
    reg [1:0] final_pc_src_sel;
    always @(*) begin
        // If Control says "Branch" (using ALU comparison)
        // We only take the branch if Condition met (Zero flag)
        // Note: Currently Control Unit emits generic signals. 
        // We need to look at opcode to know IF we are branching.
        // Simplified: If opcode is BRANCH, and Zero=1 (BEQ), take branch.
        if (opcode == 7'b1100011 && zero_flag == 1'b1 && funct3 == 3'b000) begin
             // BEQ taken
             final_pc_src_sel = 2'b01; // Branch Target
        end else if (opcode == 7'b1100011 && zero_flag == 1'b0 && funct3 == 3'b001) begin
             // BNE taken
             final_pc_src_sel = 2'b01;
        end else begin
             // Otherwise follow control unit hint (Jumps or Next)
             final_pc_src_sel = pc_src_sel;
        end
    end

    // Datapath Instance
    datapath dp (
        .clk(clk),
        .rst(rst),
        .instruction(instruction),
        .mem_rdata(mem_rdata),
        
        .pc_src_sel(final_pc_src_sel),
        .alu_src_a_sel(alu_src_a_sel),
        .alu_src_b_sel(alu_src_b_sel),
        .rf_wdata_sel(rf_wdata_sel),
        .rf_write_enable(rf_write_enable),
        .alu_op(alu_op),
        .is_32bit_alu(is_32bit_alu),
        
        .pc_out(pc_out),
        .alu_result(alu_result),
        .mem_wdata(mem_wdata),
        .zero_flag(zero_flag),
        .opcode(opcode),
        .funct3(funct3),
        .funct7(funct7)
    );
    
    // Control Unit Instance
    control_unit cu (
        .opcode(opcode),
        .funct3(funct3),
        .funct7(funct7),
        
        .pc_src_sel(pc_src_sel),
        .alu_src_a_sel(alu_src_a_sel),
        .alu_src_b_sel(alu_src_b_sel),
        .rf_wdata_sel(rf_wdata_sel),
        .rf_write_enable(rf_write_enable),
        .alu_op(alu_op),
        .is_32bit_alu(is_32bit_alu),
        
        .mem_read(mem_read),
        .mem_write(mem_write)
    );

endmodule

`endif // CPU_CORE_V
