#include "../emulator/include/cpu_core.h"
#include <iostream>
#include <iomanip>

using namespace Glacier;

// Helper to encode instructions
uint32_t encode_r(uint8_t op, uint8_t rs1, uint8_t rs2, uint8_t rd, uint8_t funct) {
    return (op << 26) | (rs1 << 21) | (rs2 << 16) | (rd << 11) | funct;
}

uint32_t encode_i(uint8_t op, uint8_t rs, uint8_t rd, int16_t imm) {
    return (op << 26) | (rs << 21) | (rd << 16) | (imm & 0xFFFF);
}

uint32_t encode_b(uint8_t op, uint8_t rs1, uint8_t rs2, int16_t offset) {
    return (op << 26) | (rs1 << 21) | (rs2 << 16) | (offset & 0xFFFF);
}

uint32_t encode_j(uint8_t op, uint32_t addr) {
    return (op << 26) | (addr & 0x3FFFFFF);
}

int main() {
    std::cout << "\n=== Glacier/Nul CPU - Factorial Test ===" << std::endl;
    std::cout << "Testing: factorial(5) = 120\n" << std::endl;
    
    CPU cpu;
    
    // Factorial program
    std::vector<uint32_t> program = {
        // factorial function (starts at 0x00)
        encode_i(0x01, 0, 11, 1),           // 0x00: ADDI a1, zero, 1
        encode_i(0x08, 10, 5, 2),           // 0x04: SLTI t0, a0, 2
        encode_b(0x21, 5, 0, 7),            // 0x08: BNE t0, zero, done (offset +7)
        encode_i(0x01, 0, 6, 1),            // 0x0C: ADDI t1, zero, 1
        // loop:
        encode_b(0x22, 10, 6, 5),           // 0x10: BLT a0, t1, done (offset +5)
        encode_r(0x00, 11, 6, 11, 0x10),    // 0x14: MUL a1, a1, t1
        encode_i(0x01, 6, 6, 1),            // 0x18: ADDI t1, t1, 1
        encode_j(0x30, 0x10/4),             // 0x1C: JAL zero, loop
        // done:
        encode_r(0x00, 0, 11, 10, 0x00),    // 0x20: ADD a0, zero, a1
        encode_i(0x31, 1, 0, 0),            // 0x24: JALR zero, ra, 0
        
        // main function (starts at 0x28)
        encode_i(0x01, 0, 10, 5),           // 0x28: ADDI a0, zero, 5
        encode_j(0x30, 0x00/4),             // 0x2C: JAL ra, factorial (addr 0)
        encode_i(0x01, 0, 5, 0x100),        // 0x30: ADDI t0, zero, 0x100
        encode_i(0x18, 5, 10, 0),           // 0x34: SW a0, 0(t0)
        encode_i(0x3F, 0, 0, 0)             // 0x38: HALT
    };
    
    // Load program starting at main (0x28)
    cpu.reset();
    cpu.load_program(program);
    
    // Set PC to main function
    cpu.set_register(0, 0);  // Ensure R0 = 0
    
    std::cout << "Running factorial(5)..." << std::endl;
    std::cout << "\nExecution trace:" << std::endl;
    std::cout << "Cycle\tPC\tInstruction\t\ta0\ta1\tt1" << std::endl;
    std::cout << "-----\t----\t-----------\t\t--\t--\t--" << std::endl;
    
    // Run with trace
    int max_cycles = 100;
    for (int i = 0; i < max_cycles && !cpu.is_halted(); i++) {
        uint32_t pc = cpu.get_pc();
        uint32_t a0 = cpu.get_register(10);
        uint32_t a1 = cpu.get_register(11);
        uint32_t t1 = cpu.get_register(6);
        
        // Print every 5th cycle or important ones
        if (i % 5 == 0 || i < 5 || cpu.is_halted()) {
            std::cout << std::dec << i << "\t"
                      << "0x" << std::hex << std::setw(4) << std::setfill('0') << pc << "\t"
                      << cpu.disassemble(program[pc/4]) << "\t"
                      << std::dec << a0 << "\t" << a1 << "\t" << t1 << std::endl;
        }
        
        cpu.step();
    }
    
    std::cout << "\n=== Final Results ===" << std::endl;
    std::cout << "Cycles executed: " << cpu.get_cycle_count() << std::endl;
    std::cout << "Result in a0: " << cpu.get_register(10) << " (0x" 
              << std::hex << cpu.get_register(10) << ")" << std::endl;
    std::cout << "Memory[0x100]: " << std::dec << cpu.read_memory(0x100) << std::endl;
    
    // Verify result
    bool passed = (cpu.get_register(10) == 120);
    
    std::cout << "\n=== Test Result ===" << std::endl;
    if (passed) {
        std::cout << "✅ PASSED - factorial(5) = 120" << std::endl;
    } else {
        std::cout << "❌ FAILED - Expected 120, got " << cpu.get_register(10) << std::endl;
    }
    
    // Run additional test cases
    std::cout << "\n=== Additional Test Cases ===" << std::endl;
    std::cout << "n\tExpected\tActual\t\tStatus" << std::endl;
    std::cout << "-\t--------\t------\t\t------" << std::endl;
    
    int test_cases[] = {0, 1, 2, 3, 4, 5, 6, 7};
    int expected[] = {1, 1, 2, 6, 24, 120, 720, 5040};
    
    for (int i = 0; i < 8; i++) {
        cpu.reset();
        cpu.load_program(program);
        cpu.set_register(10, test_cases[i]);  // Set input in a0
        
        // Jump to factorial function
        cpu.run(200);
        
        int result = cpu.get_register(10);
        bool test_passed = (result == expected[i]);
        
        std::cout << test_cases[i] << "\t" 
                  << expected[i] << "\t\t" 
                  << result << "\t\t"
                  << (test_passed ? "✅" : "❌") << std::endl;
    }
    
    std::cout << "\n=== Factorial Test Complete ===" << std::endl;
    
    return 0;
}
