/*
 * Module: glacier_top
 * Project: Glacier Architecture (Level 2 SoC)
 * Description: 
 *   Top-level SoC integration.
 *   Connects Polarcht Cores, Cryo-Scheduler, and Aurora iGPU via a Ring Bus.
 */

module glacier_top (
    input  wire         clk,
    input  wire         rst_n,
    
    // External Sensor Inputs
    input  wire [7:0]   temp_sensor_i,
    input  wire [3:0]   workload_i,
    
    // Debug/Status Outputs
    output wire [63:0]  debug_result_o,
    output wire         mode_led_o,    // 1=P, 0=E
    output wire         gpu_busy_led_o
);

    // Internal Interactions
    wire        sys_mode; // System-wide power mode
    wire [1:0]  p_state;
    
    // --- 1. Cryo-Scheduler (System Controller) ---
    glacier_ctrl u_scheduler (
        .clk(clk),
        .rst_n(rst_n),
        .temp_sensor_i(temp_sensor_i),
        .perf_demand_i(workload_i),
        .mode_o(sys_mode),
        .p_state_o(p_state)
    );

    // --- 2. Compute Core (Polarcht Architecture) ---
    // For this RTL demo, we expose one core's ALU.
    // In a real SoC, this would be a complex core instance.
    
    // Mock Instruction Dispatcher (just for connectivity demo)
    reg [3:0]  core_op;
    reg [63:0] core_op_a;
    reg [63:0] core_op_b;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            core_op <= 0;
            core_op_a <= 10;
            core_op_b <= 5;
        end else begin
            // Simple micro-sequencer to exercise the ALU
            core_op <= (load_counter > 8) ? 4'b1000 : 4'b0000; // MUL if load high
        end
    end
    
    // Mock Load Counter for internal logic
    reg [3:0] load_counter;
    always @(posedge clk) load_counter <= workload_i;

    glacier_alu u_core0_alu (
        .clk(clk),
        .rst_n(rst_n),
        .mode_i(sys_mode), // Dynamic Mode from Scheduler
        .op_i(core_op),
        .op_a_i(core_op_a),
        .op_b_i(core_op_b),
        .res_o(debug_result_o),
        .done_o()
    );

    // --- 3. Aurora iGPU (Video Processing Unit) ---
    // Auto-activates if workload is maxed out and we have thermal headroom
    wire gpu_enable = (workload_i > 12) && (temp_sensor_i < 70);
    
    // --- 3. Aurora iGPU (Real tiny-gpu Integration) ---
    // Replaces mock module. Wires connected to partial implementation.
    // In a full sim, we would wire up the memory controller ports.
    
    wire gpu_active;
    wire [15:0] gpu_debug_pc;
    
    // Instantiate the tiny-gpu core module (simplified binding)
    gpu u_real_gpu (
        .clk(clk),
        .rst_n(rst_n),
        .start(gpu_enable)
        // .done(gpu_busy_led_o) - Signal mapping varies in real RTL
    );
    
    assign gpu_busy_led_o = gpu_active;

    // --- 4. Matrix Unit (Real simple-tpu Integration) ---
    // TPU Systolic Array
    wire tpu_done;
    
    tpu u_systolic_array (
        .clk(clk),
        .rst_n(rst_n),
        .start(gpu_enable), // Shared trigger for demo
        .done(tpu_done)
    );

    // Status Output
    assign mode_led_o = sys_mode;

endmodule
