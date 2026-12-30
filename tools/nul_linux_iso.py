#!/usr/bin/env python3
"""NUL-Linux / NUL-BSD installable-style ISO: build it, or boot a kernel from one.

  python3 tools/nul_linux_iso.py build [--out iso/nul-linux-0.1.iso]    kernels (NUL-ELF) + boot notes in an ISO 9660 image
  python3 tools/nul_linux_iso.py boot  iso/nul-linux-0.1.iso [nulinux|nubsd]   read the kernel from the ISO and boot it on the reference simulator

This is NOT a Linux distribution: NUL-Linux is our own kernel with a Linux-style system-call interface, written from scratch for NUL-ISA
(docs/architecture/NUL_UNIX_OS.md). Programs built for x86, ARM or RISC-V, and the real Linux kernel, cannot run on NUL-ISA. The ISO
carries two kernels (each with its userland initrd compiled in) so either can be started by whatever loader or simulator reads the ISO.
Needs: python3, `pip install pycdlib`."""
import io, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT + "/tools", ROOT + "/isa"]
import mkos, nulelf, nulisa as N

VERSION = "0.1"
FILES = {"nulinux": "/BOOT/NULINUX.ELF;1", "nubsd": "/BOOT/NUBSD.ELF;1"}
README = """NUL-Linux {v} and NUL-BSD {v} test ISO (architecture NUL-ISA, core NUL-N1)

BOOT/NULINUX.ELF  kernel with Linux-style system calls (own from-scratch kernel, initrd compiled in)
BOOT/NUBSD.ELF    kernel with BSD-style system calls (own from-scratch kernel, initrd compiled in)

Each kernel is a NUL-ELF file: code loads at 0x80000000, data at 0x80010000, entry _start, 1 MiB RAM.
Boot on the reference simulator:   python3 tools/nul_linux_iso.py boot <this iso> nulinux
The console is the word buffer at 0x80038000 (read out by the tool). Login-less: init starts the shell `sh` (pipes, redirection,
ls cat echo wc grep rm uname). It is not the Linux kernel and cannot run Linux programs.
"""


def build(out):
    import pycdlib
    iso = pycdlib.PyCdlib(); iso.new(interchange_level=1, vol_ident="NUL_LINUX", sys_ident="NUL"); iso.add_directory("/BOOT")
    info = []
    for osn, path in FILES.items():
        prog = mkos.build_kernel(osn)
        elf = nulelf.to_elf(prog, entry_sym="_start")
        iso.add_fp(io.BytesIO(elf), len(elf), path); info.append((osn, len(prog.words), len(prog.data), len(elf)))
    r = README.format(v=VERSION).encode(); iso.add_fp(io.BytesIO(r), len(r), "/README.TXT;1")
    buf = io.BytesIO(); iso.write_fp(buf); iso.close()
    data = bytearray(buf.getvalue())
    for off in (813, 830): data[16 * 2048 + off:16 * 2048 + off + 17] = b"2026123000000000" + b"\0"     # fixed volume dates: reproducible
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "wb").write(data)
    for osn, w, d, n in info: print(f"  {osn:8} {w} instructions, {d} data bytes, ELF {n} bytes")
    print(f"wrote {out} ({len(data)} bytes)")


def read_kernel(iso_path, osn):
    import pycdlib
    iso = pycdlib.PyCdlib(); iso.open(iso_path); b = io.BytesIO(); iso.get_file_from_iso_fp(b, iso_path=FILES[osn]); iso.close()
    return nulelf.load_elf(b.getvalue())


def boot(iso_path, osn, limit=80_000_000):
    words, data, entry = read_kernel(iso_path, osn)
    c = N.Core(words, data, ram_size=mkos.RAM)
    while not c.halted and c.n < limit: c.step()
    chars, i = [], 0
    while True:
        w = int.from_bytes(c.mem[mkos.CONS - N.BASE + 4 * i:mkos.CONS - N.BASE + 4 * i + 4], "little")
        if not w: break
        chars.append(chr(w)); i += 1
    return "".join(chars), c


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]:
        build(a[a.index("--out") + 1] if "--out" in a else ROOT + f"/iso/nul-linux-{VERSION}.iso")
    elif a[:1] == ["boot"] and len(a) >= 2:
        out, c = boot(a[1], a[2] if len(a) > 2 else "nulinux"); print(out); print(f"-- halted={c.halted} instructions={c.n} traps={c.traps}")
    else: sys.exit(__doc__)
