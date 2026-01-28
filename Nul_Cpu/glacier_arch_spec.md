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
| **Target Frequency** | 6.4 GHz+ | 3.2 - 4.0 GHz |
| **Pipeline Depth** | 16 stages (full speculation) | 16 stages (restrictive speculation) |
| **ROB Size** | 640 entries | 192 entries |
| **Execution Units** | All Active (6 ALU, 4 FMA) | Half Active (3 ALU, 1 FMA) |
| **Voltage** | 1.1V - 1.35V | 0.65V - 0.85V |
| **Power Scaling** | 100% (Baseline) | ~25% (Baseline) |

### 2.2 Execution Engine
- **Width**: 10-wide issue (P-Mode) / 4-wide issue (E-Mode).
- **Vector Units**: 
    - 2x 512-bit AVX-512-XL (P-Mode).
    - 1x 256-bit AVX-512-VL (E-Mode, power-gated upper lanes).
- **Matrix Units**: Integrated AMX-2 tile for AI workloads (INT8/BF16).

---

## 3. Memory Subsystem: Nexus Forward Integration

Glacier adopts the **Nexus Forward** memory controller for maximum bandwidth and minimum latency.

### 3.1 Supported Memory Standards
- **Primary**: DDR6-14400 (PAM-4 signaling, 1.0V).
- **High-Bandwidth**: HBM3E on-package (Optional for Pro SKUs).
- **Legacy Support**: REMOVED to save 12% die area and reduce static power leakage.

### 3.2 Key Memory Features
- **PAM-4 Signaling**: Transmits 2 bits per cycle, doubling data rate without increasing frequency/heat.
- **On-DIMM Compute**: Simple vector ops (ADD, MUL, DOT) can be offloaded to the DIMM, saving CPU cycles and reducing data movement energy by 40%.
- **AI-Driven Prefetcher**: A small on-die neural network predicts memory access patterns with 98% accuracy, minimizing wasted prefetch energy.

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
- **Node**: TSMC N3E (3nm Enhanced).
- **Packaging**: 3D-stacked "Foveros" style.
    - Base Die: I/O, Cache, Power Management.
    - Compute Die: Cores (N3E).
    - Thermal Interface: Integrated graphene heat spreader layer between dies.

---


### 6. Video Processing Unit (VPU) - The integrated GPU
To meet modern content creation demands, Glacier includes a dedicated **"Aurora" iGPU**.

**Specs**:
- **Architecture**: Tile-based Deferred Rendering (TBDR).
- **Core Count**: 8 Executive Units (EUs) @ 2.0 GHz.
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
