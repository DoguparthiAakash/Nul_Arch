#!/usr/bin/env python3
"""NUL ELF32 writer and loader (first piece of the NUL toolchain, see docs/architecture/NUL_ABI.md).

  python3 tools/nulelf.py prog.nul prog.elf     assemble and write an ELF32 executable
  python3 tools/nulelf.py --run prog.elf        load an ELF and run it on the reference simulator

Machine number 0x4E55 is a private value until one is assigned. Two PT_LOAD segments:
code (R+X) at the program base and data (R+W) at the data base. Symbols go in .symtab."""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N

EM_NUL = 0x4E55
PF_X, PF_W, PF_R = 1, 2, 4


def to_elf(prog, base=N.BASE, data_base=N.DATA_BASE, entry_sym="main"):
    text = b"".join(struct.pack("<I", w & 0xFFFFFFFF) for w in prog.words); data = bytes(prog.data)
    syms = [("", 0, 0, 0, 0)]                                    # name, value, size, info, shndx
    for n, i in sorted(prog.labels.items()): syms.append((n, base + 4 * i, 0, 0x12, 1))            # GLOBAL FUNC in .text
    for n, v in sorted(prog.syms.items()):
        if data and data_base <= v < data_base + len(data) + 4: syms.append((n, v, 0, 0x11, 2))   # GLOBAL OBJECT in .data
    strtab = b"\0"; ent = b""
    for n, v, sz, info, sh in syms:
        off = len(strtab) if n else 0
        if n: strtab += n.encode() + b"\0"
        ent += struct.pack("<IIIBBH", off, v, sz, info, 0, sh)
    shstr = b"\0.text\0.data\0.symtab\0.strtab\0.shstrtab\0"
    nm = lambda s: shstr.index(b"\0" + s.encode() + b"\0") + 1
    ehsz, phsz, shsz = 52, 32, 40
    off_text = 0x100; off_data = off_text + len(text); off_data += (-off_data) % 4
    off_sym = off_data + len(data); off_sym += (-off_sym) % 4
    off_str = off_sym + len(ent); off_shs = off_str + len(strtab); off_sh = off_shs + len(shstr); off_sh += (-off_sh) % 4
    entry = base + 4 * prog.labels[entry_sym] if entry_sym in prog.labels else base
    eh = b"\x7fELF" + bytes([1, 1, 1, 0]) + b"\0" * 8 + struct.pack("<HHIIIIIHHHHHH", 2, EM_NUL, 1, entry, ehsz, off_sh, 0, ehsz, phsz, 2, shsz, 6, 5)
    ph = struct.pack("<8I", 1, off_text, base, base, len(text), len(text), PF_R | PF_X, 4)
    bss = getattr(prog, "bss", 0)
    ph += struct.pack("<8I", 1, off_data, data_base, data_base, len(data), len(data) + bss, PF_R | PF_W, 4)
    sh = lambda *a: struct.pack("<10I", *a)
    shdrs = sh(0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    shdrs += sh(nm(".text"), 1, 6, base, off_text, len(text), 0, 0, 4, 0)
    shdrs += sh(nm(".data"), 1, 3, data_base, off_data, len(data), 0, 0, 4, 0)
    shdrs += sh(nm(".symtab"), 2, 0, 0, off_sym, len(ent), 4, 1, 4, 16)
    shdrs += sh(nm(".strtab"), 3, 0, 0, off_str, len(strtab), 0, 0, 1, 0)
    shdrs += sh(nm(".shstrtab"), 3, 0, 0, off_shs, len(shstr), 0, 0, 1, 0)
    out = bytearray(eh + ph); out += b"\0" * (off_text - len(out)); out += text; out += b"\0" * (off_data - len(out)); out += data
    out += b"\0" * (off_sym - len(out)); out += ent + strtab + shstr; out += b"\0" * (off_sh - len(out)); out += shdrs
    return bytes(out)


def load_elf(b):
    """-> (words, data, entry). Rejects anything that is not a NUL executable."""
    assert b[:4] == b"\x7fELF" and b[4] == 1 and b[5] == 1, "not a 32-bit little-endian ELF"
    e_type, e_machine, _, entry, phoff, shoff, _, _, phentsize, phnum = struct.unpack("<HHIIIIIHHH", b[16:46])
    assert e_machine == EM_NUL, "not a NUL executable (machine 0x%X)" % e_machine
    words, data = [], b""
    for i in range(phnum):
        t, off, va, pa, fsz, msz, fl, al = struct.unpack("<8I", b[phoff + i * 32:phoff + i * 32 + 32])
        if t != 1: continue
        seg = b[off:off + fsz]
        if fl & PF_X:
            assert va == N.BASE, "code must load at the program base"; words = list(struct.unpack("<%dI" % (len(seg) // 4), seg))
        else:
            assert va == N.DATA_BASE, "data must load at the data base"; data = seg + bytes(msz - fsz)      # .bss: zero-filled up to memsz
    return words, data, entry


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--run":
        w, d, e = load_elf(open(a[1], "rb").read()); c = N.Core(w, d)
        while not c.halted and c.n < 50_000_000: c.step()
        print(f"halted after {c.n} instructions; r1 = {c.r[1] if hasattr(c, 'r') else '?'}"); sys.exit(0)
    if len(a) != 2: sys.exit(__doc__)
    p = nulasm.assemble(open(a[0]).read(), a[0]); open(a[1], "wb").write(to_elf(p)); print(f"wrote {a[1]}: {len(p.words)} instructions, {len(p.data)} data bytes")
