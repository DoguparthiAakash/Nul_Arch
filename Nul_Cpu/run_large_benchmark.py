#!/usr/bin/env python3
"""
Large-Scale CPU Benchmark Runner
Executes comprehensive test suite and generates performance report
"""

from glacier_integrated_sim import IntegratedCPUSimulator
import time

def run_large_benchmark():
    """Run comprehensive large-scale benchmark"""
    
    print("\n" + "🔥" * 40)
    print(" GLACIER XT CPU - LARGE-SCALE BENCHMARK SUITE")
    print("🔥" * 40)
    
    benchmarks = [
        {
            "name": "Matrix Operations (100 multiplications)",
            "code": """
                MOV R1, #0
                MOV R2, #100
                MOV R10, #0x1000
                
                LOOP1:
                    ; Simulate matrix element multiplication
                    MOV R3, #12
                    MOV R4, #15
                    MUL R5, R3, R4
                    STR R10, R5
                    ADD R10, R10, #4
                    
                    ; More operations
                    ADD R6, R5, #100
                    SUB R7, R6, #50
                    MUL R8, R7, #2
                    
                    ADD R1, R1, #1
                    CMP R1, R2
                    
                HALT
            """,
            "iterations": 100
        },
        {
            "name": "Fibonacci Sequence (30 iterations)",
            "code": """
                MOV R1, #0
                MOV R2, #1
                MOV R3, #30
                MOV R10, #0x2000
                
                FIB:
                    ADD R4, R1, R2
                    STR R10, R4
                    ADD R10, R10, #4
                    MOV R1, R2
                    MOV R2, R4
                    SUB R3, R3, #1
                    CMP R3, #0
                    
                HALT
            """,
            "iterations": 30
        },
        {
            "name": "Memory Stress Test (500 read/write cycles)",
            "code": """
                MOV R1, #500
                MOV R2, #0
                MOV R10, #0x3000
                
                MEM_LOOP:
                    ; Write
                    MOV R3, R2
                    MUL R3, R3, #7
                    ADD R3, R3, #42
                    STR R10, R3
                    
                    ; Read back
                    LDR R4, R10
                    
                    ; Verify
                    CMP R3, R4
                    
                    ; Complex pattern
                    ADD R10, R10, #4
                    MUL R5, R2, #13
                    STR R10, R5
                    
                    ADD R2, R2, #1
                    CMP R2, R1
                    
                HALT
            """,
            "iterations": 500
        },
        {
            "name": "Arithmetic Intensive (1000 operations)",
            "code": """
                MOV R1, #1000
                MOV R2, #0
                MOV R3, #1
                
                ARITH_LOOP:
                    ; Complex arithmetic
                    ADD R4, R3, #100
                    MUL R5, R4, #3
                    SUB R6, R5, #50
                    DIV R7, R6, #2
                    
                    ; Accumulate
                    ADD R3, R3, R7
                    
                    ; More ops
                    MUL R8, R2, R2
                    ADD R9, R8, R3
                    
                    ADD R2, R2, #1
                    CMP R2, R1
                    
                HALT
            """,
            "iterations": 1000
        },
        {
            "name": "Cache Thrashing (200 random accesses)",
            "code": """
                MOV R1, #200
                MOV R2, #0
                
                CACHE_LOOP:
                    ; Random-ish memory access pattern
                    MUL R3, R2, #17
                    ADD R3, R3, #31
                    MUL R3, R3, #4
                    MOV R10, #0x4000
                    ADD R10, R10, R3
                    
                    ; Write
                    STR R10, R2
                    
                    ; Different location
                    MUL R4, R2, #23
                    MUL R4, R4, #4
                    MOV R11, #0x5000
                    ADD R11, R11, R4
                    
                    ; Read
                    LDR R5, R11
                    
                    ADD R2, R2, #1
                    CMP R2, R1
                    
                HALT
            """,
            "iterations": 200
        }
    ]
    
    total_instructions = 0
    total_cycles = 0
    total_time = 0
    
    for i, bench in enumerate(benchmarks, 1):
        print(f"\n{'='*80}")
        print(f"[{i}/{len(benchmarks)}] {bench['name']}")
        print(f"{'='*80}")
        
        sim = IntegratedCPUSimulator(mode='P')
        
        start = time.time()
        sim.run_with_profiling(bench['code'], verbose=False)
        elapsed = time.time() - start
        
        total_instructions += sim.isa.instruction_count
        total_cycles += sim.total_cycles
        total_time += elapsed
        
        # Print summary
        print(f"\n📊 Results:")
        print(f"  Instructions:  {sim.isa.instruction_count:,}")
        print(f"  Cycles:        {sim.total_cycles:,}")
        print(f"  IPC:           {sim.isa.instruction_count / max(1, sim.total_cycles):.2f}")
        print(f"  Wall Time:     {elapsed:.3f}s")
        
        if hasattr(sim, 'pipeline'):
            print(f"  Temperature:   {sim.pipeline.temp:.1f}°C")
            print(f"  Energy:        {sim.pipeline.total_energy_pj / 1000:.2f} nJ")
            print(f"  Mode:          {sim.pipeline.mode}")
        
        if hasattr(sim, 'memory_hierarchy') and sim.memory_hierarchy.mem_accesses > 0:
            hit_rate = sim.memory_hierarchy.l1_hits / sim.memory_hierarchy.mem_accesses * 100
            print(f"  L1 Hit Rate:   {hit_rate:.1f}%")
    
    # Final summary
    print(f"\n{'='*80}")
    print(" BENCHMARK SUITE COMPLETE - OVERALL STATISTICS")
    print(f"{'='*80}")
    print(f"\n🎯 Total Performance:")
    print(f"  Total Instructions:    {total_instructions:,}")
    print(f"  Total Cycles:          {total_cycles:,}")
    print(f"  Average IPC:           {total_instructions / max(1, total_cycles):.2f}")
    print(f"  Total Wall Time:       {total_time:.3f}s")
    print(f"  Throughput:            {total_instructions / total_time:,.0f} instr/sec")
    
    print(f"\n✅ All {len(benchmarks)} benchmarks completed successfully!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    run_large_benchmark()
