/*
 * Module: nul_instruction_fusion
 * Description: Hardware Macro-Op Fusion Logic (Inspired by x86/ARM).
 *              This module sits directly behind the fetch buffer.
 *              It detects common sequential instruction patterns (e.g. CMP + BEQ)
 *              and mathematically fuses them into a singular "Macro-Op".
 *              When dispatched to the Out-of-Order execution core, they 
 *              consume only one slot in the Reorder Buffer (ROB) and execute
 *              simultaneously, saving power and boosting IPC throughput.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 8 - Advanced Core Microarchitecture)
 */
module nul_instruction_fusion #(
    parameter INSTR_WIDTH = 32
)(
    input  wire                   clk,
    input  wire                   rst_n,

    // Instruction Fetch Buffer Interface (Lookahead window of 2 instructions)
    input  wire                   instr1_valid_i,
    input  wire [INSTR_WIDTH-1:0] instr1_data_i,
    input  wire                   instr2_valid_i,
    input  wire [INSTR_WIDTH-1:0] instr2_data_i,
    
    // Dispatch Interface (Fused Macro-Op or standard instructions)
    output reg                    macro_op_valid_o,
    output reg  [63:0]            macro_op_data_o, // Packed fused data
    output reg                    macro_op_is_fused_o,
    
    // Acknowledgement back to Fetch (did we consume 1 or 2 instructions?)
    output reg  [1:0]             fetch_consume_cnt_o
);

    // =========================================================================
    // Simplistic OP-codes for Fusion Demonstration
    // =========================================================================
    // Assume opcode is top 8 bits for 32-bit width format B
    localparam [7:0] OP_CMP = 8'h17; // Compare Reg1 and Reg2, throw condition flags
    localparam [7:0] OP_BEQ = 8'h30; // Branch if Equal (reads flags)
    localparam [7:0] OP_BNE = 8'h31; // Branch if Not Equal
    localparam [7:0] OP_BGE = 8'h34; // Branch if Greater or Equal

    // =========================================================================
    // Fusion Detection Logic
    // =========================================================================
    wire [7:0] i1_op = instr1_data_i[31:24];
    wire [7:0] i2_op = instr2_data_i[31:24];

    wire is_i1_compare = (i1_op == OP_CMP);
    wire is_i2_branch  = (i2_op == OP_BEQ || i2_op == OP_BNE || i2_op == OP_BGE);

    // Primary Fusion Rule: CMP followed immediately by conditional branch.
    wire match_cmp_branch = (instr1_valid_i && instr2_valid_i) && (is_i1_compare && is_i2_branch);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            macro_op_valid_o    <= 1'b0;
            macro_op_data_o     <= 64'd0;
            macro_op_is_fused_o <= 1'b0;
            fetch_consume_cnt_o <= 2'd0;
        end else begin
            if (match_cmp_branch) begin
                // FUSE: Pack both instructions into a single 64-bit micro-operation
                // The ROB will treat this as a single entity. The ALU will compute the difference
                // and the branch resolution unit will immediately read the sign bit simultaneously.
                macro_op_valid_o    <= 1'b1;
                macro_op_data_o     <= {instr1_data_i, instr2_data_i}; 
                macro_op_is_fused_o <= 1'b1;
                fetch_consume_cnt_o <= 2'd2; // We consumed two instructions from the buffer
            end else if (instr1_valid_i) begin
                // NO FUSION: Just pass the first instruction through standardly
                macro_op_valid_o    <= 1'b1;
                macro_op_data_o     <= {32'd0, instr1_data_i}; 
                macro_op_is_fused_o <= 1'b0;
                fetch_consume_cnt_o <= 2'd1; // Consumed only 1
            end else begin
                macro_op_valid_o    <= 1'b0;
                macro_op_is_fused_o <= 1'b0;
                fetch_consume_cnt_o <= 2'd0;
            end
        end
    end

endmodule
