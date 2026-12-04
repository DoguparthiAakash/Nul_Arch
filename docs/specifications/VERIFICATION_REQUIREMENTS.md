# NUL-X verification requirements

Revision 1.0, 2026-12-02.

Status: **normative Phase 1 verification plan**. No NUL-X verification has been
performed. This document defines the evidence required before a NUL-X claim may
move from Specified to Modeled, Implemented, Verified, Synthesized, Fabricated,
or Measured.

## 1. Purpose and scope

This document defines:

- verification levels and methods,
- requirement identifiers and traceability,
- block, subsystem, SoC, FPGA, and silicon gates,
- regression and coverage requirements,
- benchmark and model-input requirements,
- legacy V0/V1 preservation requirements,
- the evidence needed for each claim label.

It does not define the RTL testbench hierarchy, the final CI vendor, or the
silicon lab equipment. Those are Phase 2-7 implementation choices.

## 2. Claim and evidence rules

Every verification claim must cite:

1. the requirement identifier,
2. the verification method,
3. the test, assertion, or formal property,
4. the configuration and seed,
5. the pass/fail result and artifact location,
6. the evidence label.

| Label | Minimum evidence |
| --- | --- |
| Specified | Normative text and review record |
| Modeled | Reproducible model and input set |
| Implemented | RTL, lint, and unit tests |
| Verified | Regression, formal, or equivalence results |
| Synthesized | Netlist, area, and timing reports |
| Fabricated | Manufactured die and test access |
| Measured | Calibrated silicon measurement |

A lower label must never be reported as a higher one. A simulation cycle count
is not timing. An estimated power is not a measurement. A GDSII is not a
product.

## 3. Verification levels

| Level | Scope | Entry | Exit |
| --- | --- | --- | --- |
| L0 | Specification review | Document complete | Cross-references and consistency review pass |
| L1 | Unit | Block RTL compiles | Directed unit tests and assertions pass |
| L2 | Block | Unit tests pass | Block regression, coverage, and formal properties pass |
| L3 | Subsystem | Blocks integrate | Interface, ordering, error, and power tests pass |
| L4 | SoC | Subsystems integrate | Boot, demo, fault, and stress tests pass |
| L5 | FPGA | SoC synthesizes for FPGA | Workloads run and measurements are recorded |
| L6 | Silicon | Fabricated samples | Bring-up, validation, and measurement complete |

Phase 1 delivers L0 only. Phase 2 delivers Modeled evidence. Phase 3-5 deliver
L1-L4. Phase 6 delivers L5. Phase 7-9 deliver L6.

## 4. Verification methods

### 4.1 Static checks

- SystemVerilog lint with all warnings enabled.
- Elaboration and parameter-boundary checks.
- Clock-domain crossing (CDC) and reset-domain crossing (RDC) checks.
- Lint for unused, undriven, and multiply-driven signals.
- Synthesis sanity check for latches and combinational loops.

### 4.2 Directed simulation

Directed tests must cover:

- reset and boot,
- every instruction or command class,
- every status and fault code,
- boundary values,
- illegal and reserved encodings,
- backpressure and error injection.

### 4.3 Constrained-random simulation

Randomized tests must use a recorded seed and a reference model. A failure must
be reproducible from the seed and configuration. Randomization must include:

- descriptor fields and queue indices,
- graph topology and token counts,
- memory addresses and aliasing,
- arbitration and backpressure,
- interrupt timing,
- power-state requests.

### 4.4 ISS and reference-model co-simulation

- NUL-R: compare architectural state against a RISC-V reference model or QEMU.
- NUL-XE: compare descriptor validation, queue state, and completion records
  against a software reference model.
- NUL-D: compare graph results and token state against a reference interpreter.
- Mismatches must report the first divergent cycle and the architectural state.

### 4.5 Formal verification

Formal properties are required for:

- queue ownership and no overwrite,
- no out-of-window access,
- no response loss,
- no combinational valid/ready loop,
- no clock or power removal before quiesce,
- no user write to M-mode CSRs,
- no DMA outside its window,
- no context reads another context's queue,
- no token double-consume,
- no output overwrite,
- acyclic admission.

Formal properties must be bounded or proven with a documented bound. A bounded
proof is not a full proof.

### 4.6 Equivalence and trace comparison

- RTL versus gate-level simulation for the same test set.
- RTL versus ISS for the same program.
- Model versus RTL for the same descriptor or graph.
- A mismatch is a failure, not a tolerance, unless the specification defines a
  numerical tolerance.

### 4.7 Performance and energy modeling

- Cycle-level model for CPU, NUL-XE, NUL-D, fabric, and memory.
- Memory-traffic model with measured or specified bandwidth.
- Energy model with activity, voltage, frequency, and technology inputs.
- Model inputs and outputs must be archived with the result.

### 4.8 FPGA and silicon measurement

- FPGA measurements are labeled FPGA-measured.
- Silicon measurements are labeled silicon-measured.
- Both must report board, clock, voltage, temperature, workload, and toolchain.
- A simulation result must not be presented as a measurement.

## 5. Requirement identifiers and traceability

Requirement identifiers use `VR-<area>-<number>`:

| Prefix | Area |
| --- | --- |
| `VR-R` | NUL-R |
| `VR-XE` | NUL-XE |
| `VR-D` | NUL-D |
| `VR-M` | Memory |
| `VR-N` | NUL-Fabric |
| `VR-P` | Power/EPM |
| `VR-S` | Security |
| `VR-SYS` | NXD-1 system |
| `VR-PERF` | Performance/energy |
| `VR-LEG` | Legacy V0/V1 |

Every normative requirement in the architecture and specification set must map
to at least one verification requirement. The traceability matrix is a Phase 2
deliverable; Phase 1 defines the identifier scheme and the required areas.

A waiver must record the requirement, reason, risk, owner, expiry, and
compensating check. A waiver does not change the requirement.

## 6. Legacy V0/V1 preservation

NUL-X work must not break the frozen baseline.

Required checks:

| Check | Command | Pass condition |
| --- | --- | --- |
| V0 lint | `make lint` | Clean with `-Wall` |
| V0 test | `make test` | Directed smoke and illegal-opcode tests pass |
| V1 lint | `make lint-v1` | Clean with `-Wall` |
| V1 test | `make test-v1` | Directed V1 and V0-on-V1 tests pass |
| V0/V1 compare | `make compare` | Both images match the ISS and cycle counts are recorded |
| QEMU V0 | `make qemu-test` | V0 smoke and illegal-opcode tests pass |
| Baseline identity | `git describe --tags` | `nul-v1-baseline` ancestor of the change |

A NUL-X change that alters V0/V1 encodings, test expectations, or cycle counts
must be rejected or explicitly approved as a baseline revision.

## 7. NUL-R verification

### 7.1 Profile compliance

- RV64I, M, A, F, D, C, Zicsr, Zifencei, Zicntr, Zihpm.
- M/S/U privilege and the required CSRs.
- Sv39 translation and page permissions.
- PMP with 16 entries and 4 KiB granularity.
- CLINT and PLIC 1.0.0.
- RVWMO 2.0.
- LP64D ABI.

### 7.2 Required tests

- Ratified RISC-V architectural tests for the configured extensions.
- Directed tests for every required CSR and trap cause.
- PMP allow/deny tests for each entry, lock, and granularity.
- Sv39 page-table walk, superpage, permission, and fault tests.
- `mret`/`sret` privilege transitions and delegation tests.
- CLINT timer and software interrupt tests.
- PLIC priority, threshold, claim/complete, and re-pend tests.
- LR/SC and AMO tests, including lost-reservation cases.
- RVWMO litmus tests for message passing, load buffering, and store buffering.
- `fence.i` and code-modification tests.
- Boot, S-mode handoff, and SBI timer/console tests.
- Debug authentication, halt/resume, breakpoint, and memory-access tests.
- CVA6 upstream regression for the pinned configuration.
- Negative tests for unsupported CSRs and instructions.

### 7.3 CVA6 integration audit

Before NUL-R is called compliant, record:

- exact CVA6 release tag and configuration,
- license and distribution obligations,
- debug specification compliance and known gaps,
- PMP entry count and granularity,
- cache geometry and write policy,
- interrupt and trace interfaces,
- area and timing on the target flow.

## 8. NUL-XE verification

### 8.1 Descriptor and register tests

- Encode/decode every field at minimum, maximum, and reserved values.
- Verify every class and opcode, including unsupported ones.
- Verify every status code and fault-code path.
- Verify register reset values, access permissions, and reserved offsets.
- Verify 64-bit LO/HI write ordering and commit.
- Verify context register writes are rejected while enabled.

### 8.2 Queue tests

- Wrap-around at 16, 32, 64, and maximum entries.
- Full, empty, and one-slot-remaining conditions.
- Doorbell idempotence and out-of-range tail rejection.
- Producer/consumer ownership under concurrent access.
- CQ full backpressure and `ERROR_STALLED` timeout.
- CQ head return and slot reuse.
- Interrupt coalescing, threshold, and W1C behavior.
- Queue memory alignment and window validation.

### 8.3 Validation and isolation tests

- Every address window: read, write, execute, privileged, secure.
- Upper-address-bit and base+length overflow.
- Descriptor outside the SQ window.
- Data address overlapping the SQ/CQ ring.
- Engine mask not a subset of the context mask.
- Descriptor privilege above the context privilege.
- Cross-context dependency and duplicate in-flight ID.
- Dependency cycle rejection.
- Non-zero reserved field.
- Context disabled or queue unconfigured.

### 8.4 Ordering, cancellation, and context switch

- Release fence before doorbell; acquire fence after completion.
- `FENCE_BEFORE` and `FENCE_AFTER` litmus tests.
- `ORDERED` stream order and cross-stream concurrency.
- Cancellation before dispatch, during execution, and after completion.
- Partial-write cancellation with `bytes_done`.
- Timeout and engine-reset path.
- Preemption only at a safe point and only re-queue if memory is unmodified.
- Context switch with empty, partially drained, and in-flight queues.
- Cancel-and-drain teardown.

### 8.5 Formal and randomized checks

Formal:

- queue ownership, no overwrite, no out-of-window access,
- no completion record written twice,
- no descriptor dispatched before validation,
- no CQ tail advance before the record is visible.

Randomized:

- descriptor fuzzing against the reference model,
- queue index fuzzing with concurrent producer/consumer,
- fault injection at every validation step.

## 9. NUL-D verification

### 9.1 Graph admission

- Header magic, version, size, flags, and checksum.
- Node/edge/token table bounds and alignment.
- Cycle detection and rejection.
- Graph limits: 96/192/192 for NXD-1; product limits separately.
- Unsupported opcode, engine class, precision, or layout.
- Address range validation and overflow.
- Config block version, range table, and range overlap.
- Duplicate node IDs and edge endpoints.

### 9.2 Token and scheduling

- Token produce, consume, poison, cancel, and reuse.
- Fan-out copy semantics and independent consumption.
- Buffer depth and token pool exhaustion.
- Ready-queue priority, graph age, node age, and aging.
- No starvation under sustained load.
- Engine exhaustion and output-space backpressure.
- Memory-range conflict serialization and pre-dispatch check.
- Safe points for cancellation and preemption.

### 9.3 Completion and faults

- Graph completion record fields and visibility.
- NUL-XE descriptor completion record and graph record consistency.
- Fault propagation, poison tokens, and dependent cancellation.
- Partial completion only when explicitly enabled.
- Cancellation idempotence.
- Resource-exhaustion behavior.
- Error record isolation between contexts.

### 9.4 Reference-model and formal checks

- Randomized graph equivalence against a reference interpreter.
- Formal: no token double-consume, no output overwrite, acyclic admission,
  bounded resource use.
- Trace comparison for every NXD-1 node type.

## 10. Memory subsystem verification

- Address decode for every region and boundary.
- Unmapped access returns `DECERR`.
- PMP and page-permission negative tests.
- Descriptor window, overflow, alignment, and upper-bit tests.
- NUL-R private SRAM is inaccessible to NUL-E0, DMA, and NUL-D.
- NUL-D scratchpad is inaccessible to NUL-R and NUL-E0.
- NUL-E0 code window is excluded from NUL-XE and DMA windows.
- DMA source/destination isolation and cancellation.
- Cacheability and ordering litmus tests.
- `fence.i` and cache-maintenance tests.
- ECC injection, correction, and uncorrectable-error reporting.
- Boot ROM read-only and CRC failure tests.
- Bank-conflict and bandwidth tests at the specified traffic.
- Product coherence and IOMMU tests are Phase 3+ and must not be claimed for
  NXD-1.

## 11. NUL-Fabric verification

- Valid/ready stability and payload stability.
- Exactly one response per request.
- Same-ID ordering and different-ID concurrency.
- Burst length, 4 KiB boundary, and write-strobe tests.
- Arbitration fairness, QoS, and starvation.
- Response-space reservation and backpressure.
- Credit initialization, return, and underflow prevention (product).
- CDC and RDC checks for every asynchronous crossing.
- Reset with outstanding transactions.
- Decode error, slave error, and error-response exactly-once.
- Security metadata propagation and enforcement.
- Performance-counter accuracy, clear, and overflow.
- Deadlock-freedom proof for the product topology or exhaustive small-system
  test.
- Randomized traffic against a reference model.

## 12. Power and EPM verification

- Register reset values and access permissions.
- Unsupported-feature write behavior.
- Every mode transition and reject reason.
- Quiesce with outstanding traffic and timeout.
- No clock removal before `quiesce_ack`.
- No power removal before isolation and quiesce.
- Clock-gate glitch and enable/disable tests.
- Reset-while-busy rejection.
- Watchdog expiry, clear, and bite.
- Lock behavior until reset.
- Counter clear and overflow.
- DVFS sequencing: voltage before frequency up, frequency before voltage down.
- Thermal threshold monotonicity, trip priority, and hysteresis.
- Retention save/restore (product).
- Formal: no mode change that violates a safety interlock.

## 13. Security verification

- U-to-S and S-to-M privilege escalation attempts.
- PMP and page-table negative tests.
- NUL-XE window and permission negative tests.
- DMA out-of-window and cross-context tests.
- Debug locked/unlocked access tests.
- Debug cannot program NUL-XE global control or bypass context isolation.
- Fault record isolation and no cross-context data leak.
- Boot image corruption and CRC failure.
- Production signature, anti-rollback, and recovery tests (Phase 3+).
- IOMMU fault, invalidation, and page-table tests (product).
- Formal: no user write to M-mode CSRs, no DMA outside its window, no context
  reads another context's queue.
- Threat-model review and penetration test before a production claim.
- Side-channel plan: cache, branch, power, and shared-buffer channels. NXD-1
  does not claim side-channel resistance.

## 14. NXD-1 system verification

### 14.1 Boot and platform

- Power-on reset and reset values.
- Boot ROM execution and CRC check.
- PMP, CLINT, PLIC, UART, EPM, and NUL-XE initialization.
- Payload copy to NUL-R private SRAM and S-mode handoff.
- NUL-E0 release, boot address, PMP, and window lock.
- UART console output.
- Timer tick and software interrupt.

### 14.2 Functional demo

- NUL-R submits an NMT COPY and observes completion.
- NUL-R submits an NDP LAUNCH and NUL-D executes a directed graph.
- DMA moves data between shared SRAM and NUL-D scratchpad.
- NUL-E0 executes a worker kernel and signals completion.
- Interrupt-driven completion and error handling.
- Context 0 firmware use and context 1 user use.
- Context switch and teardown.

### 14.3 Fault and stress

- Invalid descriptor for every status code.
- Queue full and CQ stall.
- DMA window violation and cancellation.
- NUL-D node fault and graph cancellation.
- Fabric decode error and slave error.
- Watchdog reset.
- Clock-gating entry and exit under load.
- Randomized descriptor and graph stress.
- Long-running soak test with periodic interrupts.

### 14.4 FPGA

- Synthesize and program the FPGA.
- Run the same directed and randomized tests.
- Record throughput, board power, clock, and temperature.
- Label results FPGA-measured, not silicon-measured.

## 15. Performance and energy validation

### 15.1 Benchmark categories

- scalar control and OS boot,
- integer and floating-point CPU workloads,
- memory-bound streaming,
- vector/matrix workloads (when engines exist),
- dataflow-friendly graph workloads,
- mixed CPU + accelerator workloads,
- idle and wake latency,
- thermal sustained load.

### 15.2 Baseline

Every comparison must define:

- baseline implementation and version,
- compiler and optimization level,
- input data and tolerances,
- memory size and bandwidth,
- clock, voltage, and process,
- measurement boundary and warm-up,
- repetition count and statistical method.

### 15.3 Metrics

- execution time,
- energy per operation and per task,
- average and peak power,
- idle power,
- sustained throughput,
- memory traffic,
- engine utilization,
- temperature and thermal stability,
- transition latency,
- area.

### 15.4 Model input contract

Phase 2 models must declare:

- CPU pipeline width, depth, and cache geometry,
- NUL-D PE count, buffer size, and token capacity,
- NUL-XE queue depth, descriptor fetch cost, and validation latency,
- fabric topology, width, latency, and arbitration,
- memory latency, bandwidth, and banking,
- clock frequency and voltage,
- technology and SRAM macro energy per access,
- activity factors and idle power,
- workload traces and input sizes.

A model result without these inputs is not reproducible and cannot support a
claim.

### 15.5 Reporting

A result table must state:

- evidence label,
- platform and configuration,
- workload and input size,
- clock, voltage, and temperature,
- toolchain and version,
- measurement boundary,
- raw and derived values,
- limitations and known errors.

## 16. Regression and CI

Required regression tiers:

| Tier | Trigger | Scope |
| --- | --- | --- |
| Smoke | Every change | Lint, V0/V1 tests, NUL-XE unit smoke |
| Block | Every merge | Block unit and assertions |
| Subsystem | Nightly | NUL-R + XE + D + memory + fabric |
| SoC | Weekly | NXD-1 boot and demo |
| Randomized | Nightly | Seeds and reference-model comparison |
| Formal | Every merge for critical blocks | Queue, window, quiesce, privilege |
| Synthesis | Weekly | Area and timing trend |

CI must archive:

- logs,
- failing seed and waveform,
- coverage report,
- test list and result,
- tool versions,
- commit hash.

A regression is not green if a test is skipped without a waiver.

## 17. Coverage and signoff

### 17.1 Coverage types

- Functional coverage: descriptor classes, status codes, queue states, graph
  topologies, power modes, interrupt combinations.
- Code coverage: line, branch, toggle, and FSM state.
- Assertion coverage: every assertion fired at least once in a passing run.
- Cross coverage: context x class, QoS x traffic, power mode x wake source.
- Formal coverage: proven properties and unreachable states.

### 17.2 Signoff checklist

- All required tests pass.
- No open severity-1 or severity-2 bug.
- Coverage targets met or waived.
- Formal properties pass at the documented bound.
- Lint and CDC/RDC clean.
- Synthesis timing and area reported.
- Gate-level simulation passes.
- Security review complete.
- Evidence labels and limitations documented.

## 18. Deliverables and gates

| Phase | Verification deliverable | Gate |
| --- | --- | --- |
| 2 | Functional model, reference models, trace comparison | Model matches directed semantics |
| 3 | NUL-R and NUL-XE unit/block tests | Lint, unit, formal pass |
| 4 | NUL-D and engine tests | Graph equivalence and fault tests pass |
| 5 | Memory, fabric, EPM, security tests | Subsystem and SoC tests pass |
| 6 | FPGA regression and measurement | Workloads run, measurements recorded |
| 7 | Synthesis, gate-level, post-layout | Timing, DRC/LVS, gate-level pass |
| 8-9 | Silicon validation | Measured results meet requirements |

## 19. Open issues

- The exact RISC-V architectural test suite and version are not selected.
- The reference model for NUL-XE and NUL-D is not implemented.
- Formal tooling is not installed or selected.
- Coverage targets are not quantified.
- The benchmark suite and baseline workloads are not selected.
- The FPGA board and lab equipment are not selected.
- CVA6 debug compliance and license obligations remain open.
- NXD-1 area feasibility remains unknown.
- No NUL-X verification has been performed; this document is a plan, not a
  result.
