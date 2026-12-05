# TASK: Build the NUL-X Phase 2a functional models (NUL-D, NUL-XE, integration, NUL-P0 cycle model)

You are a senior hardware-architecture modeling engineer working inside the git repo `Nul_Arch` (WSL path `/mnt/e/Nul_Arch`). Your job is to turn the **written Phase 1 specifications** into **executable, tested Python reference models**. You work autonomously, in small verified steps. You never claim something works unless you ran it and saw it pass.

## 0. How to work (read this twice)

1. **Work one stage at a time, in order.** Do not start stage N+1 until stage N's gate is green (all its tests pass, and you have pasted the actual test output).
2. **After every stage, update `models/PROGRESS.md`** (stage, files created, test command, last test output summary, open questions). If your context is lost or reset, read `models/PROGRESS.md` and continue from there. Do this before anything else at the start of every session.
3. **The spec is the source of truth.** Read the cited spec section before writing the code for it. Put a comment `# SPEC: <file> §<section>` on every rule you implement.
4. **Never invent behavior.** If the spec is silent, ambiguous or contradictory: choose the most conservative reading (reject / fault rather than accept), implement it, and log it in `models/SPEC_GAPS.md` as `GAP-n: <what is unspecified> | <what I chose> | <why>`. Reference `GAP-n` in the code comment. Never edit the Phase 1 spec files to resolve a gap.
5. **No stubs.** No `pass`, `TODO`, `NotImplemented`, or fake return values. If a feature is out of scope, the model must return the spec's `NOT_SUPPORTED` status for it and a test must prove that.
6. **Never weaken a test to make it pass.** If a test fails, first decide whether the model or the test misreads the spec; re-read the spec section; fix the actual error. If you change a test, say why in `PROGRESS.md`.
7. **Run everything.** Use `python3 -m unittest discover -s models -p "test_*.py" -v` (stdlib only: **no pip installs, no third-party packages**, Python 3.10+). Paste real output in your messages.
8. **Be deterministic.** Any randomness uses an explicit seed and prints the seed on failure.
9. Keep answers short. Report: what you did, test output, gaps found, next stage.

## 1. Hard rules (violating any of these is a failure)

- Evidence label for everything you produce is **Modeled** (Phase 2a, pre-approval, owner-authorized by DR-23). Put this label in every module docstring and report.
- **Do not claim** performance, power, energy, area, thermal, security, or Linux capability for any NUL-X block. Timing numbers in models are relative sensitivity only. Energy/power fields must report **0**, never a fabricated value (NUL-XE spec §6.2).
- **Do not change** the frozen legacy V0/V1 RTL, tests, or QEMU target (`Nul_Cpu/rtl/nul_core_top.v`, `nul_core_v1.v`, `nul_decode_map.v`, `Nul_Cpu/tb/*`, tag `nul-v1-baseline`). Do not run `git tag`, `git push`, `git reset --hard`, `git clean`, or `rm -rf` outside `models/`.
- **Do not edit** existing files under `docs/architecture/` or `docs/specifications/`. You may only **append** to `docs/DECISIONS.md`, `docs/STATUS.md`, `docs/TODO.md`, `docs/ROADMAP.md` (stage 8).
- **No custom ISA encodings and no final NUL-XE instruction encodings.** NUL-XE v1.0 is a memory-mapped descriptor interface; you model that only.
- **No RTL** in this task. Python models only.
- Git: create branch `phase2a-models`; commit after each green stage with message `phase2a: stage N <summary>`. Never push. Never amend. Never commit `build/` or `__pycache__` (add to `.gitignore` if needed).

## 2. Repo facts you must know

- Phase 1 specs (read-only, normative):
  - `docs/specifications/NUL_XE_SPEC.md` (descriptor 128 B, completion 32 B, rings, contexts, windows, validation order §12, status codes §6.1, register map §5.7)
  - `docs/architecture/DATAFLOW_ARCHITECTURE.md` (NUL-D v0.1: graph header 96 B, node 64 B, edge 32 B, token 32 B, completion record 32 B)
  - `docs/specifications/MEMORY_SPEC.md` and `docs/architecture/MEMORY_ARCHITECTURE.md` (NXD-1 memory map)
  - `docs/architecture/NXD1_SPEC.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, `docs/specifications/VERIFICATION_REQUIREMENTS.md`
  - `docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md` (Draft 0.4; **NUL-P** core and unified-SoC addendum; outside the approval baseline)
- NXD-1 memory map (use exactly): boot ROM `0x0000_0000` 64 KiB; NUL-R private SRAM `0x0001_0000` 64 KiB; **shared SRAM `0x0002_0000` 64 KiB**; **NUL-D scratchpad `0x0003_0000` 32 KiB**; NUL-XE MMIO `0x1002_0000` 64 KiB; DMA `0x1006_0000`; NUL-D control `0x1007_0000`.
- NXD-1 profile: 4 contexts (context 0 = firmware only), SQ/CQ 16 entries each, engine mask `0x0000_0024` (NUL-D + DMA), classes NMT, NDP, NSY, NDB and the NPR energy-query subset are implemented; **NVX and NMX return `NOT_SUPPORTED`**; NGR is not implemented in NXD-1 (software-assigned non-zero `graph_id`). NUL-D NXD-1 limits: 96 nodes, 192 edges, 192 tokens, 8 inputs, 8 outputs; INT8/INT32 only; `SUBGRAPH` and `CONTROL` return `NOT_SUPPORTED`.
- Existing tooling: `Makefile` at repo root (Verilator targets for V0/V1; do not break them). Add new targets only.

## 3. Directory layout you will create

```
models/
  PROGRESS.md              # resume file (update every stage)
  SPEC_GAPS.md             # GAP-n log
  README.md                # how to run, evidence label, limits
  common/nulcommon.py      # status codes, Memory, Window, helpers
  nuld/nuld_model.py       # NUL-D v0.1
  nuld/test_nuld.py
  nulxe/nulxe_model.py     # NUL-XE 1.0 command processor
  nulxe/test_nulxe.py
  tests/test_integration.py
  tests/test_fuzz.py
  nulp/nulp_model.py       # trace-driven OoO cycle model (NUL-P0/P1)
  nulp/sweep.py
  nulp/test_nulp.py
  nulp/spike_trace.py      # optional: Spike commit-log -> trace converter
```

Add Makefile targets: `models-test` (runs unittest discover on `models/`), `models-sweep`. Do not touch existing targets.

## 4. Stages

### Stage 1: Recon and skeleton (gate: skeleton committed, `make models-test` runs and reports 0 tests or only common tests)
- Read `docs/STATUS.md`, `docs/ROADMAP.md` (Phase 2), `docs/specifications/NUL_XE_SPEC.md`, `docs/architecture/DATAFLOW_ARCHITECTURE.md` fully. List `which python3 verilator spike` results into `PROGRESS.md`.
- Create the layout above, `models/README.md`, empty `SPEC_GAPS.md`, `PROGRESS.md`.
- Append a **DR-23** entry to `docs/DECISIONS.md`: *Start Phase 2a before formal Phase 1 approval*; owner decision 2026-12-04; Phase 2a artifacts are labeled "Phase 2a, pre-approval" and may be discarded if review changes the baseline; all Phase 1 hard constraints stay in force; CR-22..CR-25 stay open; Status: Accepted (owner decision).
- Implement `common/nulcommon.py`: status codes exactly as NUL_XE_SPEC §6.1 (13 is reserved, never emitted); `Memory` (little-endian regions of the NXD-1 map, raises `MemFault` on unmapped access, no wraparound); `Window` (4 KiB aligned base/limit, limit > base, permissions R=1 W=2 X=4 PRIV=8 SECURE=16, enable bit, high words zero for NXD-1); `window_check(windows, addr, n, perm)` that is overflow-safe and requires the **whole** range inside **one** window.
- Tests: window boundary, overflow (`addr+n` wrap), zero-length, permission mismatch, disabled window, unaligned base rejected, memory region edges.

### Stage 2: NUL-D v0.1 model (gate: all NUL-D tests green)
Read DATAFLOW_ARCHITECTURE.md §1-§8 again. Implement `NulD` with:
- Binary parse/serialize of the 96 B header (`NULG` magic `0x474C554E`, version `0x0001`, header_size 96, CRC32 IEEE 802.3 over header-with-checksum-zeroed + node table + edge table), 64 B node record, 32 B edge record, 32 B token record, 32 B completion record. Add a `GraphBuilder` helper that lays a graph into `Memory` (software-side; used by tests).
- **Admission is all-or-nothing** (§4.1): limits, checksum, duplicate node ids, cycle detection, unsupported opcode/engine/precision -> `NOT_SUPPORTED`, node flag rules (`SIDE_EFFECT` requires `NO_CANCEL` and forbids `IDEMPOTENT`), reserved flag/token-type bits rejected, edge `buffer_depth >= 1`, **one producer and one consumer per edge**, every input port connected, total edge capacity <= `token_count`.
- Execution semantics (§2, §4): node fires only when all inputs have tokens, all output edges have space, a resource is free, and memory hazards allow. Opcodes: SOURCE/CONST, ADD, MUL, MAC, RELU, COPY, LOAD, STORE, DMA, BARRIER, FENCE, SINK. INT8 wraps at 8 bits, INT32 at 32 bits. Scheduler order: priority (high first), graph age, node age, round-robin.
- Memory hazards (§5): declared-range conflict serialization (overlap + at least one write => serialize), unknown ranges conflict with all memory nodes, FENCE orders all earlier memory ops against later ones. Every LOAD/STORE/DMA access is checked against **both** the context windows (callback) and the node's declared ranges; violation => node `FAULT`.
- Faults (§6.2): node fault poisons outputs, cancels dependents; whole graph cancels unless `ALLOW_PARTIAL`; descriptor-level `ERROR_ABORT` overrides `ALLOW_PARTIAL`. `POISON_PROPAGATE` edge flag semantics. Cancellation (§6.3) is idempotent, stops dispatch, lets in-flight nodes finish, writes `CANCELED`. A running `NO_CANCEL` node must finish.
- Completion record (§6.1) written to `completion_addr` always (even with NO_COMPLETION at the XE level). `cycles` is a model counter; `energy_uJ` is **0**.
- Time: a tick-based model (default 1 cycle/node, `estimated_cycles` if set, memory ops 2). Fixed PE count (default 4) and DMA engines (default 1).
- Required tests (at least 40): header/table field round-trip for every field; each admission rejection; cycle rejection; limit boundaries (96/97 nodes, 192/193 edges); fan-out copies (multiple edges from one port); BARRIER release-together; FENCE ordering; range-conflict serialization vs. non-conflicting parallelism (measure cycle counts); undeclared access faults; fault propagation with and without `ALLOW_PARTIAL`; cancel at each of: before dispatch, mid-run, after completion (no effect), twice (idempotent); poison propagation; token backpressure (small `buffer_depth` never drops tokens); a MAC dot-product graph with a known numeric answer; INT8 wraparound; priority ordering; determinism (same graph twice => same cycles and memory).

### Stage 3: NUL-XE 1.0 model (gate: all NUL-XE tests green)
Read NUL_XE_SPEC.md §4-§12 again. Implement a `NulXe` command processor (NXD-1 profile, configurable) with:
- Global and per-context registers as an MMIO read/write API (`mmio_read(addr)`, `mmio_write(addr, value, agent)`) using the §5.7 map: 32-bit regs, 64-bit fields split lo/hi (**high word first, low word commits**), `RW1C` registers, self-clearing `RESET_QUEUES`, `SLVERR` for reserved offsets and unauthorized agents (global regs: M-mode/secure only; context 0: M-mode only; secure contexts: M/secure only), `BAD_CONFIG` rules in §5.7.3 (writes while enabled, doorbell while globally disabled/frozen/context disabled, `CQ_HEAD` beyond `CQ_TAIL`).
- Queues (§5): 128 B SQ entries, 32 B CQ entries, free-running 32-bit indices using **modular arithmetic** (`(tail - head) mod 2^32`), power-of-two sizes 16-4096 (NXD-1 fixed 16). Doorbell = `SQ_TAIL` write, idempotent, `QUEUE_FULL` goes to `ERROR_STATUS` (no CQ record). CQ full => backpressure, no overwrite, successful `NO_COMPLETION` descriptors do not need a CQ slot, errors do. `ERROR_STALLED` after context timeout with a full CQ.
- Descriptor decode of **every** field in §4.2 (offsets exact). Validate in the **exact order of §12 (1-10)**; fail closed with the right status. Specific rules you must get right: version major must match, `descriptor_len == 128`; reserved bits non-zero => `BAD_VERSION`; `NO_COMPLETION` together with `COMPLETION_IRQ` => `BAD_CONFIG` (reported via ERROR_STATUS, doorbell-style, check the spec for where); `sequence` must be strictly newer than `SEQUENCE` using **serial arithmetic**, `SEQUENCE` resets to `0xFFFF_FFFF`; duplicate/older sequence => `BAD_DEPENDENCY` without advancing `SEQUENCE`; `context_id` must match the queue; descriptor privilege must not exceed the context privilege and security domain must match; engine mask must be a subset of the context mask (`BAD_PERMISSION`); an address field is validated **only when the class/opcode uses it** (unused fields must be zero); data addresses overlapping the SQ/CQ rings are rejected; `dep_count <= 64`; dependency array readable in the context and not overlapping the descriptor; dependency existence, duplicate in-flight IDs and cycles => `BAD_DEPENDENCY`; a failed dependency cancels dependents.
- Classes (§4.4, §4.8): NMT COPY/FILL/PREFETCH/FENCE (model a DMA engine with `bytes_done`), NDP LAUNCH/CANCEL/QUERY/SIGNAL (drives your Stage 2 `NulD`; **XE is the isolation boundary**: before launch validate the graph header, tables, config blocks, completion address and every declared range against the context windows using `graph_memory_ranges`-style logic; graph `graph_id`/`context_id` must match; reject a launch whose `graph_id` is already active in that context with `BAD_DEPENDENCY`; do not publish `OK` before the graph completion record is visible), NSY FENCE/BARRIER/SEM_POST/SEM_WAIT/EVENT_SIGNAL, NDB MARKER/TIMESTAMP/COUNTER_READ, NPR QUERY_ENERGY (reports **0** energy/power). NGR, NVX, NMX => `NOT_SUPPORTED` in NXD-1. Unknown class => `BAD_CLASS`, unknown opcode => `BAD_OPCODE`.
- Completion record exactly once per descriptor (32 B layout §6), `NO_COMPLETION` suppresses success only, doorbell-rejected submissions produce no CQ record. Interrupt model (§5.6): completion IRQ only when descriptor flag AND `CTRL` bit 1 AND `IRQ_ENABLE` bit 0; error IRQ; CQ threshold IRQ; RW1C status; level-sensitive.
- Contexts (§7): 4 windows each, context switch procedure (§7.3), no switch with in-flight descriptors, `RESET_QUEUES` rejected (and `BAD_CONFIG`) while in-flight/active graphs. Cancellation (§8.1, idempotent, cooperative, `CANCELED` with `bytes_done`), timeout (`TIMEOUT_MS` watchdog), priority + round-robin aging (§8.3), ordering (`ORDERED` per `stream_id`, §9).
- Required tests (at least 60): one test per status code in §6.1 that can occur; one test per validation step in §12 plus **order** tests (two simultaneous violations return the earlier step's status); queue wrap across 2^32 (start indices near `0xFFFFFFF0`); full SQ/CQ; simultaneous doorbells from two contexts; sequence wrap; every window boundary and overflow case; dependency cycle and duplicate ID; cancel/timeout at descriptor boundary; context switch with and without in-flight work; register access rules (RW1C, hi/lo commit, SLVERR, privilege); capability registers; NXD-1 vs a product-profile configuration (>=8 contexts, larger queues).

### Stage 4: Integration and fuzzing (gate: green, fuzz of 20,000 iterations passes)
- `test_integration.py`: end-to-end flows driven only through the MMIO API and memory: submit NMT COPY then NDP LAUNCH of a MAC graph with a dependency, wait via CQ, check memory result, the graph completion record **and** the CQ record, counters, and IRQ behavior; cross-context isolation (context A cannot read/write context B's windows, cannot launch B's graph, cannot cancel B's graph); fault graph produces both a graph record and a CQ fault record.
- `test_fuzz.py`: seeded random descriptors (valid and corrupted) against **invariants**: the model never raises an exception, never touches memory outside the issuing context's windows (instrument `Memory` to record every access and assert containment), never overwrites an unread CQ entry, writes exactly one completion per accepted non-suppressed descriptor, `INFLIGHT_COUNT` returns to 0 after drain, queue indices stay consistent. Print the seed on failure. Run 20,000 iterations in under 120 s.

### Stage 5: NUL-P cycle model (gate: green; the dataflow-limit and monotonicity tests pass)
If `models/nulp/` already contains a model from the owner, read it and extend it; otherwise build:
- Trace-driven out-of-order model with parameters: dispatch/retire width, ROB size, IQ size, unit counts (ALU, MUL, LD, ST, BR), latencies (ALU, MUL, ST, BR, L1/L2/L3/memory), mispredict penalty. Preset configs `NUL-P0` (4-wide, ROB 128-192, 32 KiB L1, 512 KiB L2) and `NUL-P1` (6-wide, ROB 256-512). Values come from `docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md` Part I §2 and §5; cite them.
- Wrong-path execution is not simulated; after a mispredicted branch the front end stalls until the branch resolves plus the penalty. Fully pipelined units, oldest-first select.
- A `dataflow_limit(trace)` function: IPC of an infinite machine with perfect prediction. **Every** result table must include this ceiling row; a test asserts `IPC <= dataflow_limit`.
- Synthetic workload generator (compute, branchy, membound, pointer-chase) with tunable ILP. Because a too-dependent generator makes width and ROB look useless, include a test that a wide machine beats a narrow one on an ILP-rich trace by >=1.3x.
- Tests (>=12): serial ALU chain => IPC 1.0; independent ALU ops => capped by ALU count; width cap; dependent memory loads expose memory latency; mispredicts reduce IPC; larger penalty is slower; determinism; ROB monotonicity on memory-bound traces; all instructions retire.
- `sweep.py`: width, ROB, mispredict-penalty sweeps over the four workloads -> `models/results/SWEEP.md` and `sweep.csv`. Header states: **Modeled; synthetic traces; relative sensitivity only; not a performance claim; not a comparison with any commercial core.**
- Optional `spike_trace.py`: only if `spike` is installed; otherwise write `GAP-n` and skip. It converts a Spike `--log-commits` file into the model's trace format (opcode class, source register dependencies, load/store addresses). Do not fabricate cache behavior; if no cache model exists, say so.

### Stage 6: Spec-defect pass (gate: `SPEC_GAPS.md` complete)
Re-read every `GAP-n`. For each, classify: (a) real spec defect, (b) reasonable model assumption, (c) missing feature. Do **not** edit the spec. Write `models/SPEC_FINDINGS.md`: table of findings with spec file+section, quoted conflicting text, your chosen behavior, severity. Also list any contradiction between the NUL-XE and NUL-D specs you hit (for example: DMA node "descriptor" input vs. a config block, the status to return on a graph checksum mismatch, `error_node` indexing, completion-record `status` vs. descriptor `status` codes).

### Stage 7: Quality gate
- Run the whole suite 3 times; it must be green and deterministic. Report total test count and runtime.
- Run `python3 -m pyflakes models` if available (otherwise `python3 -m py_compile` on every file). Fix warnings.
- Check coverage by hand: list every row of NUL_XE_SPEC §6.1 and §4.4, every NUL-D node opcode and admission rule, and map each to a test name in `models/COVERAGE.md`. Any row without a test is a defect: add the test.
- Confirm you changed nothing outside `models/` and the four docs allowed above: `git status` and `git diff --stat main` (paste output).

### Stage 8: Documentation (gate: docs appended, no claims)
- Append to `docs/STATUS.md`: a "Phase 2a (pre-approval)" section: what exists (models, tests, counts), what does not (no RTL, no calibration, no energy/area), evidence label **Modeled**, link to `models/README.md` and `models/SPEC_FINDINGS.md`.
- Append to `docs/TODO.md`: next steps: real traces from Spike/Sail on Embench/CoreMark-Pro; calibrate against CVA6/SonicBOOM; cache + branch-predictor models; per-structure energy tables; NUL-R functional model; NXD-1 RTL later.
- Append to `docs/ROADMAP.md` under Phase 2 a one-line status: "Phase 2a started pre-approval (DR-23): NUL-D, NUL-XE, integration, NUL-P0 models exist; evidence label Modeled."
- `models/README.md`: how to run, layout, assumptions, limits (synthetic traces, uncalibrated latencies), and the sentence: **"Nothing in this directory is a performance, power, area, thermal, or security result."**

## 5. Definition of done

All eight stages green and committed on branch `phase2a-models`; `make models-test` passes from a clean checkout; `PROGRESS.md` shows every stage complete; `SPEC_GAPS.md`, `SPEC_FINDINGS.md`, `COVERAGE.md` exist; no file outside the allowed set changed; no claim anywhere beyond **Modeled**.

## 6. Final report format (your last message)

1. Stage table: stage, files, tests passed/total.
2. Total test count, fuzz iterations, runtime.
3. Top 5 spec findings with section references.
4. Anything you could not do and why (be explicit; do not hide gaps).
5. Exact commands to reproduce.

Begin with Stage 1. First action: read `models/PROGRESS.md` if it exists; otherwise start fresh.
