/*
 * Module: phase2_integration_tb
 * Description: Verification for Glacier Fusion Phase 2 (Ring Bus & NPU)
 */
`timescale 1ns/1ps

module phase2_integration_tb;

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
    reg [31:0] ram [0:4095];
    
    assign imem_data = ram[imem_addr[13:2]];

    always @(posedge clk) begin
        if (dmem_we) ram[dmem_addr[13:2]] <= dmem_wdata;
        dmem_rdata <= ram[dmem_addr[13:2]];
    end

    // --- Clock Gen ---
    initial clk = 0;
    always #5 clk = ~clk;

    // --- Test Program ---
    initial begin
        $display("--- Starting Glacier Phase 2 Simulation ---");
        
        // 1. Configure NPU via Ring Bus (Addr 0x8xxx_xxxx)
        // LUI x1, 0x80000 -> x1 = 0x8000_0000
        ram[0] = 32'h800000B7;
        // ADDI x2, x0, 1 -> x2 = 1
        ram[1] = 32'h00100113;
        // SW x2, 0(x1) -> Write 'start' to NPU via Ring Bus
        ram[2] = 32'h0020A023;
        
        // 2. Access Sparse Core via Ring Bus (Addr 0x9xxx_xxxx)
        // LUI x3, 0x90000 -> x3 = 0x9000_0000
        ram[3] = 32'h900001B7;
        // LW x4, 0(x3) -> Read from Sparse Core (should return CAFE_BABE)
        ram[4] = 32'h0001A203;

        // Reset
        rst_n = 0;
        #20 rst_n = 1;

        // Monitoring
        repeat (200) begin
            @(posedge clk);
            if (imem_addr > 32'h14) begin
                $display("Phase 2 test sequence completed.");
                $finish;
            end
        end
        
        $display("Simulation timed out.");
        $finish;
    end

    initial begin
        $dumpfile("glacier_phase2.vcd");
        $dumpvars(0, phase2_integration_tb);
    end

endmodule
