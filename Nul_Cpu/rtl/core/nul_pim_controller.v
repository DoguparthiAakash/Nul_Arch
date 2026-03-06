/*
 * Module: nul_pim_controller
 * Description: Processing-in-Memory (PIM) Array Controller.
 *              - Rather than spending huge energy transferring gigabytes of 
 *                data from the HBM4 stacks into the CPU vector registers,
 *                this logic sits physically inside the DRAM dies (Like Samsung HBM-PIM).
 *              - The CPU sends an "Execute" command with an operator over the Memory Bus.
 *              - The DRAM evaluates the math (e.g. VADD, VMUL) across wide memory banks 
 *                simultaneously and writes it back in-place, drastically saving power.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 10 - Exotic Frontier Concepts)
 */
module nul_pim_controller #(
    parameter DATA_BUS_WIDTH = 256, // Wide internal bank row width
    parameter ADDR_WIDTH     = 32
)(
    input  wire                      clk,
    input  wire                      rst_n,

    // ------------------------------------------------------------------
    // Memory Interface (From the CPU/Memory Controller)
    // ------------------------------------------------------------------
    input  wire                      mem_req_i,
    input  wire                      mem_we_i,
    input  wire                      mem_is_pim_cmd_i, // Special flag indicating an ALU command, not a store
    input  wire [ADDR_WIDTH-1:0]     mem_addr_i,       // Target bank row A
    input  wire [ADDR_WIDTH-1:0]     pim_addr_b_i,     // Target bank row B (from command payload)
    
    // Command Opcode (Sent over the write data bus during a PIM command)
    input  wire [7:0]                pim_opcode_i, 
    
    // Normal Data bus
    input  wire [DATA_BUS_WIDTH-1:0] mem_wdata_i,
    output reg  [DATA_BUS_WIDTH-1:0] mem_rdata_o,
    output reg                       mem_ack_o,

    // ------------------------------------------------------------------
    // Native DRAM Array Interface (Internal to the HBM stack)
    // ------------------------------------------------------------------
    output reg                       dram_read_req_o,
    output reg  [ADDR_WIDTH-1:0]     dram_addr_o,
    input  wire [DATA_BUS_WIDTH-1:0] dram_rdata_i,
    input  wire                      dram_ack_i,
    
    output reg                       dram_write_req_o,
    output reg  [DATA_BUS_WIDTH-1:0] dram_wdata_o
);

    // Simplistic PIM Opcodes
    localparam [7:0] PIM_OP_VADD = 8'h01; // Vector Add Array A + Array B
    localparam [7:0] PIM_OP_VMUL = 8'h02; // Vector Multiply Array A * Array B
    localparam [7:0] PIM_OP_RELU = 8'h03; // Relu Activation on Array A
    
    // State Machine
    localparam ST_IDLE       = 3'd0;
    localparam ST_FETCH_A    = 3'd1;
    localparam ST_FETCH_B    = 3'd2;
    localparam ST_COMPUTE    = 3'd3;
    localparam ST_STORE      = 3'd4;
    localparam ST_NORMAL_RW  = 3'd5;
    
    reg [2:0] state_q, state_d;
    
    // Internal Holding Registers
    reg [DATA_BUS_WIDTH-1:0] row_a_data;
    reg [DATA_BUS_WIDTH-1:0] row_b_data;
    reg [DATA_BUS_WIDTH-1:0] alu_result;
    
    reg [7:0] active_op_q;
    
    integer i;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_q     <= ST_IDLE;
            mem_ack_o   <= 1'b0;
            mem_rdata_o <= {DATA_BUS_WIDTH{1'b0}};
            active_op_q <= 8'h0;
            
            dram_read_req_o  <= 1'b0;
            dram_write_req_o <= 1'b0;
        end else begin
            state_q <= state_d;
            
            // FSM Flip Flops
            case (state_q)
                ST_IDLE: begin
                    mem_ack_o <= 1'b0;
                    if (mem_req_i && mem_is_pim_cmd_i) begin
                        active_op_q <= pim_opcode_i;
                        // Fire off the first row read
                        dram_read_req_o <= 1'b1;
                        dram_addr_o     <= mem_addr_i;
                    end
                end
                
                ST_FETCH_A: begin
                    if (dram_ack_i) begin
                        row_a_data <= dram_rdata_i;
                        dram_read_req_o <= 1'b0;
                        
                        // If it's a dual-operand command, fetch B
                        if (active_op_q == PIM_OP_VADD || active_op_q == PIM_OP_VMUL) begin
                            dram_read_req_o <= 1'b1;
                            dram_addr_o     <= pim_addr_b_i;
                        end
                    end
                end
                
                ST_FETCH_B: begin
                    if (dram_ack_i) begin
                        row_b_data <= dram_rdata_i;
                        dram_read_req_o <= 1'b0;
                    end
                end
                
                ST_COMPUTE: begin
                    // Partition the 256-bit bus into 32x 8-bit elements for processing
                    // (Simplified conceptual ALU loop)
                    for (i=0; i < DATA_BUS_WIDTH/8; i=i+1) begin
                        case (active_op_q)
                            PIM_OP_VADD: alu_result[(i*8)+:8] <= row_a_data[(i*8)+:8] + row_b_data[(i*8)+:8];
                            PIM_OP_VMUL: alu_result[(i*8)+:8] <= row_a_data[(i*8)+:8] * row_b_data[(i*8)+:8];
                            PIM_OP_RELU: alu_result[(i*8)+:8] <= (row_a_data[(i*8)+:8] > 8'h00) ? row_a_data[(i*8)+:8] : 8'h00;
                            default:     alu_result[(i*8)+:8] <= row_a_data[(i*8)+:8];
                        endcase
                    end
                end
                
                ST_STORE: begin
                    dram_write_req_o <= 1'b1;
                    dram_addr_o      <= mem_addr_i; // Overwrite A (In-place)
                    dram_wdata_o     <= alu_result;
                    
                    if (dram_ack_i) begin
                        dram_write_req_o <= 1'b0;
                        mem_ack_o        <= 1'b1; // Tell the massive CPU that the Math is done!
                    end
                end
            endcase
            
            // Clear Ack
            if (state_q == ST_IDLE && mem_ack_o && !mem_req_i) mem_ack_o <= 1'b0;
        end
    end

    // Next State Logic
    always @(*) begin
        state_d = state_q;
        case (state_q)
            ST_IDLE: begin
                if (mem_req_i && mem_is_pim_cmd_i) state_d = ST_FETCH_A;
            end
            ST_FETCH_A: begin
                if (dram_ack_i) begin
                    if (active_op_q == PIM_OP_VADD || active_op_q == PIM_OP_VMUL) state_d = ST_FETCH_B;
                    else state_d = ST_COMPUTE;
                end
            end
            ST_FETCH_B: begin
                if (dram_ack_i) state_d = ST_COMPUTE;
            end
            ST_COMPUTE: state_d = ST_STORE;
            ST_STORE:   if (dram_ack_i) state_d = ST_IDLE;
            default: state_d = ST_IDLE;
        endcase
    end

endmodule
