#include "cpu_core.h"
#include "display.h"
#include <iostream>
#include <iomanip>
#include <chrono>

using namespace Glacier;

// Helper to encode instructions
uint32_t encode_r(uint8_t op, uint8_t rs1, uint8_t rs2, uint8_t rd, uint8_t funct) {
    return (op << 26) | (rs1 << 21) | (rs2 << 16) | (rd << 11) | funct;
}

uint32_t encode_i(uint8_t op, uint8_t rs, uint8_t rd, int16_t imm) {
    return (op << 26) | (rs << 21) | (rd << 16) | (imm & 0xFFFF);
}

int main() {
    std::cout << "\n╔════════════════════════════════════════════════════════════╗" << std::endl;
    std::cout << "║    Glacier/Nul CPU - PURE CPU Graphics Test               ║" << std::endl;
    std::cout << "║    100% Custom CPU - No PC CPU Logic!                     ║" << std::endl;
    std::cout << "╚════════════════════════════════════════════════════════════╝\n" << std::endl;
    
    // Initialize display
    Display display;
    if (!display.init()) {
        std::cerr << "❌ Failed to initialize display!" << std::endl;
        return 1;
    }
    
    // Initialize CPU
    CPU cpu;
    cpu.set_display(&display);
    
    std::cout << "✅ Glacier/Nul CPU initialized" << std::endl;
    std::cout << "✅ Framebuffer mapped to 0x10000-0x29563" << std::endl;
    std::cout << "\n🎯 IMPORTANT: Every pixel will be drawn by YOUR CPU!" << std::endl;
    std::cout << "   PC CPU only emulates instruction execution.\n" << std::endl;
    
    // ========================================================================
    // Simple test: Draw 10 red pixels
    // ========================================================================
    std::cout << "Test: CPU draws 10 red pixels" << std::endl;
    std::cout << "═══════════════════════════════" << std::endl;
    
    std::vector<uint32_t> program;
    
    // R1 = framebuffer base (0x10000)
    // We need to build 0x10000 = 65536
    program.push_back(encode_i(0x08, 0, 1, 256));      // ADDI R1, R0, 256
    program.push_back(encode_r(0x05, 1, 0, 1, 8));     // SHL R1, R1, 8 → R1 = 65536 = 0x10000
    
    // R2 = pixel counter (10 pixels)
    program.push_back(encode_i(0x08, 0, 2, 10));       // ADDI R2, R0, 10
    
    // R3 = red value (255)
    program.push_back(encode_i(0x08, 0, 3, 255));      // ADDI R3, R0, 255
    
    std::cout << "\nCPU Program:" << std::endl;
    std::cout << "  R1 = 0x10000 (framebuffer)" << std::endl;
    std::cout << "  R2 = 10 (counter)" << std::endl;
    std::cout << "  R3 = 255 (red)\n" << std::endl;
    
    // Loop: draw pixels
    int loop_start = program.size();
    std::cout << "Loop (address " << loop_start << "):" << std::endl;
    std::cout << "  SB R3, 0(R1)   # Write red" << std::endl;
    std::cout << "  SB R0, 1(R1)   # Write green=0" << std::endl;
    std::cout << "  SB R0, 2(R1)   # Write blue=0" << std::endl;
    std::cout << "  ADDI R1, R1, 3 # Next pixel" << std::endl;
    std::cout << "  ADDI R2, R2, -1 # Decrement counter" << std::endl;
    std::cout << "  BNE R2, R0, loop # Continue if R2 != 0\n" << std::endl;
    
    program.push_back(encode_i(0x13, 1, 3, 0));        // SB R3, 0(R1)
    program.push_back(encode_i(0x13, 1, 0, 1));        // SB R0, 1(R1)
    program.push_back(encode_i(0x13, 1, 0, 2));        // SB R0, 2(R1)
    program.push_back(encode_i(0x08, 1, 1, 3));        // ADDI R1, R1, 3
    program.push_back(encode_i(0x08, 2, 2, -1));       // ADDI R2, R2, -1
    program.push_back(encode_i(0x21, 2, 0, -(program.size() - loop_start + 1))); // BNE R2, R0, loop
    
    program.push_back(encode_i(0x3F, 0, 0, 0));        // HALT
    
    cpu.reset();
    cpu.load_program(program);
    
    std::cout << "Executing CPU instructions..." << std::endl;
    std::cout << "Cycle\tPC\tR1\t\tR2\tInstruction" << std::endl;
    std::cout << "-----\t----\t--------\t--\t-----------" << std::endl;
    
    auto start_time = std::chrono::high_resolution_clock::now();
    int cycle = 0;
    
    // Execute CPU step by step
    while (!cpu.is_halted() && cycle < 1000) {
        uint32_t pc = cpu.get_pc();
        uint32_t r1 = cpu.get_register(1);
        uint32_t r2 = cpu.get_register(2);
        
        // Show every instruction
        if (cycle < 50 || cycle % 10 == 0) {
            std::cout << cycle << "\t"
                      << "0x" << std::hex << std::setw(4) << std::setfill('0') << pc << "\t"
                      << "0x" << std::hex << std::setw(6) << std::setfill('0') << r1 << "\t"
                      << std::dec << r2 << "\t"
                      << cpu.disassemble(program[pc/4]) << std::endl;
        }
        
        cpu.step();
        cycle++;
        
        // Update display every 10 cycles
        if (cycle % 10 == 0) {
            display.update();
            display.handle_events();
        }
    }
    
    // Final update
    display.update();
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end_time - start_time);
    
    std::cout << "\n✅ CPU execution complete!\n" << std::endl;
    std::cout << "Performance:" << std::endl;
    std::cout << "  Total cycles: " << cycle << std::endl;
    std::cout << "  Time: " << duration.count() << " ms" << std::endl;
    std::cout << "  CPU speed: " << (cycle * 1000.0 / duration.count()) << " inst/sec" << std::endl;
    
    std::cout << "\nFinal CPU state:" << std::endl;
    std::cout << "  R1 = 0x" << std::hex << cpu.get_register(1) << " (should be 0x1001E)" << std::endl;
    std::cout << "  R2 = " << std::dec << cpu.get_register(2) << " (should be 0)" << std::endl;
    std::cout << "  R3 = " << cpu.get_register(3) << " (should be 255)" << std::endl;
    
    std::cout << "\n╔════════════════════════════════════════════════════════════╗" << std::endl;
    std::cout << "║  🎉 YOUR GLACIER/NUL CPU DREW THE PIXELS!                 ║" << std::endl;
    std::cout << "║                                                            ║" << std::endl;
    std::cout << "║  Every SB instruction was executed by YOUR CPU.           ║" << std::endl;
    std::cout << "║  PC CPU only emulated the instruction execution.          ║" << std::endl;
    std::cout << "║                                                            ║" << std::endl;
    std::cout << "║  Look at the top-left corner - you should see red pixels! ║" << std::endl;
    std::cout << "╚════════════════════════════════════════════════════════════╝\n" << std::endl;
    
    std::cout << "Press ESC to quit..." << std::endl;
    
    // Keep window open
    while (display.is_running()) {
        display.handle_events();
        SDL_Delay(16);
    }
    
    return 0;
}
