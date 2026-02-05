/*
 * Module: branch_pred_tb
 * Description: Specialized testbench for Branch Predictor verification
 */
`timescale 1ns/1ps

module branch_pred_tb;

    reg clk;
    reg rst_n;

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
    assign imem_data = ram[imem_addr[11:2]];

    always @(posedge clk) begin
        if (dmem_we) ram[dmem_addr[11:2]] <= dmem_wdata;
        dmem_rdata <= ram[dmem_addr[11:2]];
    end

    // Clock Gen
    initial clk = 0;
    always #5 clk = ~clk;

    // Test Sequence
    initial begin
        $display("--- Starting Branch Predictor Verification ---");
        
        // Loop Test Program (Assembled manually)
        ram[0] = 32'h00A00093; // 00: addi x1, x0, 10
        ram[1] = 32'h00000113; // 04: addi x2, x0, 0
        ram[2] = 32'h00110113; // 08: addi x2, x2, 1 (LOOP START)
        ram[3] = 32'hFFF08093; // 0C: addi x1, x1, -1
        ram[4] = 32'hFE009CE3; // 10: bne  x1, x0, -8 (Jump to 0x08)
        ram[5] = 32'h00A00193; // 14: addi x3, x0, 10
        ram[6] = 32'h00310663; // 18: beq  x2, x3, +12 (Jump to 0x24)
        ram[7] = 32'h00100F93; // 1C: addi x31, x0, 1 (FAIL)
        ram[8] = 32'h00100073; // 20: ebreak
        ram[9] = 32'h00200F93; // 24: addi x31, x0, 2 (PASS)
        ram[10]= 32'h00100073; // 28: ebreak

        // Reset
        rst_n = 0;
        #20 rst_n = 1;

        // Monitor
        repeat (1000) begin
            @(posedge clk);
            // Wait for terminal state (ebreak at 0x28)
            if (imem_addr == 32'h28) begin
                $display("SUCCESS: Branch loop completed correctly.");
                $finish;
            end
        end
        
        $display("TIMEOUT: Simulation took too long.");
        $finish;
    end

    initial begin
        $dumpfile("glacier_branch_test.vcd");
        $dumpvars(0, branch_pred_tb);
    end

endmodule
