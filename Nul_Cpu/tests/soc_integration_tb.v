/*
 * Module: soc_integration_tb
 * Description: System-level testbench for Glacier Fusion SoC
 */
`timescale 1ns/1ps

module soc_integration_tb;

    reg clk;
    reg rst_n;

    // Interfaces
    wire [31:0] imem_addr;
    wire [31:0] imem_data;
    wire [31:0] dmem_addr;
    wire [31:0] dmem_wdata;
    reg  [31:0] dmem_rdata;
    wire        dmem_we;
    wire [31:0] perf_stat;

    // --- Instantiate SoC ---
    glacier_fusion_soc soc (
        .clk(clk),
        .rst_n(rst_n),
        .imem_addr(imem_addr),
        .imem_data(imem_data),
        .dmem_addr_ext(dmem_addr),
        .dmem_wdata_ext(dmem_wdata),
        .dmem_rdata_ext(dmem_rdata),
        .dmem_we_ext(dmem_we),
        .perf_stat(perf_stat)
    );

    // --- Mock Memory (RAM) ---
    reg [31:0] ram [0:1023];
    
    // Instruction Fetch
    assign imem_data = ram[imem_addr[11:2]];

    // Data Access
    always @(posedge clk) begin
        if (dmem_we) ram[dmem_addr[11:2]] <= dmem_wdata;
        dmem_rdata <= ram[dmem_addr[11:2]];
    end

    // --- Clock Gen ---
    initial clk = 0;
    always #5 clk = ~clk;

    // --- Main Test Sequence ---
    initial begin
        $display("--- Starting Glacier Fusion SoC Simulation ---");
        
        // Load Test Program into RAM
        // Goal: Add r1, r2 -> r3; then write to TPU MMIO
        
        // 1. ADDI x1, x0, 10
        ram[0] = 32'h00A00093; 
        // 2. ADDI x2, x0, 20
        ram[1] = 32'h01400113;
        // 3. ADD x3, x1, x2
        ram[2] = 32'h002081B3;
        // 4. SW x3, 0(x0)  - Store result to verify
        ram[3] = 32'h00302023; 
        
        // TPU Configuration (MMIO)
        // 5. ADDI x4, x0, 8 (M=8)
        ram[4] = 32'h00800213;
        // 6. LUI x5, 0x80000 (TPU Base 0x80000000)
        ram[5] = 32'h800002B7;
        // 7. SW x4, 8(x5)  - Set M=8
        ram[6] = 32'h0042A423;
        // 8. ADDI x6, x0, 1
        ram[7] = 32'h00100313;
        // 9. SW x6, 0(x5)  - Start TPU
        ram[8] = 32'h0062A023;

        // Reset
        rst_n = 0;
        #20 rst_n = 1;

        // Monitor
        repeat (100) begin
            @(posedge clk);
            if (imem_addr > 32'h24) begin
                 $display("Simulation reached end of program.");
                 $finish;
            end
        end
        
        $display("Simulation timed out.");
        $finish;
    end

    initial begin
        $dumpfile("glacier_soc.vcd");
        $dumpvars(0, soc_integration_tb);
    end

endmodule
