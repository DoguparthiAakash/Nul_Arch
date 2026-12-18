# isa/
- `nulisa.py` assembler, encoder/decoder, reference simulator (`Core`). Spec: `docs/architecture/NUL_ISA.md`.
- `nul2rv.py` NUL-ISA to RV32IM+Zbb translator (for QEMU), `dump_wrap.S` register/RAM dump over the QEMU UART.
- `cosim.py` ISS vs QEMU vs Python oracle. `compare_counts.py` instruction-count comparison (indicative only).
- `programs/*.nul` test programs.
Needs: qemu-system-riscv32, clang, ld.lld, llvm-nm. `python3 isa/cosim.py`.
