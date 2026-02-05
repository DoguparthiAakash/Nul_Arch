/*
 * Module: glacier_physical_regfile
 * Description: Physical Register File with Register Renaming Support
 *              256 physical registers, RAT (Register Alias Table), RRAT
 */
module glacier_physical_regfile #(
    parameter NUM_ARCH_REGS = 32,
    parameter NUM_PHYS_REGS = 256,
    parameter PHYS_REG_ADDR_WIDTH = 8,
    parameter ROB_ADDR_WIDTH = 9
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Rename Interface (from Decode)
    input  wire        rename_valid_i,
    input  wire [4:0]  rename_rd_i,        // Architectural destination
    output wire [PHYS_REG_ADDR_WIDTH-1:0] rename_phys_rd_o,  // Allocated physical reg
    output wire        rename_ready_o,     // Free list not empty
    
    // Read Interface (for Issue)
    input  wire [4:0]  read_rs1_arch_i,
    input  wire [4:0]  read_rs2_arch_i,
    output wire [PHYS_REG_ADDR_WIDTH-1:0] read_rs1_phys_o,
    output wire [PHYS_REG_ADDR_WIDTH-1:0] read_rs2_phys_o,
    output wire        read_rs1_ready_o,
    output wire        read_rs2_ready_o,
    output wire [31:0] read_rs1_data_o,
    output wire [31:0] read_rs2_data_o,
    
    // Write Interface (from Commit)
    input  wire        commit_valid_i,
    input  wire [4:0]  commit_rd_arch_i,
    input  wire [PHYS_REG_ADDR_WIDTH-1:0] commit_phys_rd_i,
    input  wire [31:0] commit_data_i,
    
    // Writeback Interface (from Execution - marks ready before commit)
    input  wire        writeback_valid_i,
    input  wire [PHYS_REG_ADDR_WIDTH-1:0] writeback_phys_rd_i,
    input  wire [31:0] writeback_data_i,
    
    // Flush Interface
    input  wire        flush_i
);

    // Physical Register File
    reg [31:0] phys_regs [0:NUM_PHYS_REGS-1];
    reg        phys_ready [0:NUM_PHYS_REGS-1]; // Is the value valid?
    
    // Register Alias Table (RAT) - Speculative mapping
    reg [PHYS_REG_ADDR_WIDTH-1:0] rat [0:NUM_ARCH_REGS-1];
    
    // Retired RAT (RRAT) - Committed state for recovery
    reg [PHYS_REG_ADDR_WIDTH-1:0] rrat [0:NUM_ARCH_REGS-1];
    
    // Free List - Circular buffer of available physical registers
    reg [PHYS_REG_ADDR_WIDTH-1:0] free_list [0:NUM_PHYS_REGS-1];
    reg [PHYS_REG_ADDR_WIDTH-1:0] free_head, free_tail;
    reg [PHYS_REG_ADDR_WIDTH:0] free_count;
    
    assign rename_ready_o = (free_count > 0);
    assign rename_phys_rd_o = free_list[free_head];
    
    // Read from RAT
    assign read_rs1_phys_o = rat[read_rs1_arch_i];
    assign read_rs2_phys_o = rat[read_rs2_arch_i];
    assign read_rs1_ready_o = phys_ready[rat[read_rs1_arch_i]];
    assign read_rs2_ready_o = phys_ready[rat[read_rs2_arch_i]];
    assign read_rs1_data_o = phys_regs[rat[read_rs1_arch_i]];
    assign read_rs2_data_o = phys_regs[rat[read_rs2_arch_i]];
    
    // Initialization
    initial begin
        for (integer i = 0; i < NUM_PHYS_REGS; i = i + 1) begin
            phys_regs[i] = 32'h0;
            phys_ready[i] = 1'b1; // Initially all ready (0)
        end
        // Initial mapping: arch reg i -> phys reg i
        for (integer i = 0; i < NUM_ARCH_REGS; i = i + 1) begin
            rat[i] = i[PHYS_REG_ADDR_WIDTH-1:0];
            rrat[i] = i[PHYS_REG_ADDR_WIDTH-1:0];
        end
        // Free list: phys regs 32-255 are free
        for (integer i = 0; i < NUM_PHYS_REGS - NUM_ARCH_REGS; i = i + 1) begin
            free_list[i] = (i + NUM_ARCH_REGS);
        end
        free_head = 0;
        free_tail = NUM_PHYS_REGS - NUM_ARCH_REGS;
        free_count = NUM_PHYS_REGS - NUM_ARCH_REGS;
    end
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Reset to initial state
            for (integer i = 0; i < NUM_ARCH_REGS; i = i + 1) begin
                rat[i] <= i[PHYS_REG_ADDR_WIDTH-1:0];
                rrat[i] <= i[PHYS_REG_ADDR_WIDTH-1:0];
            end
            free_head <= 0;
            free_tail <= NUM_PHYS_REGS - NUM_ARCH_REGS;
            free_count <= NUM_PHYS_REGS - NUM_ARCH_REGS;
        end else if (flush_i) begin
            // Restore RAT from RRAT
            for (integer i = 0; i < NUM_ARCH_REGS; i = i + 1) begin
                rat[i] <= rrat[i];
            end
            // Free list recovery would be more complex in full impl
        end else begin
            // Rename: Allocate new physical register
            if (rename_valid_i && rename_ready_o && rename_rd_i != 5'd0) begin
                rat[rename_rd_i] <= free_list[free_head];
                phys_ready[free_list[free_head]] <= 1'b0; // Not ready until writeback
                free_head <= free_head + 1;
                free_count <= free_count - 1;
                $display("[PRF] Rename: x%0d -> p%0d", rename_rd_i, free_list[free_head]);
            end
            
            // Writeback: Mark physical register as ready
            if (writeback_valid_i) begin
                phys_regs[writeback_phys_rd_i] <= writeback_data_i;
                phys_ready[writeback_phys_rd_i] <= 1'b1;
                $display("[PRF] Writeback: p%0d = %h", writeback_phys_rd_i, writeback_data_i);
            end
            
            // Commit: Update RRAT and free old physical register
            if (commit_valid_i && commit_rd_arch_i != 5'd0) begin
                // Return old physical register to free list
                free_list[free_tail] <= rrat[commit_rd_arch_i];
                free_tail <= free_tail + 1;
                free_count <= free_count + 1;
                // Update RRAT
                rrat[commit_rd_arch_i] <= commit_phys_rd_i;
                $display("[PRF] Commit: x%0d -> p%0d (free p%0d)", 
                         commit_rd_arch_i, commit_phys_rd_i, rrat[commit_rd_arch_i]);
            end
        end
    end

endmodule
