/*
 * Module: glacier_reorder_buffer
 * Description: 512-Entry Reorder Buffer (ROB) for Out-of-Order Execution
 *              Maintains program order for precise exceptions and commits
 */
module glacier_reorder_buffer #(
    parameter ROB_SIZE = 512,
    parameter ROB_ADDR_WIDTH = 9  // log2(512) = 9
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Dispatch Interface (from Decode)
    input  wire        dispatch_valid_i,
    input  wire [4:0]  dispatch_rd_i,       // Destination register
    input  wire [31:0] dispatch_pc_i,       // Instruction PC
    input  wire [3:0]  dispatch_op_type_i,  // Operation type (ALU, MEM, BRANCH, etc.)
    output wire        dispatch_ready_o,     // Can accept new instruction
    output wire [ROB_ADDR_WIDTH-1:0] dispatch_rob_id_o,  // Allocated ROB entry
    
    // Complete Interface (from Execution Units)
    input  wire        complete_valid_i,
    input  wire [ROB_ADDR_WIDTH-1:0] complete_rob_id_i,
    input  wire [31:0] complete_result_i,
    input  wire        complete_exception_i,
    
    // Commit Interface (to Register File / Memory)
    output wire        commit_valid_o,
    output wire [4:0]  commit_rd_o,
    output wire [31:0] commit_result_o,
    output wire [ROB_ADDR_WIDTH-1:0] commit_rob_id_o,
    
    // Flush Interface (for mispredictions)
    input  wire        flush_i,
    output wire        empty_o,
    output wire        full_o
);

    // ROB Entry Structure
    reg [31:0] rob_pc       [0:ROB_SIZE-1];
    reg [31:0] rob_result   [0:ROB_SIZE-1];
    reg [4:0]  rob_rd       [0:ROB_SIZE-1];
    reg [3:0]  rob_op_type  [0:ROB_SIZE-1];
    reg        rob_valid    [0:ROB_SIZE-1];
    reg        rob_complete [0:ROB_SIZE-1];
    reg        rob_exception[0:ROB_SIZE-1];
    
    // Head and Tail Pointers
    reg [ROB_ADDR_WIDTH-1:0] head, tail;
    reg [ROB_ADDR_WIDTH:0] count;  // Extra bit for overflow
    
    // Status Signals
    assign empty_o = (count == 0);
    assign full_o  = (count == ROB_SIZE);
    assign dispatch_ready_o = !full_o;
    assign dispatch_rob_id_o = tail;
    
    // Commit Output
    assign commit_valid_o  = rob_valid[head] && rob_complete[head] && !rob_exception[head];
    assign commit_rd_o     = rob_rd[head];
    assign commit_result_o = rob_result[head];
    assign commit_rob_id_o = head;
    
    // Dispatch: Add new instruction to tail
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || flush_i) begin
            tail <= 0;
            count <= 0;
            for (integer i = 0; i < ROB_SIZE; i = i + 1) begin
                rob_valid[i] <= 0;
                rob_complete[i] <= 0;
            end
        end else begin
            // Dispatch
            if (dispatch_valid_i && dispatch_ready_o) begin
                rob_pc[tail]       <= dispatch_pc_i;
                rob_rd[tail]       <= dispatch_rd_i;
                rob_op_type[tail]  <= dispatch_op_type_i;
                rob_valid[tail]    <= 1'b1;
                rob_complete[tail] <= 1'b0;
                rob_exception[tail] <= 1'b0;
                tail <= tail + 1;
                count <= count + 1;
            end
            
            // Complete: Mark entry as ready to commit
            if (complete_valid_i) begin
                rob_result[complete_rob_id_i]    <= complete_result_i;
                rob_complete[complete_rob_id_i]  <= 1'b1;
                rob_exception[complete_rob_id_i] <= complete_exception_i;
            end
            
            // Commit: Remove from head
            if (commit_valid_o) begin
                rob_valid[head] <= 1'b0;
                head <= head + 1;
                count <= count - 1;
            end
        end
    end
    
    // Simultaneous dispatch and commit adjustment
    always @(posedge clk) begin
        if (dispatch_valid_i && dispatch_ready_o && commit_valid_o)
            count <= count;  // No net change
    end
    
    // Debug
    always @(posedge clk) begin
        if (rst_n && dispatch_valid_i && dispatch_ready_o)
            $display("[ROB] Dispatch: ROB[%0d] <- rd=x%0d, PC=%h", tail, dispatch_rd_i, dispatch_pc_i);
        if (rst_n && commit_valid_o)
            $display("[ROB] Commit: ROB[%0d] -> x%0d = %h", head, commit_rd_o, commit_result_o);
    end

endmodule
