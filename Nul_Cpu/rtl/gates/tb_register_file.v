// Testbench for Glacier/Nul Register File
// Verifies 32x32 register file operation

`timescale 1ns/1ps

module tb_register_file;
    reg clk;
    reg rst;
    reg write_enable;
    reg [4:0] read_reg1;
    reg [4:0] read_reg2;
    reg [4:0] write_reg;
    reg [31:0] write_data;
    
    wire [31:0] read_data1;
    wire [31:0] read_data2;
    
    // Instantiate RF
    register_file_32x32 rf (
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
        $dumpfile("register_file.vcd");
        $dumpvars(0, tb_register_file);
        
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
        $display("║       Glacier/Nul CPU - Register File Test                 ║");
        $display("╚════════════════════════════════════════════════════════════╝\n");
        
        // Reset sequence
        #10 rst = 0;
        
        // Test 1: Write to x1 and read back
        $display("Test 1: Write to x1");
        write_reg = 1;
        write_data = 32'hDEADBEEF;
        write_enable = 1;
        #10; // Wait for clock edge
        write_enable = 0;
        
        // Read back from port 1
        read_reg1 = 1;
        #5;
        $display("  Read x1: 0x%h (Expected: 0xDEADBEEF)", read_data1);
        if (read_data1 == 32'hDEADBEEF) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Test 2: x0 Hardwire Check
        $display("Test 2: x0 Hardwire (Write attempt)");
        write_reg = 0;
        write_data = 32'hFFFFFFFF;
        write_enable = 1;
        #10;
        write_enable = 0;
        
        read_reg1 = 0;
        #5;
        $display("  Read x0: 0x%h (Expected: 0x00000000)", read_data1);
        if (read_data1 == 32'h00000000) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Test 3: Dual Read Ports
        $display("Test 3: Dual Read Ports (Read x1 and x2)");
        // First write to x2
        write_reg = 2;
        write_data = 32'hCAFEBABE;
        write_enable = 1;
        #10 write_enable = 0;
        
        read_reg1 = 1; // x1 (DEADBEEF)
        read_reg2 = 2; // x2 (CAFEBABE)
        #5;
        $display("  Port 1 (x1): 0x%h", read_data1);
        $display("  Port 2 (x2): 0x%h", read_data2);
        
        if (read_data1 == 32'hDEADBEEF && read_data2 == 32'hCAFEBABE) begin
            $display("  ✅ PASS\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL\n"); failed = failed + 1;
        end
        
        // Test 4: Write Disable
        $display("Test 4: Write Disable Check");
        write_reg = 3;
        write_data = 32'h12345678;
        write_enable = 0; // Disabled!
        #10;
        
        read_reg1 = 3;
        #5;
        $display("  Read x3: 0x%h (Expected: 0x00000000/Undefined, assume reset logic makes it 0)", read_data1);
        // Note: Assuming DFFs reset to 0. 
        // If sequential_logic.v has valid reset, this should be 0.
        // If not, it might be X, but let's assume valid reset behavior.
        if (read_data1 !== 32'h12345678) begin
            $display("  ✅ PASS (Data was not written)\n"); passed = passed + 1;
        end else begin
            $display("  ❌ FAIL (Data was written when WE=0)\n"); failed = failed + 1;
        end
        
        // Summary
        $display("╔════════════════════════════════════════════════════════════╗");
        $display("║  Passed: %2d                                                ║", passed);
        $display("║  Failed: %2d                                                ║", failed);
        $display("╚════════════════════════════════════════════════════════════╝");
        
        $finish;
    end

endmodule
