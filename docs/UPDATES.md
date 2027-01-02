# NUL-X project updates (running log)

One repo, one branch (`main`), newest entry on top. Every
work session appends an entry here and commits to this branch; no new repos
and no new branches per task. Older side branches (`phase2a-models`,
`claude/spec-annex-review`, `claude/spec-revision`) are historical and can be
merged or deleted by the owner.

Evidence labels: Specified, Modeled, Implemented, Verified, Synthesized,
Fabricated, Measured. Nothing here is Fabricated or Measured.

## 2026-12-22 (NULCC compiler, Zdiv, Zbi, NUL-N1)

- **NUL-N1** (`rtl/nulcore.v`): NUL-ISA core in RTL, single-cycle, with hardware loops. Verified by co-simulation against the reference simulator (`tools/cosim_nulcore.py`): example programs, random programs, and deliberately broken variants of the RTL. Not synthesized yet (generic synthesis timed out). Not fabricated.
- **Zdiv** (`udiv sdiv urem srem`) and **Zbi** (six compare-with-immediate branches, format BI): Specified (`docs/reference/ext_zdiv_zbi.md`), in Python and JavaScript simulators and in the RTL. 69 instructions now. Both are unratified.
- **NULCC** (`site/public/assets/nulcc.js`, page `/compiler`): C-subset compiler with register allocation, hardware loops, strength reduction, indexed addressing, Zbi branches and loop inversion. Checked against the host C compiler on 12 examples and random programs, and the machine code is run on the NUL-N1 RTL (`tools/test_nulcc.py`). The page shows tokens, syntax tree, intermediate code, assembly, machine-code fields and run statistics. Clock speed is an assumed input, not a measurement.
- Instruction counts, O0 to O1 (modeled by simulation): sum_loop 512 to 212, bubble_sort 1530 to 885, matmul 1907 to 1287.
- **NUL-Q** (`docs/architecture/NUL_Q.md`, page `/quantum`): honest scope. A classical chip cannot match a quantum computer; NUL-Q covers simulation, error-correction decoding and QPU control. Browser statevector simulator Verified against Bell, GHZ, Grover (0.945), QFT and rotations (`node site/test_qsim.js`). Proposed Zcx complex instructions are Specified only.
- **Architecture survey** (`docs/architecture/ARCH_SURVEY.md`): what NUL takes and avoids from CPU, GPU, accelerator and other families. General knowledge, no benchmarks.
- **`/os`**: boots x86 ISOs in the browser with v86 (BSD-2) and SeaBIOS (LGPL), vendored in `site/public/assets/v86/`. It is an emulated x86 PC, not a NUL chip; no OS is ported to NUL-ISA. Also a NUL simulator speed test. The simulator's run mode now skips undo and display bookkeeping and caches decoding: fib(24), 2.55 million instructions, 36 s to 0.43 s in a headless browser. Results unchanged (`site/test_nulcore.py`, `tools/test_nulcc.py`).
- **NUL-PRIV level 1 (Zpriv)**: kernel and user mode, control registers, `csrr csrw syscall eret`, timer interrupt, `lal` pseudo-instruction (`docs/architecture/NUL_PRIV.md`). In the Python simulator, browser simulator and NUL-N1 RTL; co-simulation matches on `priv_timer`, `priv_illegal` and the kernel; deliberate faults in the privileged RTL are caught (3 of 4 confirmed so far; the fourth run was interrupted and is being re-run). 73 instructions now. No memory protection yet.
- **Tiny kernel** (`isa/programs_ext/kernel_rr.nul`, checked by `tools/test_kernel.py`): three user tasks, round-robin on the timer, syscalls for yield, print and exit. Results are correct and the per-task instruction counts it reports equal an exact trace. Finding: with a 150-instruction slice, the kernel itself uses about 60% of all instructions, because every switch saves and restores 32 registers (about 110 instructions). A longer slice or a multi-register save instruction would cut that; the second is a candidate extension. Demo on `/os`.
- **NUL-PRIV level 2: paging for user mode** (`NUL_PRIV.md`): control registers `ptbase`, `tval`; two-level 4 KiB page tables; page faults (causes 3, 4, 5) that are not retired and restart after the handler. Implemented in the Python and browser simulators, which agree on `priv_paging` (demand mapping, refused writes to code, refused reads and jumps to unmapped memory). **Not in the RTL**: it needs a multi-cycle walker, and the single-cycle NUL-N1 core has no extra memory port for it. The tiny kernel runs on the NUL-N1 RTL with the same result as the simulators (17,521 instructions).
- Direction recorded in `DECISIONS.md`: NUL-N1 and NUL-ISA are primary, NUL-mini is frozen.

## 2026-12-20 (NULASM assembler, hardware loops)
- New assembler `isa/nulasm.py`: constants, macros, `.data` sections, expressions, register aliases, shortcuts (li, la, push, pop, call, min, max, shifts
  and ALU ops with immediates, and others), friendly errors with line, source and suggestion, `--list --map --hex --bin --run --disasm`, peephole optimizer (`-O`)
  with a per-change report, and a relative-energy report with ASSUMED weights (not measurements).
- NUL-ISA v0.1 gained `loop0` and `loop1` (zero-overhead hardware loops) in the encoder, simulator and QEMU translator. No RTL yet.
- Results (simulator, exact instruction counts): dot product 190 to 128 instructions (energy 470 to 361 in assumed units), matrix multiply 788 to 733, Fibonacci
  125 to 86 with `-O`, call-heavy program 119 to 110. All programs match the Python model and QEMU, including the optimized versions.
- Tests: `isa/test_nulasm.py` (optimizer keeps results, errors, macros, data, loop rules, disassembler round trip). Mutants caught: loop count off by one;
  wrong loop-back order in the translator (needed a new shared-end test program, `loops_nested.nul`; the QEMU hang now fails in 30 s).
- New programs: `dot_hw`, `matmul_hw`, `bytesum` (data section and macro), `loops_nested`.
- Correction found while testing: comparing final registers between plain and optimized programs failed on the loop counter, which a hardware loop leaves at
  its start value instead of zero. The optimizer only converts loops whose counter is dead; the test now ignores those registers.

## 2026-12-20 (thermal and hysteresis, GF180 result, research and deep-dive docs)
- NUL-PHM: added `hot` input (no new jobs to a hot core; a running job may finish; a hot leader stays on but gets no job) and `SLEEP_HOLD`
  hysteresis. Tests: `tb_nul_phm_hyst` (second core power-ups 4 without hold, 1 with an 8 cycle hold), cluster scenarios "core0 hot" and
  "leader hot" (6 of 6 correct, 114 cycles). Three mutants caught (picking hot cores, no hold, dispatching to a hot core). Cost: powered
  core-cycles in the normal cluster run rose from 328 to 336 with the hold. No temperature sensor exists; label Implemented (simulation).
- GF180MCU portability run (CI, same chip RTL, XLEN 8): DRC 0, LVS 0, antenna 0 at 60, 40 and 25 ns; setup slack +10.7 ns at 25 ns in the
  worst corner; 9,698 µm² of cells (SKY130: about 3,300); power estimate 3.8 mW at 25 ns, 5 V cells (vectorless, not comparable to SKY130 at 1.8 V).
  Shorter periods (18 ns, 14 ns) queued. Label: Synthesized.
- Research: `docs/research/` (programme log and carbon-silicon literature review with sources). No device modeling yet.
- Deep dives: pipeline, power manager, fault model, scheduling and contention, instruction reference.
- Contributions: issue templates (research, proposal, bug, offer help), contributing guide table, site pages Research, Deep dives, Contribute.

## 2026-12-19 (materials, affordability, full docs set)
- Added `docs/MATERIALS_AND_AFFORDABILITY.md`: what an architecture can and cannot decide about rare earths; where they appear in
  public sources (mostly equipment and consumables); design rules (mature nodes first, process-independent RTL, small silicon,
  defect tolerance for yield); an honest test for "outperform" (jobs per second, joules per job and area against rebuildable baselines).
  No foundry materials list was verified. Label: Specified.
- Added a GF180MCU (180 nm) portability run for the chip: `.github/workflows/openlane_gf180.yml`, `prototype/openlane/chip_gf180_*`.
  Result pending; not yet evidence.
- Added docs: GETTING_STARTED, FAQ, GLOSSARY, CONTRIBUTING, architecture/ABI_AND_MEMORY_MAP, architecture/NUL_HOW_IT_WORKS.
  Docs index on the site is now grouped into sections. `STATUS.md` marked outdated.
- Site: new Materials page and How it works page.

## 2026-12-19 (NUL-CLUSTER: core-loss survival demo; P1 v3 timing)
- Added `rtl/nul_cluster.v` + `rtl/tb/tb_nul_cluster.v` (behavioral, simulation only): 4 cores (high, medium, medium, low) under
  NUL-PHM with a hardware job scheduler. Six jobs (sum 1..n); demand = unfinished jobs; running cores are protected from power-down
  (new PHM `keep` input). Verified in Icarus: all results correct with no failure; with core 0 killed mid-job, with the leader
  killed mid-job (new leader elected, job re-run on a survivor, 91 -> 111 cycles), and with 3 of 4 cores killed (1 survivor finishes
  all jobs). Powered core-cycles 328 vs 364 for always-on in the normal run (small, jobs are short); light load 89 vs 112.
  Two injected bugs (failed job not returned to pool; running core not protected) are caught.
- Bugs found by the new test: PHM `present_r` was uninitialized when classes never changed (sim-only race); the PHM leader loop
  was not synthesizable (non-constant loop bound). Both fixed; NUL-PHM now synthesizes (generic Yosys: 737 cells, 80 flops, N=4).
- Limits: heartbeat is modeled (clock-enabled and not dead), jobs restart from scratch (no checkpoint), per-core RAM only,
  no shared-resource redundancy. This shows the mechanism, not hardware durability.
- NUL-P1 v3 CI (run 50442914612, SKY130, XLEN=32, 10 ns): worst setup slack -1.72 ns at the slow corner (+3.7 ns typical),
  DRC/LVS 0, antenna 4 nets. This is WORSE than v2 (-0.94 ns): the ID-stage jal and predictor did not help timing there (CPI is better,
  clock is not). Not published as a GDS release. Several CI jobs failed on GitHub API rate limits or stop-in-flow at tight periods.
## 2026-12-19 (architecture goal: demand-driven power, fault tolerance; docs + site)
- Added `rtl/nul_phm.v` (NUL-PHM): per-core power/clock/isolation sequencing driven by a demand count, heartbeat/fault health
  tracking with sticky failure, leader election (medium > high > low). Testbench `rtl/tb/tb_nul_phm.v`: 8 scenarios pass in Icarus.
  Label: Implemented (simulation only). Not synthesized; power gating is modeled (no switch cells in SKY130 HD).
- Voltage regulation: specification only, with limits (`docs/architecture/NUL_RESILIENCE_POWER.md`).
- Added directed predictor test (seed 7) for NUL-P1. Correction: an earlier note said all three predictor mutants were caught by
  random seeds; two were not. With seed 7 all three are caught.
- Docs set: `docs/index.md`, `PROGRAMMERS_GUIDE.md`, `VERIFICATION.md`, `INDUSTRY_GAP.md`; static site builder `site/build.py`
  and `.github/workflows/pages.yml` (GitHub Pages).
- Note: `docs/STATUS.md` predates the RTL/GDS work and is outdated; see `docs/index.md` and `VERIFICATION.md`.

## 2026-12-18 (NUL-P1 v3)
- NUL-P1 v3: `jal` resolved in ID (1 bubble) and a static predictor (backward branches predicted taken, resolved in EX; mispredict 2 bubbles). 0 mismatches at XLEN 8 and 32 over 12 runs. Correction: my first mutation run showed two predictor bugs surviving the random seeds; a directed predictor test (seed 7) now catches all three injected predictor/recovery bugs. CPI on the random programs falls from up to 2.86 to 1.96 (directed branch seed) and 1.26 to 1.64 elsewhere (random code, not a benchmark). Frequency is not expected to change; CI re-measures it.

## 2026-12-18 (layout readability)
- Owner saw the GDS: random look, can't tell units apart. Explained in `docs/architecture/CHIP_MAP.md`: auto-placed standard cells always look like that; stripes are tap cells/power. NUL-P1 refactored into `nulp1_rf` / `nulp1_exu` / control top (still 0 mismatches, 8 and 32 bit), hierarchical synthesis (`prototype/synth_hier.sh`) gives block areas: control + pipeline regs 16,517 um^2 (44%), register file 13,240 (35%), execute unit 7,601 (20%). Labelled block picture and an honest chip map: only a CPU is in any GDS; NPU/TPU/GPU are not built.

## 2026-12-18 (NUL-P1 pipeline)
- NUL-P1 v2 hardened (run 50285615425): XLEN=32 slow-corner slack at 10 ns improved from -2.87 to -0.94 ns (about 11 ns achievable, about 90 MHz), XLEN=8 at 5 ns from -3.85 to -2.77. DRC/LVS 0. Table in `NXD0_PROTOTYPE.md` 6e. Not a GDS-release candidate yet (does not close timing at the slow corner). Next: read the new critical path and shorten it again.
- NUL-P1 retime (v2): the probe showed the critical path m_lw -> forwarding compare -> ALU/branch compare -> redirect -> select of ~60 pipeline-register muxes. Changes: forwarding selects are computed in ID and registered (EX only has a 2-level mux), and the wide data registers no longer depend on the late redirect (only valid bits and PC do). Still 0 mismatches at XLEN 8 and 32 (6 seeds x 500 commits), same CPI, four injected hazard bugs still caught. Timing re-measured by CI next.
- NUL-P1 first CI hardening (run 50242464194): timing is worse than hoped. XLEN=32 slow-corner slack -2.87 ns at 10 ns (about 13 ns achievable), XLEN=8 -3.85 ns at 5 ns; DRC/LVS 0, antenna violations 1 and 5 at XLEN=32. Details in `NXD0_PROTOTYPE.md` 6d. Next: read the critical path (probe workflow), rebalance stages, re-run. GDS releases `gds-core-20ns-a8f23fd` and `gds-chip-10ns-a8f23fd` exist (first rollback points; CI publish had one transient 403 earlier).
- NUL-P1 (`rtl/nulp1.v`): 5-stage in-order pipeline (IF ID EX MEM WB), same ISA subset as NUL-mini rev 3, MEM/WB forwarding into EX, WB bypass in ID, one-cycle load-use stall, branches and jumps resolved in EX (2 bubbles). `prototype/pipe_check.py` compares every committed instruction and the store sequence with the sequential reference at XLEN 8 and 32, directed seed plus 5 random seeds, 500 commits each: 0 mismatches. Four injected hazard bugs (no MEM forward, no load-use stall, one-stage flush, no WB bypass) are all caught. CPI on the random programs 1.26 to 2.86 (branch-heavy random code, not a benchmark).
- Synthesized area (SKY130 HD, cells only): XLEN=32 36,693 um^2 vs 21,840 single-cycle (1.7x); XLEN=8 11,106 um^2. Not yet formally checked or gate-simulated. Timing is not known until CI hardens it (jobs p1x32 at 10/7/5 ns and p1x8 at 5/3 ns added); I do not yet know the achievable clock.

## 2026-12-18 (gds records)
- Owner direction: target GHz-class speed, produce a GDSII on every improvement for record and rollback. CI now publishes a GitHub Release (GDS, metrics, final/ archive, SHA256SUMS) for each design that closes timing; ledger and rollback steps in `docs/GDS_LEDGER.md`. Honest GHz plan in `docs/architecture/GHZ_ROADMAP.md` (SKY130 will not reach GHz; pipeline for low hundreds of MHz, Model scaling on ASAP7). Owner is collecting public research data; I continue with the pipelined core NUL-P1.

## 2026-12-18 (flow)
- Rev 3 hardened in OpenLane CI (run 50105697169, all jobs green): DRC/LVS/antenna clean; chip meets setup at all corners at 10 ns (+1.87 ns), core at 20 ns (+4.60 ns). Table in `NXD0_PROTOTYPE.md` 6c.
- Staged flow written down in `docs/FLOW.md` (RTL sim, Yosys, formal, OpenLane P&R, DRC/LVS, GDSII, shuttle) with commands and pass criteria. Stage 1 now also runs on Icarus Verilog and Verilator: self-checking testbench `rtl/tb/tb_nxd0_chip.v` PASS at XLEN 8 and 32 on both, Verilator -Wall lint clean, a broken branch makes it FAIL.
- PDK note: no open manufacturable PDK exists below 130 nm; SKY130/IHP130 are the real-silicon path, ASAP7/Nangate45 only for a Modeled scaling study. Next: re-harden rev 3 in CI, add the scaling jobs, then the NUL-ISA RTL core.

## 2026-12-18 (later)
- Direction change (owner): own ISA instead of plain RISC-V. NUL-ISA v0.1 drafted (`docs/architecture/NUL_ISA.md`, `isa/`): 32-bit fixed width, shifted-operand ALU, scaled/post-increment addressing, csel, madd, sdot4, bit ops, cbz/cbnz, own encoding. Assembler + reference simulator running the real encodings; 6 programs match a Python oracle and QEMU (translated to RV32). Negative control caught.
- Honest result: instruction counts vs clang -O2 RV32IM+Zbb are equal or worse on scalar kernels (fib 125/125, bsort 2622/1531, matmul 788/748) and 3.9x better only on int8 dot (190/735, sdot4). No RTL, no performance claim yet.

## 2026-12-18
- NUL-mini rev 3 (adds bne/blt/bge/bltu/bgeu and jalr): RTL vs reference (incl. directed branch seed 0 that kills four injected mutations), gate-level sim, formal equivalence at XLEN 8 and 32 all pass. Synthesized cell area (SKY130 HD): 5,497 um^2 (XLEN=8), 21,840 um^2 (XLEN=32) vs rev 2 5,172 / 20,844.
- QEMU co-simulation (`qemu/`): 7 kernels (fib, checksum, bsort, gcd, mulloop, primes, calls) run on `qemu-system-riscv32 -M virt` and on the NUL RTL (and on the synthesized gate netlist); final RAM and registers match each other and an independent Python oracle; retired-instruction count from the QEMU trace equals RTL cycles (single-cycle core, CPI 1). A broken `bne` is caught. QEMU is functional only; it gives no timing and no CPU performance comparison.

## 2026-12-17
- Reference cleanup: removed named-vendor comparisons and benchmark claims, renamed the Apple-class scoping doc to `COMMERCIAL_SOC_SCOPING.md`, neutralized vendor mentions in RTL comments and docs, added `docs/REFERENCES_AND_TRADEMARKS.md`. `baselines/` untouched.
- Consolidation: everything is now on `main`. Merged `claude/transistor-level`, `claude/spec-annex-review`, `claude/spec-revision` and `codex/rv32i-baseline` (history kept). Conflicts: annex and TODO took the annex-review versions; the second spec-revision draft is kept as `docs/reports/SPEC_REVISION_PROPOSAL_ALT.md`; the Codex RV32I core differs from `Nul_Cpu/` file by file, so its changed files are kept in `baselines/rv32i_codex/` (see `baselines/README.md`) and are not reconciled. Owner decision: `Nul_Cpu/` is the canonical core; `baselines/rv32i_codex/` is a reference archive. The old branches are left in place and can be deleted. The OpenLane workflow now triggers on `main`.

## 2026-12-17
- Full chip top `nxd0_chip` hardened in OpenLane CI (run 49803260723) with the real SDC: DRC/LVS/antenna clean at 20/10/6/4 ns. Setup closes at all corners at 10 ns (+1.16 ns), slow corner fails at 6 ns (-1.25), 4 ns fails (-3.3 at slow, +0.14 typical). Hold about +0.11 ns. First real reg-to-reg numbers. Details and caveats (assumed SDC, vectorless power, area smaller than core run and unexplained) in `NXD0_PROTOTYPE.md` 6b.

## 2026-12-16
- Full chip top `nxd0_chip` (SoC + ROM compiled to logic via `tools/gen_rom.py`), `chip_check.py` verifies the Fibonacci demo through GPIO at XLEN 8 and 32. Real SDC (`prototype/openlane/chip.sdc`, assumptions stated) and a CI sweep hardening the chip at 20/10/6/4 ns; results to be recorded after the run.

## 2026-12-12
- **First real back-end result:** OpenLane 2.3.10 ran in GitHub Actions on the XLEN=8 core: DRC 0 (Magic and KLayout), LVS clean, antenna clean at 20/10/6 ns; typical-corner timing closes at 6 ns, slow corner at about 11 ns; 4 ns fails. Numbers and caveats in `NXD0_PROTOTYPE.md` section 6.
- OpenLane via GitHub Actions (`.github/workflows/openlane.yml`) so no local Docker/PDK is needed; local Windows install failed on Python 3.14 (klayout/libparse have no wheels). Workflow is untested until its first run finishes.
- Single-branch policy and this log.
- Chip view: placed-but-unrouted SKY130 layout of the synthesized core
  (real cell polygons, GDS + images). Not mask data: no routing, no DRC.
- Top level gains memory-mapped GPIO (0x80) and a cycle counter (0x84); `prototype/top_check.py` passes at XLEN 8 and 32 and a mutation is caught.
- Layer L6 physical view added to the architecture docs (floorplan and mask-layer zooms).
- Found and fixed a wrong GDS boundary layer in my first placement attempt (236/0, not 235/4); placed area now equals synthesis area.

## 2026-12-10
- NUL-mini rev 2 (lw/sw/lui/jal, data-RAM port, XLEN=8 and 32): RTL vs
  reference, gate-level simulation, formal equivalence (105/105 and 417/417).
- Layered architecture docs L0-L5 with generated diagrams (`docs/architecture/layers/`).
- OpenLane config written but not run (registry/cache hosts blocked here).

## 2026-12-08
- Transistor-level library: gates, adders (ripple, Kogge-Stone), multiplier,
  ALU, decoder, mux tree, shifter, comparator, latch/flop, clock gate,
  register file; NUL-mini rev 1 core (5,130 transistors) at switch level.
- NXD-0 prototype RTL, SKY130 synthesis, TRANSISTOR_BUDGET.md.

## Earlier
- Phase 2a models (opencode), NUL-XE class-extension annex, spec-revision
  review, NUL-P / unified SoC specs. See `docs/architecture/` and `docs/reports/`.

## 2026-12-20 (later): NXS-1 system-on-chip plan

- Added `docs/architecture/NUL_SOC.md`: control cluster, performance cluster with vector unit, graphics, tensor tiles, cache, memory, NoC, power domains, security, debug, and a build order. All Specified; nothing new implemented.
- Added a take/avoid/answer table of public architecture lessons. It is a design list, not a measured comparison against any product.
- Added three ways to relate NUL to RISC-V. Recommendation: keep translation-only now, move NUL-mini to a RISC-V profile next; the decision stays open.

## 2026-12-20 (later): docs index links, own-architecture decision

- Fixed the Documentation index: its links were relative to the page directory, so on Vercel (clean URLs, page served at `/docs`) every document link resolved to the site root and returned 404. They are now root-based. Re-checked all 2,517 links in all pages with a script that mimics clean-URL resolution: 0 broken.
- Recorded the decision that NUL stays its own architecture (RISC-V and others as references only). NUL_SOC section 5 rewritten.

## 2026-12-20 (later): browser chip simulator

- Added `site/public/assets/nulcore.js` (NUL-ISA assembler, disassembler and instruction-accurate simulator in JavaScript), `sim.js` (viewer) and the Simulator page. The viewer shows an illustrative floorplan of a NUL-ISA core in layout-viewer style with blocks, wires and registers lighting up as each instruction runs, plus listing, trace, memory and editor panels, step-back, phase stepping and a relative energy counter. Modeled on the features of the public visual6502 JSSim page (layout view, half-step stepping, trace table, memory highlight), none of its code or data.
- The floorplan is a drawing of the architecture. It is not the NXD-0 GDS, and no NUL-ISA core exists in RTL. Phases inside an instruction are a teaching animation.
- `python3 site/test_nulcore.py` runs all 10 repository programs (plain and optimized) and 11 page examples through both simulators and requires identical registers, memory, instruction count, taken branches, loop-backs and energy, and identical machine words from both assemblers where no macros are used. Two deliberate bugs (loop count, clz) were caught.

## 2026-12-20 (later): reference manual with HTML and PDF

- Added the NUL Reference Manual at `/reference`: 25 documents in seven categories modeled on the layout of the public RISC-V documentation (core architecture, profiles, platforms, system architecture, debug trace and RAS, platform software, application enablement). 9 Ratified, 12 Unratified, 4 guides. Ratified means approved by the project owner with a reference model, conformance suite and independent check; it is not outside-body approval. The ratified set is the base ISA, ABI, assembler, conformance suite, NUL-B1 profile, NXD-0 platform, the PHM interface and the specification process.
- Each document is a web page and a PDF built from the same Markdown (`site/refbuild.py`, PDFs in `site/public/reference/pdf/`, direct download from the site and from GitHub). Also a complete-manual PDF and a ratified-only PDF.
- The instruction reference (59 entries, one per instruction) is generated from the ISA table by `tools/gen_isa_reference.py`; each example is assembled with the real assembler and the fields printed are read back from the machine word.
- 10 architecture diagrams (`tools/gen_ref_diagrams.py`, SVG, downloadable).
- New: privileged architecture draft, Zlp, NUL-V and NUL-T concept pages, profiles, NXS-1 platform, security, memory, NoC, debug/trace, RAS, boot, conformance, programming guide (code blocks run by `tools/check_doc_code.py`), and a full build-your-own-chip guide with a worked example block (`examples/my_timer`, tested in Icarus, linted in Verilator, synthesized in Yosys; a deliberate bug is caught).
- Method taken from the RISC-V, ARM and x86 documentation: numbered rules, instruction page template, volumes, ratification states, profiles, platform specs. Content is NUL's own.

## 2026-12-21: gate-level chip viewer (/chip)

- Added a browser viewer that simulates the real synthesized NXD-0 core (NUL-mini, `prototype/synth_nulmini_8.v`, 493 SKY130 HD cells, 71 flip-flops) cell by cell and draws it as a die: standard-cell rows with polysilicon, diffusion, metal and contacts, metal 2 and 3 wiring in channels, and a bond-pad ring. Wires, cells and pads light up when high and flash when they change. Includes cycle and half-cycle stepping, run with speed control, GPIO pins, registers read from the real `rf` nets, trace, memory, signal inspector (click any wire, cell or pad) and an RV-lite editor. Modeled on the features of the public visual6502 viewer; no code or data from it.
- The core runs RV-lite (the NXD-0 subset), not NUL-ISA. Placement and routing are drawn by `tools/gen_chip_view.py` (quadratic placement, row legalisation, left-edge channel router) only to visualise the netlist. They are not the OpenROAD result, not DRC-clean and not a GDS. Eight cell types had no stored width, so their widths are estimated (drawing only). The model is zero-delay: logic values per clock edge, no timing.
- Checks: `tools/check_cell_models.py` proves the cell-function table and the netlist equivalent to `rtl/nulmini.v` (Yosys formal, 105 equivalence cells). `tools/test_chipcore.py` compares the JS model with Icarus simulation of `nxd0_top` cycle by cycle (pc, GPIO, debug port, cycle counter, RAM) on 8 example programs, the boot program and 80 random programs, checks the JS assembler against clang for RISC-V on every example and a 38-word all-formats program, and mutates the data to confirm it fails (10 of 12 mutants caught; the rest sit in logic those programs do not exercise). Power-up register state is undefined in silicon; both models start from zero.

## 2026-12-23 NUL-OS: shell, package manager, test ISO, CI

- Added NUL-OS: shell `nush`, package manager `nupkg` (Debian-style control fields, dependency checks), 6 sample packages, all built with NULCC (new intrinsics `__csrr __csrw __syscall __call __halt`, package-mode `_start`).
- Test ISO `iso/nul-os-0.1.iso` (ISO 9660), runs on the Python and browser simulators with identical results (`tools/test_nul_os.py`). Browser page `/nulos`.
- `.github/workflows/nul-ci.yml` runs the test suites and builds the ISO as an artifact. Not yet run on GitHub.
- `docs/architecture/NUL_PACKAGING.md`: what a distribution package manager needs from a new architecture. Debian packages do not run on NUL; the toolchain and libc are the blocker.

## 2026-12-23 Real Linux ISO workflow, ABI draft, docs-site fix

- `.github/workflows/linux-iso.yml` builds a real 32-bit x86 Linux live ISO with Buildroot (`linux/buildroot/`), boot-tests it in QEMU, uploads it as an artifact and to the `test-isos` release. x86 reference image, **not NUL**. Not yet run when written.
- `docs/architecture/NUL_ABI.md`: ABI v0.1 written from what NULCC does, with open items for an LLVM/GCC back end.
- `docs-site` workflow was failing (the build needs Playwright for PDFs); it now builds with `--no-pdf`.

## 2026-12-23 `emu` command

- `emu` (repo root, one Python file): `emu fetch` (test ISOs from the `test-isos` release), `emu run prog.c|prog.nul` (compile/assemble and run on the reference simulator), `emu run nul-os.iso` (interactive NUL-OS shell), `emu probe any.iso` (says what an ISO is and, for x86/UEFI images, that it cannot run on NUL until ported and what is missing), `emu update`. Outside a checkout it downloads the sources from GitHub into `~/.nul-emu`. Install: `curl -fsSLO https://raw.githubusercontent.com/DoguparthiAakash/Nul_Arch/main/emu && python3 emu help`.
- Tested here: C program, NUL-OS session over a pipe, probe of a NUL-OS ISO and of a synthetic x86 El Torito image. `fetch` and `update` untested (need the network from your machine).

## 2026-12-24 nul-qemu and the QEMU target plan

- `tools/nul-qemu`: QEMU-style options over the NUL-N1 simulator (alongside `emu`). `docs/architecture/NUL_QEMU.md` lists what a real QEMU target would need. Runs NUL-ISA images only.
- Linux x86 ISO workflow: Buildroot build now succeeds on GitHub Actions; the boot test and release upload still fail and the workflow now reports why in annotations.

## 2026-12-25 Real Linux ISO boots

- `linux-x86-test.iso` (Buildroot 2025.02 root file system and kernel, GRUB from `grub-mkrescue`) is built by `.github/workflows/linux-iso.yml`, boots to a login prompt in QEMU on both the serial console and the screen (checked on GitHub Actions), and is published at the `test-isos` release. Earlier failures: Buildroot's own ISO step produced an image that printed nothing, so the ISO is now made with the host's GRUB; `/dev` was not mounted for the getty.
- It is 32-bit **x86** Linux, a reference image. It is not Linux on NUL.

## 2026-12-25 Chip release workflow and CPU on the OS page

- `.github/workflows/release-chip.yml`: runs the tests and co-simulation, then publishes the NUL-N1 RTL, tools, simulators and NUL-OS ISO as a GitHub release with checksums. It states that NUL-N1 is not synthesized: no speed, power or area numbers.
- `/os` page: says which CPU it runs (NUL-N1), links NUL-OS, explains that the chip page is NXD-0 (NUL-mini, the only synthesized core), and adds a button that loads the Linux test ISO from the release.

## 2026-12-25 First toolchain step: ELF

- Decision recorded: NUL is RISC-style with its own encoding; all supporting software is ours (`DECISIONS.md`).
- `tools/nulelf.py`: writes NUL programs as ELF32 executables (code and data segments, symbol table) and loads them back; `tools/test_nulelf.py` checks the round trip on three programs against direct assembly and the file against GNU `readelf`. Added to CI. Relocations and a linker are not done yet.

## 2026-12-25 Hybrid plan

- `docs/architecture/NUL_HYBRID_PLAN.md`: maps each architecture family (ARM, RISC, RISC-V, x86, DSP, MCUs, GPU, AI, dataflow, DPU, FPGA, neuromorphic, quantum) to the NUL part that uses its ideas, with status and next step. `HYBRID_ISA.md` now notes that its RISC-V half is superseded.

## 2026-12-25 CISC-style extensions decided

- `NUL_HYBRID_PLAN.md` and `DECISIONS.md`: RISC base plus CISC-style extension candidates (`pushm`/`popm` first, backed by the kernel measurement). Nothing implemented yet.

## 2026-12-26 Zmm: first CISC-style instruction (ldm / stm)

- New extension Zmm: `stm`/`ldm` (and pseudos `pushm`/`popm`) move a register range in one instruction. 75 instructions now. Python and JavaScript simulators, assembler, NUL-N1 RTL (one word per cycle) and ISA reference done; spec in `NUL_ZMM.md`.
- Kernel with Zmm (`kernel_rr_zmm.nul`, generated by `tools/make_kernel_zmm.py`): same results, -31% instructions, -23% code, -7% cycles, -19% modeled energy.
- Checks: `tools/test_zmm.py` (reserved encodings, page-fault atomicity, kernel comparison), JS vs Python, RTL co-simulation on both kernels and 130 random programs, two RTL fault injections caught. The previously unconfirmed fourth privileged-mode fault injection is now confirmed caught. `cosim_nulcore.py --only TEXT` runs selected fault injections.
- Not done: compiler use, synthesis.

## 2026-12-26 Compiler option for Zmm; candidate queue

- NULCC option `zmm` / `--zmm`: saved-register runs use one `stm`/`ldm`. 12 examples: -7.8% instructions, -2% code, cycles unchanged; checked against gcc and on the RTL (`test_nulcc.py` has O0-zmm and O1-zmm variants).
- Pair mining (`tools/mine_pairs.js`) gives the ranked candidate queue in `NUL_HYBRID_PLAN.md`.

## 2026-12-26 NUL-HM hybrid machine model

- `tools/nulhm.py`: one machine, eight instruction styles selected by a 3-bit tag per word (RISC, stack, accumulator, subleq, VLIW, packed SIMD, TTA, systolic engine); the same dot product and a 4x4 matrix multiply run in each style and are checked. A program mixing four styles runs correctly. Cost model is one cycle per word (engine: 3n-2). Modeled only. Added to CI.
- `docs/architecture/NUL_HM.md`: where each of the 17 styles lands (modeled, implemented, not started) and the profile idea (core, compute, research).

## 2026-12-26 Zp packed int8 extension

- New extension Zp (opcode 0x1C): `padd8`, `psub8`, `paddsat8`, `pmax8`, `phsum8` on four signed 8-bit lanes. 80 instructions now. Python and JavaScript simulators, assembler, NUL-N1 RTL, ISA reference; spec in `NUL_ZP.md`.
- Checks: `tools/test_zp.py` (2352 cases), JS vs Python, RTL co-simulation (random programs plus `zp_basic`), two new mutants caught.
- Not done: compiler intrinsics, synthesis, wider lanes and the matrix engine interface.

## 2026-12-26 NXS-2 reference floorplan and engine interface

- Using the owner's reference block diagram: `NUL_NXS2.md` maps each block to a NUL block with honest status, adds a physical address map and a doorbell/descriptor matrix-engine interface (no new instruction). Floorplan SVG generated by `tools/nulsoc.py --svg`.
- `tools/nulsoc.py`: address-map checks, engine model on the NUL-N1 simulator, error paths, 8x8x8 int8 matmul 7,775 scalar instructions vs 6 + 56 modeled engine cycles. Modeled only.
- Not done: core cluster/coherence, interrupts, engine RTL, any synthesis.

## 2026-12-26 Cluster coherence model

- `tools/nulcoh.py`: four cores, private write-back caches, MESI on an atomic snooping bus. 240,000 random operations: loads match a golden memory, MESI invariants hold; two injected protocol faults are caught 10/10. Spec in `NUL_COHERENCE.md`.
- Not done: split-transaction states, memory-ordering model, atomics (compare-and-swap), RTL.

## 2026-12-26 Za atomics

- New extension Za (opcode 0x1D): `cas`, `amoadd`, `amoswap`. 83 instructions now. Simulators, assembler, NUL-N1 RTL, ISA reference; spec `NUL_ZA.md`. Removes the main ISA blocker for a multi-core Linux port.
- Checks: `tools/test_za.py` (two-hart interleavings, spin lock exact, unlocked control fails), JS vs Python, RTL co-simulation, two mutants caught.
- Not done: LR/SC, memory-ordering rules, cache interaction in the coherence model, compiler builtins.

## 2026-12-26 Object files and linker

- Assembler object mode (`.global`, `.extern`, relocations HI16/LO16/CALL26/ABS32), ELF32 `ET_REL` objects, linker `tools/nuld.py` (symbol resolution, relocation, error reporting, map). Spec `NUL_OBJECT.md`.
- `tools/test_nuld.py`: a two-file program linked from objects gives the same results as the same source assembled as one file; `readelf` reads the objects; undefined, duplicate and missing-entry errors reported.
- Not done: archives, `.rodata`/`.bss`, shared objects, compiler output as objects, LLVM back end.

## 2026-12-26 Separate compilation of C

- NULCC `--obj` (extern and static handled, no start-up code, no main required), unnamed pointer parameters in prototypes, `lib/crt0.nul`, `lib/libnul.c`, driver `tools/nucc.py`.
- `tools/test_nucc.py`: two C files plus the library, three optimization settings, output identical to host gcc; link errors reported.
- Not done: `.rodata`/`.bss`, structs, archives, LLVM back end.

## 2026-12-26 .rodata and .bss

- Object mode has `.rodata` (placed after the code, inside the code segment) and `.bss` (zero-filled, no file space; ELF memsz > filesz). Assembler, objects, linker, loader and NULCC (strings and `const` data to .rodata, uninitialized globals to .bss) updated.
- Tests: `.rodata`/`.bss` across two objects with relocations into both, initialized data in `.bss` rejected, a C program with a 200-int `.bss` array matches host gcc, readelf sees NOBITS.
- Not done: separate read-only (non-executable) segment, symbols of .rodata in the executable's symbol table, structs, archives, LLVM back end.

## 2026-12-26 Chip release bundle

- `release-chip.yml` now verifies Zmm, Zp, Za, linker, C driver, NXS-2 and coherence tests before releasing, and bundles the toolchain (`nuld`, `nucc`, ELF tools, `lib/`) and the extension specs next to the RTL. Manifest states 83 instructions; no synthesis numbers exist.

## 2026-12-27 Structs in NULCC

- `struct` definitions and uses: members with natural alignment and size rounding, nesting, arrays of structs and arrays inside structs, `.` and `->`, `&` of members, `sizeof`, self-referential pointers, global initializers with braces (nested, padded), uninitialized structs in .bss, `const` initialized ones in .rodata.
- Rejected with a message: copying or passing a struct by value, unknown members, `->` on a non-pointer, `.` on a pointer, incomplete types, redefinition, duplicate members.
- `tools/test_structs.py`: five programs at three optimization settings match host gcc exactly; a two-file struct program; seven rejection cases. All earlier compiler, linker and OS tests still pass.
- Not done: struct copy/by-value, unions, bit-fields, typedef, enums, function pointers, 64-bit integers, more than four arguments.

## 2026-12-27 typedef, enum, struct copy, local struct initializers

- `typedef` (global and in functions; the name stays visible to the end of the file), `enum` (values by constant expression, usable in case labels and array sizes; enumerators are global names), struct assignment `a = b` and `T x = y` (unrolled word moves up to 128 bytes, a loop beyond; moves respect the struct's alignment), brace initializers for local structs, arrays of structs and nested aggregates; `{0}` zeroes an aggregate.
- Rejected with a message: struct returns, struct by value in calls, `?:` on structs, compound assignment on structs, structs of different types, brace elision with a non-zero value, non-constant or repeated enumerators.
- `tools/test_structs.py` now has eight programs checked against host gcc at three optimization settings (copy of 1-, 2- and 4-byte-aligned structs and a 203-byte struct, copy through pointers and array elements) plus eleven rejection cases.
- Not done: unions, bit-fields, function pointers, 64-bit integers, structs passed or returned by value, more than four arguments.

## 2026-12-27 Function pointers in NULCC

- Declarators `ret (*name)(params)`, arrays of function pointers, typedefs of them, struct members and parameters; `f` and `&f` give an address, `fp(x)`, `(*fp)(x)`, `tab[i](x)` and `s->cb(x)` call through it (up to four arguments, argument count checked). Global tables of functions initialize in plain assembly (new: `.word codeLabel` fixups) and in objects (ABS32 relocations).
- IR: calls may carry a function register (`blr`), new `lea_func`.
- `tools/test_fnptr.py`: five programs (basic, tables, members, four arguments with live values around the call, recursion through a pointer) and a two-file qsort-style callback program, all identical to host gcc at up to three optimization settings; four rejection cases.
- Not done: casts to function-pointer types, functions returning function pointers, varargs, unions, bit-fields, 64-bit integers.

## 2026-12-27 NXS-3: unified-memory multi-die family

- Design inspired by publicly stated Apple M-series ideas (two CPU classes, matrix units in GPU cores, neural engine, unified memory, fused dies), using only public figures and no Apple implementation. `NUL_NXS3.md`, floorplan SVG, `tools/nulnxs3.py` (tier arithmetic, die-to-die requirement, roofline with assumed inputs, memory interleave checked on 7 streams x 3 tiers with a failing control).
- The first interleave hash failed the stride check and was replaced by a field-folding XOR.
- Not done: any RTL for NUL-S1/E1/G/U, split-transaction coherence, FPGA prototype. No speed, power or area claims.

## 2026-12-27: release of the latest design of each chip family
New workflow `release-families.yml` verifies each family (NXD-0/NUL-mini, NUL-P1 compile, NUL-N1 cosim, NUL-CLUSTER/PHM, NXS-2/3 models, NUL-Q) and publishes `chip-nul-families-<date>-<sha>` with one tarball per family, `FAMILIES.md` (evidence per family) and SHA256SUMS. NUL-P1 has no testbench yet; NXS engines have no RTL; nothing synthesized or measured by this release.

## 2026-12-27: NUL-Linux and NUL-BSD, two from-scratch Unix-style kernels
Written in C (NULCC) plus NUL assembly: shared hardware layer and kernel library (`os/hal`, `os/kern`), separate personalities (`os/nulinux`, `os/nubsd`) with their own system call numbers, error conventions, `/proc` versus `sysctl`, and schedulers (round robin versus multilevel feedback), a shared C userland (`sh` with pipelines and redirection, `init`, `cat`, `ls`, `wc`, `grep`, test programs). Paging with per-process page tables, demand stack growth, fork, exec from an initial RAM file system, pipes, `brk`. `tools/test_unixos.py` boots both (about 10.5 million instructions each) and checks output, four deliberate protection faults, the process limit, and no page leaks. Not Linux or BSD code; Linux or BSD software cannot run on them. Runs only on the reference simulator (RAM 1 MiB; the RTL has 256 KiB). Toolchain changes: `nucc` textual `#include`, `Core(ram_size=...)`. Doc: `NUL_UNIX_OS.md`.

## 2026-12-28: assembler features and first NUL-N1 back-end runs
NULASM: `.include`, conditional assembly (`.if/.ifdef/.ifndef/.else/.endif` with comparison and `&& || !` operators), `.rept/.endr`, numeric local labels (`1:` `1b` `1f`), `.string`, `.fill`, `.error`, `-D NAME[=VALUE]`, `--lint` (unused labels, writes to r0, unreachable code) and `--stats`. Tests added to `isa/test_nulasm.py` with `isa/programs_ext/asm_features.nul`. OpenLane workflow: new `n1core` configuration (the NUL-N1 core `nulcore` alone, no memories, SKY130A, 20, 12 and 8 ns), published as a pre-release if the 20 ns run completes. These are the first back-end runs for NUL-N1; results (tool-reported) will go into `NXD0_PROTOTYPE.md` once read. Nothing here is fabricated or measured.

## 2026-12-28: compiler intrinsics for Zp and Za
NULCC: `__padd8 __psub8 __paddsat8 __pmax8 __phsum8`, `__cas __amoadd __amoswap`. `tools/test_intrinsics.py` compiles and runs a program using all of them and compares against values computed from the definitions.

## 2026-12-28: NUL-N1 objectives, scorecard, task-specific engines
`NUL_OBJECTIVES.md` states the six objectives (performance, power, heat, performance per watt, fault tolerance, small task-specific engines), how each is measured, and what will not be claimed (no comparison with other companies' chips). `tools/nul_score.py` generates `NUL_SCORECARD.md` (ISS counts and assumed-weight relative energy; back-end rows stay "not run yet" until OpenLane numbers exist). New tiny engines in `rtl/asic/`: `nul_crc32` (CRC-32), `nul_wdt` (watchdog), `nul_dma` (memory-to-memory copy), testbench `rtl/tb/tb_nul_asic.v` passes; OpenLane configs and workflow entries added (pre-release GDS publication). Layout previews of the RISC-V-based NUL-mini and NXD-0 added (`LAYOUT_PREVIEW.md`). NUL-N1 has no layout yet.

## 2026-12-28: NUL-N1 divide is iterative
The RTL had four combinational 32-bit dividers (the first NUL-N1 OpenLane runs did not finish in a reasonable time, which is the likely reason; the failure was not read from logs). Replaced by one iterative restoring divider in `rtl/nulcore.v`: 33 cycles per divide, one retirement, x/0 answered at once, an interrupt aborts and later re-executes the divide. Co-simulation against the reference simulator: all programs including `divrem` and 40 random programs identical (the mutant section was cut short after 9 of the mutants, all caught). Smaller area, shorter critical path and less power are expected, not yet measured.

## 2026-12-28 — NUL-N1 synthesis blocker found
- yosys inferred a phantom `$div`/`$mod` from the text `x/0 = 0, x%0 = x` inside a comment on one line of `rtl/nulcore.v` (read_verilog quirk). Reworded the comment; the word-level netlist no longer has a divider. Behaviour unchanged (cosim identical).
- Local `yosys synth -flatten` of nulcore now runs to the abc stage in ~30 s; about 35k gates before abc (32x32 multiplier, madd, 4-way dot product dominate). No area/timing/power numbers yet (evidence level: Implemented, not Synthesized).

## 2026-12-28 — NXD-1: the first full chip on NUL-N1 (NUL-ISA)
- New `rtl/nxd1_soc.v`: nulcore + 512-word ROM + 128-word RAM (second port for DMA) + CRC-32, watchdog, DMA, console/UART engines + GPIO. New engines `rtl/asic/nul_uart_tx.v`, `nul_console.v`.
- NULCC-compiled demo (`rtl/soc/nxd1_demo.c`, start-up `crt0_nxd1.nul`, ROM generated by `tools/build_nxd1_rom.py`) runs from reset and prints over the serial line; testbench `rtl/tb/tb_nxd1_soc.v` checks 7 words, GPIO, DMA, CRC-32, watchdog reset, halt: PASS. CI and families release run it.
- OpenLane: `nxd1_config.json`; n1core/nxd1 matrix at 40/30 ns, job timeout 330 min, annotation also on cancel. Not yet run. Doc `NUL_NXD1.md` (status: Implemented, simulated; no synthesis numbers).

## 2026-12-29 — NUL-N1 and NXD-1 completed the OpenLane flow
- n1core and nxd1 (40 and 30 ns) now finish RTL to GDS. NUL-N1: 33.8k cells, 0.249 mm2 cell area, +10.3 ns typical / -3.0 ns slow-corner setup slack at 40 ns. NXD-1: 72.6k cells, 0.567 mm2, +16.4 / -5.1 ns. LVS clean; antenna violations remain (99 / 169 nets), so not clean. Power is a default-activity estimate only. Details in NUL_NXD1.md. The slow-corner failure sets a realistic target of about 50 ns until the multiplier is pipelined.

## 2026-12-29 — Roadmap toward high-end CPU/GPU class at low power
- New `NUL_ROADMAP_M5.md`: owner goal (M-series-class CPU, Nvidia-class GPU, low heat/power) recorded as a goal with eight staged milestones, metrics and evidence labels, a gap analysis (process node, micro-architecture, memory system, silicon tuning) and what will not be claimed. Next: S1, NXD-1 timing and antenna fixes.

## 2026-12-29 — Roadmap stage S1 started: two-cycle multiply class
- `mul`, `madd` and `sdot` in NUL-N1 now take two cycles (first registers 32x16 and 16x16 partial products, or two int8 pair sums; second adds them). Results identical: cosim vs ISS passes all programs, 30 random programs, 9 mutants caught; NXD-1 demo and both kernels pass. Architectural change: these instructions are 2 cycles, not 1 (retirement count unchanged).
- Why: the post-route netlist's longest path (53 logic levels) runs from the instruction input through decode, register read, execute and write-back; the multiplier shares it. Effect on slow-corner slack unknown until the OpenLane run on this commit finishes; no claim until then.

## 2026-12-30 — wfi, NXD-1 firmware, NUL-Linux ISO, assembler firmware options
- Architecture: new instruction `wfi` (opcode 0x3C, Zpriv, kernel only; 84 instructions). Sleeps until the timer compare value, then takes the timer interrupt with `epc` at the next instruction; no-op if interrupts are off, no timer is set or inside a hardware loop. RTL output `sleep` (for clock gating, not wired to a gate yet). ISS, RTL, browser simulator, assembler, ISA reference and NUL_PRIV agree (test `priv_wfi`, cosim identical).
- NXD-1 firmware v0.1 (self-test, banner, trap handler, application, wfi idle) in the ROM; testbench checks 13 console words including a watchdog reset and reboot, and that the sleep pin was high.
- `tools/nul_linux_iso.py`: ISO 9660 with the NUL-Linux and NUL-BSD kernels as NUL-ELF files; `boot` reads a kernel from the ISO and runs it (verified: NUL-Linux boots to "no more processes"). CI builds it and uploads it as an artifact. Still our own kernels, not the Linux kernel.
- Assembler: `--crc`, `--max-words`, `--rom-verilog`; helper functions tested.

## 2026-12-30 — S1 measured
- OpenLane on 00304f1: NUL-N1 32,170 cells (-5 %), typical +11.1 ns, slow corner -4.1 ns (was -3.0); NXD-1 70,838 cells, slow -5.7 ns (was -5.1). Multiplier was not the limiting path; next step is the pipeline (S2). Recorded in NUL_NXD1.md.

## 2026-12-30 — S2 first step: instruction register in NUL-N1
- NUL-N1 now reads the next instruction during the current cycle (at the address pc will have, `pc_n`) and registers it (`ir`), so the instruction input no longer starts the 53-level decode/execute path and, in NXD-1, the ROM lookup is no longer in it. No bubbles, same cycle counts; cosim vs ISS identical (all programs, 25 random, mutants caught), NXD-1 testbench passes. Rule added: a store into the very next instruction word is not seen. Effect on timing is unknown until OpenLane finishes on this commit.

## 2026-12-31 — MAC4 tensor tile engine; timing and antenna settings
- `rtl/asic/nul_mac4.v` (4x4 int8 matrix tile, int32 results) integrated in NXD-1 at 0xF0000400 with RAM-port arbitration (DMA first); demo prints 1 after comparing the engine's 16 results with software; testbench now checks 14 words: PASS. OpenLane entry `asic-mac4`.
- Layout results for the instruction register (b729f05): NUL-N1 typical +14.9 ns, slow -3.3 ns, only 32 violating endpoints (was 372 on the previous commit); NXD-1 +19.1 / -4.6 ns, 57 violating endpoints; antenna nets 87 / 143. Longest path still 46 levels (instruction bits -> register read -> execute -> write-back).
- Flow: n1core/nxd1 now run at 50 ns (published) and 44 ns, with heuristic diode insertion on to cut antenna violations.

## 2027-01-02 — NXD-1 drivers for NUL-Linux and NUL-BSD
- Reference simulator: kernel-mode MMIO hook and `isa/nxd1_dev.py` (CRC-32, GPIO, MAC4, DMA, watchdog registers, console window) with the same register layout as the RTL.
- Kernels: `os/hal/drv.c` (platform detected by a flag word from the loader), devices `/dev/gpio`, `/dev/crc`, `/dev/mac`, DMA-based page copy in `fork` (30 page copies per test boot), software fallback. Userland `devtest`. `tools/test_nxd1_drivers.py` (both kernels, with and without the chip): ALL OK; `test_unixos.py` unchanged: ALL OK. CI runs the new test.
- Honest status: this is our own kernel. The real Linux kernel still needs the compiler back end (M4), RTL paging and `arch/nul`.
