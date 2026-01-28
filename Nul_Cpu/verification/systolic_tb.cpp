#include "Vsystolic_array_4x4.h"
#include "verilated.h"
#include <iostream>
#include <iomanip>

// Helper to print 4x4 matrix
void print_matrix(Vsystolic_array_4x4* top) {
    std::cout << "┌                                         ┐" << std::endl;
    std::cout << "│ " << std::setw(8) << top->c00 << " " << std::setw(8) << top->c01 << " " << std::setw(8) << top->c02 << " " << std::setw(8) << top->c03 << " │" << std::endl;
    std::cout << "│ " << std::setw(8) << top->c10 << " " << std::setw(8) << top->c11 << " " << std::setw(8) << top->c12 << " " << std::setw(8) << top->c13 << " │" << std::endl;
    std::cout << "│ " << std::setw(8) << top->c20 << " " << std::setw(8) << top->c21 << " " << std::setw(8) << top->c22 << " " << std::setw(8) << top->c23 << " │" << std::endl;
    std::cout << "│ " << std::setw(8) << top->c30 << " " << std::setw(8) << top->c31 << " " << std::setw(8) << top->c32 << " " << std::setw(8) << top->c33 << " │" << std::endl;
    std::cout << "└                                         ┘" << std::endl;
}

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Vsystolic_array_4x4* top = new Vsystolic_array_4x4;

    std::cout << "[XT] Starting Tensor Core Simulation..." << std::endl;

    // Reset
    top->clk = 0; top->rst_n = 0; top->clear = 1; top->eval();
    top->clk = 1; top->rst_n = 0; top->eval();
    top->clk = 0; top->rst_n = 1; top->clear = 0; top->eval();

    // Test: A = Identity, B = Values [1,2,3,4...]
    // In a systolic array, data must be staggered. 
    // For simplicity of this test, we accept that results propagate over time.
    
    std::cout << "[XT] Feeding Inputs..." << std::endl;
    
    // Feed inputs for 10 cycles
    for(int i=0; i<10; i++) {
        // Simple input pattern
        top->a0 = 1; top->a1 = 1; top->a2 = 1; top->a3 = 1;
        top->b0 = 2; top->b1 = 2; top->b2 = 2; top->b3 = 2;
        
        // Clock
        top->clk = 1; top->eval();
        top->clk = 0; top->eval();
    }
    
    std::cout << "[XT] Matrix Result (Should be accumulating):" << std::endl;
    print_matrix(top);
    
    std::cout << "[XT] Clearing Accumulators..." << std::endl;
    top->clear = 1;
    top->clk = 1; top->eval();
    top->clk = 0; top->eval();
    top->clear = 0;
    
    std::cout << "[XT] Matrix Result (Should be 0):" << std::endl;
    print_matrix(top);

    delete top;
    return 0;
}
