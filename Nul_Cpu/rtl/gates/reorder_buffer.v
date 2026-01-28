// Reorder Buffer (ROB) for Out-of-Order Execution
// Ensures in-order commit of out-of-order executed instructions
// Handles precise exceptions

`ifndef REORDER_BUFFER_V
`define REORDER_BUFFER_V

module reorder_buffer #(
    parameter ENTRIES = 64,
    parameter PHYS_REG_BITS = 7  // log2(128)
) (
    input clk,
    input rst,
    
    // Allocate (dispatch stage)
    input alloc_valid,
    input [63:0] alloc_pc,
    input [4:0] alloc_arch_dest,
    input [PHYS_REG_BITS-1:0] alloc_phys_dest,
    input [PHYS_REG_BITS-1:0] alloc_old_phys_dest,  // For freeing
    input alloc_is_branch,
    output reg [$clog2(ENTRIES)-1:0] alloc_rob_id,
    output reg alloc_ready,
    
    // Complete (execution stage)
    input complete_valid,
    input [$clog2(ENTRIES)-1:0] complete_rob_id,
    input [63:0] complete_result,
    input complete_exception,
    input [3:0] complete_exception_code,
    
    // Branch resolution
    input branch_resolve_valid,
    input [$clog2(ENTRIES)-1:0] branch_rob_id,
    input branch_taken,
    input [63:0] branch_target,
    
    // Commit (retire stage)
    output reg commit_valid,
    output reg [63:0] commit_pc,
    output reg [4:0] commit_arch_dest,
    output reg [PHYS_REG_BITS-1:0] commit_phys_dest,
    output reg [PHYS_REG_BITS-1:0] commit_old_phys_dest,
    output reg [63:0] commit_result,
    output reg commit_exception,
    output reg [3:0] commit_exception_code,
    
    // Misprediction recovery
    output reg flush,
    output reg [63:0] flush_pc,
    
    // Status
    output reg [$clog2(ENTRIES):0] rob_count
);

    // ROB Entry Structure
    reg [63:0] pc [ENTRIES-1:0];
    reg [4:0] arch_dest [ENTRIES-1:0];
    reg [PHYS_REG_BITS-1:0] phys_dest [ENTRIES-1:0];
    reg [PHYS_REG_BITS-1:0] old_phys_dest [ENTRIES-1:0];
    reg [63:0] result [ENTRIES-1:0];
    reg completed [ENTRIES-1:0];
    reg exception [ENTRIES-1:0];
    reg [3:0] exception_code [ENTRIES-1:0];
    reg is_branch [ENTRIES-1:0];
    reg branch_taken_actual [ENTRIES-1:0];
    reg [63:0] branch_target_actual [ENTRIES-1:0];
    
    // Head and tail pointers
    reg [$clog2(ENTRIES)-1:0] head, tail;
    
    // Calculate ROB occupancy
    always @(*) begin
        if (tail >= head)
            rob_count = tail - head;
        else
            rob_count = ENTRIES - head + tail;
            
        alloc_ready = (rob_count < ENTRIES - 1);
        alloc_rob_id = tail;
    end
    
    // Commit logic
    always @(*) begin
        commit_valid = completed[head] && (rob_count > 0);
        commit_pc = pc[head];
        commit_arch_dest = arch_dest[head];
        commit_phys_dest = phys_dest[head];
        commit_old_phys_dest = old_phys_dest[head];
        commit_result = result[head];
        commit_exception = exception[head];
        commit_exception_code = exception_code[head];
        
        // Check for branch misprediction
        flush = commit_valid && is_branch[head] && 
                (branch_taken_actual[head] != 1'b0);  // Simplified
        flush_pc = branch_target_actual[head];
    end
    
    always @(posedge clk) begin
        if (rst) begin
            head <= 0;
            tail <= 0;
            
            integer i;
            for (i = 0; i < ENTRIES; i = i + 1) begin
                completed[i] <= 0;
                exception[i] <= 0;
            end
        end else begin
            // Allocate
            if (alloc_valid && alloc_ready) begin
                pc[tail] <= alloc_pc;
                arch_dest[tail] <= alloc_arch_dest;
                phys_dest[tail] <= alloc_phys_dest;
                old_phys_dest[tail] <= alloc_old_phys_dest;
                is_branch[tail] <= alloc_is_branch;
                completed[tail] <= 0;
                exception[tail] <= 0;
                tail <= tail + 1;
            end
            
            // Complete
            if (complete_valid) begin
                result[complete_rob_id] <= complete_result;
                completed[complete_rob_id] <= 1;
                exception[complete_rob_id] <= complete_exception;
                exception_code[complete_rob_id] <= complete_exception_code;
            end
            
            // Branch resolution
            if (branch_resolve_valid) begin
                branch_taken_actual[branch_rob_id] <= branch_taken;
                branch_target_actual[branch_rob_id] <= branch_target;
            end
            
            // Commit (retire)
            if (commit_valid) begin
                head <= head + 1;
            end
            
            // Flush on misprediction
            if (flush) begin
                tail <= head + 1;  // Squash all younger instructions
            end
        end
    end

endmodule

`endif // REORDER_BUFFER_V
