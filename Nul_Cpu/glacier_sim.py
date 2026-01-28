import random
import time

class GlacierCore:
    def __init__(self, core_id):
        self.id = core_id
        self.mode = 'P'  # 'P' for Performance, 'E' for Efficiency
        self.temp = 45.0  # Celsius
        self.power = 0.0  # Watts
        self.IPC = 0.0
        
        # Configuration Constants
        self.P_MODE_IPC = 4.5
        self.E_MODE_IPC = 2.2
        self.P_MODE_WATTS_BASE = 20.0
        self.P_MODE_WATTS_ACTIVE = 60.0  # dynamic
        self.E_MODE_WATTS_BASE = 5.0
        self.E_MODE_WATTS_ACTIVE = 15.0 # dynamic
        
        self.THERMAL_MASS = 10.0 # Heat capacity factor
        self.COOLING_RATE = 2.5 # Degrees per cycle dissipation
        
    def switch_mode(self, new_mode):
        if self.mode != new_mode:
            print(f"[Core {self.id}] Switching mode: {self.mode} -> {new_mode}")
            self.mode = new_mode
            # Penalty for switching (stall)
            return 50 
        return 0

    def step(self, workload_intensity):
        """
        Simulate one time step (e.g., 1ms or 1000 cycles)
        workload_intensity: 0.0 to 1.0 (idle to full load)
        """
        
        # Determine stats based on mode
        if self.mode == 'P':
            ipc_potential = self.P_MODE_IPC
            base_power = self.P_MODE_WATTS_BASE
            active_power = self.P_MODE_WATTS_ACTIVE
        else:
            ipc_potential = self.E_MODE_IPC
            base_power = self.E_MODE_WATTS_BASE
            active_power = self.E_MODE_WATTS_ACTIVE
            
        # Actual performance
        actual_ipc = ipc_potential * workload_intensity
        self.IPC = actual_ipc
        
        # Power Calculation
        current_power = base_power + (active_power * workload_intensity)
        self.power = current_power
        
        # Thermal Calculation
        # Heat generation = Power * factor
        heat_gen = current_power * 0.15 
        # Cooling
        cooling = (self.temp - 25.0) * 0.05 # Newton's law of cooling approximation
        
        self.temp += (heat_gen - cooling)
        
        return actual_ipc

class Scheduler:
    def __init__(self, core):
        self.core = core
        self.cycles = 0
        self.total_instructions = 0
        
    def run_simulation(self, duration_steps):
        print(f"Starting Glacier Architecture Simulation for {duration_steps} steps...")
        print("-" * 60)
        print(f"{'Step':<6} | {'Mode':<4} | {'Load':<5} | {'IPC':<5} | {'Power (W)':<10} | {'Temp (C)':<10} | {'Event'}")
        print("-" * 60)
        
        workload = 0.5
        
        for t in range(duration_steps):
            self.cycles += 1
            
            # Simulate variable workload
            if random.random() < 0.1:
                workload = random.random() # Change workload randomly
            
            # Step the core
            instr = self.core.step(workload)
            self.total_instructions += instr
            
            # Scheduler Logic (Thermal Management)
            event = ""
            if self.core.temp > 85.0 and self.core.mode == 'P':
                penalty = self.core.switch_mode('E')
                event = "THERMAL THROTTLE -> E"
            elif self.core.temp < 60.0 and self.core.mode == 'E' and workload > 0.6:
                penalty = self.core.switch_mode('P')
                event = "Load High -> P"
            elif workload < 0.2 and self.core.mode == 'P':
                penalty = self.core.switch_mode('E')
                event = "Idle -> E"
                
            # Print state every 10 steps or on event
            if t % 10 == 0 or event:
                print(f"{t:<6} | {self.core.mode:<4} | {workload:.2f}  | {self.core.IPC:.2f}  | {self.core.power:.1f}       | {self.core.temp:.1f}       | {event}")
                
            time.sleep(0.05) # Slow down output for readability if running interactively

        print("-" * 60)
        print("Simulation Complete.")
        print(f"Total Instructions Retired: {int(self.total_instructions * 1000)}")
        print(f"Final Core Temp: {self.core.temp:.1f} C")

if __name__ == "__main__":
    core0 = GlacierCore(0)
    os_scheduler = Scheduler(core0)
    os_scheduler.run_simulation(200)
