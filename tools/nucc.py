#!/usr/bin/env python3
"""NUL C driver: NULCC -> assembler -> linker.

  python3 tools/nucc.py -c file.c -o file.o            compile to an object
  python3 tools/nucc.py a.c b.c -o prog.elf            compile, link with lib/crt0.nul (and lib/libnul.c unless --nostdlib)
  python3 tools/nulelf.py --run prog.elf               run on the reference simulator

Options: -O1 (NULCC optimizations), --zmm, --nostdlib. Needs node for NULCC."""
import argparse, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulasm, nuld, nulelf


def expand_includes(path, seen=None, inc=()):
    """Textual #include "file" (quoted only, relative to the including file, each file once). NULCC itself ignores #include."""
    import re
    seen = set() if seen is None else seen
    def sub(m):
        f = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
        for d in inc:
            if not os.path.exists(f): f = os.path.normpath(os.path.join(d, m.group(1)))
        if f in seen: return ""
        seen.add(f); return expand_includes(f, seen, inc)
    return re.sub(r'^[ \t]*#[ \t]*include[ \t]*"([^"]+)"[ \t]*$', sub, open(path).read(), flags=re.M)


def compile_c(path, flags, inc=()):
    with tempfile.TemporaryDirectory() as td:
        src = f"{td}/in.c"; open(src, "w").write(expand_includes(path, None, inc))
        s = f"{td}/o.s"; r = subprocess.run(["node", ROOT + "/tools/nulcc_cli.js", src, s, "--obj"] + flags, capture_output=True, text=True)
        if r.returncode: raise nulasm.AsmError(os.path.basename(path) + ": " + (r.stderr.strip() or "NULCC failed"))
        return nuld.write_object(nulasm.assemble_object(open(s).read(), os.path.basename(path)))


def build(sources, flags=(), stdlib=True, entry="_start", inc=(), crt0=None, **kw):
    objs = [nuld.write_object(nulasm.assemble_object(open(crt0 or ROOT + "/lib/crt0.nul").read(), "crt0.nul"))]
    for f in sources: objs.append(compile_c(f, list(flags), inc) if f.endswith(".c") else open(f, "rb").read() if f.endswith(".o") else nuld.write_object(nulasm.assemble_object(open(f).read(), f)))
    if stdlib: objs.append(compile_c(ROOT + "/lib/libnul.c", list(flags)))
    return nuld.link(objs, entry, **kw)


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
