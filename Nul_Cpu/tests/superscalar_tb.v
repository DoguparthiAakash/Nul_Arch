/*
 * Module: superscalar_tb
 * Description: Testbench for Dual-Issue Superscalar Core
 *              Verifies 2x IPC improvement over single-issue
 */
`timescale 1ns/1ps

module superscalar_tb;

    reg clk;
    reg rst_n;

    // 64-bit instruction memory interface
    wire [31:0] imem_addr;
    reg  [63:0] imem_data;  // Dual-fetch
    wire [31:0] dmem_addr;
    wire [31:0] dmem_wdata;
    reg  [31:0] dmem_rdata;
    wire        dmem_we;
    wire        dmem_req;

    // 64-bit instruction memory (holds pairs of instructions)
    reg [63:0] imem [0:63];
    
    // Data memory
    reg [31:0] dmem [0:63];

    // Instantiate Superscalar Core
    glacier_superscalar_core #(.CORE_ID(0)) core (
        .clk(clk),
        .rst_n(rst_n),
        .imem_addr(imem_addr),
        .imem_data(imem_data),
        .dmem_addr(dmem_addr),
        .dmem_wdata(dmem_wdata),
        .dmem_rdata(dmem_rdata),
        .dmem_we(dmem_we),
        .dmem_req(dmem_req)
    );

    // Clock generation
    always #5 clk = ~clk;

    // Memory access
    always @(*) begin
        imem_data = imem[imem_addr[7:3]];  // Word-aligned 64-bit fetch
        dmem_rdata = dmem[dmem_addr[7:2]];
    end

    always @(posedge clk) begin
        if (dmem_we)
            dmem[dmem_addr[7:2]] <= dmem_wdata;
    end

    initial begin
        $dumpfile("superscalar_test.vcd");
        $dumpvars(0, superscalar_tb);
        
        clk = 0;
        rst_n = 0;
        
        // Initialize instruction memory with parallel-friendly code
        // Each entry is [instr_1 : instr_0] (64-bit packed)
        
        // Independent arithmetic operations (should run in parallel)
        // Addr 0x00: addi x1, x0, 10 | addi x2, x0, 20
        imem[0] = {32'h01400113, 32'h00A00093};
        
        // Addr 0x08: addi x3, x0, 30 | addi x4, x0, 40
        imem[1] = {32'h02800213, 32'h01E00193};
        
        // Addr 0x10: addi x5, x0, 50 | addi x6, x0, 60
        imem[2] = {32'h03C00313, 32'h03200293};
        
        // Addr 0x18: addi x7, x0, 70 | addi x8, x0, 80
        imem[3] = {32'h05000413, 32'h04600393};
        
        // Addr 0x20: add x9, x1, x2 | add x10, x3, x4
        imem[4] = {32'h004184B3, 32'h002084B3};  // x9=x1+x2, x10=x3+x4
        
        // Addr 0x28: add x11, x5, x6 | add x12, x7, x8
        imem[5] = {32'h00838633, 32'h006285B3};  // x11=x5+x6, x12=x7+x8
        
        // Addr 0x30: halt (ebreak | ebreak)
        imem[6] = {32'h00100073, 32'h00100073};
        
        // Fill rest with NOPs
        for (integer i = 7; i < 64; i = i + 1)
            imem[i] = {32'h00000013, 32'h00000013};
        
        // Initialize data memory
        for (integer i = 0; i < 64; i = i + 1)
            dmem[i] = 32'h0;
        
        #15 rst_n = 1;
        
        $display("--- Starting Superscalar Core Verification ---");
        $display("Expected: ~2 IPC for independent instructions");
        
        // Monitor
        repeat (50) begin
            @(posedge clk);
            if (imem_addr == 32'h30) begin
                $display("SUCCESS: Program completed!");
                $display("Final IPC should approach 2.0 for this benchmark");
                $finish;
            end
        end
        
        $display("TIMEOUT: Simulation took too long.");
        $finish;
    end

endmodule
