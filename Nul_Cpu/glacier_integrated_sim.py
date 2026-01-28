#!/usr/bin/env python3
"""
Glacier XT Integrated Simulation Suite
Combines ISA execution, thermal modeling, cache simulation, and OS-level scheduling
"""

import sys
import time
from glacier_isa_simulator import GlacierISA

# Import advanced simulator components
try:
    from glacier_sim_advanced import MemoryHierarchy, GlacierPipeline
    ADVANCED_SIM_AVAILABLE = True
except ImportError:
    ADVANCED_SIM_AVAILABLE = False
    print("Warning: Advanced simulator not available")


class IntegratedCPUSimulator:
    """
    Complete CPU + OS simulation combining:
    - Instruction execution (ISA)
    - Cache hierarchy
    - Thermal modeling
    - Power consumption
    - OS scheduling
    """
    
    def __init__(self, mode='P'):
        # ISA Simulator
        self.isa = GlacierISA()
        
        # Advanced features (if available)
        if ADVANCED_SIM_AVAILABLE:
            self.memory_hierarchy = MemoryHierarchy()
            self.pipeline = GlacierPipeline(mode=mode)
        
        # Performance counters
        self.total_cycles = 0
        self.cache_accesses = 0
        self.cache_hits = 0
        self.cache_misses = 0
        
    def run_with_profiling(self, assembly_code, verbose=True):
        """Run program with full profiling"""
        
        if verbose:
            print("\n" + "=" * 80)
            print(" GLACIER XT INTEGRATED SIMULATION")
            print("=" * 80)
            print(f" Mode: {'Performance' if self.pipeline.mode == 'P' else 'Efficiency'}")
            print(f" Features: ISA Execution + Cache + Thermal + Power")
            print("=" * 80 + "\n")
        
        # Parse program
        instructions = self.isa.load_program(assembly_code)
        
        if verbose:
            print(f"Loaded {len(instructions)} instructions\n")
            print("-" * 80)
            print(f"{'Cycle':<8} {'PC':<6} {'Instruction':<30} {'Temp(C)':<10} {'Mode':<6}")
            print("-" * 80)
        
        # Execute with profiling
        start_time = time.time()
        
        while self.isa.running and self.isa.pc < len(instructions):
            instr = instructions[self.isa.pc]
            
            # Execute instruction
            self.isa.execute_instruction(instr)
            
            # Simulate pipeline/cache/thermal if available
            if ADVANCED_SIM_AVAILABLE:
                # Determine opcode for pipeline simulation
                parts = instr.strip().split()
                opcode = parts[0].upper() if parts else "NOP"
                
                # Execute in pipeline (updates thermal, power, etc.)
                self.pipeline.execute_block(opcode)
                
                # Track cache stats
                if opcode in ['LDR', 'LOAD', 'STR', 'STORE']:
                    self.cache_accesses += 1
                    latency = self.memory_hierarchy.access(0x1000)
                    self.total_cycles += latency
                    if latency <= self.memory_hierarchy.L1_LATENCY:
                        self.cache_hits += 1
                    else:
                        self.cache_misses += 1
            
            # Print progress
            if verbose and (self.isa.instruction_count % 5 == 0 or self.isa.instruction_count < 10):
                temp = self.pipeline.temp if ADVANCED_SIM_AVAILABLE else 0
                mode = self.pipeline.mode if ADVANCED_SIM_AVAILABLE else 'P'
                print(f"{self.total_cycles:<8} {self.isa.pc:<6} {instr:<30} {temp:<10.1f} {mode:<6}")
            
            self.isa.pc += 1
            self.total_cycles += 1
        
        end_time = time.time()
        
        if verbose:
            print("-" * 80)
            self.print_comprehensive_report(end_time - start_time)
    
    def print_comprehensive_report(self, wall_time):
        """Print detailed simulation report"""
        print("\n" + "=" * 80)
        print(" SIMULATION COMPLETE - COMPREHENSIVE REPORT")
        print("=" * 80)
        
        # Execution stats
        print("\n📊 EXECUTION STATISTICS")
        print("-" * 80)
        print(f"  Instructions Retired:     {self.isa.instruction_count}")
        print(f"  Total Cycles:             {self.total_cycles}")
        print(f"  IPC (Instructions/Cycle): {self.isa.instruction_count / max(1, self.total_cycles):.2f}")
        print(f"  Wall Time:                {wall_time:.3f} seconds")
        
        # Register state
        print("\n💾 REGISTER STATE")
        print("-" * 80)
        for i in range(0, 8):  # Show first 8 registers
            reg_name = f'R{i}'
            value = self.isa.get_register(reg_name)
            print(f"  {reg_name} = 0x{value:08X} ({value})")
        
        # Flags
        print(f"\n  Flags: Z={self.isa.flags['Z']} N={self.isa.flags['N']} " +
              f"C={self.isa.flags['C']} V={self.isa.flags['V']}")
        
        # Advanced stats
        if ADVANCED_SIM_AVAILABLE:
            print("\n🌡️  THERMAL & POWER")
            print("-" * 80)
            print(f"  Final Temperature:        {self.pipeline.temp:.2f}°C")
            print(f"  Energy Consumed:          {self.pipeline.total_energy_pj / 1000:.2f} nJ")
            print(f"  Operating Mode:           {'Performance' if self.pipeline.mode == 'P' else 'Efficiency'}")
            
            print("\n💿 MEMORY HIERARCHY")
            print("-" * 80)
            if self.memory_hierarchy.mem_accesses > 0:
                l1_rate = self.memory_hierarchy.l1_hits / self.memory_hierarchy.mem_accesses * 100
                l2_rate = self.memory_hierarchy.l2_hits / self.memory_hierarchy.mem_accesses * 100
                l3_rate = self.memory_hierarchy.l3_hits / self.memory_hierarchy.mem_accesses * 100
                
                print(f"  Total Memory Accesses:    {self.memory_hierarchy.mem_accesses}")
                print(f"  L1 Cache Hit Rate:        {l1_rate:.2f}%")
                print(f"  L2 Cache Hit Rate:        {l2_rate:.2f}%")
                print(f"  L3 Cache Hit Rate:        {l3_rate:.2f}%")
                print(f"  DRAM Accesses:            {self.memory_hierarchy.l3_misses}")
            else:
                print("  No memory accesses recorded")
        
        print("\n" + "=" * 80)


def run_demo_suite():
    """Run demonstration programs"""
    
    print("\n" + "🚀" * 40)
    print(" GLACIER XT CPU - INTEGRATED SIMULATION DEMO")
    print("🚀" * 40)
    
    # Demo 1: Simple arithmetic
    print("\n\n📝 DEMO 1: Basic Arithmetic Operations")
    print("=" * 80)
    
    program1 = """
        MOV R1, #10
        MOV R2, #20
        ADD R3, R1, R2
        MUL R4, R3, #2
        SUB R5, R4, #5
        HALT
    """
    
    sim1 = IntegratedCPUSimulator(mode='P')
    sim1.run_with_profiling(program1, verbose=True)
    
    # Demo 2: Memory operations
    print("\n\n📝 DEMO 2: Memory Load/Store Operations")
    print("=" * 80)
    
    program2 = """
        MOV R1, #100
        MOV R2, #0x1000
        STR R2, R1
        MOV R3, #0x1000
        LDR R4, R3
        ADD R5, R4, #50
        HALT
    """
    
    sim2 = IntegratedCPUSimulator(mode='P')
    sim2.run_with_profiling(program2, verbose=True)
    
    # Demo 3: Loop simulation
    print("\n\n📝 DEMO 3: Loop Execution (Unrolled)")
    print("=" * 80)
    
    program3 = """
        MOV R1, #0
        MOV R2, #1
        ADD R1, R1, R2
        ADD R1, R1, R2
        ADD R1, R1, R2
        ADD R1, R1, R2
        ADD R1, R1, R2
        MUL R3, R1, #10
        HALT
    """
    
    sim3 = IntegratedCPUSimulator(mode='E')  # Efficiency mode
    sim3.run_with_profiling(program3, verbose=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo_suite()
    else:
        # Quick test
        print("Glacier XT Integrated Simulator")
        print("Run with --demo flag for full demonstration")
        print("\nQuick Test:")
        
        test_program = """
            MOV R1, #42
            MOV R2, #8
            MUL R3, R1, R2
            HALT
        """
        
        sim = IntegratedCPUSimulator()
        sim.run_with_profiling(test_program, verbose=True)
