#!/usr/bin/env python3
"""
Glacier XT Instruction Set Simulator
Executes assembly programs and verifies arithmetic operations
"""

import re
import sys

class GlacierISA:
    """Glacier XT CPU Instruction Set Simulator"""
    
    def __init__(self):
        self.registers = {f'R{i}': 0 for i in range(32)}
        self.memory = [0] * 65536  # 64KB memory
        self.pc = 0  # Program counter
        self.flags = {'Z': 0, 'N': 0, 'C': 0, 'V': 0}  # Zero, Negative, Carry, Overflow
        self.running = True
        self.instruction_count = 0
        
    def reset(self):
        """Reset CPU state"""
        self.registers = {f'R{i}': 0 for i in range(32)}
        self.memory = [0] * 65536
        self.pc = 0
        self.flags = {'Z': 0, 'N': 0, 'C': 0, 'V': 0}
        self.running = True
        self.instruction_count = 0
        
    def set_register(self, reg, value):
        """Set register value"""
        if reg in self.registers:
            self.registers[reg] = value & 0xFFFFFFFF  # 32-bit mask
            
    def get_register(self, reg):
        """Get register value"""
        return self.registers.get(reg, 0)
    
    def update_flags(self, result):
        """Update CPU flags based on result"""
        self.flags['Z'] = 1 if (result & 0xFFFFFFFF) == 0 else 0
        self.flags['N'] = 1 if (result & 0x80000000) != 0 else 0
        
    def execute_instruction(self, instruction):
        """Execute a single instruction"""
        self.instruction_count += 1
        parts = instruction.strip().split()
        if not parts:
            return
            
        opcode = parts[0].upper()
        
        # ADD: Add two registers or register + immediate
        if opcode == 'ADD':
            if len(parts) == 3:
                # ADD Rd, Rs (Rd = Rd + Rs)
                rd, rs = parts[1].rstrip(','), parts[2]
                result = self.get_register(rd) + self.get_register(rs)
                self.set_register(rd, result)
                self.update_flags(result)
            elif len(parts) == 4:
                # ADD Rd, Rs1, Rs2 (Rd = Rs1 + Rs2)
                rd, rs1, rs2 = parts[1].rstrip(','), parts[2].rstrip(','), parts[3]
                if rs2.startswith('#'):
                    # Immediate
                    result = self.get_register(rs1) + int(rs2[1:])
                else:
                    result = self.get_register(rs1) + self.get_register(rs2)
                self.set_register(rd, result)
                self.update_flags(result)
                
        # SUB: Subtract
        elif opcode == 'SUB':
            if len(parts) == 3:
                rd, rs = parts[1].rstrip(','), parts[2]
                result = self.get_register(rd) - self.get_register(rs)
                self.set_register(rd, result)
                self.update_flags(result)
            elif len(parts) == 4:
                rd, rs1, rs2 = parts[1].rstrip(','), parts[2].rstrip(','), parts[3]
                if rs2.startswith('#'):
                    result = self.get_register(rs1) - int(rs2[1:])
                else:
                    result = self.get_register(rs1) - self.get_register(rs2)
                self.set_register(rd, result)
                self.update_flags(result)
                
        # MUL: Multiply
        elif opcode == 'MUL':
            if len(parts) == 3:
                rd, rs = parts[1].rstrip(','), parts[2]
                result = self.get_register(rd) * self.get_register(rs)
                self.set_register(rd, result)
                self.update_flags(result)
            elif len(parts) == 4:
                rd, rs1, rs2 = parts[1].rstrip(','), parts[2].rstrip(','), parts[3]
                result = self.get_register(rs1) * self.get_register(rs2)
                self.set_register(rd, result)
                self.update_flags(result)
                
        # DIV: Divide
        elif opcode == 'DIV':
            if len(parts) == 3:
                rd, rs = parts[1].rstrip(','), parts[2]
                divisor = self.get_register(rs)
                if divisor != 0:
                    result = self.get_register(rd) // divisor
                    self.set_register(rd, result)
                    self.update_flags(result)
                else:
                    print(f"ERROR: Division by zero at instruction {self.instruction_count}")
            elif len(parts) == 4:
                rd, rs1, rs2 = parts[1].rstrip(','), parts[2].rstrip(','), parts[3]
                divisor = self.get_register(rs2)
                if divisor != 0:
                    result = self.get_register(rs1) // divisor
                    self.set_register(rd, result)
                    self.update_flags(result)
                    
        # MOV/CONST: Move immediate to register
        elif opcode in ['MOV', 'CONST']:
            rd, value = parts[1].rstrip(','), parts[2]
            if value.startswith('#'):
                # Decimal immediate
                imm_str = value[1:]
                if imm_str.startswith('0x'):
                    self.set_register(rd, int(imm_str, 16))
                else:
                    self.set_register(rd, int(imm_str))
            elif value.startswith('0x'):
                # Hex immediate without #
                self.set_register(rd, int(value, 16))
            else:
                # Move from register
                self.set_register(rd, self.get_register(value))
                
        # LDR: Load from memory
        elif opcode in ['LDR', 'LOAD']:
            rd, addr = parts[1].rstrip(','), parts[2]
            if addr.startswith('[') and addr.endswith(']'):
                addr_reg = addr[1:-1]
                address = self.get_register(addr_reg)
            else:
                address = self.get_register(addr)
            if 0 <= address < len(self.memory):
                self.set_register(rd, self.memory[address])
                
        # STR: Store to memory
        elif opcode in ['STR', 'STORE']:
            if parts[1].startswith('['):
                # STORE [Raddr], Rdata
                addr_part, rd = parts[1].rstrip(','), parts[2]
                addr_reg = addr_part[1:-1]
                address = self.get_register(addr_reg)
            else:
                # STR Raddr, Rdata
                addr_reg, rd = parts[1].rstrip(','), parts[2]
                address = self.get_register(addr_reg)
            if 0 <= address < len(self.memory):
                self.memory[address] = self.get_register(rd)
                
        # CMP: Compare (sets flags)
        elif opcode == 'CMP':
            rs1, rs2 = parts[1].rstrip(','), parts[2]
            result = self.get_register(rs1) - self.get_register(rs2)
            self.update_flags(result)
            
        # HALT/RET: Stop execution
        elif opcode in ['HALT', 'RET']:
            self.running = False
            
        # NOP: No operation
        elif opcode == 'NOP':
            pass
            
    def load_program(self, assembly_code):
        """Load assembly program into memory"""
        lines = assembly_code.strip().split('\n')
        return [line.split(';')[0].strip() for line in lines if line.strip() and not line.strip().startswith(';') and not line.strip().startswith('.')]
        
    def run_program(self, assembly_code, max_instructions=10000, verbose=False):
        """Execute assembly program"""
        self.reset()
        instructions = self.load_program(assembly_code)
        
        if verbose:
            print("=" * 60)
            print("GLACIER XT ISA SIMULATOR")
            print("=" * 60)
            print(f"Loaded {len(instructions)} instructions\n")
        
        while self.running and self.pc < len(instructions) and self.instruction_count < max_instructions:
            instr = instructions[self.pc]
            if verbose:
                print(f"[{self.instruction_count:04d}] PC={self.pc:03d} | {instr}")
            self.execute_instruction(instr)
            self.pc += 1
            
        if verbose:
            print("\n" + "=" * 60)
            print("EXECUTION COMPLETE")
            print("=" * 60)
            self.print_state()
            
    def print_state(self):
        """Print CPU state"""
        print(f"\nInstructions Executed: {self.instruction_count}")
        print(f"Program Counter: {self.pc}")
        print(f"\nFlags: Z={self.flags['Z']} N={self.flags['N']} C={self.flags['C']} V={self.flags['V']}")
        print("\nRegisters:")
        for i in range(0, 32, 4):
            regs = [f"R{j}={self.registers[f'R{j}']:08X}" for j in range(i, min(i+4, 32))]
            print("  " + "  ".join(regs))


def run_arithmetic_tests():
    """Run comprehensive arithmetic operation tests"""
    cpu = GlacierISA()
    
    print("\n" + "=" * 70)
    print(" GLACIER XT CPU - ARITHMETIC OPERATIONS TEST SUITE")
    print("=" * 70)
    
    tests = [
        {
            "name": "Addition Test",
            "code": """
                MOV R1, #100
                MOV R2, #50
                ADD R3, R1, R2
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R3') == 150,
            "expected": "R3 = 150 (100 + 50)"
        },
        {
            "name": "Subtraction Test",
            "code": """
                MOV R1, #200
                MOV R2, #75
                SUB R3, R1, R2
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R3') == 125,
            "expected": "R3 = 125 (200 - 75)"
        },
        {
            "name": "Multiplication Test",
            "code": """
                MOV R1, #12
                MOV R2, #8
                MUL R3, R1, R2
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R3') == 96,
            "expected": "R3 = 96 (12 × 8)"
        },
        {
            "name": "Division Test",
            "code": """
                MOV R1, #100
                MOV R2, #4
                DIV R3, R1, R2
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R3') == 25,
            "expected": "R3 = 25 (100 ÷ 4)"
        },
        {
            "name": "Complex Expression: (5 + 3) × 4",
            "code": """
                MOV R1, #5
                MOV R2, #3
                ADD R3, R1, R2
                MOV R4, #4
                MUL R5, R3, R4
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R5') == 32,
            "expected": "R5 = 32 ((5 + 3) × 4)"
        },
        {
            "name": "Memory Load/Store Test",
            "code": """
                MOV R1, #42
                MOV R2, #100
                STR R2, R1
                MOV R3, #100
                LDR R4, R3
                HALT
            """,
            "check": lambda cpu: cpu.get_register('R4') == 42,
            "expected": "R4 = 42 (loaded from memory)"
        }
    ]
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(tests, 1):
        print(f"\n[Test {i}/{len(tests)}] {test['name']}")
        print("-" * 70)
        
        cpu.run_program(test['code'], verbose=False)
        
        if test['check'](cpu):
            print(f"✅ PASS - {test['expected']}")
            print(f"   Instructions executed: {cpu.instruction_count}")
            passed += 1
        else:
            print(f"❌ FAIL - Expected: {test['expected']}")
            print(f"   Actual state:")
            cpu.print_state()
            failed += 1
    
    print("\n" + "=" * 70)
    print(f" TEST RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 70)
    
    return passed == len(tests)


if __name__ == "__main__":
    # Run test suite
    success = run_arithmetic_tests()
    
    # Example: Run a custom program
    print("\n\n" + "=" * 70)
    print(" CUSTOM PROGRAM EXECUTION DEMO")
    print("=" * 70)
    
    demo_program = """
        ; Calculate factorial of 5
        MOV R1, #5      ; N = 5
        MOV R2, #1      ; Result = 1
        
        LOOP:
            MUL R2, R2, R1  ; Result *= N
            SUB R1, R1, #1  ; N--
            CMP R1, #0
            ; Would need conditional branch here
            ; For now, manual unroll:
        
        MUL R2, R2, R1
        SUB R1, R1, #1
        MUL R2, R2, R1
        SUB R1, R1, #1
        MUL R2, R2, R1
        SUB R1, R1, #1
        MUL R2, R2, R1
        
        HALT
    """
    
    cpu = GlacierISA()
    cpu.run_program(demo_program, verbose=True)
    
    print(f"\nFactorial result in R2: {cpu.get_register('R2')}")
    
    sys.exit(0 if success else 1)
