// Free List for Physical Register Management
// Tracks which physical registers are available for allocation
// Uses circular FIFO for allocation/deallocation

`ifndef FREE_LIST_V
`define FREE_LIST_V

module free_list #(
    parameter NUM_PHYS_REGS = 128,
    parameter NUM_ARCH_REGS = 32
) (
    input clk,
    input rst,
    
    // Allocate (rename stage)
    input alloc_valid,
    output reg [$clog2(NUM_PHYS_REGS)-1:0] alloc_phys_reg,
    output reg alloc_ready,
    
    // Deallocate (commit stage - free old mapping)
    input dealloc_valid,
    input [$clog2(NUM_PHYS_REGS)-1:0] dealloc_phys_reg,
    
    // Status
    output reg [$clog2(NUM_PHYS_REGS):0] free_count
);

    // Free list storage (FIFO)
    reg [$clog2(NUM_PHYS_REGS)-1:0] free_regs [NUM_PHYS_REGS-1:0];
    reg [$clog2(NUM_PHYS_REGS)-1:0] head, tail;
    
    // Calculate free count
    always @(*) begin
        if (tail >= head)
            free_count = tail - head;
        else
            free_count = NUM_PHYS_REGS - head + tail;
    end
    
    // Ready if we have free registers
    always @(*) begin
        alloc_ready = (free_count > 0);
        alloc_phys_reg = free_regs[head];
    end
    
    always @(posedge clk) begin
        if (rst) begin
            // Initialize free list with registers 32-127
            // (0-31 are initial mappings for architectural regs)
            integer i;
            for (i = NUM_ARCH_REGS; i < NUM_PHYS_REGS; i = i + 1) begin
                free_regs[i - NUM_ARCH_REGS] <= i;
            end
            head <= 0;
            tail <= NUM_PHYS_REGS - NUM_ARCH_REGS;
        end else begin
            // Allocate
            if (alloc_valid && alloc_ready) begin
                head <= head + 1;
            end
            
            // Deallocate
            if (dealloc_valid) begin
                free_regs[tail] <= dealloc_phys_reg;
                tail <= tail + 1;
            end
        end
    end

endmodule

`endif // FREE_LIST_V
