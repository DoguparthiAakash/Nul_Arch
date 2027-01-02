#!/usr/bin/env python3
"""Build and boot the two from-scratch NUL kernels (NUL-Linux, NUL-BSD) on the reference simulator.

  python3 tools/mkos.py nulinux --run        build and boot, print the console
  python3 tools/mkos.py nubsd --run
Each OS = HAL (os/hal) + Unix kernel library (os/kern) + personality (os/<os>) + userland (os/userland, shared sources, own libc layer per OS).
User programs are linked at 0x00400000 (text) and 0x00500000 (data) and packed with files into an initial RAM file system compiled into the kernel."""
import os, sys, struct, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulasm, nuld, nucc, nulisa as N
UTEXT, UDATA, CONS, RAM = 0x00400000, 0x00500000, 0x80038000, 0x100000
PROGS = "devtest sh echo cat ls wc grep hello segv forktest forkmax pingpong heap rm uname spin evil".split()
DEVS = ["/dev/null", "/dev/zero", "/dev/console", "/dev/tty"]


def asm_obj(path): return nuld.write_object(nulasm.assemble_object(open(path).read(), os.path.basename(path)))


def build_user(osn, name, cache, src=None):
    d = f"{ROOT}/os/{osn}"; inc = [d, f"{ROOT}/os/userland"]
    if "lib" not in cache: cache["lib"] = [nucc.compile_c(f"{ROOT}/os/userland/ucommon.c", [], inc), nucc.compile_c(f"{d}/ulib.c", [], inc), asm_obj(f"{d}/ucrt0.nul")]
    src = src or f"{ROOT}/os/userland/{name}.c"
    objs = [cache["lib"][2], nucc.compile_c(src, [], inc), cache["lib"][0], cache["lib"][1]]
    return nuld.link(objs, "_start", base=UTEXT, data_base=UDATA)


def pad(b, n=4): return b + b"\0" * (-len(b) % n)


def record(name, kind, a=0, b=0, c=0, d=0, payload=b""):
    nm = name.encode(); assert len(nm) < 16, name
    return struct.pack("<4I5I", *struct.unpack("<4I", nm.ljust(16, b"\0")), kind, a, b, c, d) + pad(payload)


def initrd(osn, extra_files=None):
    cache, out = {}, b""
    progs = [("/bin/" + p, p) for p in PROGS] + [("/sbin/init", "init")]
    for path, p in progs:
        prog = build_user(osn, p, cache)
        text = struct.pack("<%dI" % len(prog.words), *prog.words)
        assert prog.map["_start"] == UTEXT, "crt0 must come first"
        out += record(path, 2, prog.map["_start"] - UTEXT, len(text), len(prog.data), prog.bss, text + pad(prog.data))
    own = f"{ROOT}/os/{osn}"
    for path, p in (("/bin/sysctl", f"{own}/sysctl.c"),):
        if os.path.exists(p):
            prog = build_user(osn, "sysctl", cache, p); text = struct.pack("<%dI" % len(prog.words), *prog.words)
            out += record(path, 2, 0, len(text), len(prog.data), prog.bss, text + pad(prog.data))
    files = {"/etc/rc": open(f"{own}/rc").read(), "/etc/motd": open(f"{own}/motd").read()}
    files.update(extra_files or {})
    for path, s in files.items(): out += record(path, 1, len(s), payload=s.encode())
    for d in DEVS: out += record(d, 1, 0)
    return out + b"\0" * 36                                   # terminator record (name word 0 = 0)


def build_kernel(osn, extra_files=None):
    import tempfile
    blob = initrd(osn, extra_files); words = struct.unpack("<%dI" % (len(blob) // 4), blob)
    inc = [f"{ROOT}/os/{osn}", f"{ROOT}/os/kern"]
    with tempfile.TemporaryDirectory() as td:
        open(f"{td}/initrd.c", "w").write("int initrd[%d] = {%s};\n" % (len(words), ",".join(str(w) for w in words)))
        objs = [asm_obj(f"{ROOT}/os/hal/hal.nul")] + [nucc.compile_c(f, [], inc) for f in (f"{ROOT}/os/hal/kvm.c", f"{ROOT}/os/hal/drv.c", f"{ROOT}/os/kern/kern.c", f"{ROOT}/os/{osn}/os.c", f"{td}/initrd.c")]
    prog = nuld.link(objs, "_start")
    assert len(prog.words) * 4 <= N.DATA_BASE - N.BASE, "kernel text too big"
    return prog


def boot(osn, limit=80_000_000, extra_files=None, prog=None, nxd1=False):
    prog = prog or build_kernel(osn, extra_files)
    c = N.Core(prog.words, prog.data, ram_size=RAM)
    if nxd1:                                              # the NXD-1 peripherals are present: flag word for the kernel + device model
        import nxd1_dev
        c.mem[0x80037FF0 - N.BASE:0x80037FF0 - N.BASE + 4] = (0x4E584431).to_bytes(4, 'little'); c.mmio = nxd1_dev.Nxd1Devices(c)
    while not c.halted and c.n < limit: c.step()
    chars, i = [], 0
    while True:
        w = int.from_bytes(c.mem[CONS - N.BASE + 4 * i:CONS - N.BASE + 4 * i + 4], "little")
        if not w: break
        chars.append(chr(w)); i += 1
    return "".join(chars), c, prog


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("os", choices=["nulinux", "nubsd"]); ap.add_argument("--run", action="store_true"); a = ap.parse_args()
    prog = build_kernel(a.os)
    print(f"{a.os}: kernel {len(prog.words)} instructions ({4 * len(prog.words)} bytes), data {len(prog.data)} bytes")
    if a.run:
        out, c, _ = boot(a.os, prog=prog); print(out); print(f"-- halted={c.halted} instructions={c.n} traps={c.traps} page walks={c.walks}")
