#include <cstdint>
#include <vector>
#include <string>

// Forward declaration
namespace Glacier {
    class Display;
}

namespace Glacier {

// Instruction opcodes
enum Opcode {
    // R-Type (Register operations)
    OP_ADD  = 0x00,
    OP_SUB  = 0x01,
    OP_AND  = 0x02,
    OP_OR   = 0x03,
    OP_XOR  = 0x04,
    OP_SHL  = 0x05,
    OP_SHR  = 0x06,
    OP_SLT  = 0x07,  // Set less than
    
    // I-Type (Immediate operations)
    OP_ADDI = 0x08,
    OP_ANDI = 0x09,
    OP_ORI  = 0x0A,
    OP_XORI = 0x0B,
    OP_SLTI = 0x0C,
    OP_LUI  = 0x0D,  // Load upper immediate
    
    // Memory operations
    OP_LW   = 0x10,  // Load word
    OP_SW   = 0x11,  // Store word
    OP_LB   = 0x12,  // Load byte
    OP_SB   = 0x13,  // Store byte
    
    // Branch operations
    OP_BEQ  = 0x20,  // Branch if equal
    OP_BNE  = 0x21,  // Branch if not equal
    OP_BLT  = 0x22,  // Branch if less than
    OP_BGE  = 0x23,  // Branch if greater or equal
    
    // Jump operations
    OP_J    = 0x30,  // Jump
    OP_JAL  = 0x31,  // Jump and link
    OP_JR   = 0x32,  // Jump register
    
    // System operations
    OP_HALT = 0x3F   // Halt execution
};

// CPU State
class CPU {
private:
    // Registers
    uint32_t registers[32];      // R0-R31 (R0 is always 0)
    uint32_t pc;                 // Program counter
    
    // Memory
    std::vector<uint32_t> instruction_memory;  // 64KB instruction memory
    std::vector<uint8_t> data_memory;          // 64KB data memory
    
    // Graphics display (optional)
    Display* display;
    static const uint32_t FRAMEBUFFER_BASE = 0x10000;
    
    // Execution state
    bool halted;
    uint64_t cycle_count;
    
    // Instruction decode
    struct Instruction {
        uint8_t opcode;
        uint8_t rs1, rs2, rd;
        uint8_t shamt;
        uint8_t funct;
        uint16_t imm;
        uint32_t addr;
    };
    
    Instruction decode(uint32_t instruction) const;
    
    // ALU operations
    uint32_t alu_add(uint32_t a, uint32_t b);
    uint32_t alu_sub(uint32_t a, uint32_t b);
    uint32_t alu_and(uint32_t a, uint32_t b);
    uint32_t alu_or(uint32_t a, uint32_t b);
    uint32_t alu_xor(uint32_t a, uint32_t b);
    uint32_t alu_shl(uint32_t a, uint32_t shift);
    uint32_t alu_shr(uint32_t a, uint32_t shift);
    uint32_t alu_slt(uint32_t a, uint32_t b);  // Set less than
    
    // Memory access
    uint32_t load_word(uint32_t address) const;
    void store_word(uint32_t address, uint32_t value);
    uint8_t load_byte(uint32_t address) const;
    void store_byte(uint32_t address, uint8_t value);
    
public:
    CPU();
    
    // Control
    void reset();
    void step();                              // Execute one instruction
    void run(int max_cycles = -1);            // Run until halt or max cycles
    
    // Program loading
    void load_program(const std::vector<uint32_t>& program);
    void load_program_from_file(const std::string& filename);
    
    // Graphics integration
    void set_display(Display* disp) { display = disp; }
    
    // State inspection
    uint32_t get_register(int reg) const;
    void set_register(int reg, uint32_t value);
    uint32_t get_pc() const { return pc; }
    uint64_t get_cycle_count() const { return cycle_count; }
    bool is_halted() const { return halted; }
    
    // Memory inspection
    uint32_t read_memory(uint32_t address) const;
    void write_memory(uint32_t address, uint32_t value);
    
    // Debugging
    void dump_registers() const;
    void dump_memory(uint32_t start, uint32_t count) const;
    std::string disassemble(uint32_t instruction) const;
};

} // namespace Glacier
