#!/usr/bin/env python3
"""NUL C driver: NULCC -> assembler -> linker.

  python3 tools/nucc.py -c file.c -o file.o            compile to an object
  python3 tools/nucc.py a.c b.c -o prog.elf            compile, link with lib/crt0.nul (and lib/libnul.c unless --nostdlib)
  python3 tools/nulelf.py --run prog.elf               run on the reference simulator

Options: -O1 (NULCC optimizations), --zmm, --nostdlib. Needs node for NULCC."""
import argparse, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulasm, nuld, nulelf


def compile_c(path, flags):
    with tempfile.TemporaryDirectory() as td:
        s = f"{td}/o.s"; r = subprocess.run(["node", ROOT + "/tools/nulcc_cli.js", path, s, "--obj"] + flags, capture_output=True, text=True)
        if r.returncode: raise nulasm.AsmError(r.stderr.strip() or "NULCC failed")
        return nuld.write_object(nulasm.assemble_object(open(s).read(), os.path.basename(path)))


def build(sources, flags=(), stdlib=True, entry="_start"):
    objs = [nuld.write_object(nulasm.assemble_object(open(ROOT + "/lib/crt0.nul").read(), "crt0.nul"))]
    for f in sources: objs.append(compile_c(f, list(flags)) if f.endswith(".c") else open(f, "rb").read() if f.endswith(".o") else nuld.write_object(nulasm.assemble_object(open(f).read(), f)))
    if stdlib: objs.append(compile_c(ROOT + "/lib/libnul.c", list(flags)))
    return nuld.link(objs, entry)


def main(argv=None):
    ap = argparse.ArgumentParser(description="NUL C driver"); ap.add_argument("files", nargs="+"); ap.add_argument("-c", action="store_true"); ap.add_argument("-o", required=True)
    ap.add_argument("-O1", action="store_true"); ap.add_argument("--zmm", action="store_true"); ap.add_argument("--nostdlib", action="store_true"); a = ap.parse_args(argv)
    flags = (["--O1"] if a.O1 else []) + (["--zmm"] if a.zmm else [])
    try:
        if a.c:
            if len(a.files) != 1: sys.exit("-c takes one file")
            open(a.o, "wb").write(compile_c(a.files[0], flags)); return 0
        prog = build(a.files, flags, not a.nostdlib)
    except (nuld.LinkError, nulasm.AsmError) as e: print("error:", e, file=sys.stderr); return 1
    open(a.o, "wb").write(nulelf.to_elf(prog, entry_sym="_start")); print(f"linked: {len(prog.words)} instructions, {len(prog.data)} data bytes"); return 0


if __name__ == "__main__": sys.exit(main())
