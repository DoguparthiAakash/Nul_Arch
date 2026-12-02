# NUL V0/V1 reproducible baseline

Updated 2026-12-02.

This document defines the frozen reference behavior that NUL-X work must not
break. It is a working-tree baseline until the V1 changes are committed and
tagged.

## 1. Baseline identity

| Item | Value |
| --- | --- |
| Repository | `E:\Nul_Arch` |
| Branch | `main` |
| Last commit | `6c2fc0d` (`Updates`) |
| V0 core | `Nul_Cpu/rtl/nul_core_top.v` |
| V1 core | `Nul_Cpu/rtl/nul_core_v1.v` |
| V1 map | `Nul_Cpu/rtl/nul_decode_map.v` |
| V0 SoC | `Nul_Cpu/tb/nul_soc.v` |
| V1 SoC | `Nul_Cpu/tb/nul_soc_v1.v` |
| Harness | `Nul_Cpu/tb/nul_harness.cpp` |
| Assembler | `Nul_Cpu/tb/nul_asm.py` |
| ISS | `Nul_Cpu/tb/nul_iss.py` |
| Programs | `Nul_Cpu/tb/programs/` |
| QEMU model | `Nul_Cpu/qemu-upstream`, branch `nul-cisc-v0`, V0 only |

The working tree also contains the V1 implementation, V1 tests, and the
documentation added for this audit. They are **not yet committed**. A baseline
tag is required before NUL-X changes.

## 2. Toolchain

Validated environment:

| Tool | Version |
| --- | --- |
| WSL Linux | Debian-based, kernel 6.18 |
| Verilator | 5.032 |
| Python | 3.13.5 |
| GNU g++ | 14.2.0 |
| GNU Make | 4.4.1 |
| QEMU | 11.1.50 (`qemu-system-nul32`) |

Verilator is not installed system-wide. The Makefile checks
`$(HOME)/.local/codex-tools/verilator/usr/bin/verilator` first. To recreate it:

```sh
mkdir -p ~/.local/codex-tools
cd /tmp
apt-get download verilator
mkdir -p ~/.local/codex-tools/verilator
dpkg-deb -x /tmp/verilator_*.deb ~/.local/codex-tools/verilator
```

Yosys, OpenROAD, KLayout, Magic, Netgen, OpenLane, Icarus Verilog, GTKWave,
cocotb, and SymbiYosys are **not installed**. They are not needed for the
functional baseline.

## 3. Reproduction commands

From the repository root:

```sh
wsl -e bash -lc 'cd /mnt/e/Nul_Arch && make lint lint-v1 test-all compare'
wsl -e bash -lc 'cd /mnt/e/Nul_Arch && make qemu-test'
```

If the Verilator fallback is not available:

```sh
wsl -e bash -lc 'cd /mnt/e/Nul_Arch && \
  make VERILATOR=$HOME/.local/codex-tools/verilator/usr/bin/verilator \
       PYTHON=python3 lint lint-v1 test-all compare'
```

## 4. Expected results

### Lint

`make lint` and `make lint-v1` must complete without Verilator `-Wall` errors
or warnings. The current baseline is clean.

### V0 directed test

`make test`:

- runs `smoke.nul` through the V0 RTL with periodic instruction and data
  backpressure,
- compares the retired trace against the Python ISS,
- requires **105 matching instruction commits**,
- requires `tohost=1`,
- runs `illegal.nul` and requires rejection after **3 cycles**.

### V1 directed test

`make test-v1`:

- runs `smoke_v1.nul` and compares **83 matching instruction commits**,
- runs the unchanged V0 `smoke.nul` and compares **105 matching commits**,
- rejects the illegal program after **3 cycles**.

### Cycle comparison

`make compare`:

| Image | V0 cycles | V1 cycles | Reduction |
| --- | ---: | ---: | ---: |
| `smoke.hex` | 243 | 220 | 23 (9.5%) |
| `bench_alu.hex` | 139 | 93 | 46 (33.1%) |

These are simulation cycles, not synthesis timing or energy. The ALU image
uses only V0 instructions, so its difference isolates front-end overlap.

### QEMU V0 smoke

`make qemu-test`:

- loads a flat NUL image at address zero,
- passes arithmetic, `CMP`/`JCC`, `LDIL`, and `tohost` exit,
- rejects one illegal instruction.

QEMU is an ISA/software model, not a cycle, power, or thermal model. It does
not implement V1.

## 5. Test matrix

| Area | V0 | V1 | QEMU |
| --- | --- | --- | --- |
| Arithmetic and logic | Directed + ISS | Directed + ISS | Smoke |
| Shifts and flags | Directed + ISS | Directed + ISS | Partial |
| Byte/half/word memory | Directed + ISS | Directed + ISS | Smoke |
| Unaligned access rejection | Directed | Directed | Not covered |
| Stack and calls | Directed + ISS | Directed + ISS | Not covered |
| Fused compare/branch | N/A | Directed + ISS | N/A |
| Indexed load/store | N/A | Directed + ISS | N/A |
| Memory read-modify-write | `ADDM` | `ADDM`, `RMEM` | `ADDM` not covered |
| `LEA`, `CMOV` | N/A | Directed + ISS | N/A |
| Two-word `LDIL` | Directed + ISS | Directed + ISS | Smoke |
| Two-word `CMPBRL` | N/A | Directed + ISS | N/A |
| Illegal opcode | Directed | Directed | Smoke |
| Backpressure | Periodic | Periodic | N/A |
| Randomized equivalence | Not present | Not present | Not present |
| Formal verification | Not present | Not present | N/A |
| Coverage counters | Not present | Not present | Not present |
| Synthesis/STA/power | Not present | Not present | N/A |
| Gate-level/post-layout | Not present | Not present | N/A |

## 6. Baseline behavior contract

NUL-X work must preserve:

1. Every V0 opcode, encoding, flag rule, and memory effect.
2. The V1 additions and their documented semantics.
3. The two-word `LDIL` and `CMPBRL` PC rules.
4. The `valid && ready` handshake and stable request fields while waiting.
5. The illegal-instruction halt behavior for the baseline.
6. The trace record format used by the ISS comparator.
7. The existing Makefile targets and test programs.

Changes to any of these require:

- an updated ISA document,
- an updated ISS,
- a new or updated directed test,
- a regenerated RTL/ISS comparison,
- a recorded decision in [DECISIONS.md](DECISIONS.md).

## 7. What the baseline does not prove

The baseline does not prove:

- synthesizability of a chip top,
- timing closure at any clock frequency,
- area, power, energy, or thermal behavior,
- general performance or IPC,
- correctness under randomized or formal exploration,
- security, privilege separation, or memory protection,
- Linux or compiler compatibility,
- manufacturability or silicon operation.

Those require the NUL-X program and its own evidence gates.

## 8. Freeze procedure

Recommended before NUL-X implementation:

1. Review the V1 diff.
2. Remove generated build outputs from version control or ignore them.
3. Commit the V1 RTL, tests, and documentation.
4. Tag the commit `nul-v1-baseline`.
5. Record the tag in this document and in [STATUS.md](STATUS.md).
6. Keep V0/V1 Makefile targets working for the life of the NUL-X program.

The tag is not created by this audit. It requires an explicit commit action.
