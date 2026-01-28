// Glacier/Nul CPU - Explicit Datapath (DPCO)
// Connects PC, RF, ALU, ImmGen with explicit Multiplexers

`ifndef DATAPATH_V
`define DATAPATH_V

`include "program_counter.v"
`include "register_file_64.v"
`include "alu_64bit.v"
`include "immediate_generator.v"
`include "muxes.v"

module datapath (
    input clk,
    input rst,
    input [31:0] instruction,
    input [63:0] mem_rdata,    // Read Data from Data Memory
    
    // Control Signals (from Control Unit)
    input [1:0] pc_src_sel,    // 00=PC+4, 01=Branch, 10=Jump, 11=EPC
    input alu_src_a_sel,       // 0=ReadData1, 1=PC
    input alu_src_b_sel,       // 0=ReadData2, 1=Imm
    input [1:0] rf_wdata_sel,  // 00=ALU, 01=Mem, 10=PC+4
    input rf_write_enable,
    input [3:0] alu_op,
    input is_32bit_alu,
    
    // Outputs to Control/Memory
    output [63:0] pc_out,
    output [63:0] alu_result,  // Memory Address / Calculation Result
    output [63:0] mem_wdata,   // Data to write to memory
    output zero_flag,          // For branch logic
    output [6:0] opcode,
    output [2:0] funct3,
    output [6:0] funct7
);

    // --- Wires ---
    wire [63:0] pc_current;
    wire [63:0] pc_plus_4;
    wire [63:0] pc_next;
    wire [63:0] pc_branch_target; // PC + Imm
    
    wire [63:0] rf_rs1_data;
    wire [63:0] rf_rs2_data;
    wire [63:0] rf_wdata;
    
    wire [63:0] imm_val;
    
    wire [63:0] alu_in_a;
    wire [63:0] alu_in_b;
    wire [63:0] alu_out;
    
    // --- Instruction Decode ---
    assign opcode = instruction[6:0];
    assign funct3 = instruction[14:12];
    assign funct7 = instruction[31:25];
    wire [4:0] rs1_idx = instruction[19:15];
    wire [4:0] rs2_idx = instruction[24:20];
    wire [4:0] rd_idx  = instruction[11:7];
    
    // --- 1. Program Counter Logic ---
    assign pc_plus_4 = pc_current + 64'd4;
    assign pc_branch_target = pc_current + imm_val;
    
    // PC Source Mux (Next PC Logic)
    // 00: PC+4 (Sequential)
    // 01: Branch Target (PC + Imm)
    // 10: Jump Reg Target (ALU Result - JALR style)
    // 11: Exception PC (not impl yet, typically from CSR)
    
    // We implement a behavioral mux for clarity here, but conceptually
    // this would be a large mux_4to1_64bit.
    // For DPCO strictness, let's use a behavioral assign which implies the mux structure.
    assign pc_next = (pc_src_sel == 2'b00) ? pc_plus_4 :
                     (pc_src_sel == 2'b01) ? pc_branch_target :
                     (pc_src_sel == 2'b10) ? alu_out :
                     pc_plus_4; // Default
                     
    program_counter pc_module (
        .clk(clk),
        .rst(rst),
        .write_enable(1'b1), // Simplified: PC always updates (stall logic separate)
        .next_pc(pc_next),
        .pc(pc_current)
    );
    assign pc_out = pc_current;
    
    // --- 2. Immediate Generator ---
    immediate_generator imm_gen (
        .instruction(instruction),
        .imm(imm_val)
    );
    
    // --- 3. Register File ---
    register_file_32x64 rf (
        .clk(clk),
        .rst(rst),
        .write_enable(rf_write_enable),
        .read_reg1(rs1_idx),
        .read_reg2(rs2_idx),
        .write_reg(rd_idx),
        .write_data(rf_wdata), // Source determined by rf_wdata_sel
        .read_data1(rf_rs1_data),
        .read_data2(rf_rs2_data)
    );
    assign mem_wdata = rf_rs2_data; // Store data comes efficiently from RS2
    
    // --- 4. ALU Source Muxes ---
    
    // Source A Mux (Reg1 vs PC)
    // AUIPC uses PC. JAL uses PC. Instructions use Rs1.
    assign alu_in_a = (alu_src_a_sel == 1'b0) ? rf_rs1_data : pc_current;
    
    // Source B Mux (Reg2 vs Imm)
    // R-Type uses Reg2. I/S/B/J types use Imm.
    assign alu_in_b = (alu_src_b_sel == 1'b0) ? rf_rs2_data : imm_val;
    
    // --- 5. ALU ---
    alu_64bit alu (
        .a(alu_in_a),
        .b(alu_in_b),
        .alu_op(alu_op),
        .is_32bit(is_32bit_alu),
        .result(alu_out),
        .zero(zero_flag),
        .carry(),     // Unused for now
        .overflow()   // Unused for now
    );
    assign alu_result = alu_out;
    
    // --- 6. Writeback Mux ---
    // Selects what data enters the Register File
    // 00: ALU Result
    // 01: Memory Read Data
    // 10: PC+4 (Link Address for JAL/JALR)
    assign rf_wdata = (rf_wdata_sel == 2'b00) ? alu_out :
                      (rf_wdata_sel == 2'b01) ? mem_rdata :
                      (rf_wdata_sel == 2'b10) ? pc_plus_4 :
                      64'b0;

endmodule

`endif // DATAPATH_V
