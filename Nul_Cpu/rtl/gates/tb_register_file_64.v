// Testbench for Glacier/Nul 64-bit Register File
// Verifies 32x64-bit register file operation

`timescale 1ns/1ps

module tb_register_file_64;
    reg clk;
    reg rst;
    reg write_enable;
    reg [4:0] read_reg1;
    reg [4:0] read_reg2;
    reg [4:0] write_reg;
    reg [63:0] write_data;
    
    wire [63:0] read_data1;
    wire [63:0] read_data2;
    
    // Instantiate RF
    register_file_32x64 rf (
        .clk(clk),
        .rst(rst),
        .write_enable(write_enable),
        .read_reg1(read_reg1),
        .read_reg2(read_reg2),
        .write_reg(write_reg),
        .write_data(write_data),
        .read_data1(read_data1),
        .read_data2(read_data2)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    integer passed, failed;
    
    initial begin
        $dumpfile("register_file_64.vcd");
        $dumpvars(0, tb_register_file_64);
        
        passed = 0;
        failed = 0;
        clk = 0;
        rst = 1;
        write_enable = 0;
        write_reg = 0;
        write_data = 0;
        read_reg1 = 0;
        read_reg2 = 0;
        
        $display("\n╔════════════════════════════════════════════════════════════╗");
        $display("║       Glacier/Nul CPU - 64-bit Register File Test          ║");
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        // Reset sequence
        #10 rst = 0;
        
        // Test 1: Write to x1 and read back (Full 64-bit value)
        $display("Test 1: Write to x1 (64-bit)");
        write_reg = 1;
        write_data = 64'hDEADBEEFCAFEBABE;
        write_enable = 1;
        #10; // Wait for clock edge
        write_enable = 0;
        
        // Read back from port 1
        read_reg1 = 1;
        #5;
        $display("  Read x1: 0x%h", read_data1);
        $display("  Expect : 0xDEADBEEFCAFEBABE");
        
        if (read_data1 == 64'hDEADBEEFCAFEBABE) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Test 2: x0 Hardwire Check
        $display("Test 2: x0 Hardwire");
        write_reg = 0;
        write_data = 64'hFFFFFFFFFFFFFFFF;
        write_enable = 1;
        #10;
        write_enable = 0;
        
        read_reg1 = 0;
        #5;
        $display("  Read x0: 0x%h", read_data1);
        if (read_data1 == 64'h0000000000000000) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Test 3: Dual Read Ports
        $display("Test 3: Dual Read Ports");
        // Write to x2
        write_reg = 2;
        write_data = 64'h1234567890ABCDEF;
        write_enable = 1;
        #10 write_enable = 0;
        
        read_reg1 = 1; // DEADBEEF...
        read_reg2 = 2; // 12345678...
        #5;
        
        if (read_data1 == 64'hDEADBEEFCAFEBABE && read_data2 == 64'h1234567890ABCDEF) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Final Summary
        $display("╔════════════════════════════════════════════════════════════╗");
        $display("║  Passed: %2d                                                ║", passed);
        $display("║  Failed: %2d                                                ║", failed);
        $display("╚════════════════════════════════════════════════════════════╝");
        
        $finish;
    end

endmodule
