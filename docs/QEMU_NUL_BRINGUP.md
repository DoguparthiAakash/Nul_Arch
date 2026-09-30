# NUL on QEMU: bring-up scope

QEMU is being extended with a TCG CPU target for NUL CISC V0. Its first board,
`nul32-sim`, exists to run NUL software against a simple system model and to
compare software behavior with the RTL/ISS. It is not a cycle-accurate or
power/thermal model of the RTL.

## Initial board contract

- One 32-bit NUL CPU, 16 MiB of RAM starting at address zero.
- `-kernel` accepts a flat raw NUL program loaded at address zero.
- The test board maps a 32-bit test-exit register at `0x10000000`; writing one
  reports success, any other value reports failure.
- Unsupported instructions produce a failing QEMU guest exit.
- The QEMU executable target is named `qemu-system-nul32` because Windows
  reserves the path component `nul`.

Build the QEMU target in WSL from `Nul_Cpu/qemu-upstream` after installing
QEMU's build dependencies:

```sh
./configure --target-list=nul32-softmmu --disable-docs --disable-gtk \
  --disable-sdl --disable-vnc --disable-slirp --disable-tools \
  --disable-guest-agent --disable-werror
ninja -C build qemu-system-nul32
```

From the repository root, `make qemu-test` builds the target if needed and runs
the directed success and illegal-instruction programs.

## Linux compatibility

A Linux ISO is not a generic operating-system image. Its bootloader, kernel,
and userspace binaries target a specific processor architecture and firmware
interface. An ARM or x86 ISO cannot execute on NUL just because QEMU can load
its files.

The current board and ISA are also short of the interfaces a Linux kernel
expects. NUL V0 has no privilege levels, recoverable exception/trap vectors,
interrupt controller, timer, CSR set, virtual-memory unit, or Linux ABI. The
QEMU board currently has no firmware, serial console, storage, or device tree.
There is not yet a C compiler/binutils backend that emits NUL binaries.

The next OS-enablement milestones are:

1. Specify NUL privilege, exception/interrupt, timer, CSR, memory-protection,
   and ABI behavior. Decide whether the first Linux target is a constrained
   NOMMU profile or a full MMU-capable profile.
2. Implement the specification in RTL and QEMU, with shared tests for traps,
   interrupts, atomics/memory ordering, and page translation where applicable.
3. Bring up an assembler/linker and compiler backend, then a small freestanding
   program and boot monitor.
4. Add QEMU console, timer/interrupt, storage, and firmware/boot loading. Port
   Linux under `arch/nul`, build a kernel and initramfs for NUL, and boot those
   images on `nul32-sim`.
5. Package a NUL-specific bootable ISO only if the chosen firmware/bootloader
   flow uses ISO media. The ISO still needs NUL kernel and userspace binaries.

Until those milestones are complete, QEMU testing is ISA and bare-metal
software validation; it is not evidence that Linux boots on NUL.

## Supplied ISO check (2026-09-30)

`C:\Users\dogup\Downloads\test_iso\linux.iso` is an El Torito BIOS/ISOLINUX
image containing an x86 Linux 2.6.34.14 kernel and an ext2 root image. Attaching
it to `nul32-sim` did not boot a guest. Loading the ISO as a raw NUL image
failed at PC `0x00008008` with an illegal NUL instruction, as expected for x86
boot data. Booting this image requires an x86 CPU model; it cannot validate
Linux on the NUL CPU.
