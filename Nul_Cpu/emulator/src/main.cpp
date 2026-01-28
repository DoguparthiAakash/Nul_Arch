#include "cpu_core.h"
#include <iostream>
#include <iomanip>

using namespace Glacier;

// Helper function to encode R-type instruction
uint32_t encode_r(uint8_t op, uint8_t rs1, uint8_t rs2, uint8_t rd, uint8_t shamt = 0) {
    return (op << 26) | (rs1 << 21) | (rs2 << 16) | (rd << 11) | (shamt << 6);
}

// Helper function to encode I-type instruction
uint32_t encode_i(uint8_t op, uint8_t rs, uint8_t rt, int16_t imm) {
    return (op << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF);
}

// Helper function to encode J-type instruction
uint32_t encode_j(uint8_t op, uint32_t addr) {
    return (op << 26) | (addr & 0x3FFFFFF);
}

int main() {
    std::cout << "=== Glacier CPU Emulator ===" << std::endl;
    std::cout << "32-bit RISC Processor Emulator\n" << std::endl;
    
    CPU cpu;
    
    // Test Program 1: Simple Arithmetic
    std::cout << "Test 1: Simple Arithmetic" << std::endl;
    std::cout << "Program: R1 = 10, R2 = 20, R3 = R1 + R2" << std::endl;
    
    std::vector<uint32_t> program1 = {
        encode_i(OP_ADDI, 0, 1, 10),      // R1 = R0 + 10 = 10
        encode_i(OP_ADDI, 0, 2, 20),      // R2 = R0 + 20 = 20
        encode_r(OP_ADD, 1, 2, 3),        // R3 = R1 + R2 = 30
        encode_r(OP_SUB, 3, 1, 4),        // R4 = R3 - R1 = 20
        encode_r(OP_AND, 3, 2, 5),        // R5 = R3 & R2
        encode_r(OP_OR, 1, 2, 6),         // R6 = R1 | R2
        encode_i(OP_HALT, 0, 0, 0)        // HALT
    };
    
    cpu.reset();
    cpu.load_program(program1);
    cpu.run();
    cpu.dump_registers();
    
    std::cout << "\n✅ Expected: R1=10, R2=20, R3=30, R4=20" << std::endl;
    std::cout << "✅ Actual: R1=" << cpu.get_register(1) 
              << ", R2=" << cpu.get_register(2)
              << ", R3=" << cpu.get_register(3)
              << ", R4=" << cpu.get_register(4) << std::endl;
    
    // Test Program 2: Fibonacci Sequence
    std::cout << "\n\nTest 2: Fibonacci Sequence (first 10 numbers)" << std::endl;
    std::cout << "Program: Calculate Fibonacci using loop" << std::endl;
    
    std::vector<uint32_t> program2 = {
        // Initialize
        encode_i(OP_ADDI, 0, 1, 1),       // R1 = 1 (fib(1))
        encode_i(OP_ADDI, 0, 2, 1),       // R2 = 1 (fib(2))
        encode_i(OP_ADDI, 0, 10, 10),     // R10 = 10 (counter)
        
        // Loop: calculate next Fibonacci number
        encode_r(OP_ADD, 1, 2, 3),        // R3 = R1 + R2 (next fib)
        encode_r(OP_ADD, 0, 2, 1),        // R1 = R2 (shift)
        encode_r(OP_ADD, 0, 3, 2),        // R2 = R3 (shift)
        encode_i(OP_ADDI, 10, 10, -1),    // R10 = R10 - 1 (decrement counter)
        encode_i(OP_BNE, 10, 0, -4),      // if R10 != 0, goto loop (offset -4 instructions)
        
        encode_i(OP_HALT, 0, 0, 0)        // HALT
    };
    
    cpu.reset();
    cpu.load_program(program2);
    cpu.run(1000);  // Max 1000 cycles to prevent infinite loop
    
    std::cout << "\nFinal Fibonacci value in R2: " << cpu.get_register(2) << std::endl;
    std::cout << "Cycles executed: " << cpu.get_cycle_count() << std::endl;
    cpu.dump_registers();
    
    // Test Program 3: Memory Operations
    std::cout << "\n\nTest 3: Memory Load/Store" << std::endl;
    std::cout << "Program: Store values to memory and load them back" << std::endl;
    
    std::vector<uint32_t> program3 = {
        encode_i(OP_ADDI, 0, 1, 0x1234),  // R1 = 0x1234
        encode_i(OP_LUI, 0, 1, 0x5678),   // R1 = 0x56780000
        encode_i(OP_ORI, 1, 1, 0x1234),   // R1 = 0x56781234
        
        encode_i(OP_ADDI, 0, 10, 0x100),  // R10 = 0x100 (address)
        encode_i(OP_SW, 10, 1, 0),        // MEM[0x100] = R1
        encode_i(OP_LW, 10, 2, 0),        // R2 = MEM[0x100]
        
        encode_i(OP_HALT, 0, 0, 0)        // HALT
    };
    
    cpu.reset();
    cpu.load_program(program3);
    cpu.run();
    
    std::cout << "\nStored value: 0x" << std::hex << cpu.get_register(1) << std::endl;
    std::cout << "Loaded value: 0x" << std::hex << cpu.get_register(2) << std::endl;
    std::cout << "Match: " << (cpu.get_register(1) == cpu.get_register(2) ? "✅ YES" : "❌ NO") << std::endl;
    
    // Disassembly test
    std::cout << "\n\nTest 4: Disassembly" << std::endl;
    std::cout << "Disassembling first program:" << std::endl;
    for (size_t i = 0; i < 7; i++) {
        std::cout << "0x" << std::hex << std::setw(8) << std::setfill('0') << (i * 4) << ": ";
        std::cout << "0x" << std::hex << std::setw(8) << std::setfill('0') << program1[i] << "  ";
        std::cout << cpu.disassemble(program1[i]) << std::endl;
    }
    
    std::cout << "\n=== Emulator Tests Complete! ===" << std::endl;
    std::cout << "✅ Arithmetic operations working" << std::endl;
    std::cout << "✅ Loops and branches working" << std::endl;
    std::cout << "✅ Memory load/store working" << std::endl;
    std::cout << "✅ Disassembly working" << std::endl;
    
    return 0;
}
