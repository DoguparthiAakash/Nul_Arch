#!/usr/bin/env python3
"""ELF round trip: assemble, write ELF, load it back, run, compare with running the assembler output directly.
Also checks the file with GNU readelf when it is installed."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools"); sys.path.insert(0, ROOT + "/isa")
import nulelf, nulasm, nulisa as N


def run(w, d):
    c = N.Core(w, d)
    while not c.halted and c.n < 5_000_000: c.step()
    return c.n, list(c.r), bytes(c.mem)


bad = 0
for src in ["examples/elf_demo.nul", "isa/programs_ext/kernel_rr.nul", "isa/programs_ext/priv_timer.nul"]:
    p = nulasm.assemble(open(os.path.join(ROOT, src)).read(), src); elf = nulelf.to_elf(p)
    w, d, e = nulelf.load_elf(elf); ok = run(p.words, p.data) == run(w, d) and e == N.BASE
    if shutil.which("readelf"):
        f = tempfile.NamedTemporaryFile(suffix=".elf", delete=False); f.write(elf); f.close()
        r = subprocess.run(["readelf", "-h", "-l", "-s", f.name], capture_output=True, text=True); os.unlink(f.name)
        ok = ok and r.returncode == 0 and "0x4e55" in r.stdout and "LOAD" in r.stdout and "Warning" not in r.stderr
    print(("ok  " if ok else "FAIL"), src, len(elf), "bytes"); bad += not ok
try:
    nulelf.load_elf(b"\x7fELF\x01\x01\x01" + b"\0" * 60); print("FAIL accepted a foreign ELF"); bad += 1
except AssertionError:
    print("ok   rejects a foreign ELF")
print("ALL OK" if not bad else "FAILURES"); sys.exit(bool(bad))
