/* NUL-OS loader: reads an ISO 9660 image, boots the shell on the NUL core and bridges the terminal ring buffers.
   Browser: window.NULOS. Node: module.exports. The memory layout is documented in os/nulibc.h. */
(function (root) {
"use strict";
const TTY_OUT = 0x80039000, TTY_IN = 0x8003A000, REPO_BASE = 0x8003B000;
const dec = (b, a, n) => String.fromCharCode.apply(null, Array.from(b.subarray(a, a + n)));
const u32 = (b, o) => (b[o] | b[o + 1] << 8 | b[o + 2] << 16 | b[o + 3] << 24) >>> 0;

function parseISO(bytes) {                                  // -> { "/BOOT/NUL.IMG": Uint8Array, ... } (version suffix ;1 removed)
  if (bytes.length < 17 * 2048 || dec(bytes, 16 * 2048 + 1, 5) !== "CD001") throw new Error("not an ISO 9660 image");
  const files = {};
  const walk = (extent, len, path) => {
    for (let p = extent * 2048, end = p + len; p < end;) {
      const rl = bytes[p]; if (rl === 0) { p = (Math.floor(p / 2048) + 1) * 2048; continue; }
      const loc = u32(bytes, p + 2), size = u32(bytes, p + 10), flags = bytes[p + 25], nl = bytes[p + 32], nm = dec(bytes, p + 33, nl);
      if (!(nl === 1 && (bytes[p + 33] === 0 || bytes[p + 33] === 1))) {
        const name = nm.replace(/;\d+$/, "");
        if (flags & 2) walk(loc, size, path + name + "/"); else files[path + name] = bytes.subarray(loc * 2048, loc * 2048 + size);
      }
      p += rl;
    }
  };
  const rootRec = 16 * 2048 + 156; walk(u32(bytes, rootRec + 2), u32(bytes, rootRec + 10), "/");
  return files;
}

class Machine {
  constructor(N, files) {
    const img = files["/BOOT/NUL.IMG"], repo = files["/PKGS/REPO.BIN"];
    if (!img || dec(img, 0, 4) !== "NULI") throw new Error("this ISO has no NUL boot image (BOOT/NUL.IMG)");
    if (!repo) throw new Error("this ISO has no package repository (PKGS/REPO.BIN)");
    const nw = u32(img, 8), nd = u32(img, 12), words = [];
    for (let i = 0; i < nw; i++) words.push(u32(img, 16 + 4 * i));
    this.N = N; this.core = new N.Core(words, img.slice(16 + 4 * nw, 16 + 4 * nw + nd)); this.outPos = 0;
    this.core.mem.set(repo, REPO_BASE - N.BASE);
  }
  word(a) { const m = this.core.mem, o = a - this.N.BASE; return (m[o] | m[o + 1] << 8 | m[o + 2] << 16 | m[o + 3] << 24) >>> 0; }
  setw(a, v) { const m = this.core.mem, o = a - this.N.BASE; m[o] = v & 255; m[o + 1] = (v >>> 8) & 255; m[o + 2] = (v >>> 16) & 255; m[o + 3] = (v >>> 24) & 255; }
  type(text) { let t = this.word(TTY_IN + 4); for (const ch of new TextEncoder().encode(text)) { this.setw(TTY_IN + 12 + 4 * (t & 511), ch); t++; } this.setw(TTY_IN + 4, t); this.setw(TTY_IN + 8, 0); }
  read() { const n = this.word(TTY_OUT); let s = ""; for (let i = this.outPos; i < n; i++) s += String.fromCharCode(this.word(TTY_OUT + 4 + 4 * (i & 511)) & 255); this.outPos = n; return s; }
  idle() { return this.word(TTY_IN + 8) === 1 && this.word(TTY_IN) === this.word(TTY_IN + 4); }
  run(budget) { const c = this.core, f = c.fast; c.fast = true; let k = 0; try { while (!c.halted && !this.idle() && k < budget) { c.step(); k++; } } finally { c.fast = f; } return k; }
}
function session(N, files, lines, limit = 5e6) {
  const m = new Machine(N, files); let out = "";
  for (const ln of [null, ...lines]) { if (ln !== null) m.type(ln + "\r"); while (!m.core.halted && !m.idle() && m.core.n < limit) m.run(100000); out += m.read(); if (m.core.halted) break; }
  return { out, core: m.core };
}
const api = { parseISO, Machine, session, TTY_OUT, TTY_IN, REPO_BASE };
if (typeof module !== "undefined" && module.exports) module.exports = api; else root.NULOS = api;
})(typeof window !== "undefined" ? window : globalThis);
