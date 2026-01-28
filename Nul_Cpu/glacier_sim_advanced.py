import random
import time
import re

class MemoryHierarchy:
    def __init__(self):
        self.l1_hits = 0
        self.l1_misses = 0
        self.l2_hits = 0
        self.l2_misses = 0
        self.l3_hits = 0
        self.l3_misses = 0
        self.mem_accesses = 0
        
        # Latencies (Cycles)
        self.L1_LATENCY = 4
        self.L2_LATENCY = 12
        self.L3_LATENCY = 40
        self.MEM_LATENCY = 140 # DDR6 remote

    def access(self, address):
        self.mem_accesses += 1
        # Simulated Hit Rates based on Glacier Spec
        # L1: 90%, L2: 95% (cumulative), L3: 98% (cumulative)
        
        r = random.random()
        if r < 0.90:
            self.l1_hits += 1
            return self.L1_LATENCY
        self.l1_misses += 1
        
        if r < 0.98: # 8% miss L1, of which most hit L2
            self.l2_hits += 1
            return self.L2_LATENCY
        self.l2_misses += 1
        
        if r < 0.995:
            self.l3_hits += 1
            return self.L3_LATENCY
        self.l3_misses += 1
        
        return self.MEM_LATENCY

class GlacierPipeline:
    def __init__(self, mode='P'):
        self.cycle_count = 0
        self.mode = mode # 'P' or 'E'
        self.instructions_retired = 0
        self.memory = MemoryHierarchy()
        self.temp = 45.0
        
        # Power Models (pj per op)
        self.POWER_ALU_P = 15
        self.POWER_ALU_E = 5
        self.POWER_FPU_P = 40
        self.POWER_FPU_E = 15
        self.POWER_MEM = 100
        
        self.total_energy_pj = 0

    def execute_block(self, opcode):
        cycles = 1
        energy = 0
        
        # Base Execution Latency
        if opcode in ['ADD', 'SUB', 'MOV', 'JNZ']:
            cycles = 1
            energy = self.POWER_ALU_P if self.mode == 'P' else self.POWER_ALU_E
            
        elif opcode in ['FMUL', 'FADD']:
            cycles = 4
            energy = self.POWER_FPU_P if self.mode == 'P' else self.POWER_FPU_E
            
        elif opcode in ['LOAD', 'STORE']:
            cycles = self.memory.access(0x0) # Dummy address
            energy = self.POWER_MEM
            
        elif opcode in ['AESENC', 'VADDPS', 'AMX_DP']:
             cycles = 8 if self.mode == 'P' else 16
             energy = self.POWER_FPU_P * 3 # High power
             
        # Throughput scaling (IPC simulation)
        # P-Mode processes multiple instructions per cycle (superscalar)
        ipc_factor = 3.0 if self.mode == 'P' else 1.5
        cycles = max(1, int(cycles / ipc_factor))
        
        self.cycle_count += cycles
        self.total_energy_pj += energy
        self.instructions_retired += 1
        
        # Thermal Accumulation
        # Simple model: Energy -> Heat
        # Cooling applied per cycle
        heat_added = energy * 0.005 # Scaling factor
        cooling = (self.temp - 25.0) * 0.05 * cycles
        self.temp += (heat_added - cooling)
        
        # Thermal Throttle Check
        if self.temp > 90.0 and self.mode == 'P':
            print(f"[!] THERMAL CRITICAL ({self.temp:.1f}C) -> Forcing E-MODE")
            self.mode = 'E'
            self.cycle_count += 100 # Penalty
        elif self.temp < 60.0 and self.mode == 'E':
             # Hysteresis to switch back
             if random.random() < 0.05: # Occasional check
                 print(f"[*] Cooling safe ({self.temp:.1f}C) -> Restoring P-MODE")
                 self.mode = 'P'

    def run_benchmark(self, asm_file):
        print(f"Running simulation on {asm_file}...")
        with open(asm_file, 'r') as f:
            lines = f.readlines()
            
        # Parse labels
        program = []
        labels = {}
        for line in lines:
            line = line.strip()
            if not line or line.startswith(';') or line.startswith('.'):
                continue
                
            if ':' in line:
                label, rest = line.split(':', 1)
                labels[label] = len(program)
                if rest:
                    program.append(rest.strip())
            else:
                program.append(line)
        
        # Execution Loop (Simplified Trace)
        pc = 0
        loop_counter = 1000 # Hardcoded for sim
        
        # We will unroll the loop logic manually for the simulator
        # Find the loop body in our mock "program" list for simulation
        
        print(f"Parsed {len(program)} instruction lines (excluding loop unroll).")
        
        start_time = time.time()
        
        # Simulate 100,000 instructions for statistical significance
        # By randomly picking instructions from the parsed list
        # mimicking the loop behavior
        
        sim_instr_target = 100000
        for i in range(sim_instr_target):
            # Pick a random instruction from the 'loop' body approx
            line = program[random.randint(0, len(program)-1)]
            parts = line.split()
            opcode = parts[0] if parts else "NOP"
            
            self.execute_block(opcode)
            
            if i % 20000 == 0:
                print(f"Progress: {i}/{sim_instr_target} Instr | Mode: {self.mode} | Temp: {self.temp:.1f}C")
                
        end_time = time.time()
        
        self.print_report()

    def print_report(self):
        print("\n" + "="*40)
        print("GLACIER ARCHITECTURE SIMULATION REPORT")
        print("="*40)
        print(f"Total Cycles:      {self.cycle_count}")
        print(f"Instructions:      {self.instructions_retired}")
        print(f"Effective IPC:     {self.instructions_retired / self.cycle_count:.2f}")
        print(f"Final Core Temp:   {self.temp:.2f} C")
        print(f"Energy Consumed:   {self.total_energy_pj / 1000:.2f} nJ")
        print("-" * 40)
        print("MEMORY HIERARCHY STATS")
        print(f"L1 Hit Rate:       {self.memory.l1_hits / self.memory.mem_accesses * 100:.2f}%")
        print(f"L2 Hit Rate:       {self.memory.l2_hits / self.memory.mem_accesses * 100:.2f}% (cumulative)")
        print(f"DDR6 Accesses:     {self.memory.l3_misses}")
        print("="*40)

if __name__ == "__main__":
    sim = GlacierPipeline()
    sim.run_benchmark("glacier_benchmark.asm")
