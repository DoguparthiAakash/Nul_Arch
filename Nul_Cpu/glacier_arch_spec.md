# Glacier Architecture Specification
## Project Codename: "Glacier"
**Target: Ultra-High Performance, Extreme Efficiency, Minimal Thermal Output**

---

## 1. Executive Summary

"Glacier" is a revolutionary CPU architecture designed to break the "power wall" by combining dynamic heterogeneous cores with a futuristic, low-latency memory subsystem. 

**Core Innovation**:
- **Dynamic Asymmetry**: Single core microarchitecture capable of runtime reconfiguration between High-Performance (P-Mode) and High-Efficiency (E-Mode).
- **Zero-Wait Memory**: Integration of Nexus Forward's DDR6/HBM3E controller for massive bandwidth at low power.
- **Cryo-Cool Thermal Management**: Advanced thermal-aware scheduling and dark silicon utilization.

**Performance Goals**:
- **IPC**: +25% vs current gen (Zen 5/Raptor Lake).
- **Efficiency**: 60% reduction in energy per instruction in E-Mode.
- **Thermals**: 30% reduction in peak die temperature at iso-performance.

---

## 2. Core Microarchitecture: The "Polarcht" Core

Building on the "Cascade" foundation, the Glacier core introduces a "Polarcht" (Polar-Architecture) design.

### 2.1 Dynamic Mode Switching
Unlike traditional big.LITTLE designs with physically separate cores, every Glacier core can mode-switch in < 500 cycles.

| Feature | P-Mode (Performance) | E-Mode (Efficiency) |
| :--- | :--- | :--- |
| **Target Frequency** | 7.2 GHz+ | 3.6 - 4.2 GHz |
| **Pipeline Depth** | 16 stages (full speculation) | 16 stages (restrictive speculation) |
| **ROB Size** | 1024 entries | 256 entries |
| **Execution Units** | All Active (6 ALU, 4 FMA) | Half Active (3 ALU, 1 FMA) |
| **Voltage** | 1.1V - 1.25V | 0.55V - 0.75V |
| **Power Scaling** | 100% (Baseline) | ~20% (Baseline) |

### 2.2 Execution & Tensor Engine
- **Width**: 12-wide issue (P-Mode) / 4-wide issue (E-Mode).
- **Scalable Tensor Extension (STE)**: Hardware-agnostic vector registers (inspired by ARM SVE). Vectors stretch dynamically from 256-bit to 2048-bit depending on the target die. Software is compiled once and the hardware maps `VL` (Vector Length) seamlessly. 
- **Matrix Units**: Integrated AMX-2 tile for AI workloads (INT8/BF16/FP32).
- **Instruction Pipeline**: Hardware Macro-Op Fusion natively collapses common instruction pairs into single OoO micro-ops.
- **Hardware Virtualization (Glacier-VT)**: Built-in Second Level Address Translation (SLAT) allowing hypervisors to run nested page tables natively without software traps.
- **Confidential Computing (Glacier-CC)**: Secure Memory Encryption engine encrypts VM page boundaries via inline AES-XTS on L3 eviction natively, assuring total isolation from compromised hypervisors.
- **Simultaneous Multithreading (SMT)**: Two Hardware Threads per physical core for maximum execution pipeline saturation.

## 3. Memory Subsystem: Nexus Forward Integration

Glacier adopts the **Nexus Forward** memory controller for maximum bandwidth and minimum latency.

### 3.1 Memory Topology
- **Unified Memory Architecture (UMA)**: The CPU cores, Aurora VPU (GPU), and NPU share the exact same physical memory pool. Zero-copy data sharing eliminates PCIe bus bottlenecks (inspired by Apple Silicon).
- **Primary Interface**: Directly bonded **HBM4 (High Bandwidth Memory 4)** via a cutting-edge 2048-bit silicon interposer. Delivering up to 2.5 TB/s of bandwidth to feed the 12-wide OoO cores and Scalable Tensor Extension engines without stalling.
- **Secondary Interface**: DDR6-14400 (PAM-4 signaling, 1.0V) with 128-bit array mapping for extreme-capacity server scaling beyond HBM volumetric limits.

### 3.2 Glacier Infinity 3D-Cache (Memristor ReRAM)
- **Vertical Stacking**: 96MB of high-density SRAM is vertically stacked (through TSVs) directly above the center of the compute die. This drops L3 latency by 35% and allows instruction/memory bounding threads to execute without hitting main RAM.
- **Zero-Second Resume**: The deepest levels of cache (L3/L4) utilize Non-Volatile **Memristor Caches (ReRAM)**. If the core enters Deep Sleep (0.0 Watts), the cache perfectly retains state, waking up instantly without refetching from main memory.

### 3.3 Key Memory Features
- **PAM-4 Signaling**: Transmits 2 bits per cycle, doubling data rate without increasing frequency/heat.
- **AI-Driven Data Prefetcher**: Instead of legacy stride predictors, an integrated Perceptron machine-learning core dynamically predicts complex software access geometries, essentially eliminating L2 cache misses.
- **Processing-In-Memory (PIM)**: Huge vector tensor arithmetic operations (`VADD`/`VMUL`) are physically offloaded into an ALU matrix situated *inside* the HBM4 DRAM stack via the `nul_pim_controller.v`. Data doesn't move across the bus, virtually eliminating compute-data energy expenditure.

---

## 4. Thermal & Power Architecture

### 4.1 "Dark Silicon" Strategy
Glacier aggressively power-gates unused logic blocks. 
- **Granularity**: Functional unit level (e.g., if only INT ops are used, FP/Vector units are completely cut from power rail).
- **Wake-up Latency**: < 10 cycles.

### 4.2 "Cryo" Scheduler
The OS-visible scheduler works with hardware counters to minimize thermal hotspots.
- **Migration**: Threads are migrated between cores not just for load balancing, but to spread heat dissipation evenly across the die.
- **Cool-Down**: If a core region exceeds 85°C, it forces a micro-throttle or switches to E-Mode instantly until temperature stabilizes.

---

## 5. Implementation & Process
- **Glacier Wafer-Scale Engine (WSE)**: We abandon chopping silicon into discrete chips (dies). Glacier leaves the 300mm TSMC N2 wafer entirely intact. The result is a dinner-plate sized processor possessing **4 Trillion Transistors**, **850,000 Polarcht Cores**, and **40 GB** of on-wafer Infinity Cache.
- **Node**: TSMC N2 (2nm Class) logic augmented with analog Neuromorphic Spiking Neuron arrays (`nul_snn_coprocessor.v`) and Photonic Tensor Grids (`nul_photonic_tensor.v`) for light-speed, sub-microwatt AI inferences. 
- **eFPGA Morphic Fabric**: A sea of embedded FPGA logic gates (`nul_efpga_fabric.v`) spanning the wafer. The OS can dynamically flash subsets of the core into fixed ASICs (Video Encoders, Crypto blocks) at runtime.
- **Power Delivery**: **Backside Power Delivery Network (BSPDN)** routes up to 30 Kilowatts of power from the back of the wafer, preventing trace melting on the 850,000 cores.
- **Cooling Limits**: Air-cooling is impossible. The structural platform requires **Direct-to-Wafer liquid immersion cooling**, pumping submersive fluorinert across the die to dissipate 30,000 Watts of thermal energy continuously.
- **Thermal Interface**: Integrated graphene heat spreader layer between dies to prevent thermal runaway.

---


### 6. Video Processing Unit (VPU) - The integrated GPU
To meet modern content creation demands, Glacier includes a dedicated **"Aurora" iGPU**.

**Specs**:
- **Architecture**: Tile-based Deferred Rendering (TBDR).
- **Core Count**: 16 Executive Units (EUs) @ 2.4 GHz.
- **Video Engine**:
    - **Decode**: AV1, H.265 (HEVC), VP9 (Up to 8K @ 120fps).
    - **Encode**: AV1, H.265 (Hardware accelerated).
- **Compute**: OpenCL 3.0 support for video effects offloading.

---

## 7. Visual Architecture
```mermaid
graph TD
    subgraph SoC [Glacier SoC Package]
        direction TB
        
        subgraph Compute [Compute Complex]
            C0[Core 0 (P/E)] --- L2_0[L2 Cache]
            C1[Core 1 (P/E)] --- L2_1[L2 Cache]
            C2[Core 2 (P/E)] --- L2_2[L2 Cache]
            C3[Core 3 (P/E)] --- L2_3[L2 Cache]
        end
        
        subgraph GFX [Aurora VPU]
            GPU_Core[8x GPU EUs]
            V_Enc[AV1/H.265 Encoder]
            V_Dec[8K Video Decoder]
        end
        
        subgraph Uncore [System Agent]
            Cryo[Cryo-Scheduler / Thermal Ctrl]
            MemCtrl[Nexus Memory Controller]
        end
        
        Compute <== Ring Bus ==> Uncore
        GFX <== Ring Bus ==> Uncore
        
        MemCtrl <==> DDR6[DDR6 / HBM3E Interface]
    end
```

## 8. Simulation Strategy

To verify these claims, a Python-based functional simulator `glacier_sim.py` will be developed to model:
1.  **Instruction Stream**: Synthetic generation of integer, float, and memory ops.
2.  **Core State**: Dynamic switching between P/E modes based on workload intensity.
3.  **Power/Thermal Model**: Real-time estimation of watts and temperature accumulation.
