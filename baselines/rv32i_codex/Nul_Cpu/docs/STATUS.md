# NUL CPU Repository Status

**Phase:** 1 — repository scan

**Scope:** Static inspection of the source tree and its documentation. No RTL or build files were changed. Verilator lint, compilation, and simulation have not been run in this phase, so lint findings below are source-level risks rather than captured tool output.

> This is the Phase 1 snapshot. Phase 2 progress and current baseline results are appended at the end of this document.

## Summary

The repository contains several generations of CPU RTL, but it does not yet have one selected, end-to-end CPU implementation that matches the stated lightweight ARM-like target. The main candidates are an old 64-bit single-cycle RISC-V-style datapath in `rtl/gates`, a 5-stage RV32 subset in `rtl/core/glacier_xt_core.v`, a dual-issue experiment, and an incomplete OoO experiment. `glacier_top`—the top used by the sample C++ testbench—is a thermal-mode/ALU demo, not any of those cores.

The written ISA and architecture documents describe a much broader custom GISC/Glacier product than the connected RTL supports. There is no root `Makefile`, no `make test` target, and no Verilator C++ build for the CPU. Existing tests and scripts mix Icarus Verilog, standalone Verilator for a systolic array, and software emulators.

## Repository map

The actual project content is under `Nul_Cpu/` in this checkout.

| Area | Contents and role |
|---|---|
| `glacier_arch_spec.md`, `docs/gisc_specification.md` | Aspirational microarchitecture/product spec and custom GISC ISA spec. They are not a single consistent RTL contract. |
| `README.md`, `QUICKSTART.md`, `PROJECT_OVERVIEW.md`, `LATEST_DEVELOPMENTS.md`, `rtl/SIMULATION_GUIDE.md` | Project claims, setup notes, historical implementation overview, and simulation guidance. |
| `rtl/core/` | Core candidates (`glacier_xt_core.v`, `glacier_superscalar_core.v`, `glacier_ooo_core.v`), decoders, ALUs, branch predictors, execution-unit experiments, power/DVFS controls, and numerous standalone `nul_*` modules. |
| `rtl/gates/` | Gate/datapath building blocks and the older `cpu_core.v` single-cycle design: control, immediate generator, PC, ALU/shifter, register files, rename/ROB blocks, and module testbenches. |
| `rtl/cache/` | One standalone `glacier_l1_cache.v`; it is not wired into the CPU candidates. |
| `rtl/glacier_fusion/` | Fusion SoC, ring bus, MAC, and tensor/NPU/TPU blocks. |
| `rtl/glacier_xt/`, `rtl/simple_tpu/`, `rtl/tiny_gpu/` | Separate systolic-array, TPU, and GPU RTL. The GPU has its own small core/decoder/LSU and is not the general-purpose CPU. |
| `rtl/testbench/`, `tests/`, `verification/` | Verilog benches, one C++ sample bench, a branch-predictor bench, integration benches, and systolic verification. Most are not a unified self-checking CPU suite. |
| `emulator/`, `glacier_isa_simulator.py` and other `glacier_*sim*.py` files | Software emulators/simulators; they do not currently provide instruction-by-instruction comparison against RTL commit events. |
| `run_tests.sh`, `test_*.sh`, `verify_xt.sh`, CMake files | Legacy test/build entry points. They do not create the requested Verilator CPU executable or a root `make test`. |
| `rtl/physical_design/`, `datas/`, `board/`, `layouts/`, `templates/` | Physical-design collateral/vendor tree, reference data, PCB work, and visualization assets; not the CPU execution path. |

The overview document refers to `isa_specification.md`, but no such file is present in the scanned project tree. The available ISA document is `docs/gisc_specification.md`.

## Spec-to-RTL status

| Topic | Written target/spec | RTL found | Status |
|---|---|---|---|
| ISA | User brief says ARM-like. GISC spec instead says a RISC-V-compatible hybrid ISA with 16/32/48/64-bit encodings and many vector, crypto, string, math, and system operations. | `glacier_decode.v` decodes a small RV32I-like subset. `glacier_gisc_decoder.v` classifies custom opcode groups and extracts fields, but is not connected to a complete execution path. `rtl/gates/control_unit.v` is another partial RISC-V decoder. | ISA choice and encodings are unresolved; the RTL does not implement either the breadth of GISC or an ARM-like ISA. GISC's format table and decoder's low-bit length-prefix scheme also do not line up cleanly. |
| Pipeline | Architecture overview describes a 16-stage speculative core; project overview mentions a micro-op pipeline. | `glacier_xt_core.v` is a 5-stage, single-issue RV32-style pipeline. There is a separate dual-issue core and a separate OoO core experiment. | No selected/working implementation corresponds to the documented 16-stage design. |
| Register model | GISC specifies 32 architectural integer registers plus vector, FP, mask, and VL state. | Separate 32×32 and 32×64 integer register files, a speculative physical register file, and vector-unit storage exist. | Multiple incompatible register widths/interfaces; vector/FP/CSR state is not integrated into the simple pipeline. |
| Execution | GISC lists broad integer, vector, matrix, crypto, string, FP, graphics, and system instructions. | Integer ALUs and isolated vector/AI/crypto/string blocks exist. `glacier_alu` supports add/sub/and/or/mul; the 64-bit gate ALU also has xor, shifts, and signed less-than. | Most listed instructions have no connected decode/dispatch/retirement path. No general FP unit was found in the core path. |
| Branch/hazards | Spec implies prediction, OoO scheduling, and macro-op fusion. | `glacier_xt_core.v` has a BHT/BTB predictor and EX/MEM plus MEM/WB forwarding. Other cores have separate, partial hazard/branch logic. | No shared hazard unit or verified flush/forwarding contract; see likely bugs below. |
| Memory | Specs describe multilevel caches, TLB, HBM/DDR, PIM, and broad addressing modes. | Core candidates expose flat instruction/data ports. There is one separate 64 KiB 8-way cache. An LSU exists inside OoO and a different LSU exists for the GPU. | No LSU/cache/MMU/TLB hierarchy integrated with the main CPU core; byte/halfword load-store behavior and precise memory ordering are missing. |
| CSRs/exceptions | GISC lists system instructions and VL CSR; architecture diagrams imply richer system behavior. | No general-purpose CSR file, privilege/trap controller, exception return path, or interrupt flow was found in the main core candidates. The older datapath comments that its EPC/exception PC path is not implemented. | Missing. |
| Power | Brief asks for low switching, low heat, operand isolation, and idle-unit gating. Architecture docs claim P/E modes and aggressive power-gating. | `glacier_ctrl.v` selects P/E mode from temperature/load. `glacier_alu.v` contains a `mul_enable` intent signal, but it is unused; the pipelined RV32 core hardwires ALU mode high. Some registers have write enables; the old gate register implementation gates clock with a combinational AND. | Power control is mostly disconnected/demo-level. No effective unit clock gating or proven operand isolation on the core path; no power activity/energy validation. |

## Core and subsystem inventory

### Main CPU candidates

- **`rtl/gates/cpu_core.v` + `datapath.v` + `control_unit.v`:** Behavioral 64-bit, single-cycle RISC-V-like datapath. PC, ALU, integer register file, immediate generation, basic branches and jump control are present. It has no pipeline, no integrated memory handshake/LSU, no byte-lane load formatter, and no exception/CSR path. The control unit contains explicit incomplete LUI/branch/load comments.
- **`rtl/core/glacier_xt_core.v`:** Most complete general-purpose pipeline structurally: IF/ID, ID/EX, EX/MEM, MEM/WB; 32-bit register file; partial RV32I decoder; EX forwarding; basic BEQ/BNE; branch predictor; flat data-memory request outputs. It is still a subset/prototype rather than a verified core.
- **`rtl/core/glacier_superscalar_core.v`:** Dual-fetch/dual-decode/two-ALU experiment. It handles some slot-1 RAW and resource conflicts, but memory and branch control are centered on slot 0, data forwarding/retirement are incomplete, and the testbench only waits for a PC value.
- **`rtl/core/glacier_ooo_core.v` plus `glacier_reorder_buffer.v`, `glacier_issue_queue.v`, `glacier_physical_regfile.v`:** Rename/ROB/IQ/ALU/LSU concepts are present, but the core source has apparent elaboration blockers and major incomplete wiring. The source comment says “FULLY WIRED”; the actual path is not functionally complete.
- **`rtl/core/glacier_top.v`:** Demo top used by `rtl/testbench/glacier_tb.cpp`. It chooses P/E mode and runs a tiny hardcoded ALU sequence; it does not instantiate a general-purpose CPU. `gpu_active` is not driven in the shown top, so its GPU status output is not meaningful.

### Per-module snapshot

| Block | Existing implementation | Main gap |
|---|---|---|
| Decode/ISA | Partial RV32-like `glacier_decode`; broader format/category decoder `glacier_gisc_decoder`; separate gate-level control decoder. | Inconsistent encodings/contracts; illegal instructions are not reported as traps; most base and custom opcodes are missing from the pipeline decoder. |
| ALU | `glacier_alu` 64-bit add/sub/and/or/mul; `rtl/gates/alu_64bit.v` arithmetic/logic/shifts/SLT. | Distinct operation tables; no unified width/flag/latency contract; no iterative/divide/FP path. |
| Register file | 32×32 behavioral arrays in pipelined cores; 32×64 built from gate modules; physical register file and RAT/RRAT for OoO. | Different interfaces/widths and reset semantics; OoO rename recovery/commit mapping incomplete. |
| Pipeline/hazards | 5-stage RV32-style pipeline, dual-issue experiment, OoO experiment. | Not an end-to-end tested selected core; load-use, stalls, flushes, and side effects are not consistently handled. |
| Branch | 256-entry bimodal predictor/BTB; compare/branch logic in candidate cores. | Predictor reset block does not initialize/reset its tables; branch support is mainly BEQ/BNE and other core branch paths are simplified. |
| LSU/cache | One 64 KiB L1 cache; flat dmem pins on cores; LSU fragments in OoO and GPU. | No integrated CPU LSU/cache hierarchy; cache byte enables and invalidation are unused, and flush drops dirty lines. |
| CSRs/exceptions | No complete main-core implementation found. | CSR state, privilege, traps, interrupts, precise exceptions, fences, and return instructions are absent. |

## Likely functional bugs and architectural risks

These are source-review findings, not regression-test results.

1. **Build/lint blockers likely in `glacier_ooo_core.v`:** `ISSUE_WIDTH` is declared as a `localparam` from runtime input `dvfs_mode_i`; the unpacked `flush_w` array is also used as a scalar in expressions/ports; and `pc_fetch` appears where the declared thread PCs are `pc_fetch_t0`/`pc_fetch_t1`. This core should not be selected as a baseline before it elaborates cleanly.
2. **`glacier_xt_core.v` memory protocol is not transaction-safe:** no memory-ready/ack input exists, and the five-cycle counter is a fixed delay rather than a response handshake. The `mem_stall` wire is unused. Load writeback samples `dmem_rdata` unconditionally, and store data is captured from the unforwarded ID/EX register value, so dependent stores can use stale data. Load-use forwarding can select the address from EX/MEM as if it were loaded data.
3. **The RV32 decoder silently maps unsupported encodings to benign-looking defaults.** It only handles a small arithmetic/logical subset, LW/SW and BEQ/BNE. Unsupported `funct3` values within recognized opcodes may still assert register writes while selecting the default ADD operation.
4. **The gate-level single-cycle core has incomplete ISA semantics.** LUI does not force ALU input A to zero; JALR does not visibly clear target bit 0; load sizes/sign extension and most branch conditions are absent; memory behavior is external and has no ready/valid handshake.
5. **The OoO dataflow is not architecturally sound yet:** dispatch/ROB handling is gated mostly by register-write instructions, while memory/branch paths bypass normal completion/retirement. IQ source tags are 6 bits although the configured physical register file has 512 entries; wakeup broadcasts use a truncated ROB ID. The commit path passes the current free-list head as a physical destination rather than carrying the destination mapping with the ROB entry. The fetch bundle is not held while `dispatch_slot_r` walks its slots.
6. **`glacier_superscalar_core.v` has incomplete slot-1 side effects:** slot 1 may issue a memory or branch instruction, but the downstream memory/branch path is driven from slot 0. Two write ports can also target the same architectural register in a cycle without an explicit priority/validity policy.
7. **`glacier_l1_cache.v` does not honor `cpu_be_i`;** stores overwrite a whole 32-bit word. `invalidate_i` is unused. `flush_i` clears valid and dirty bits without writing back dirty data. The cache is standalone and its memory response data is consumed in a later state without a response-data capture register.
8. **Power controls are not implemented as advertised.** `glacier_alu.v` declares but does not use `mul_enable`, contains unused multiplier state, does not stall/trap when MUL is requested in E-mode, and instead returns `64'hDEAD_BEEF`. `done_o` is always asserted. `glacier_xt_core.v` ties the ALU to P-mode. Existing gated-register RTL uses a raw combinational clock AND rather than a technology-safe integrated clock-gating cell.
9. **The demo SoC/testbench does not prove core behavior.** `glacier_top.v` has hardcoded operands/op selection, ignores the PC-based CPU candidates, and does not expose a retirement trace. Its `gpu_active` status signal is undriven.

## Verilator/lint and build baseline

- No `verilator --lint-only -Wall` command has been run yet; Phase 2 should capture actual diagnostics before fixes.
- There is no repository-root `Makefile` or project `make test` target.
- `rtl/testbench/glacier_tb.cpp` instantiates `Vglacier_top` and calls `Verilated::traceEverOn(true)`, but it does not attach a VCD trace object or contain self-checking assertions. No build file invokes Verilator for this bench.
- `tests/CMakeLists.txt` builds `factorial_test` against the C++ software emulator, not RTL. `emulator/CMakeLists.txt` also builds software emulators, not Verilator models.
- `test_cpu.sh`, `test_alu*.sh`, and `test_rf*.sh` use Icarus Verilog. `verify_xt.sh` uses Verilator only for `rtl/glacier_xt/systolic_array_4x4.v`, not the CPU. It suppresses some warnings and does not preserve the run's exit status after cleanup.
- `run_tests.sh` runs Python simulators but does not stop or return failure when an individual command fails. `test_rf.sh` appears to have an incomplete `if` pipeline and needs shell syntax repair before use.
- The current benches generally print status and call `$finish`; they do not provide a consistent nonzero failure result, commit trace, instruction-by-instruction ISS comparison, random instruction generation, or opcode/hazard coverage counters.
- Source-level warning candidates for the requested `-Wall` pass include unused signals/ports and debug-only signals, unconnected outputs, width mismatches/truncation in parameterized structures, implicit-net use in the OoO experiment, and unsupported array/scalar expressions. Exact warning classes and error ordering must come from the Phase 2 lint run.

## Power-relevant design choices observed

- The P/E mode controller is a temperature/load FSM, but it is connected to a demo ALU path rather than used coherently by the CPU candidates.
- `glacier_alu` computes multiply combinationally and has no valid/ready latency contract. Its intended `mul_enable` operand gate is unused, so it does not establish operand isolation.
- Pipeline registers and register files mostly update unconditionally each active cycle or use simple write enables. No integrated clock-gating strategy, idle execution-unit gating, cache banking/port enables, or switching-activity report is present for the main core.
- The separate `nul_*` power/DVFS/thermal modules are not evidence of power control in the CPU datapath unless instantiated and connected; most are standalone blocks.
- `glacier_l1_cache` has large arrays and combinational indexed reads. It has no demonstrated access suppression or measured energy model tied to RTL switching.
- The old gate-level `register_1bit` gates clock with `clk & we`. This can glitch when `we` changes while clock is high and is not a safe portable clock-gating implementation.
- The repository includes a Python DVFS/power model, but it is a software model and is not an RTL power measurement.

## Phase 2 starting point

Before functional work, Phase 2 should choose one CPU top and one matching ISA contract, then run Verilator lint on that top and its complete source list. The current strongest structural candidate is `glacier_xt_core.v`, but its memory handshake, decoder coverage, reset/flush behavior, and data hazards need a deliberate baseline review before it can serve as the verified core. `glacier_top.v` is not a substitute top for CPU regression.

## Phase 2 baseline update — 2026-09-30

- The selected scope is now RV32I with Zicsr deferred, using `rtl/core/glacier_xt_core.v` behind `rtl/nul_core_top.v`. The chosen test SoC is `tb/nul_soc.v` with flat little-endian RAM and a `tohost` word at `0x100`; see `DECISIONS.md` and `NUL_ISA_V0.md`.
- Added a repository-root `Makefile` with `lint`, `build`, `test`, and `clean`, plus a Verilator C++ harness that reads 32-bit hex words and writes `waves.vcd`.
- Captured the pre-cleanup lint output in `docs/lint_baseline.txt`. Verilator 5.032 reported 22 warnings, including width expansion, an unused stall net/ALU state, incomplete cases, empty pin connection, debug reset-domain usage, and timescale mismatch.
- Removed those warnings in the selected dependency closure by making a 32-bit core ALU, completing decoder defaults, removing unused debug plumbing, using correctly sized RAM indices, and dropping the testbench-only timescale conflict. Current `make lint` exits 0 with no warnings.
- `make build` succeeds with `--cc --exe --build --trace -Wall`. `make test` passes the initial arithmetic/tohost smoke image: 11 simulated cycles, `tohost=0x0000001e`.
- At the initial baseline snapshot, the public ready/valid ports existed but the core still used a fixed-cycle stall. The directed handshake correction and updated results are recorded below. The RV32I decoder remains partial.
- The harness accepts either successful `tohost` completion or EBREAK once the core halt path is implemented. No EBREAK regression has run yet.

### Ready/valid handshake — completed

- `glacier_xt_core.v` now exposes instruction request/ready and consumes data ready. The fixed five-cycle counter is removed; the pipeline stalls on an unaccepted fetch or data request.
- The MEM stage holds request fields stable while waiting. It records a completed data transfer if fetch is still stalled, preventing a repeated store/load side effect.
- The test SoC can delay fetch and data responses independently. `make test` passes the smoke program and a directed backpressure program with 2-cycle instruction and 3-cycle data delays; that delayed program completed in 40 cycles and wrote `0x55` to `tohost`.

### Load-use hazard — completed

- The decoder now reports whether the current instruction consumes `rs1` and/or `rs2`. When ID/EX contains a load and IF/ID consumes its nonzero destination, the core holds PC/IF/ID and inserts one ID/EX bubble while the load advances.
- MEM/WB forwarding supplies the loaded value to the dependent EX operation. `load_use_stall_count_o` makes the directed test assert exactly one interlock.
- `make test` passes the new load/store/add program: one load-use stall, `tohost=0x52` (82), 18 cycles.

### Store-data forwarding — completed

- EX/MEM now captures store `rs2` from the forwarded operand path, so an immediately preceding ALU result is visible to the store.
- The directed `store_forward.hex` program writes the just-produced `0x5a` value to `tohost`; the expected value and nonzero failure exit are checked by `make test`.

### RV32I decoder and datapath — completed

- Added R/I ALU operations, all six branch conditions, JAL/JALR links and redirects, LUI/AUIPC, LB/LH/LW/LBU/LHU, SB/SH/SW byte lanes, FENCE-as-no-op, EBREAK stop, and an illegal-instruction indication. Illegal encodings have no register or memory side effects; ECALL remains unimplemented.
- The self-checking `rv32i_decoder.S`/`.hex` program exercises the instruction groups and reports a stage marker through `tohost` on failure. `illegal_suppression.hex` checks malformed shift and store encodings.
- A test exposed an immediate-selection bug for LUI/AUIPC; both now select the decoded upper immediate. EBREAK becomes sticky only after the older memory transaction drains.
- Latest `make lint` passed cleanly. `make test` passed smoke (11 cycles), delayed ready/valid (37), load-use (18; one stall), store-forward (5), illegal suppression (7; two illegal flags), and the RV32I program (187 cycles; `tohost=0x55`).

### Branch prediction and recovery — completed

- BHT resets to weakly-not-taken, BTB targets reset to zero, and all BTB tags reset invalid. A miss returns a zero target; updates occur once when the resolved branch can advance.
- A misprediction waits until any outstanding fetch response is accepted, then flushes younger instructions and redirects the PC. Stalled EX operands refresh from register state/WB bypass so an instruction cannot lose its source value while held.
- `branch_recovery.S` exercises taken then not-taken outcomes at the same branch PC. With 2-cycle instruction and 1-cycle data waits, it passes in 103 cycles and writes `0x55` to `tohost`.
- Illegal-instruction reporting is delayed to the valid ID/EX instruction and suppressed during a mispredict flush. `wrongpath_illegal.hex` puts reserved words behind a taken branch; they are flushed, do not assert the architectural illegal indication, and do not disturb the target path.

### x0 hardwiring — completed

- Register-file reads select constant zero for x0, and the WB write port discards rd=0. `x0_hardwired.S` attempts ADDI, LUI, load, JAL, and JALR writes to x0, then verifies zero reads; it passes in 31 cycles with `tohost=0x55`.

### WB commit trace — completed

- The core exposes valid-qualified WB fields for `pc`, `instr`, destination/value, and completed memory address/data/write/byte-enable. The C++ harness writes `commit_trace.csv` by default or a selected `--trace-out` file.
- The smoke trace contains nine committed instructions and ends with the `sw` to `0x100`, `mem_be=15`, `mem_data=0x1e`. The no-tohost illegal-suppression test confirms that EBREAK itself appears in the WB trace before `halted_o` stops simulation.
- `make lint` is warning-free. The full `make test` suite passes with trace output enabled.

### RV32I ISS and commit comparison — completed

- Added `tb/rv32i_iss.py`, a compact reference interpreter for the supported RV32I subset and a CSV comparator for the RTL WB trace.
- `make test` compares every directed test against the ISS and stops at the first mismatch, printing both records. All eight directed images match: smoke (9 commits), handshake (7), load-use (15), store-forward (3), illegal suppression (6), RV32I decoder (159), branch recovery (15), and x0 hardwiring (20).
- The model initializes registers to zero to keep the test environment deterministic, models the test-only `tohost` store, and emits the same bus-aligned store data and byte enables as the RTL trace. Cycle numbers are intentionally excluded from architectural equality.
- The `compare` Make target can compare any `PROGRAM` image. The current ISS intentionally models only the RV32I baseline and treats unsupported encodings as side-effect-free; the Make target is therefore for images within that contract.

### Test RAM capacity — completed

- Expanded the flat test SoC and ISS memory from 4 KiB to 8 KiB. The upstream `rv32ui-ld_st` image placed its final code and data just above the old boundary and otherwise ran into zero/NOP-filled out-of-range instruction reads.
- `large_memory.hex` stores and reloads `0x55` at byte address `0x1100`; RTL and ISS both pass. This gives the directed suite coverage above the original limit.

### Upstream RV32UI suite — 40/42 passed

- Ran all 42 tests from the upstream `riscv-tests` RV32UI list through the SoC harness using a bare-metal adapter for startup and `tohost` completion. No upstream instruction checks were modified.
- 40 tests pass. `fence_i` is outside the RV32I contract and asserts illegal; `ma_data` requires misaligned halfword/word access, which this v0 core does not implement. The complete per-test table and exact setup are in `docs/riscv_tests_rv32ui.md`.
- Fixing wrong-path illegal reporting and expanding test RAM to 8 KiB removed false suite failures: the memory instruction tests and `ld_st` now pass.
