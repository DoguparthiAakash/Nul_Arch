// Testbench for Glacier/Nul CPU Core 
// Verifies Instruction Execution

`timescale 1ns/1ps

module tb_cpu_core;
    reg clk;
    reg rst;
    reg [31:0] instruction;
    reg [63:0] mem_rdata;
    
    wire [63:0] pc_out;
    wire [63:0] alu_result;
    wire [63:0] mem_wdata;
    wire mem_read;
    wire mem_write;
    
    cpu_core uut (
        .clk(clk),
        .rst(rst),
        .instruction(instruction),
        .mem_rdata(mem_rdata),
        .pc_out(pc_out),
        .alu_result(alu_result),
        .mem_wdata(mem_wdata),
        .mem_read(mem_read),
        .mem_write(mem_write)
    );
    
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("cpu_core.vcd");
        $dumpvars(0, tb_cpu_core);
        
        clk = 0;
        rst = 1;
        instruction = 0;
        mem_rdata = 0;
        
        $display("\n╔════════════════════════════════════════════════════════════╗");
        $display("║       Glacier/Nul CPU - Core Integration Test              ║");
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        #10 rst = 0;
        
        // --- Test 1: ADDI x1, x0, 10 ---
        $display("T1: ADDI x1, x0, 10");
        instruction = 32'h00A00093;
        #10; // Wait for execution
        $display("    ALU Result: %d", alu_result);
        if (alu_result == 64'd10) $display("    ✅ PASS");
        else $display("    ❌ FAIL");
        
        // --- Test 2: ADD x2, x1, x1 ---
        $display("T2: ADD x2, x1, x1 (Expect 20)");
        instruction = 32'h00108133;
        #10;
        $display("    ALU Result: %d", alu_result);
        if (alu_result == 64'd20) $display("    ✅ PASS");
        else $display("    ❌ FAIL: Expected 20, Got %d. (Did x1 write fail?)", alu_result);
        
        // --- Test 3: SUB x3, x2, x1 ---
        $display("T3: SUB x3, x2, x1 (Expect 10)");
        instruction = 32'h401101B3;
        #10;
        $display("    ALU Result: %d", alu_result);
        if (alu_result == 64'd10) $display("    ✅ PASS");
        else $display("    ❌ FAIL");
        
        $display("Simulation finished.");
        $finish;
    end
endmodule
