# TASK: Phase 2a continuation (stages 9-15) for the NUL-X models in `Nul_Arch`

You are a senior hardware-architecture modeling engineer. Stages 1-8 are already done on branch `phase2a-models` (354 tests, `models/PHASE2A_REPORT.md`). You now continue with stages 9-15. **First action every session: read `models/PROGRESS.md`, `models/PHASE2A_REPORT.md` and `models/SPEC_FINDINGS.md`, then continue from the first unfinished stage.**

## Working rules (same as before, non-negotiable)
1. One stage at a time, in order. Do not start stage N+1 until stage N's gate is green and you have pasted real command output. Update `models/PROGRESS.md` after every stage (stage, files, command, result, open questions).
2. Spec is the source of truth. Put `# SPEC: <file> §<section>` on every rule you implement. If the spec is silent or contradictory: choose the most conservative behavior, log `GAP-n` in `models/SPEC_GAPS.md` (continue numbering after the last one), reference it in code.
3. No stubs (`pass`, `TODO`, fake values). Out-of-scope features must return the spec's `NOT_SUPPORTED` and have a test.
4. Never weaken a test to make it pass; re-read the spec first. Explain any test change in `PROGRESS.md`.
5. Python 3.10+, stdlib only, no pip installs, deterministic (seeded; print the seed on failure).
6. Evidence label for everything is **Modeled** (Phase 2a, pre-approval, DR-23). **Never claim** performance, power, energy, area, thermal, security, or Linux capability. Energy/power fields are **0** or reported as unitless activity counts, never fabricated joules or watts. **Never invent reference numbers** (IPC, energy, area) for any other core; if a number is not in a file you were given or a source you can cite with a URL, leave it empty and say so.
7. Do not edit `docs/architecture/*` or `docs/specifications/*` (proposals go in new files). Do not touch V0/V1 RTL, tests, QEMU, or tag `nul-v1-baseline`. No RTL in this task. No `git push`, `git tag`, `git reset --hard`, `git clean`, `rm -rf` outside `models/`.
8. Git: stay on `phase2a-models`; commit after each green stage as `phase2a: stage N <summary>`. Keep answers short.
9. Run the whole suite after every stage: `python3 -m unittest discover -s models -p "test_*.py" -v` (use `python` on Windows hosts). Earlier tests must stay green.

## Stage 9: Close the Stage 4 gap and the WSL gap
- Raise the fuzz suite to **20,000 iterations** total (seeded, split across the existing fuzz methods and any new ones you add). It must finish in **under 120 s**; if not, profile and optimize the model, not the test.
- Add invariants if missing: no memory access outside the issuing context's windows (instrument `Memory`), no CQ overwrite, exactly one completion per accepted non-suppressed descriptor, `INFLIGHT_COUNT` returns to 0 after drain, sequence/queue indices consistent across 2^32 wrap.
- Try to make the WSL path work (`wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"`). If WSL is unavailable, document the exact Windows command in `models/README.md` and add a `models-test-win` note; do not fake a pass.
- Gate: full suite green, fuzz count and runtime printed, three consecutive identical runs.

## Stage 10: Spec-revision proposal (proposal only, no spec edits)
- Read `models/SPEC_FINDINGS.md`. For each of the High findings (SF-1, SF-2, SF-11, SF-12, SF-13, SF-18) and every Medium finding, write the **exact replacement text** the spec would need, in `docs/reports/SPEC_REVISION_PROPOSAL.md`: file, section, quoted current text, proposed text, and the model/test change required if adopted.
- Preferred designs (justify in one paragraph each, or propose a better one): SF-1 add a completion `status` code for `BAD_CONFIG` and keep 13 reserved; SF-11 define graph-record `status` and `fault_code` within the existing 32 bytes using the `0x1C` reserved word and document the layout; SF-12/SF-13 define numeric enums for graph status and `precision` (including int32) shared by NUL-XE and NUL-D; SF-2 reserved fields: pick one rule (reject with `BAD_VERSION`) and make §4.1/§10/§12 agree; SF-18 make `NUL_XE_SPEC.md` §4.4 and `NXD1_SPEC.md` §8 list the same NXD-1 subset.
- Also add a table "what changes in the models if adopted" (file, function, tests).
- **Gate to apply anything:** do NOT modify the models for the proposal. Leave a section in `PROGRESS.md` titled `AWAITING OWNER APPROVAL: spec revision`. Only if the owner writes the line `APPROVED: spec revision` in `PROGRESS.md` may you implement the model changes (then update tests, re-run, and log). Otherwise stop this stage at the proposal.
- Gate: proposal file exists, covers every High/Medium finding, each with text + model impact.

## Stage 11: Real RISC-V traces
- Detect tools: `which spike riscv64-unknown-elf-gcc riscv64-linux-gnu-gcc qemu-riscv64`. If apt/network is available in WSL, try installing `spike` (package `spike` or from source: `riscv-isa-sim`) and a RISC-V GCC. Paste real command output. **Do not fabricate a trace.**
- If tools are available: build Embench-IoT (clone from the public repo) or small hand-written kernels (matmul, qsort, strlen/memcpy, pointer-chase, a dhrystone-like loop) and run with `spike --log-commits`.
- Write `models/nulp/spike_trace.py`: parse the commit log into the model's trace format: instruction class (alu/mul/div/branch/load/store/other, derived from the RISC-V opcode and funct fields, citing the RISC-V spec), source and destination registers (dependencies via a last-writer table), taken/not-taken for branches, load/store byte addresses and sizes, PC. Include a tiny hand-authored sample log (clearly marked **hand-written, not Spike output**) for unit tests so parser tests run without Spike.
- Tests (>=15): each instruction class, x0 handling (writes ignored, no dependency), branch direction, load/store address and size, malformed lines raise a clear error, 10,000-line performance sanity.
- If no tools can be installed: implement and test the parser on the hand-written sample, write `GAP-n` stating "no Spike available; real traces not produced", and stop this stage there. Say so in the report.
- Gate: parser tests green; real-trace status stated honestly.

## Stage 12: Cache, TLB and branch-predictor models for NUL-P
Extend `models/nulp/` (read `docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md` Part I §3, §5, §9, §14 and cite):
- **Caches:** parametrizable set-associative L1I/L1D/L2/L3 with true LRU (and a tree-PLRU option), 64 B lines, write-back write-allocate, NINE L2 per spec, hit/miss latency from config, MSHR count limiting outstanding misses. Stream/stride prefetcher (configurable degree), counters for useful and useless prefetches.
- **TLB:** L1 I/D TLB, shared L2 TLB, page-walk latency parameter, 4 KiB pages (Sv39), ASID ignored (single address space) with a `GAP-n`.
- **Branch predictor:** bimodal baseline, gshare, and a TAGE-style predictor (>=4 tagged tables with geometric history lengths), plus BTB and RAS. Report misprediction rate (MPKI) per trace.
- Wire these into `nulp_model.py`: load latency now comes from the cache/TLB model using trace addresses; mispredict events come from the predictor on the real branch outcomes. The old probabilistic mode must remain available for synthetic traces.
- Tests (>=40): LRU eviction order, associativity conflict, write-back count, inclusive/NINE behavior, MSHR saturation, prefetcher accuracy on a unit-stride stream, TLB miss counts, bimodal learns a loop branch, gshare beats bimodal on a correlated pattern, TAGE beats gshare on a long-history pattern (construct these patterns explicitly), RAS correct on nested calls, determinism, IPC <= dataflow limit.
- Gate: all green; a short `models/results/STRUCTURES.md` with MPKI and hit rates on the synthetic/real traces, labeled Modeled.

## Stage 13: Calibration harness (no invented references)
- Write `models/nulp/calibrate.py` that takes a **user-supplied** CSV `models/calibration/reference.csv` with columns `core,benchmark,ipc,source_url,node,notes` and compares the model's IPC on matching traces, then reports per-benchmark error and a simple parameter-fit search (grid over ROB/width/latencies within documented bounds) minimizing mean absolute percentage error.
- Create `models/calibration/README.md` explaining how to produce reference numbers by running CVA6 or SonicBOOM in Verilator or from published papers, and the required provenance. **Do not populate `reference.csv` with numbers you cannot cite**; ship it with only the header row and a clearly labeled synthetic self-test file `reference_selftest.csv` (model-vs-model, marked self-test) used only to test the harness.
- Tests (>=8): CSV parsing, missing benchmark, error metric, fit recovers known parameters from self-test data.
- Gate: green; report states that the model is **uncalibrated** until `reference.csv` has real data.

## Stage 14: Activity-count model (energy groundwork, no joules)
- Add per-structure **activity counters** to `nulp_model.py`: instructions fetched/decoded/renamed/issued/committed, ROB reads/writes, IQ wakeups and selects, register-file reads/writes (int/fp), ALU/MUL/LD/ST/BR ops, L1/L2/L3 accesses, TLB accesses, predictor lookups/updates, prefetches, wrong-path stall cycles, idle cycles.
- Write `models/nulp/energy_hooks.py` that multiplies counters by an **energy-per-event table loaded from a file** `models/calibration/energy_table.csv` with columns `structure,event,pJ,source_url,node`. Ship the file with only the header. If the table is empty the hook reports counters only and prints "no energy table; counts only". **Never put numbers in the table yourself.**
- Tests (>=10): counters add up (for example committed == retired instructions, L1 accesses == loads+stores+fetches), the hook with a self-test table gives expected arithmetic, the empty-table path.
- Gate: green; `models/results/ACTIVITY.md` with counters per workload, labeled Modeled.

## Stage 15: Planning documents (no RTL, no code beyond scripts)
Write these as Markdown in `docs/plans/`, each with explicit open questions and **no unsourced claims**:
1. `U19_BUILD_VS_EXTEND.md`: compare starting NUL-P from SonicBOOM, XiangShan, CVA6-extended, or clean-sheet. Use web search if available; for each option record: license (cite URL), language/toolchain, size, maturity, what features NUL-P needs that it has or lacks (use the NUL-P profile in the product architecture), integration risk, and a scored decision matrix with weights you state. Mark every fact you could not verify as **UNVERIFIED**. End with a recommendation and the test that would falsify it.
2. `NXD1_RTL_PLAN.md`: work breakdown for NXD-1 (CVA6-based NUL-R, NUL-E0, simplified NUL-D, NUL-XE, DMA, memories, 4x4 crossbar) in verification-first order: interfaces, testbench using the Python models as references (co-simulation interface design), Verilator flow, lint rules, milestones with exit criteria. Reference `NXD1_SPEC.md`, `VERIFICATION_REQUIREMENTS.md`, CR-22..CR-25.
3. `SKY130_FLOW_PLAN.md`: Yosys + OpenLane (or OpenROAD flow scripts) steps, required inputs, tool versions to pin (state "to be confirmed" if unknown), how area/timing evidence will close CR-25, and the exact commands to check tool availability on this machine (run them and paste results).
- Gate: three files exist; every external fact has a URL or the word UNVERIFIED.

## Final quality gate (after stage 15)
- Run the full suite 3 times; paste test count and runtime.
- `python3 -m py_compile` all files (and `pyflakes` if available).
- Update `models/COVERAGE.md` for new rows (fuzz invariants, parser, cache/TLB/predictor, calibration, activity).
- `git status` and `git diff --stat` against the Stage 8 commit: only `models/`, `docs/reports/SPEC_REVISION_PROPOSAL.md`, `docs/plans/*`, and appended lines in `docs/STATUS.md` / `docs/TODO.md` may differ.
- Append to `docs/STATUS.md` a "Phase 2a continuation" section (what exists, what is uncalibrated, what is blocked) and tick the matching lines in `docs/TODO.md`. Evidence label: Modeled; no performance, power, area, thermal or security claim.

## Final report format
1. Stage table (stage, commit, tests passed/total).
2. Totals: tests, fuzz iterations, runtime.
3. What is blocked and why (tools missing, approval pending, no reference data). Be explicit.
4. Top 5 risks for the next phase.
5. Exact commands to reproduce.

Begin with Stage 9.
