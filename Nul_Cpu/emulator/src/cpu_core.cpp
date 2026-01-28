#include "cpu_core.h"
#include "display.h"
#include <iostream>
#include <iomanip>
#include <fstream>
#include <sstream>

namespace Glacier {

CPU::CPU() {
    display = nullptr;
    reset();
}

void CPU::reset() {
    // Clear all registers (R0 is always 0)
    for (int i = 0; i < 32; i++) {
        registers[i] = 0;
    }
    
    pc = 0;
    halted = false;
    cycle_count = 0;
    
    // Initialize memory
    instruction_memory.resize(16384, 0);  // 64KB / 4 bytes = 16K instructions
    data_memory.resize(65536, 0);         // 64KB data memory
}

CPU::Instruction CPU::decode(uint32_t instr) const {
    Instruction decoded;
    
    decoded.opcode = (instr >> 26) & 0x3F;
    decoded.rs1 = (instr >> 21) & 0x1F;
    decoded.rs2 = (instr >> 16) & 0x1F;
    decoded.rd = (instr >> 11) & 0x1F;
    decoded.shamt = (instr >> 6) & 0x1F;
    decoded.funct = instr & 0x3F;
    decoded.imm = instr & 0xFFFF;
    decoded.addr = instr & 0x3FFFFFF;
    
    return decoded;
}

void CPU::step() {
    if (halted) return;
    
    // Fetch
    uint32_t instruction = instruction_memory[pc / 4];
    Instruction instr = decode(instruction);
    
    // Decode and Execute
    uint32_t rs1_val = registers[instr.rs1];
    uint32_t rs2_val = registers[instr.rs2];
    uint32_t result = 0;
    bool write_rd = false;
    bool branch_taken = false;
    uint32_t branch_target = 0;
    
    switch (instr.opcode) {
        // R-Type ALU operations
        case OP_ADD:
            result = alu_add(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        case OP_SUB:
            result = alu_sub(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        case OP_AND:
            result = alu_and(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        case OP_OR:
            result = alu_or(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        case OP_XOR:
            result = alu_xor(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        case OP_SHL:
            result = alu_shl(rs1_val, instr.shamt);
            write_rd = true;
            break;
            
        case OP_SHR:
            result = alu_shr(rs1_val, instr.shamt);
            write_rd = true;
            break;
            
        case OP_SLT:
            result = alu_slt(rs1_val, rs2_val);
            write_rd = true;
            break;
            
        // I-Type operations
        case OP_ADDI:
            result = alu_add(rs1_val, static_cast<int16_t>(instr.imm));  // Sign-extend
            registers[instr.rs2] = result;  // RT = RS + IMM
            break;
            
        case OP_ANDI:
            result = alu_and(rs1_val, instr.imm);
            registers[instr.rs2] = result;
            break;
            
        case OP_ORI:
            result = alu_or(rs1_val, instr.imm);
            registers[instr.rs2] = result;
            break;
            
        case OP_LUI:
            registers[instr.rs2] = instr.imm << 16;
            break;
            
        // Memory operations
        case OP_LW:
            result = load_word(rs1_val + static_cast<int16_t>(instr.imm));
            registers[instr.rs2] = result;
            break;
            
        case OP_SW:
            store_word(rs1_val + static_cast<int16_t>(instr.imm), rs2_val);
            break;
            
        case OP_SB:  // Store Byte - NEW!
            store_byte(rs1_val + static_cast<int16_t>(instr.imm), rs2_val & 0xFF);
            break;
            
        // Branch operations
        case OP_BEQ:
            if (rs1_val == rs2_val) {
                branch_taken = true;
                branch_target = pc + (static_cast<int16_t>(instr.imm) << 2);
            }
            break;
            
        case OP_BNE:
            if (rs1_val != rs2_val) {
                branch_taken = true;
                branch_target = pc + (static_cast<int16_t>(instr.imm) << 2);
            }
            break;
            
        // Jump operations
        case OP_J:
            branch_taken = true;
            branch_target = (pc & 0xF0000000) | (instr.addr << 2);
            break;
            
        case OP_JAL:
            registers[31] = pc + 4;  // Save return address
            branch_taken = true;
            branch_target = (pc & 0xF0000000) | (instr.addr << 2);
            break;
            
        case OP_JR:
            branch_taken = true;
            branch_target = rs1_val;
            break;
            
        // System operations
        case OP_HALT:
            halted = true;
            break;
            
        default:
            std::cerr << "Unknown opcode: 0x" << std::hex << (int)instr.opcode << std::endl;
            halted = true;
            break;
    }
    
    // Write back
    if (write_rd && instr.rd != 0) {  // R0 is always 0
        registers[instr.rd] = result;
    }
    
    // Update PC
    if (branch_taken) {
        pc = branch_target;
    } else {
        pc += 4;
    }
    
    // Ensure R0 is always 0
    registers[0] = 0;
    
    cycle_count++;
}

void CPU::run(int max_cycles) {
    int cycles = 0;
    while (!halted && (max_cycles < 0 || cycles < max_cycles)) {
        step();
        cycles++;
    }
}

void CPU::load_program(const std::vector<uint32_t>& program) {
    for (size_t i = 0; i < program.size() && i < instruction_memory.size(); i++) {
        instruction_memory[i] = program[i];
    }
}

// ALU Operations
uint32_t CPU::alu_add(uint32_t a, uint32_t b) { return a + b; }
uint32_t CPU::alu_sub(uint32_t a, uint32_t b) { return a - b; }
uint32_t CPU::alu_and(uint32_t a, uint32_t b) { return a & b; }
uint32_t CPU::alu_or(uint32_t a, uint32_t b)  { return a | b; }
uint32_t CPU::alu_xor(uint32_t a, uint32_t b) { return a ^ b; }
uint32_t CPU::alu_shl(uint32_t a, uint32_t shift) { return a << shift; }
uint32_t CPU::alu_shr(uint32_t a, uint32_t shift) { return a >> shift; }
uint32_t CPU::alu_slt(uint32_t a, uint32_t b) { return (int32_t)a < (int32_t)b ? 1 : 0; }

// Memory Operations
uint32_t CPU::load_word(uint32_t address) const {
    if (address + 3 >= data_memory.size()) return 0;
    return (data_memory[address] << 0) |
           (data_memory[address + 1] << 8) |
           (data_memory[address + 2] << 16) |
           (data_memory[address + 3] << 24);
}

void CPU::store_word(uint32_t address, uint32_t value) {
    if (address + 3 >= data_memory.size()) return;
    data_memory[address] = value & 0xFF;
    data_memory[address + 1] = (value >> 8) & 0xFF;
    data_memory[address + 2] = (value >> 16) & 0xFF;
    data_memory[address + 3] = (value >> 24) & 0xFF;
}

uint8_t CPU::load_byte(uint32_t address) const {
    if (address >= data_memory.size()) return 0;
    return data_memory[address];
}

void CPU::store_byte(uint32_t address, uint8_t value) {
#ifdef GLACIER_GRAPHICS_ENABLED
    // Check if writing to framebuffer region
    if (display && address >= FRAMEBUFFER_BASE && address < FRAMEBUFFER_BASE + 103788) {
        display->write_framebuffer(address - FRAMEBUFFER_BASE, value);
        return;
    }
#endif
    
    // Normal memory write
    if (address >= data_memory.size()) return;
    data_memory[address] = value;
}

// State Inspection
uint32_t CPU::get_register(int reg) const {
    if (reg < 0 || reg >= 32) return 0;
    return registers[reg];
}

void CPU::set_register(int reg, uint32_t value) {
    if (reg > 0 && reg < 32) {  // Can't set R0
        registers[reg] = value;
    }
}

uint32_t CPU::read_memory(uint32_t address) const {
    return load_word(address);
}

void CPU::write_memory(uint32_t address, uint32_t value) {
    store_word(address, value);
}

void CPU::dump_registers() const {
    std::cout << "\n=== Register Dump ===" << std::endl;
    for (int i = 0; i < 32; i += 4) {
        std::cout << "R" << std::setw(2) << i << ": 0x" 
                  << std::hex << std::setw(8) << std::setfill('0') << registers[i] << "  ";
        std::cout << "R" << std::setw(2) << (i+1) << ": 0x" 
                  << std::hex << std::setw(8) << std::setfill('0') << registers[i+1] << "  ";
        std::cout << "R" << std::setw(2) << (i+2) << ": 0x" 
                  << std::hex << std::setw(8) << std::setfill('0') << registers[i+2] << "  ";
        std::cout << "R" << std::setw(2) << (i+3) << ": 0x" 
                  << std::hex << std::setw(8) << std::setfill('0') << registers[i+3] << std::endl;
    }
    std::cout << "PC: 0x" << std::hex << std::setw(8) << std::setfill('0') << pc << std::endl;
    std::cout << "Cycles: " << std::dec << cycle_count << std::endl;
}

std::string CPU::disassemble(uint32_t instruction) const {
    Instruction instr = decode(instruction);
    std::ostringstream oss;
    
    switch (instr.opcode) {
        case OP_ADD: oss << "ADD R" << (int)instr.rd << ", R" << (int)instr.rs1 << ", R" << (int)instr.rs2; break;
        case OP_SUB: oss << "SUB R" << (int)instr.rd << ", R" << (int)instr.rs1 << ", R" << (int)instr.rs2; break;
        case OP_AND: oss << "AND R" << (int)instr.rd << ", R" << (int)instr.rs1 << ", R" << (int)instr.rs2; break;
        case OP_OR:  oss << "OR R" << (int)instr.rd << ", R" << (int)instr.rs1 << ", R" << (int)instr.rs2; break;
        case OP_XOR: oss << "XOR R" << (int)instr.rd << ", R" << (int)instr.rs1 << ", R" << (int)instr.rs2; break;
        case OP_ADDI: oss << "ADDI R" << (int)instr.rs2 << ", R" << (int)instr.rs1 << ", " << (int16_t)instr.imm; break;
        case OP_LW:  oss << "LW R" << (int)instr.rs2 << ", " << (int16_t)instr.imm << "(R" << (int)instr.rs1 << ")"; break;
        case OP_SW:  oss << "SW R" << (int)instr.rs2 << ", " << (int16_t)instr.imm << "(R" << (int)instr.rs1 << ")"; break;
        case OP_BEQ: oss << "BEQ R" << (int)instr.rs1 << ", R" << (int)instr.rs2 << ", " << (int16_t)instr.imm; break;
        case OP_BNE: oss << "BNE R" << (int)instr.rs1 << ", R" << (int)instr.rs2 << ", " << (int16_t)instr.imm; break;
        case OP_J:   oss << "J 0x" << std::hex << instr.addr; break;
        case OP_JAL: oss << "JAL 0x" << std::hex << instr.addr; break;
        case OP_HALT: oss << "HALT"; break;
        default: oss << "UNKNOWN (0x" << std::hex << instruction << ")"; break;
    }
    
    return oss.str();
}

} // namespace Glacier
