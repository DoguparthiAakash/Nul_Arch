# Glacier CPU Emulator

A fast C++ emulator for the Glacier CPU - a 32-bit RISC processor designed from the ground up.

## Features

- **32-bit RISC Architecture** - Clean, simple instruction set
- **32 General-Purpose Registers** - R0-R31 (R0 hardwired to 0)
- **Harvard Architecture** - Separate instruction and data memory
- **Complete ALU** - ADD, SUB, AND, OR, XOR, SHL, SHR, SLT
- **Memory Operations** - Load/Store word and byte
- **Control Flow** - Branches (BEQ, BNE) and Jumps (J, JAL, JR)
- **Fast Execution** - Millions of instructions per second
- **Disassembler** - Human-readable instruction display

## Building

```bash
cd emulator
cmake -B build
cmake --build build
```

## Running

```bash
./build/glacier_emu
```

## Test Results

```
=== Glacier CPU Emulator ===
32-bit RISC Processor Emulator

Test 1: Simple Arithmetic
✅ Expected: R1=10, R2=20, R3=30, R4=20
✅ Actual: R1=10, R2=20, R3=30, R4=20

Test 2: Fibonacci Sequence (first 10 numbers)
Final Fibonacci value in R2: 144
Cycles executed: 54

Test 3: Memory Load/Store
Stored value: 0x56781234
Loaded value: 0x56781234
Match: ✅ YES

Test 4: Disassembly
0x00000000: 0x2001000a  ADDI R1, R0, 10
0x00000004: 0x20020014  ADDI R2, R0, 20
0x00000008: 0x00221800  ADD R3, R1, R2
...

=== Emulator Tests Complete! ===
✅ Arithmetic operations working
✅ Loops and branches working
✅ Memory load/store working
✅ Disassembly working
```

## Instruction Set

### R-Type (Register Operations)
- `ADD rd, rs1, rs2` - rd = rs1 + rs2
- `SUB rd, rs1, rs2` - rd = rs1 - rs2
- `AND rd, rs1, rs2` - rd = rs1 & rs2
- `OR rd, rs1, rs2` - rd = rs1 | rs2
- `XOR rd, rs1, rs2` - rd = rs1 ^ rs2
- `SHL rd, rs1, shamt` - rd = rs1 << shamt
- `SHR rd, rs1, shamt` - rd = rs1 >> shamt
- `SLT rd, rs1, rs2` - rd = (rs1 < rs2) ? 1 : 0

### I-Type (Immediate Operations)
- `ADDI rt, rs, imm` - rt = rs + imm
- `ANDI rt, rs, imm` - rt = rs & imm
- `ORI rt, rs, imm` - rt = rs | imm
- `LUI rt, imm` - rt = imm << 16
- `LW rt, imm(rs)` - rt = MEM[rs + imm]
- `SW rt, imm(rs)` - MEM[rs + imm] = rt

### Branch Operations
- `BEQ rs, rt, offset` - if (rs == rt) PC += offset
- `BNE rs, rt, offset` - if (rs != rt) PC += offset

### Jump Operations
- `J addr` - PC = addr
- `JAL addr` - R31 = PC+4; PC = addr
- `JR rs` - PC = rs

### System
- `HALT` - Stop execution

## Architecture

```
┌─────────────────────────────────────────┐
│         Glacier CPU Emulator            │
├─────────────────────────────────────────┤
│  CPU Core                               │
│  ├── Register File (32 × 32-bit)        │
│  ├── ALU (ADD/SUB/AND/OR/XOR/SHL/SHR)   │
│  ├── Program Counter (PC)               │
│  └── Control Unit (Fetch-Decode-Exec)   │
├─────────────────────────────────────────┤
│  Memory System                          │
│  ├── Instruction Memory (64KB)          │
│  └── Data Memory (64KB)                 │
└─────────────────────────────────────────┘
```

## Dual Development Approach

This emulator complements the Verilog hardware implementation:

**C++ Emulator** (This project):
- ✅ Fast execution (millions of instructions/sec)
- ✅ Easy debugging
- ✅ Rapid software development

**Verilog Simulation** (../rtl):
- ✅ Hardware-accurate timing
- ✅ Synthesizable to FPGA/ASIC
- ✅ Gate-level verification

**Workflow:**
```
Write Assembly → Test in C++ (fast) → Verify in Verilog (accurate) → Synthesize to FPGA
```

## Example Programs

### Fibonacci Sequence
```cpp
ADDI R1, R0, 1      // R1 = 1
ADDI R2, R0, 1      // R2 = 1
ADDI R10, R0, 10    // R10 = 10 (counter)
loop:
ADD  R3, R1, R2     // R3 = R1 + R2
ADD  R1, R0, R2     // R1 = R2
ADD  R2, R0, R3     // R2 = R3
ADDI R10, R10, -1   // R10--
BNE  R10, R0, loop  // if R10 != 0, goto loop
HALT
```

Result: R2 = 144 (10th Fibonacci number) in 54 cycles

## Performance

- **Execution Speed**: >1M instructions/second
- **Fibonacci (10 iterations)**: 54 cycles
- **Memory**: 64KB instruction + 64KB data

## Future Enhancements

- [ ] Assembly language parser
- [ ] Interactive debugger with breakpoints
- [ ] Memory-mapped I/O
- [ ] Terminal-based visualizer
- [ ] Performance profiling

## License

Part of the Glacier CPU project - A complete 32-bit processor from transistors to software.
