# NXS-1: the NUL system-on-chip architecture

Status: **Specified** (design on paper). Nothing here is implemented, synthesized or fabricated except where a block is linked to existing, labeled work. Later sections say which.

NXD-0 is the prototype chip: one small core and the power manager. NXS-1 is the first full-system design in the NUL-X family: general cores, vector, graphics, tensor and neural units, caches, memory, security, debug, I/O and power management on one die. It is a plan, and a place to record decisions as each block gets built.

## 1. Design goals, in priority order

1. **Energy per useful operation.** Every block can be powered off, clock-gated and put in a retention state independently.
2. **Keep working when parts fail.** Any single core, accelerator tile or cache way can be removed without stopping the system ([fault model](deep/FAULT_MODEL.md)).
3. **Predictable timing where it matters.** The control cluster has fixed, bounded latency.
4. **Performance from specialization, not from width alone.** Work goes to the unit that does it with the fewest joules.
5. **Cheap, widely available materials and processes.** No block needs a process or material only one supplier offers ([materials](../MATERIALS_AND_AFFORDABILITY.md)).
6. **Open and checkable.** Each block has a reference model and a test before it is called implemented.

Related earlier drafts, written before this plan and to be reconciled with it: [system architecture](SYSTEM_ARCHITECTURE.md), [NoC](NOC_ARCHITECTURE.md), [memory](MEMORY_ARCHITECTURE.md), [security](SECURITY_ARCHITECTURE.md).

## 2. Block diagram

```
                         +----------------------------------------------+
                         |  Always-on island: NUL-PHM, timers, root of  |
                         |  trust, wake logic, thermal and fault sensors |
                         +----------------------+-----------------------+
                                                | power / clock / reset / fault bus
   +---------------+   +---------------+   +----+---------+   +----------------+
   | NUL-mini x2   |   | NUL-P cluster |   | NUL-G        |   | NUL-T          |
   | control and   |   | 4 cores +     |   | graphics and |   | tensor / NPU   |
   | real time     |   | NUL-V vector  |   | parallel     |   | tiles          |
   +-------+-------+   +-------+-------+   +------+-------+   +--------+-------+
           |                   |                  |                    |
   +-------+-------------------+------------------+--------------------+-------+
   |   Network on chip: coherent for cores, non-coherent for accelerators      |
   +-------+---------------+-----------------+---------------+-----------------+
           |               |                 |               |
   +-------+------+  +-----+------+   +------+-----+   +-----+---------------+
   | Shared cache |  | Memory     |   | DMA        |   | I/O: PCIe-class,    |
   | (way-gated,  |  | controller |   | engines    |   | USB, Ethernet,      |
   |  ECC)        |  | (ECC)      |   |            |   | SPI, I2C, UART, GPIO|
   +--------------+  +------------+   +------------+   +---------------------+
```

## 3. Blocks

| Block | Job | Starting point in this repository | Evidence today |
|---|---|---|---|
| NUL-PHM | Per-core and per-domain power states, leader election, thermal avoidance, hold time | `rtl/nul_phm.v` | Verified in simulation, synthesized (generic cells) |
| NUL-mini | Small always-available control and real-time core | `rtl/nulmini*.v`, GDS in NXD-0 | Verified, synthesized, laid out in the prototype |
| NUL-P | Performance core cluster | NUL-P1 five-stage core | Simulated; clock-speed regression open |
| NUL-V | Vector unit with vector-length-agnostic code | none | Specified here |
| NUL-G | Graphics and wide parallel work (many threads in lock-step groups) | none | Specified here |
| NUL-T | Tensor and neural tiles (int8 and int4 multiply-accumulate arrays) | `sdot4` instruction | Specified here |
| Cache | Per-core L1, shared way-gated L2 or last-level cache, ECC | none | Specified here |
| NoC | Moves requests between blocks; coherent part for cores only | none | Specified here |
| Memory controller, DMA, I/O | External memory and devices | none (use open IP where licenses allow) | Specified here |
| Security | Root of trust, memory protection, secure boot | none | Specified here |
| Debug and trace | Scan, JTAG-class access, low-overhead trace | none | Specified here |

### 3.1 Control cluster: NUL-mini x2 (always available)

- Small in-order cores on a low-power domain, lock-step pair optional for safety work.
- Fixed interrupt latency, a vectored interrupt controller, memory protection regions, tightly coupled memory with ECC.
- Runs the firmware that owns the power manager, boot and fault recovery. Everything else can be off while these run.
- Lesson taken from the small-microcontroller family: small gate count, deterministic timing, simple tooling.

### 3.2 Performance cluster: NUL-P x4 and NUL-V

- NUL-P1 today is a five-stage in-order pipeline. The plan is a staged path, each step added only when measured data supports it:
  1. fix the clock regression in P1 (split execute, pre-decode the branch condition);
  2. dual-issue in-order (P2);
  3. a small out-of-order window only if simulation on real workloads shows in-order stalls dominate, and only with its energy cost measured.
- Fixed-length 32-bit instructions keep decode small. The decode, rename and wakeup logic of very wide out-of-order cores is a major share of their energy, which is why NUL does not start there.
- NUL-V: vector registers with a length chosen by hardware, so one binary runs on narrow and wide units. Idle lanes are gated.
- Cores have private L1 caches and share the cache below. The power manager can park any core and any cache way.

### 3.3 NUL-G: graphics and parallel work

- Many simple threads executed in groups that share one instruction fetch, which is where a graphics unit saves energy.
- Divergence (threads in a group taking different branches) wastes lanes. NUL-G uses hardware lane compaction and tells the compiler cost up front, rather than hiding it.
- Texture, raster and display blocks are optional tiles so a chip without a display leaves them out entirely.

### 3.4 NUL-T: tensor and neural tiles

- Each tile: an int8 multiply-accumulate array with int32 accumulation, int4 and int16 modes, a local scratchpad, and its own DMA.
- Dense matrix work runs best on a fixed array. Irregular and sparse work runs on NUL-V or NUL-P, so NUL-T is never the only path.
- Data stays in the tile scratchpad between layers; moving data costs more energy than the arithmetic, so the design counts bytes moved as a first-class budget.
- Tiles are identical and replaceable. A failed tile is removed from the pool and the job re-runs on another, like a core in the cluster demo.
- `sdot4` in NUL-ISA is the single-core form of the same operation, so the small-model path works before any tile exists.

### 3.5 Memory system

- L1 per core, instruction and data, with parity or ECC.
- Shared second level, divided into ways that the power manager can switch off one by one when the working set is small. Off ways keep no data; dirty lines are written back before power-down.
- ECC everywhere data persists: caches, tightly coupled memory, external memory. Scrubbing in the background.
- Coherence for cores only. Accelerators use explicit transfers or one-way snooping ports; full coherence for every unit costs energy on every miss.
- Address map: extends [the NUL-ISA map](ABI_AND_MEMORY_MAP.md) with regions for accelerator scratchpads, device windows and the always-on island. Details are drafted when the NoC is specified.

### 3.6 Power architecture

Three levels, all driven by the same fault and thermal inputs:

1. **Chip level:** the always-on island owns wake, sleep and the global budget (watts and degrees).
2. **Domain level:** each block above is a power domain with off, retention, low and high states. Hold times stop rapid on and off cycling.
3. **Unit level:** inside a block, clock gating and operand isolation switch off idle units. Cluster-level selection of the cheapest working core is already specified and simulated in NUL-PHM.

Rules the whole design follows:

- Work is placed by energy cost per task, not by a fixed priority order.
- A hot block gets no new work; running work finishes or migrates.
- Voltage and frequency are set per domain. A droop detector slows or gates a block before it fails ([regulator plan](NUL_RESILIENCE_POWER.md)).
- The power manager itself is small, always on, and has no software in its decision path.

### 3.7 Security

- Hardware root of trust in the always-on island: immutable boot code, key storage, measured boot.
- Memory protection units on every core and an IOMMU for DMA and accelerators.
- Speculation is limited by design: any speculative state is discarded and cache state is not left changed in ways another security domain can read. This is a stated requirement for P2 and later, and a test target, not a finished feature.
- Capability-style pointers (bounds checked in hardware) are a research option for NUL-V and NUL-P, listed in the [research plan](../research/README.md).

### 3.8 Debug, test and manufacturing

- Scan chains and built-in self-test for logic and memory; results feed the fault bus so a bad unit is mapped out at boot.
- Trace and performance counters in every block, with the same counter interface, so measured energy replaces the assumed weights in the assembler's energy report.
- Fuses or configuration flags let a partly defective die ship as a smaller part. This is the same mechanism as run-time fault removal.

## 4. What to take, what to avoid, how NUL answers it

This table is a design lesson list drawn from public architecture literature and well-known product history. It is not a comparison of speed or efficiency against any named product, and NUL has made no such measurement.

| Family or idea | Good, take it | Went wrong or costs too much | NUL's answer |
|---|---|---|---|
| Small microcontroller cores | Tiny, deterministic, easy to certify | Limited performance | NUL-mini as the control cluster |
| Wide out-of-order cores | High single-thread speed from instruction-level parallelism | Front end, rename and scheduling logic burn power; large structures leak when idle | Start in-order; add width only on measured need; gate big structures |
| Variable-length instruction sets | Compact code | Decode is hard to make small and fast | Fixed 32-bit encoding with dense operations |
| Big and little core mixes | Right-size the core to the work | Software scheduler has to guess | Hardware power manager picks by class and demand, with fault and heat inputs |
| Extension-heavy open ISAs | Freedom to add what a product needs | Fragmentation: binaries that run on one part fail on another | NUL fixes named profiles; a core claims a profile or does not |
| Static-scheduling wide machines | Simple hardware | Depend on compiler foresight that real programs rarely allow | Hardware handles dynamic delays; compiler hints only |
| Explicit-memory many-core designs | Efficient data movement | Hard to program; tooling lagged | Scratchpads only in accelerators with a compiler-visible model; caches for general code |
| Vector extensions with a fixed width | Easy to build | Code rewritten per width | Vector-length-agnostic NUL-V |
| Graphics-style parallel units | Very high throughput per watt on regular work | Divergence and memory irregularity waste lanes | Lane compaction, cost shown to the programmer |
| Systolic tensor arrays | Efficient dense matrix work | Poor on irregular and sparse work | NUL-T for dense only; NUL-V and NUL-P for the rest |
| Shared-module designs (two cores share a front end) | Saves area | Shared units become the bottleneck | Cores are independent; sharing is only at cache and fabric level |
| Very deep pipelines for clock speed | High clock numbers | Heat, flush cost, poor energy per task | Moderate depth; clock targets set by energy goals |
| Aggressive speculation | Speed | Side-channel leaks | Bounded speculation and a security test target |
| Unified memory across all units | Easy data sharing | Coherence traffic costs energy everywhere | Coherent cores, explicit accelerator paths |
| Hardware memory safety (capabilities) | Removes a class of bugs | Pointer size and ecosystem cost | Research option, not a promise |
| Always-on hardware monitors and ECC | Catches faults early | Area cost | Required; ECC and fault bus are in the base design |

## 5. Working with RISC-V

RISC-V is an open instruction set maintained by a standards body, with many cores, tools and operating systems. It is a good thing to learn from and to remain compatible with.

Three ways NUL can relate to it, to be decided in the decision log:

1. **Run RISC-V binaries on NUL cores** by implementing a standard 32-bit profile in the NUL-P and NUL-mini decoders next to NUL-ISA. Benefit: the existing software ecosystem works on day one. Cost: two decoders, and the extra instructions need their own checks.
2. **Translate in tools only**, as the repository does today: NUL-ISA programs are cross-checked in QEMU after translation to RISC-V ([how](NUL_ASSEMBLER.md)). Benefit: no hardware cost. Cost: no RISC-V binaries run on NUL.
3. **Adopt RISC-V as the base** and put NUL's contributions (power manager, fault handling, hardware loops, tile instructions) in as custom extensions. Benefit: tools and software for free. Cost: NUL-ISA's own encodings are given up and the custom opcode space is limited.

Current recommendation: keep option 2 for now, move to option 1 for NUL-mini first because it is the smallest core, and revisit option 3 once NUL-ISA has a compiler back end that shows whether its extra instructions pay for themselves. The decision is the project owner's, not made yet.

Where RISC-V ideas already shape NUL: a small fixed base, optional named extensions, vector-length-agnostic vectors, physical memory protection regions and platform-level interrupt control.

## 6. Build order

Each step ends with a test and an evidence label before the next starts.

| Step | Work | Output |
|---|---|---|
| 1 | NUL-ISA core RTL with hardware loops, checked against the simulator | Implemented, Verified |
| 2 | P1 clock fix, then P2 dual-issue | Timing report |
| 3 | Cache and memory-system model with way gating, ECC, in simulation | Model plus tests |
| 4 | Cluster with real cores and real heartbeats replacing the behavioral model | Simulation of core loss with real code |
| 5 | NUL-T tile: one array, one scratchpad, one DMA, small network end to end | Simulation against a Python reference |
| 6 | NoC and DMA | Simulation |
| 7 | NUL-V and NUL-G in simulation | Simulation |
| 8 | Whole-chip floorplan and power-domain plan | Layout study (open tools) |
| 9 | Fabrication path: choose shuttle service, build the smallest useful subset | Decision plus tape-out plan |

The chip that can be built on an open shuttle is far smaller than NXS-1. A realistic first SoC uses steps 1 to 4 plus one tensor tile.

## 7. What is not claimed

- No performance, power or efficiency number for NXS-1 exists. Targets are set per block when its model exists.
- No comparison with any commercial processor has been measured.
- Area, clock and power for GPU-class and tensor blocks are unknown until they are synthesized.
- Process choice is open. Everything here is meant to port between open process kits and to commercial ones.
