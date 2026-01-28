// Register Alias Table (RAT) for Register Renaming
// Maps architectural registers to physical registers
// Supports speculative execution with checkpoint/restore

`ifndef REGISTER_ALIAS_TABLE_V
`define REGISTER_ALIAS_TABLE_V

module register_alias_table #(
    parameter NUM_ARCH_REGS = 32,
    parameter NUM_PHYS_REGS = 128
) (
    input clk,
    input rst,
    
    // Rename stage (allocate new mapping)
    input rename_valid,
    input [4:0] arch_dest,                          // Architectural register
    input [$clog2(NUM_PHYS_REGS)-1:0] phys_dest,   // New physical register
    
    // Lookup stage (read current mapping)
    input [4:0] arch_src1,
    input [4:0] arch_src2,
    output [$clog2(NUM_PHYS_REGS)-1:0] phys_src1,
    output [$clog2(NUM_PHYS_REGS)-1:0] phys_src2,
    
    // Commit stage (update committed state)
    input commit_valid,
    input [4:0] commit_arch_reg,
    input [$clog2(NUM_PHYS_REGS)-1:0] commit_phys_reg,
    
    // Misprediction recovery
    input flush,
    input [NUM_ARCH_REGS-1:0][$clog2(NUM_PHYS_REGS)-1:0] checkpoint_rat
);

    // Speculative RAT (updated on rename)
    reg [$clog2(NUM_PHYS_REGS)-1:0] spec_rat [NUM_ARCH_REGS-1:0];
    
    // Committed RAT (updated on commit)
    reg [$clog2(NUM_PHYS_REGS)-1:0] commit_rat [NUM_ARCH_REGS-1:0];
    
    // Combinational lookup
    assign phys_src1 = spec_rat[arch_src1];
    assign phys_src2 = spec_rat[arch_src2];
    
    always @(posedge clk) begin
        if (rst) begin
            // Initialize: arch reg i maps to phys reg i
            integer i;
            for (i = 0; i < NUM_ARCH_REGS; i = i + 1) begin
                spec_rat[i] <= i;
                commit_rat[i] <= i;
            end
        end else if (flush) begin
            // Restore from checkpoint on misprediction
            integer i;
            for (i = 0; i < NUM_ARCH_REGS; i = i + 1) begin
                spec_rat[i] <= checkpoint_rat[i];
            end
        end else begin
            // Normal operation
            if (rename_valid && arch_dest != 0) begin  // x0 never renamed
                spec_rat[arch_dest] <= phys_dest;
            end
            
            if (commit_valid && commit_arch_reg != 0) begin
                commit_rat[commit_arch_reg] <= commit_phys_reg;
            end
        end
    end

endmodule

`endif // REGISTER_ALIAS_TABLE_V
