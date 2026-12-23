#!/usr/bin/env python3
"""Builds NUL-OS: the shell (nush), the packages, the repository image and a bootable-by-our-loader ISO 9660 test image.

  python3 tools/build_nul_os.py [--out iso/nul-os-0.1.iso] [--O1]

Steps: C -> assembly with NULCC (node), assembly -> machine code with the Python assembler, packages are linked at fixed load
addresses in the install area, the repository blob is what the loader maps at 0x8003B000, and everything goes in an ISO 9660 file.
Needs: node, python3, and `pip install pycdlib` for the ISO container."""
import argparse, io, os, re, struct, subprocess, sys, tempfile, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N

INSTALL_BASE, INSTALL_END, REPO_BASE, REPO_END = 0x80031000, 0x80038000, 0x8003B000, 0x80040000
ENTRY = 96
VERSION = "0.1"


def compile_c(src_text, pkg, o1, work):
    c = os.path.join(work, "x.c"); s = os.path.join(work, "x.s")
    open(c, "w").write(src_text)
    r = subprocess.run(["node", ROOT + "/tools/nulcc_cli.js", c, s] + (["--pkg"] if pkg else []) + (["--O1"] if o1 else []), capture_output=True, text=True)
    if r.returncode: raise SystemExit("compile error: " + r.stderr)
    return open(s).read()


def link_at(asm, load):
    """Assemble at a fixed load address. The data goes right after the code (16-byte aligned); iterate until the size settles."""
    data_base = load + 0x100
    for _ in range(8):
        pr = nulasm.assemble(asm, "pkg", False, base=load, data_base=data_base)
        want = (load + 4 * len(pr.words) + 15) & ~15
        if want == data_base: break
        data_base = want
    else: raise SystemExit("link did not settle")
    code = b"".join(struct.pack("<I", w) for w in pr.words)
    image = code + bytes(data_base - load - len(code)) + bytes(pr.data)
    return image + bytes(-len(image) % 4)


def pkg_meta(text):
    m = {k: v.strip() for k, v in re.findall(r"^// (Package|Version|Depends|Description):(.*)$", text, re.M)}
    for k in ("Package", "Version", "Depends", "Description"): m.setdefault(k, "")
    return m


def build(o1):
    prelude = open(ROOT + "/os/nulibc.h").read()
    work = tempfile.mkdtemp(prefix="nulos_")
    srcs = sorted(f for f in os.listdir(ROOT + "/os/pkgs") if f.endswith(".c"))
    metas = {}
    for f in srcs:
        t = open(ROOT + "/os/pkgs/" + f).read(); m = pkg_meta(t); m["text"] = t; metas[m["Package"]] = m
    # order: dependencies first, then by name
    order, seen = [], set()
    def visit(n):
        if n in seen: return
        seen.add(n)
        d = metas[n]["Depends"]
        if d: visit(d)
        order.append(n)
    for n in sorted(metas): visit(n)
    load, defines, built = INSTALL_BASE, "", []
    for n in order:
        m = metas[n]
        asm = compile_c(defines + prelude + "\n" + m["text"], True, o1, work)
        img = link_at(asm, load)
        if load + len(img) > INSTALL_END: raise SystemExit("install area is full")
        built.append(dict(name=n, ver=m["Version"], dep=m["Depends"], desc=m["Description"], load=load, image=img))
        defines += f"#define {n.upper()}_LOAD {load}\n"
        load = (load + len(img) + 15) & ~15
    # repository blob
    head = 8 + ENTRY * len(built); off = head; blob_entries = b""; payload = b""
    for b in built:
        b["off"] = off + len(payload)
        ent = b["name"].encode().ljust(16, b"\0") + b["ver"].encode().ljust(8, b"\0") + b["dep"].encode().ljust(16, b"\0")
        ent += struct.pack("<III", len(b["image"]), b["off"], b["load"]) + b["desc"].encode()[:43].ljust(44, b"\0")
        assert len(ent) == ENTRY, len(ent)
        blob_entries += ent; payload += b["image"]
    repo = b"NUPK" + struct.pack("<I", len(built)) + blob_entries + payload
    if REPO_BASE + len(repo) > REPO_END: raise SystemExit("repository does not fit in 20 KiB")
    # shell
    sh_asm = compile_c(prelude + "\n" + open(ROOT + "/os/nush.c").read(), False, o1, work)
    pr = nulasm.assemble(sh_asm, "nush", False)
    code = b"".join(struct.pack("<I", w) for w in pr.words)
    img = b"NULI" + struct.pack("<III", 1, len(pr.words), len(pr.data)) + code + bytes(pr.data)
    index = "".join(f"Package: {b['name']}\nVersion: {b['ver']}\nDepends: {b['dep']}\nSize: {len(b['image'])}\nLoad-Address: 0x{b['load']:08x}\nDescription: {b['desc']}\n\n" for b in built)
    return img, repo, index, built, len(pr.words), len(pr.data)


README = """NUL-OS {v} test image
=====================
This is a test disc for the NUL core simulator. It is NOT a Linux image and it does not run on any other CPU.

BOOT/NUL.IMG   the shell (nush) as NUL machine code, in the NULI format: "NULI", version, words, data bytes, words, data
PKGS/REPO.BIN  package repository, mapped by the loader at 0x8003B000
PKGS/INDEX.TXT the same package list in Debian control-file style

Load it on the NUL-OS page of the NUL site, or run: python3 tools/run_nul_os.py iso/nul-os-{v}.iso
Packages are built for fixed addresses; there is no relocation yet.
"""


def write_iso(path, img, repo, index):
    import pycdlib
    iso = pycdlib.PyCdlib(); iso.new(interchange_level=1, vol_ident="NUL_OS", sys_ident="NUL")
    iso.add_directory("/BOOT"); iso.add_directory("/PKGS")
    for p, data in (("/BOOT/NUL.IMG;1", img), ("/PKGS/REPO.BIN;1", repo), ("/PKGS/INDEX.TXT;1", index.encode()), ("/README.TXT;1", README.format(v=VERSION).encode())):
        iso.add_fp(io.BytesIO(data), len(data), p)
    buf = io.BytesIO(); iso.write_fp(buf); iso.close()
    data = bytearray(buf.getvalue())
    # fix the volume creation and modification dates (directory-record dates still carry the build time)
    fixed = b"2026122300000000" + b"\0"
    for off in (813, 830):
        data[16 * 2048 + off:16 * 2048 + off + 17] = fixed
    open(path, "wb").write(data)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=ROOT + f"/iso/nul-os-{VERSION}.iso"); ap.add_argument("--O1", action="store_true")
    a = ap.parse_args()
    img, repo, index, built, nw, nd = build(a.O1)
    os.makedirs(os.path.dirname(a.out), exist_ok=True); write_iso(a.out, img, repo, index)
    print(f"shell: {nw} words, {nd} data bytes; {len(built)} packages, repository {len(repo)} bytes; wrote {a.out} ({os.path.getsize(a.out)} bytes)")
    for b in built: print(f"  {b['name']:8} {b['ver']}  {len(b['image']):5} bytes at 0x{b['load']:08x}  depends: {b['dep'] or '-'}")


if __name__ == "__main__": main()
