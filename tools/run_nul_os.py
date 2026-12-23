#!/usr/bin/env python3
"""Boot a NUL-OS ISO on the Python reference simulator with scripted input and print what the terminal shows.
   python3 tools/run_nul_os.py iso/nul-os-0.1.iso "nupkg install hello" "hello" "halt"
Used by tests/CI. The browser page does the same with the JavaScript core."""
import io, os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulisa as N

TTY_OUT, TTY_IN, REPO_BASE = 0x80039000, 0x8003A000, 0x8003B000


def read_iso(path):
    import pycdlib
    iso = pycdlib.PyCdlib(); iso.open(path); files = {}
    for p in ("/BOOT/NUL.IMG;1", "/PKGS/REPO.BIN;1", "/PKGS/INDEX.TXT;1", "/README.TXT;1"):
        b = io.BytesIO(); iso.get_file_from_iso_fp(b, iso_path=p); files[p.split("/")[-1].split(";")[0]] = b.getvalue()
    iso.close(); return files


def boot(files):
    img = files["NUL.IMG"]; assert img[:4] == b"NULI", "not a NUL image"
    ver, nw, nd = struct.unpack("<III", img[4:16]); words = list(struct.unpack(f"<{nw}I", img[16:16 + 4 * nw])); data = img[16 + 4 * nw:16 + 4 * nw + nd]
    c = N.Core(words, data); repo = files["REPO.BIN"]; o = REPO_BASE - N.BASE; c.mem[o:o + len(repo)] = repo
    return c


class Terminal:
    def __init__(self, core): self.c = core; self.out_pos = 0
    def word(self, a): o = a - N.BASE; return int.from_bytes(self.c.mem[o:o + 4], "little")
    def setw(self, a, v): o = a - N.BASE; self.c.mem[o:o + 4] = (v & 0xFFFFFFFF).to_bytes(4, "little")
    def type(self, text):
        t = self.word(TTY_IN + 4)
        for ch in text.encode(): self.setw(TTY_IN + 12 + 4 * (t & 511), ch); t += 1
        self.setw(TTY_IN + 4, t); self.setw(TTY_IN + 8, 0)
    def read(self):
        n = self.word(TTY_OUT); s = bytes(self.word(TTY_OUT + 4 + 4 * (i & 511)) & 255 for i in range(self.out_pos, n)); self.out_pos = n; return s.decode("latin1")
    def idle(self): return self.word(TTY_IN + 8) == 1 and self.word(TTY_IN) == self.word(TTY_IN + 4)


def session(files, lines, limit=5_000_000):
    """Type each line, run until the shell waits for input again. Returns the whole terminal text and the instruction count."""
    c = boot(files); t = Terminal(c); out = ""
    for ln in [None] + list(lines):
        if ln is not None: t.type(ln + "\r")
        while not c.halted and not t.idle() and c.n < limit: c.step()
        out += t.read()
        if c.halted: break
    return out, c


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    out, c = session(read_iso(sys.argv[1]), sys.argv[2:]); print(out, end=""); print(f"\n[{c.n} instructions retired]", file=sys.stderr)
