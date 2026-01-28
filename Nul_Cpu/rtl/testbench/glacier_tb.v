`timescale 1ns / 1ps

module glacier_tb;

    // Clock and Reset
    reg clk;
    reg rst_n;
    
    // Core Signals
    wire mode_signal;
    wire [1:0] p_state;
    wire [63:0] alu_result;
    
    // Sensor Inputs (Mock)
    reg [7:0] temp_sensor_mock;
    reg [3:0] workload_mock;
    
    // ALU Inputs
    reg [63:0] op_a, op_b;
    reg [3:0]  op_code;
    
    // GPU Signals
    reg gpu_enable;
    reg [3:0] gpu_func;
    wire gpu_busy;
    wire gpu_irq;

    // Instantiate Controller
    glacier_ctrl u_ctrl (
        .clk(clk),
        .rst_n(rst_n),
        .temp_sensor_i(temp_sensor_mock),
        .perf_demand_i(workload_mock),
        .mode_o(mode_signal),
        .p_state_o(p_state)
    );

    // Instantiate ALU
    glacier_alu u_alu (
        .clk(clk),
        .rst_n(rst_n),
        .mode_i(mode_signal),
        .op_i(op_code),
        .op_a_i(op_a),
        .op_b_i(op_b),
        .res_o(alu_result),
        .done_o() // unused
    );
    
    // Instantiate GPU
    glacier_gpu u_gpu (
        .clk(clk),
        .rst_n(rst_n),
        .enable_i(gpu_enable),
        .func_i(gpu_func),
        .data_ptr_i(64'd0),
        .busy_o(gpu_busy),
        .irq_o(gpu_irq)
    );

    // Clock Generation
    always #5 clk = ~clk; // 100MHz simulated clock

    initial begin
        // Trace Setup
        $dumpfile("glacier_trace.vcd");
        $dumpvars(0, glacier_tb);
        
        // Initialize
        clk = 0;
        rst_n = 0;
        temp_sensor_mock = 40; // Cool
        workload_mock = 5;     // Low Load
        gpu_enable = 0;
        
        #20 rst_n = 1;
        
        // Test 1: P-Mode Capability
        $display("[%0t] Starting Test...", $time);
        workload_mock = 15; // High demand
        #100; // Wait for state transition
        
        op_code = 4'b1000; // MUL
        op_a = 10;
        op_b = 5;
        #10;
        $display("[%0t] P-Mode MUL (10*5): Result = %d (Expected 50)", $time, alu_result);
        
        // Test 2: Thermal Throttling -> E-Mode
        temp_sensor_mock = 90; // HOT!
        #100; // Wait for throttle
        
        $display("[%0t] Triggered Thermal Event. Mode Signal: %b (Expected 0)", $time, mode_signal);
        
        // Test 3: GPU Video Encode
        gpu_enable = 1;
        gpu_func = 2; // Encode
        #20;
        $display("[%0t] GPU Status: Busy=%b (Expected 1)", $time, gpu_busy);
        wait(gpu_irq);
        $display("[%0t] GPU Finished Video Encode.", $time);

        $finish;
    end

endmodule
