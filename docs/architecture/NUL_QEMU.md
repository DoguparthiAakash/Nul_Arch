# Running NUL images: `emu`, `nul-qemu` and a real QEMU target

Status: **Specified** (plan) plus two **Implemented** front ends over the NUL-N1 reference simulator.

## What exists

| Command | What it does |
|---|---|
| `./emu fetch / run / probe` | Downloads test ISOs from GitHub releases, runs C or assembly programs and NUL-OS ISOs, and says why a foreign ISO cannot run. |
| `tools/nul-qemu -cdrom X.iso -nographic -icount` | The same simulator with QEMU's option names (`-machine nul-virt -cpu nul-n1 -cdrom -kernel -nographic -icount -d`). |

Both run **NUL-ISA only**. Linux, Windows, BSD and other systems built for x86, ARM or RISC-V cannot run on them, in QEMU or anywhere else, until they are recompiled for NUL.

## The `nul-virt` machine (what a QEMU target must model)

- CPU: NUL-ISA v0.1 with Zlp, Zdiv, Zbi and Zpriv (`NUL_PRIV.md`), 32 registers.
- RAM: 256 KiB at 0x80000000 (a QEMU machine would make this larger once paging exists in hardware).
- Console: two ring buffers in RAM (output at 0x80039000, input at 0x8003A000, 512 slots each); no interrupts.
- Timer: `time` and `timecmp` control registers.
- Boot: NUL-OS image (`NULI` format) copied to RAM; repository blob at 0x8003B000.

## A real QEMU target (not started)

QEMU runs a new CPU by translating its instructions to host code (TCG). A target needs about:
1. `target/nul/`: CPU state, a decoder for the 75 instructions (73 plus Zmm `stm`/`ldm`), translation to TCG ops, exception and CSR handling, MMU walk for NUL-PRIV level 2.
2. `hw/nul/virt.c`: the `nul-virt` machine, with a UART in place of the ring buffers.
3. A Linux `arch/nul` and a device tree (see `NUL_LINUX_PORT.md`).
4. Regression: the same programs must give identical results to the Python and JavaScript simulators and the RTL.

That would give fast execution (the browser simulator runs about 6M instructions per second) and make GDB and a booting kernel practical. It needs the toolchain from `NUL_PACKAGING.md` before it is useful for Linux.
