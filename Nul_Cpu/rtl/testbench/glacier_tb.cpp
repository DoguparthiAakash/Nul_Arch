#include <verilated.h>
#include "Vglacier_top.h"
#include <iostream>

// Standard C++ Testbench for Verilator
// Drives the Glacier SoC and monitors Output

vluint64_t main_time = 0;

double sc_time_stamp() {
    return main_time;
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Vglacier_top* top = new Vglacier_top;
    
    // Enable Waveform Tracing
    Verilated::traceEverOn(true);
    
    // Reset Sequence
    top->clk = 0;
    top->rst_n = 0;
    top->temp_sensor_i = 40; // Cold
    top->workload_i = 0;     // Idle
    
    std::cout << "[Testbench] Starting Glacier SoC Simulation..." << std::endl;
    
    // Simulation Loop
    while (!Verilated::gotFinish() && main_time < 200) {
        if (main_time > 10) top->rst_n = 1; // Release Reset
        
        // Toggle Clock
        if ((main_time % 5) == 0) top->clk = !top->clk;
        
        // --- Test Scenario 1: Idle (E-Mode expected) ---
        if (main_time == 50) {
             std::cout << "[Scenario] IDLE: Check E-Mode" << std::endl;
        }
        
        // --- Test Scenario 2: High Load (P-Mode switch expected) ---
        if (main_time == 80) {
            top->workload_i = 15; // Max Load
            std::cout << "[Scenario] LOAD SPIKE: Requesting P-Mode..." << std::endl;
        }
        
        // --- Test Scenario 3: Thermal Event (Throttle expected) ---
        if (main_time == 150) {
            top->temp_sensor_i = 90; // Overheating
            std::cout << "[Scenario] OVERHEAT: Triggering Thermal Throttle..." << std::endl;
        }
        
        top->eval();
        
        // Monitor Outputs on Clock Edge
        if (top->clk == 1 && (main_time % 10 == 0)) {
            printf("Time: %lld | Temp: %d | Load: %d | Mode: %s | Result: %ld | GPU: %s\n",
                main_time,
                top->temp_sensor_i,
                top->workload_i,
                top->mode_led_o ? "P-MODE" : "E-MODE",
                top->debug_result_o,
                top->gpu_busy_led_o ? "BUSY" : "IDLE"
            );
        }
        
        main_time++;
    }
    
    top->final();
    delete top;
    std::cout << "[Testbench] Simulation Finished." << std::endl;
    return 0;
}
