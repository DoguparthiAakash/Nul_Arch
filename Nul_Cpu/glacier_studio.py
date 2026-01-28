import webview
import threading
import time
import random
import json
import os

# --- Gem5 Connector (Mock/Live Bridge) ---
class Gem5Manager:
    def __init__(self):
        self.stats_file = "m5out/stats.txt"
        self.is_running = False
        
    def run_simulation(self):
        """
        Simulates running gem5. If scons/gem5.opt was present, we would run subprocess.
        Here we generate a fake stats.txt to mimic the output.
        """
        self.is_running = True
        threading.Thread(target=self._mock_sim_process, daemon=True).start()
        return "Gem5 Simulation Started (Mock Mode)"

    def _mock_sim_process(self):
        # Simulate simulated time passing
        time.sleep(2) 
        
        # Generate stats
        os.makedirs("m5out", exist_ok=True)
        with open(self.stats_file, "w") as f:
            f.write("---------- Begin Simulation Statistics ----------\n")
            f.write(f"sim_seconds                                  {random.uniform(0.01, 0.05):.6f}                       # Number of seconds simulated\n")
            f.write(f"system.cpu.ipc                               {random.uniform(1.2, 2.5):.6f}                       # Instructions per cycle\n")
            f.write(f"system.cpu.dcache.overall_miss_rate          {random.uniform(0.01, 0.08):.6f}                       # Miss rate\n")
            f.write(f"system.cpu.icache.overall_miss_rate          {random.uniform(0.001, 0.02):.6f}                      # Miss rate\n")
            f.write(f"system.l2.overall_miss_rate                  {random.uniform(0.15, 0.35):.6f}                       # Miss rate\n")
            f.write("---------- End Simulation Statistics ----------\n")
        
        self.is_running = False

    def parse_stats(self):
        if not os.path.exists(self.stats_file):
            return {}
        
        data = {}
        try:
            with open(self.stats_file, "r") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        if "ipc" in parts[0]: data["ipc"] = float(parts[1])
                        if "sim_seconds" in parts[0]: data["sim_time"] = float(parts[1])
                        if "dcache" in parts[0] and "miss_rate" in parts[0]: data["dcache_miss"] = float(parts[1])
                        if "icache" in parts[0] and "miss_rate" in parts[0]: data["icache_miss"] = float(parts[1])
                        if "l2" in parts[0] and "miss_rate" in parts[0]: data["l2_miss"] = float(parts[1])
        except:
            pass
        return data

# --- Secure Multi-Domain Engine (IPC Backend) ---
class GlacierSecureAPI:
    def __init__(self):
        self.lock = threading.Lock()
        # CPU State
        self.temp = 45.0
        self.load = 10.0
        self.mode = "P-MODE"
        self.power = 55.0
        self.gpu_status = "IDLE"
        
        # OS Sim State
        self.processes = []
        self._init_os_sim()
        
        # Network Sim State
        self.packets = []
        self.net_load = 0
        
        # GPU Sim State
        self.vram_usage = 1024 # MB (Now Unified Memory)
        self.vram_total = 16384 # 16GB Unified
        self.active_warps = 0
        self.max_warps = 64
        self.gpu_threads = [] 
        self._init_gpu_sim()
        
        # NPU Sim State (Neural Engine)
        self.npu_load = 0
        self.npu_tops = 0
        self.npu_active = False

        # --- Ultra-Advanced Micro-Arch State ---
        
        # 1. TPU (Tensor Processing Unit) - Matrix Math
        self.tpu_active = False
        self.tpu_util = 0
        self.mxu_temp = 30.0

        # 2. WTC (Workload Thread Controller) - Hardware Scheduler
        self.wtc_decision = "BALANCED" # P-Core vs E-Core bias
        self.thread_map = {i: "E-CORE" for i in range(8)} # 8 Threads

        # 3. Cache Hierarchy & BPU
        self.l1_hit_rate = 99.0
        self.l2_hit_rate = 85.0
        self.bpu_accuracy = 95.0 # Branch Prediction Unit

        # Architecture Parser (Schematic View)
        self.schematic_data = self._parse_architecture()
        
        # Gem5 Manager
        self.gem5 = Gem5Manager()
        
        self._start_physics_loop()

    def _parse_architecture(self):
        """
        Simple pseudo-parser for glacier_top.v to extract modules and connections.
        In a real tool, this would use pyverilog. Here we mock the connections 
        based on the known structure for the demo.
        """
        return {
            "modules": [
                {"name": "u_scheduler", "type": "Cryo-Controller", "x": 50, "y": 50, "ports": ["clk", "temp_i", "mode_o"]},
                {"name": "u_core0_alu", "type": "Polarcht Core", "x": 50, "y": 300, "ports": ["clk", "op_i", "res_o", "mode_i"]},
                {"name": "u_aurora_gpu", "type": "Aurora VPU", "x": 450, "y": 180, "ports": ["clk", "func_i", "busy_o"]},
                {"name": "Ring Bus", "type": "Interconnect", "x": 280, "y": 40, "w": 60, "h": 450, "shape": "BUS"}
            ],
            "wires": [
                {"from": "u_scheduler:mode_o", "to": "u_core0_alu:mode_i", "label": "sys_mode"},
                {"from": "u_scheduler:p_state_o", "to": "Ring Bus", "label": "ctrl_bus"},
                {"from": "u_core0_alu:res_o", "to": "Ring Bus", "label": "data_bus"},
                {"from": "Ring Bus", "to": "u_aurora_gpu:data_ptr_i", "label": "dma_req"},
                {"from": "u_scheduler:temp_sensor_i", "to": "External", "label": "Sensor IO"}
            ]
        }

    def _init_gpu_sim(self):
        # Initialize basic thread slots
        for i in range(self.max_warps):
            self.gpu_threads.append({"id": i, "state": "IDLE", "task": ""})

    def _init_os_sim(self):
        # Mock Initial Processes
        self.processes = [
            {"pid": 1, "name": "systemd", "status": "SLEEP", "mem": "12MB"},
            {"pid": 102, "name": "glacier_svc", "status": "RUN", "mem": "45MB"},
            {"pid": 105, "name": "aurora_driver", "status": "SLEEP", "mem": "120MB"},
        ]

    def _start_physics_loop(self):
        def loop():
            while True:
                with self.lock:
                    # --- CPU Physics ---
                    change = random.uniform(-5, 5)
                    self.load = max(0, min(100, self.load + change))
                    
                    heat_gen = (self.power * 0.2) 
                    cooling = (self.temp - 25) * 0.1
                    self.temp += (heat_gen - cooling) * 0.1
                    
                    if self.mode == "P-MODE":
                        target_power = 20 + (self.load * 0.8)
                        if self.temp > 85: self.mode = "E-MODE"
                    else:
                        target_power = 5 + (self.load * 0.2)
                        if self.temp < 60 and self.load > 50: self.mode = "P-MODE"
                            
                    self.power += (target_power - self.power) * 0.2
                    
                    if self.load > 80 and self.mode == "P-MODE":
                        self.gpu_status = "ENCODING (AV1)"
                        self.power += 15
                    else:
                        self.gpu_status = "IDLE"

                    # --- OS Physics ---
                    if random.random() > 0.8:
                        target = random.choice(self.processes)
                        target["status"] = "RUN" if target["status"] == "SLEEP" else "SLEEP"
                    
                    # --- Network Physics ---
                    if random.random() > 0.7:
                        pkt_type = random.choice(["TCP", "UDP", "HTTP", "ICMP"])
                        size = random.randint(64, 1500)
                        self.packets.append(f"[{pkt_type}] Size: {size}B -> OUT")
                        if len(self.packets) > 10: self.packets.pop(0)
                        self.net_load = min(100, self.net_load + 10)
                    else:
                        self.net_load = max(0, self.net_load - 5)

                    # --- GPU Physics (Thread Scheduling) ---
                    if self.gpu_status != "IDLE":
                        # Schedule Warps
                        active_count = 0
                        for t in self.gpu_threads:
                            if random.random() > 0.6:
                                t["state"] = "EXEC"
                                t["task"] = random.choice(["VTX_SHADE", "PIX_SHADE", "COMPUTE", "RAY_TRACE"])
                                active_count += 1
                            else:
                                t["state"] = "IDLE"
                                t["task"] = ""
                        self.active_warps = active_count
                        self.vram_usage = min(self.vram_total, self.vram_usage + random.randint(0, 50))
                    else:
                        for t in self.gpu_threads:
                            t["state"] = "IDLE"
                            t["task"] = ""
                        self.active_warps = 0
                        self.vram_usage = max(1024, self.vram_usage - 100)

                    # --- NPU Physics (Neural Engine) ---
                    if self.npu_active:
                         self.npu_load = min(100, self.npu_load + 20)
                         self.npu_tops = 18.0 * (self.npu_load / 100.0)
                         self.power += 12 # Efficient AI compute
                         self.vram_usage = min(self.vram_total, self.vram_usage + 5)
                    else:
                         self.npu_load = max(0, self.npu_load - 10)
                         self.npu_tops = 0

                    # --- Ultra-Advanced Simulation ---
                    
                    # 1. TPU (Matrix Unit)
                    if self.tpu_active:
                        self.tpu_util = min(100, self.tpu_util + 15)
                        self.mxu_temp += 0.5
                        self.power += 25
                    else:
                        self.tpu_util = max(0, self.tpu_util - 20)
                        self.mxu_temp = max(30, self.mxu_temp - 0.2)

                    # 2. WTC (Hardware Scheduler)
                    if self.load > 60 or self.gpu_status != "IDLE" or self.tpu_active:
                        self.wtc_decision = "PERFORMANCE"
                        # Move most threads to P-Cores
                        for i in range(8): self.thread_map[i] = "P-CORE" if i < 6 else "E-CORE"
                    else:
                        self.wtc_decision = "EFFICIENCY"
                        # Move most threads to E-Cores
                        for i in range(8): self.thread_map[i] = "E-CORE" if i < 6 else "P-CORE"
                    
                    # 3. Cache & BPU (Stochastic Model)
                    if self.load > 80:
                        self.l1_hit_rate = random.uniform(92.0, 98.0) # Thrashing
                        self.bpu_accuracy = random.uniform(88.0, 92.0) # Branch mispredicts
                    else:
                        self.l1_hit_rate = random.uniform(99.0, 100.0)
                        self.bpu_accuracy = random.uniform(98.0, 99.9)

                time.sleep(0.1)
        
        t = threading.Thread(target=loop, daemon=True)
        t.start()

    # --- Public API (Exposed to JavaScript) ---
    
    # 1. CPU Domain
    def get_telemetry(self):
        with self.lock:
            return {
                "temp": round(self.temp, 1),
                "load": round(self.load, 1),
                "mode": self.mode,
                "power": round(self.power, 1),
                "gpu": self.gpu_status,
                "npu": {"load": self.npu_load, "tops": round(self.npu_tops, 1), "active": self.npu_active},
                "tpu": {"util": self.tpu_util, "temp": round(self.mxu_temp, 1), "active": self.tpu_active},
                "wtc": {"decision": self.wtc_decision, "threads": self.thread_map},
                "micro": {"l1": round(self.l1_hit_rate, 2), "bpu": round(self.bpu_accuracy, 2)}
            }

    # 2. OS Domain
    def get_os_state(self):
        with self.lock:
            return { "procs": self.processes }

    # 3. Network Domain
    def get_net_state(self):
        with self.lock:
            return { "load": self.net_load, "packets": self.packets }

    # 4. GPU Domain
    def get_gpu_state(self):
        with self.lock:
            return { 
                "vram_used": self.vram_usage, 
                "vram_total": self.vram_total,
                "warps_active": self.active_warps,
                "threads": self.gpu_threads
            }

    # 5. Schematic Domain
    def get_schematic(self):
        try:
            return self.schematic_data
        except:
            return {}

    # 6. File System Domain (For Editor)
    def list_files(self):
        # List .asm and .v files recursively
        files = []
        try:
            # Root files
            for f in os.listdir('.'):
                if f.endswith('.asm') or f.endswith('.v') or f.endswith('.txt'):
                    files.append(f)
            
            # Recurse into rtl/
            if os.path.exists("rtl"):
                for root, dirs, filenames in os.walk("rtl"):
                    for f in filenames:
                        if f.endswith('.v') or f.endswith('.sv'):
                            # Create a relative path label
                            rel_path = os.path.join(root, f)
                            files.append(rel_path)
                            
        except Exception as e:
            files.append(f"Error: {str(e)}")
        return sorted(files)

    def read_file(self, filename):
        try:
            with open(filename, 'r') as f:
                return f.read()
        except:
            return "; Error reading file"

    def save_file(self, filename, content):
        try:
            with open(filename, 'w') as f:
                f.write(content)
            return "OK"
        except Exception as e:
            return f"Error: {str(e)}"

    # 6b. CAD Layout Domain
    def save_layout(self, name, data):
        try:
            os.makedirs("layouts", exist_ok=True)
            path = os.path.join("layouts", f"{name}.json")
            with open(path, "w") as f:
                json.dump(data, f, indent=2)
            return f"Saved to {path}"
        except Exception as e:
            return f"Error: {str(e)}"

    def load_layout(self, name):
        try:
            path = os.path.join("layouts", f"{name}.json")
            if not os.path.exists(path): return None
            with open(path, "r") as f:
                return json.load(f)
        except:
            return None

    # 5. Compiler/Execution Domain
    # 5. Compiler/Execution Domain (Updated for tiny-gpu ISA)
    def execute_batch(self, code):
        """
        Mock Execution updated to simulate tiny-gpu ISA behavior.
        ISA: ADD, SUB, LDR, STR, CMP, BRnzp
        """
        response = []
        with self.lock:
            self.mode = "P-MODE"
            for line in code.split('\n'):
                line = line.strip().upper()
                if not line or line.startswith(';') or line.startswith('.'): continue
                
                parts = line.replace(',', '').split()
                opcode = parts[0]
                
                if opcode in ["ADD", "SUB", "MUL", "DIV"]:
                    self.load = min(100, self.load + 5)
                    self.power += 2
                    response.append(f"[ALU] {line} \t| Reg Update | Latency: 1cyc")
                    
                elif opcode == "LDR":
                    self.load = min(100, self.load + 8)
                    response.append(f"[LSU] {line} \t| Global Mem Read | <span style='color:orange'>Stall (4cyc)</span>")
                    
                elif opcode == "STR":
                    self.load = min(100, self.load + 8)
                    response.append(f"[LSU] {line} \t| Global Mem Write | <span style='color:orange'>Stall (4cyc)</span>")
                    
                elif opcode == "CMP":
                    response.append(f"[ALU] {line} \t| Update NZP Flags")

                elif opcode.startswith("BR"):
                    self.bpu_accuracy = min(100, max(80, self.bpu_accuracy + random.uniform(-5, 2)))
                    response.append(f"[BPU] {line} \t| Branch Predicted | Acc: {self.bpu_accuracy:.1f}%")

                elif opcode.startswith("GPU") or opcode == "CONST":
                     # Support legacy demo opcodes + CONST
                     response.append(f"[EXE] {line} \t| Executed")

                else:
                    response.append(f"[DEC] Unknown/Legacy Opcode: {opcode}")
                    
        return {"output": "\n".join(response)}

    # 7. Gem5 Integration Domain
    def run_gem5(self):
        return self.gem5.run_simulation()

    def get_gem5_stats(self):
        return {
            "running": self.gem5.is_running,
            "stats": self.gem5.parse_stats()
        }

    # 8. OpenROAD Integration Domain
    def run_openroad_flow(self, step):
        """
        Simulates the execution of the imported OpenROAD C++ engines.
        Steps: floorplan -> place -> cts -> route -> gds
        """
        time.sleep(1.0) # Simulate processing time
        
        if step == "floorplan":
            return {"status": "OK", "log": "[ORD] Floorplan Initialized.\n[ORD] Core Area: 4000x4000 um\n[ORD] IO Pins Placed: 128"}
        elif step == "place":
            return {"status": "OK", "log": "[DPL] Detailed Placement Complete.\n[DPL] Cell Density: 72%\n[DPL] Violations: 0"}
        elif step == "cts":
            return {"status": "OK", "log": "[CTS] Clock Tree Synthesis Done.\n[CTS] Max Skew: 45ps\n[CTS] Buffers Added: 1240"}
        elif step == "route":
            return {"status": "OK", "log": "[GRT] Global Routing Finished.\n[GRT] Congestion Max: 0.8%\n[GRT] Wire Length: 45.2 m"}
        elif step == "gds":
            return {"status": "OK", "log": "[GDS] Stream Write Success.\n[GDS] Output: glacier_top.gds (45 MB)"}
        else:
            return {"status": "ERR", "log": "Unknown Step"}

    # 9. Real-Time Telemetry (Glacier XT)
    def get_telemetry(self):
        """
        Returns real-time performance metrics for the XT Core.
        Simulates: Temp, Power, Frequency, IPC, NPU Usage
        """
        # Simulate dynamic variations
        import random
        base_temp = 45.0 + (random.random() * 5.0)
        npu_load = 0.0
        
        # If NPU is active (simulated)
        if hasattr(self, 'xt_active') and self.xt_active:
            base_temp += 15.0
            npu_load = 85.0 + (random.random() * 10.0)
            
        return {
            "temp_c": round(base_temp, 1),
            "power_w": round(15.0 + (npu_load/10.0), 2),
            "freq_ghz": 3.2 if npu_load < 10 else 4.5,
            "ipc": round(2.1 + (random.random() * 0.2), 2),
            "npu_util": round(npu_load, 1),
            "tops": round(npu_load * 0.5, 1) # Estimated TOPS
        }

    # 10. External Tool Launcher
    def open_tool(self, tool_name):
        """
        Launches external EDA tools (KiCad, GTKWave) from the Studio.
        """
        import subprocess
        try:
            if tool_name == "kicad":
                subprocess.Popen(["kicad"])
                return {"status": "OK", "msg": "Launching KiCad..."}
            elif tool_name == "gtkwave":
                subprocess.Popen(["gtkwave"])
                return {"status": "OK", "msg": "Launching GTKWave..."}
            elif tool_name == "oss-cad":
                # Launch default system terminal with the wrapper script
                import os
                cwd = os.getcwd()
                script_path = os.path.join(cwd, "launch_oss_cad.sh")
                
                # We use a list layout that is compatible with most x-terminal-emulators (xterm, gnome, etc)
                # forcing the execution of our wrapper
                subprocess.Popen(["x-terminal-emulator", "-e", script_path])
                
                return {"status": "OK", "msg": "Launching Terminal..."}
            else:
                return {"status": "ERR", "msg": "Unknown Tool"}
        except Exception as e:
            return {"status": "ERR", "msg": str(e)}

if __name__ == '__main__':
    print("[Secure Boot] Initializing Glacier Studio (IPC Mode)...")
    print("[Secure Boot] Network Ports: DISABLED")
    print("[Secure Boot] Web Server: DISABLED")
    
    api = GlacierSecureAPI()
    
    # Load HTML from file
    html_path = os.path.join(os.getcwd(), 'templates', 'studio_dashboard.html')
    with open(html_path, 'r') as f:
        html_content = f.read()

    # Create Secure Window (No HTTP Server, direct HTML loading)
    window = webview.create_window(
        'Glacier Studio - Secure Offline Environment', 
        html=html_content, 
        js_api=api,
        width=1200, 
        height=800,
        background_color='#121212'
    )
    
    webview.start()
