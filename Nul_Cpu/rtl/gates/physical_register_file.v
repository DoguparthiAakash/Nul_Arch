// Physical Register File for Out-of-Order Execution
// Supports register renaming with 128 physical registers
// Maps to 32 architectural RISC-V registers

`ifndef PHYSICAL_REGISTER_FILE_V
`define PHYSICAL_REGISTER_FILE_V

module physical_register_file #(
    parameter NUM_PHYS_REGS = 128,  // Physical registers (4x architectural)
    parameter NUM_ARCH_REGS = 32,   // Architectural registers
    parameter DATA_WIDTH = 64
) (
    input clk,
    input rst,
    
    // Read ports (4 ports for 2-wide superscalar)
    input [$clog2(NUM_PHYS_REGS)-1:0] read_addr1,
    input [$clog2(NUM_PHYS_REGS)-1:0] read_addr2,
    input [$clog2(NUM_PHYS_REGS)-1:0] read_addr3,
    input [$clog2(NUM_PHYS_REGS)-1:0] read_addr4,
    
    output [DATA_WIDTH-1:0] read_data1,
    output [DATA_WIDTH-1:0] read_data2,
    output [DATA_WIDTH-1:0] read_data3,
    output [DATA_WIDTH-1:0] read_data4,
    
    // Write ports (2 ports for 2-wide commit)
    input write_enable1,
    input [$clog2(NUM_PHYS_REGS)-1:0] write_addr1,
    input [DATA_WIDTH-1:0] write_data1,
    
    input write_enable2,
    input [$clog2(NUM_PHYS_REGS)-1:0] write_addr2,
    input [DATA_WIDTH-1:0] write_data2,
    
    // Ready bits (for scoreboarding)
    output [NUM_PHYS_REGS-1:0] ready_bits
);

    // Physical register storage
    reg [DATA_WIDTH-1:0] registers [NUM_PHYS_REGS-1:0];
    
    // Ready bits (1 = value available, 0 = waiting for write)
    reg [NUM_PHYS_REGS-1:0] ready;
    
    // Combinational reads (bypass-friendly)
    assign read_data1 = registers[read_addr1];
    assign read_data2 = registers[read_addr2];
    assign read_data3 = registers[read_addr3];
    assign read_data4 = registers[read_addr4];
    assign ready_bits = ready;
    
    // Sequential writes
    always @(posedge clk) begin
        if (rst) begin
            // Initialize all to zero
            integer i;
            for (i = 0; i < NUM_PHYS_REGS; i = i + 1) begin
                registers[i] <= 0;
                ready[i] <= 1;  // All ready initially
            end
        end else begin
            // Write port 1
            if (write_enable1) begin
                registers[write_addr1] <= write_data1;
                ready[write_addr1] <= 1;
            end
            
            // Write port 2
            if (write_enable2) begin
                registers[write_addr2] <= write_data2;
                ready[write_addr2] <= 1;
            end
        end
    end
    
    // Mark register as not ready when allocated (external signal needed)
    // This would be driven by the rename stage

endmodule

`endif // PHYSICAL_REGISTER_FILE_V
