# Architecture decisions

## 2026-09-30: Replace the RISC-V baseline with NUL CISC V0

- The active baseline ISA is the independent NUL CISC V0 described in [NUL_ISA_V0.md](NUL_ISA_V0.md). The previous RISC-V-oriented decoder/core is not the active architecture.
- Use eight 32-bit general registers and a two-address instruction model. `R7` is the stack pointer by convention; `R0` is writable.
- Keep the first implementation single-issue and microsequenced. The core performs no speculative fetch, has no branch predictor, and sends memory requests only for explicit loads/stores or stack operations. This removes pipeline forwarding and flush complexity from the bring-up baseline.
- Use 32-bit base instruction words and a 64-bit `LDIL` form. PC-relative displacements are scaled in words. This gives extended immediates and memory operands without a variable-byte fetch boundary in V0.
- Use a ready/valid request interface where data transfers on `valid && ready`; the flat test RAM responds in the same cycle. A request stays asserted with stable fields until accepted.
- Use synchronous enables and ALU operand isolation. Do not create a derived gated clock. The core has no cache in V0, so it cannot cause cache tag/data-array activity.
- Reserve opcodes `70`-`7F` for future NUL-specific extensions. Do not reuse another ISA's custom opcode slots.
- Baseline misalignment and illegal-instruction behavior is sticky `illegal_instr` plus halt. A trap vector, interrupts, and recovery are deferred until the execution baseline is stable.

## Evidence limits

These are design choices intended to reduce unnecessary switching and implementation area. They do not establish lower energy, lower temperature, higher throughput, or an ARM replacement. Those claims require a synthesizable implementation, comparable process/clock constraints, representative software, and power/performance/thermal measurements. The microsequenced baseline is selected for correctness and low activity first; its one-instruction-at-a-time execution may reduce throughput compared with a pipelined ARM core.

## 2026-09-30: QEMU is a software execution model for NUL

- Keep the QEMU port in its own upstream checkout at `Nul_Cpu/qemu-upstream`, on branch `nul-cisc-v0`; do not vendor the full QEMU tree into the NUL RTL commit.
- Implement the custom CPU as a TCG system-emulation target. QEMU validates instruction/software behavior; it does not model NUL RTL cycle timing, switching activity, power, or temperature.
- Name the QEMU target `nul32` and the initial machine `nul32-sim`. Windows reserves `nul` as a device path, so the longer build-target name keeps the QEMU source editable in this workspace.
- The bring-up machine loads a flat NUL image at address zero, maps RAM from zero, and provides a test-exit MMIO register at `0x10000000`. This is a development board contract, not a Linux boot ABI.
- A stock ARM or x86 Linux ISO is not compatible with NUL. Linux needs a NUL compiler/toolchain, a kernel architecture port and a NUL boot protocol; a bootable ISO can be packaged after those pieces exist.
- NUL V0 lacks privilege levels, recoverable traps, interrupts, CSRs, and virtual memory. Select and document these in a later privileged-architecture spec before attempting a standard Linux kernel port.
