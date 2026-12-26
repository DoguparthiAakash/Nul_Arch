#!/usr/bin/env python3
"""NUL relocatable objects (ELF32 ET_REL, machine 0x4E55) and the linker.

  python3 tools/nuld.py -c file.nul -o file.o              assemble to an object
  python3 tools/nuld.py a.o b.o -o prog.elf [--map]        link objects into an executable ELF (run with tools/nulelf.py --run)

Relocation types (r_info & 0xFF), formulas use S = symbol address, A = addend, P = address of the patched word:
  1 ABS32   32-bit word in .data: S + A
  2 HI16    low 16 bits of the instruction word (movhi): (S + A) >> 16
  3 LO16    low 16 bits of the instruction word (ori): (S + A) & 0xFFFF
  4 CALL26  26-bit signed word offset in b / bl: (S + A - P) / 4
Format is documented in docs/architecture/NUL_OBJECT.md."""
import argparse, os, struct, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulasm, nulisa as N, nulelf

R_ABS32, R_HI16, R_LO16, R_CALL26 = 1, 2, 3, 4
RT = {"ABS32": 1, "HI16": 2, "LO16": 3, "CALL26": 4}
class LinkError(Exception): pass


def write_object(pr):
    o = pr.obj; text = b"".join(struct.pack("<I", w & 0xFFFFFFFF) for w in pr.words); data = bytes(pr.data)
    names = [("text", n, v) for n, v in sorted(o["textlabels"].items())] + [(sc, n, v) for n, (v, sc) in sorted(o["datalabels"].items())]
    SHN = {"text": 1, "data": 2, "rodata": 3, "bss": 4}
    loc = [x for x in names if x[1] not in o["globals"]]; glob = [x for x in names if x[1] in o["globals"]]
    und = sorted(o["externs"] - {x[1] for x in names})
    syms = [("", 0, 0, 0)]                                                   # name, value, info, shndx
    for k, n, v in loc: syms.append((n, v, 0x02 if k == "text" else 0x01, SHN[k]))
    first_global = len(syms)
    for k, n, v in glob: syms.append((n, v, 0x12 if k == "text" else 0x11, SHN[k]))
    for n in und: syms.append((n, 0, 0x10, 0))
    idx = {s[0]: i for i, s in enumerate(syms) if s[0]}
    strtab = b"\0"; ent = b""
    for n, v, info, sh in syms:
        off = len(strtab) if n else 0
        if n: strtab += n.encode() + b"\0"
        ent += struct.pack("<IIIBBH", off, v, 0, info, 0, sh)
    rel = {"text": b"", "data": b"", "rodata": b""}
    for sec, at, kind, name, add in o["relocs"]:
        if name not in idx: raise LinkError(f"relocation against unknown symbol {name}")
        rel[sec] += struct.pack("<II", 4 * at if sec == "text" else at, idx[name] << 8 | RT[kind])
        if add: rel[sec] = rel[sec]                                              # addends live in the section (REL), see below
    # REL has no addend field: keep the addend in the patched place (instruction immediate / data word), as ELF REL does
    text = bytearray(text); data = bytearray(data); rod = bytearray(o["rodata"]); buf = {"data": data, "rodata": rod}
    for sec, at, kind, name, add in o["relocs"]:
        if add == 0: continue
        if sec != "text": buf[sec][at:at + 4] = (add & 0xFFFFFFFF).to_bytes(4, "little")
        else:
            if kind == "CALL26": raise LinkError("call with addend is not supported")
            w = struct.unpack_from("<I", text, 4 * at)[0] & 0xFFFF0000; struct.pack_into("<I", text, 4 * at, w | (add & 0xFFFF))      # addend, low half of the field (HI/LO ignore it unless nonzero, see apply())
    shstr = b"\0.text\0.data\0.rodata\0.bss\0.symtab\0.strtab\0.shstrtab\0.rel.text\0.rel.data\0.rel.rodata\0"
    nm = lambda s: shstr.index(b"\0" + s.encode() + b"\0") + 1
    parts = [(".text", bytes(text)), (".data", bytes(data)), (".rodata", bytes(rod)), (".bss", b""), (".symtab", ent), (".strtab", strtab), (".shstrtab", shstr), (".rel.text", rel["text"]), (".rel.data", rel["data"]), (".rel.rodata", rel["rodata"])]
    body = bytearray(b"\0" * 52); offs = []
    for _, b in parts:
        body += b"\0" * (-len(body) % 4); offs.append(len(body)); body += b
    body += b"\0" * (-len(body) % 4); shoff = len(body)
    sh = lambda *a: struct.pack("<10I", *a)
    shd = sh(*[0] * 10)
    typ = [1, 1, 1, 8, 2, 3, 3, 9, 9, 9]; flg = [6, 3, 2, 3, 0, 0, 0, 0x40, 0x40, 0x40]; link = [0, 0, 0, 0, 6, 0, 0, 5, 5, 5]; info = [0, 0, 0, 0, first_global, 0, 0, 1, 2, 3]; esz = [0, 0, 0, 0, 16, 0, 0, 8, 8, 8]
    for i, (n, b) in enumerate(parts): shd += sh(nm(n), typ[i], flg[i], 0, offs[i], o["bss"] if n == ".bss" else len(b), link[i], info[i], 4, esz[i])
    eh = b"\x7fELF" + bytes([1, 1, 1, 0]) + b"\0" * 8 + struct.pack("<HHIIIIIHHHHHH", 1, nulelf.EM_NUL, 1, 0, 0, shoff, 0, 52, 0, 0, 40, 11, 7)
    body[:52] = eh
    return bytes(body) + shd


def read_object(b):
    assert b[:4] == b"\x7fELF" and struct.unpack_from("<H", b, 16)[0] == 1, "not a relocatable ELF"
    assert struct.unpack_from("<H", b, 18)[0] == nulelf.EM_NUL, "not a NUL object"
    shoff, = struct.unpack_from("<I", b, 32); shnum, shstrndx = struct.unpack_from("<HH", b, 48)
    sec = [struct.unpack_from("<10I", b, shoff + 40 * i) for i in range(shnum)]
    name = lambda s: b[sec[shstrndx][4] + s[0]:].split(b"\0")[0].decode()
    by = {name(s): s for s in sec[1:]}; get = lambda n: b[by[n][4]:by[n][4] + by[n][5]]
    strtab = get(".strtab"); sy = get(".symtab"); syms = []
    for i in range(0, len(sy), 16):
        no, v, sz, inf, _, shn = struct.unpack_from("<IIIBBH", sy, i); syms.append((strtab[no:].split(b"\0")[0].decode(), v, inf >> 4, shn))
    rels = []
    for secn, key in ((".rel.text", "text"), (".rel.data", "data"), (".rel.rodata", "rodata")):
        r = get(secn)
        for i in range(0, len(r), 8):
            off, inf = struct.unpack_from("<II", r, i); rels.append((key, off, inf & 0xFF, syms[inf >> 8]))
    return dict(text=bytearray(get(".text")), data=bytearray(get(".data")), rodata=bytearray(get(".rodata")), bss=by[".bss"][5], syms=syms, rels=rels)


def link(objects, entry="main", base=N.BASE, data_base=N.DATA_BASE):
    """Layout: code of all objects from `base`, then all .rodata (inside the code segment); .data of all objects from `data_base`, then .bss."""
    objs = [read_object(o) for o in objects]
    pad = lambda n: n + (-n % 4)
    toff, roff, doff, boff, t, r, d, z = [], [], [], [], 0, 0, 0, 0
    for o in objs:
        toff.append(t); t += len(o["text"])
        roff.append(r); r += pad(len(o["rodata"]))
        doff.append(d); d += pad(len(o["data"]))
        boff.append(z); z += pad(o["bss"])
    rbase = base + t; zbase = data_base + d
    start = {1: lambda k: base + toff[k], 2: lambda k: data_base + doff[k], 3: lambda k: rbase + roff[k], 4: lambda k: zbase + boff[k]}
    glob = {}
    for k, o in enumerate(objs):                                                   # global definitions
        for n, v, bind, shn in o["syms"][1:]:
            if bind == 1 and shn in start:
                if n in glob: raise LinkError(f"duplicate definition of {n!r}")
                glob[n] = start[shn](k) + v
    def addr(k, sym):
        n, v, bind, shn = sym
        if shn in start: return start[shn](k) + v
        if n not in glob: raise LinkError(f"undefined symbol {n!r}")
        return glob[n]
    text = bytearray(t + r); data = bytearray(d)
    for k, o in enumerate(objs):
        text[toff[k]:toff[k] + len(o["text"])] = o["text"]; data[doff[k]:doff[k] + len(o["data"])] = o["data"]
        text[t + roff[k]:t + roff[k] + len(o["rodata"])] = o["rodata"]
    for k, o in enumerate(objs):
        for sec, off, typ, sym in o["rels"]:
            S = addr(k, sym)
            if sec != "text":
                buf, at = (data, doff[k] + off) if sec == "data" else (text, t + roff[k] + off)
                A = struct.unpack_from("<I", buf, at)[0]; struct.pack_into("<I", buf, at, (S + A) & 0xFFFFFFFF); continue
            at = toff[k] + off; P = base + at; w = struct.unpack_from("<I", text, at)[0]
            if typ == R_CALL26:
                dist = S - P
                if dist % 4: raise LinkError("call target not word aligned")
                q = dist // 4
                if not -(1 << 25) <= q < (1 << 25): raise LinkError(f"call to {sym[0]!r} out of range")
                w = (w & 0xFC000000) | (q & 0x3FFFFFF)
            elif typ in (R_HI16, R_LO16):
                s16 = lambda x: x - 0x10000 if x & 0x8000 else x
                if typ == R_HI16:                                  # the pair shares one addend, kept in the LO16 word that follows
                    A = s16(struct.unpack_from("<I", text, at + 4)[0] & 0xFFFF); v = ((S + A) & 0xFFFFFFFF) >> 16
                else: A = s16(w & 0xFFFF); v = (S + A) & 0xFFFF
                w = (w & 0xFFFF0000) | v
            else: raise LinkError(f"unknown relocation type {typ}")
            struct.pack_into("<I", text, at, w)
    if entry not in glob: raise LinkError(f"entry symbol {entry!r} is not defined")
    words = list(struct.unpack("<%dI" % (len(text) // 4), bytes(text)))
    labels = {n: (a - base) // 4 for n, a in glob.items() if base <= a < base + t}
    ds = {n: a for n, a in glob.items() if a >= data_base}
    return types.SimpleNamespace(words=words, data=bytes(data), bss=z, labels=labels, syms=ds, map=glob)


def main(argv=None):
    ap = argparse.ArgumentParser(description="NUL assembler driver and linker"); ap.add_argument("files", nargs="+"); ap.add_argument("-c", action="store_true", help="assemble to an object")
    ap.add_argument("-o", required=True); ap.add_argument("-e", "--entry", default="main"); ap.add_argument("--map", action="store_true"); a = ap.parse_args(argv)
    try:
        if a.c:
            for f in a.files: open(a.o if len(a.files) == 1 else f + ".o", "wb").write(write_object(nulasm.assemble_object(open(f).read(), f)))
            return 0
        prog = link([open(f, "rb").read() for f in a.files], a.entry)
    except (LinkError, nulasm.AsmError) as e: print("error:", e, file=sys.stderr); return 1
    open(a.o, "wb").write(nulelf.to_elf(prog, entry_sym=a.entry))
    if a.map: [print(f"{v:#010x}  {n}") for n, v in sorted(prog.map.items(), key=lambda x: x[1])]
    print(f"linked {len(a.files)} object(s): {len(prog.words)} words (code and read-only data), {len(prog.data)} data bytes, {prog.bss} bss bytes"); return 0


if __name__ == "__main__": sys.exit(main())
