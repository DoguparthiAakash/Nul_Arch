/* Statevector quantum simulator (classical code). Browser: window.QSIM, Node: module.exports.
   Amplitudes are double-precision complex numbers in two Float64Arrays. Qubit 0 is the least significant bit of the basis index. */
(function (root) {
"use strict";
const S2 = Math.SQRT1_2;
const G1 = { // 2x2 complex matrices [a00,a01,a10,a11] as [re,im] pairs
  h: [[S2, 0], [S2, 0], [S2, 0], [-S2, 0]], x: [[0, 0], [1, 0], [1, 0], [0, 0]], y: [[0, 0], [0, -1], [0, 1], [0, 0]], z: [[1, 0], [0, 0], [0, 0], [-1, 0]],
  s: [[1, 0], [0, 0], [0, 0], [0, 1]], t: [[1, 0], [0, 0], [0, 0], [S2, S2]], sdg: [[1, 0], [0, 0], [0, 0], [0, -1]], tdg: [[1, 0], [0, 0], [0, 0], [S2, -S2]]
};
function rot(kind, th) { const c = Math.cos(th / 2), s = Math.sin(th / 2);
  if (kind === "rx") return [[c, 0], [0, -s], [0, -s], [c, 0]]; if (kind === "ry") return [[c, 0], [-s, 0], [s, 0], [c, 0]];
  return [[c, -s], [0, 0], [0, 0], [c, s]]; }
class State {
  constructor(n) { if (n < 1 || n > 22) throw new Error("1 to 22 qubits"); this.n = n; this.N = 1 << n; this.re = new Float64Array(this.N); this.im = new Float64Array(this.N); this.re[0] = 1; this.cmul = 0; this.cadd = 0; this.swaps = 0; this.gates = 0; }
  chk(q) { if (!(q >= 0 && q < this.n) || q !== (q | 0)) throw new Error("qubit " + q + " out of range 0.." + (this.n - 1)); }
  apply1(m, q) { this.chk(q); const b = 1 << q, N = this.N, re = this.re, im = this.im;
    const [[ar, ai], [br, bi], [cr, ci], [dr, di]] = m;
    for (let i = 0; i < N; i++) { if (i & b) continue; const j = i | b, xr = re[i], xi = im[i], yr = re[j], yi = im[j];
      re[i] = ar * xr - ai * xi + br * yr - bi * yi; im[i] = ar * xi + ai * xr + br * yi + bi * yr;
      re[j] = cr * xr - ci * xi + dr * yr - di * yi; im[j] = cr * xi + ci * xr + dr * yi + di * yr; }
    this.cmul += 2 * N; this.cadd += N; this.gates++; }
  cx(c, t) { this.chk(c); this.chk(t); if (c === t) throw new Error("control equals target"); const cb = 1 << c, tb = 1 << t;
    for (let i = 0; i < this.N; i++) if ((i & cb) && !(i & tb)) { const j = i | tb; let v = this.re[i]; this.re[i] = this.re[j]; this.re[j] = v; v = this.im[i]; this.im[i] = this.im[j]; this.im[j] = v; this.swaps++; } this.gates++; }
  cz(a, b) { this.chk(a); this.chk(b); if (a === b) throw new Error("same qubit"); const m = (1 << a) | (1 << b); for (let i = 0; i < this.N; i++) if ((i & m) === m) { this.re[i] = -this.re[i]; this.im[i] = -this.im[i]; } this.gates++; }
  ccz(a, b, c) { this.chk(a); this.chk(b); this.chk(c); if (a === b || b === c || a === c) throw new Error("ccz needs three different qubits"); const m = (1 << a) | (1 << b) | (1 << c); for (let i = 0; i < this.N; i++) if ((i & m) === m) { this.re[i] = -this.re[i]; this.im[i] = -this.im[i]; } this.gates++; }
  cp(a, b, th) { this.chk(a); this.chk(b); const m = (1 << a) | (1 << b), c = Math.cos(th), s = Math.sin(th); for (let i = 0; i < this.N; i++) if ((i & m) === m) { const r = this.re[i], q = this.im[i]; this.re[i] = r * c - q * s; this.im[i] = r * s + q * c; this.cmul++; } this.gates++; }
  swap(a, b) { this.chk(a); this.chk(b); if (a === b) return; const ab = 1 << a, bb = 1 << b; for (let i = 0; i < this.N; i++) if ((i & ab) && !(i & bb)) { const j = (i ^ ab) | bb; let v = this.re[i]; this.re[i] = this.re[j]; this.re[j] = v; v = this.im[i]; this.im[i] = this.im[j]; this.im[j] = v; this.swaps++; } this.gates++; }
  prob() { const p = new Float64Array(this.N); for (let i = 0; i < this.N; i++) p[i] = this.re[i] * this.re[i] + this.im[i] * this.im[i]; return p; }
  norm() { let s = 0; for (let i = 0; i < this.N; i++) s += this.re[i] * this.re[i] + this.im[i] * this.im[i]; return s; }
  sample(shots, rnd) { const p = this.prob(), cum = new Float64Array(this.N); let a = 0; for (let i = 0; i < this.N; i++) { a += p[i]; cum[i] = a; } const h = {};
    for (let k = 0; k < shots; k++) { const u = rnd() * a; let lo = 0, hi = this.N - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m] < u) lo = m + 1; else hi = m; } h[lo] = (h[lo] || 0) + 1; } return h; }
}
/* Circuit text: one gate per line or separated by ';'. Examples: h 0 / cx 0 1 / rz 0 pi/4 / cp 1 0 pi/2 / swap 0 2 / # comment. */
function parseAngle(s) { const t = s.replace(/pi/g, "(" + Math.PI + ")"); if (!/^[0-9+\-*/(). eE]+$/.test(t)) throw new Error("bad angle " + s); return Function('"use strict";return (' + t + ")")(); }
function parse(text, n) { const ops = [];
  text.split(/[\n;]/).forEach((raw, i) => { const l = raw.replace(/#.*/, "").trim(); if (!l) return; const w = l.split(/\s+/), g = w[0].toLowerCase(); const q = k => { const v = +w[k]; if (!Number.isInteger(v)) throw new Error("gate " + g + ": qubit expected"); return v; };
    try {
      if (G1[g]) { if (w.length !== 2) throw new Error("needs one qubit"); ops.push({ g, q: [q(1)] }); }
      else if (g === "rx" || g === "ry" || g === "rz") { if (w.length !== 3) throw new Error("needs qubit and angle"); ops.push({ g, q: [q(1)], a: parseAngle(w[2]) }); }
      else if (g === "cx" || g === "cnot" || g === "cz" || g === "swap") { if (w.length !== 3) throw new Error("needs two qubits"); ops.push({ g: g === "cnot" ? "cx" : g, q: [q(1), q(2)] }); }
      else if (g === "ccz") { if (w.length !== 4) throw new Error("needs three qubits"); ops.push({ g, q: [q(1), q(2), q(3)] }); }
      else if (g === "cp") { if (w.length !== 4) throw new Error("needs two qubits and an angle"); ops.push({ g, q: [q(1), q(2)], a: parseAngle(w[3]) }); }
      else throw new Error("unknown gate '" + g + "'");
    } catch (e) { throw new Error("line " + (i + 1) + ": " + e.message); } });
  return ops; }
function run(n, ops) { const s = new State(n); for (const o of ops) { if (G1[o.g]) s.apply1(G1[o.g], o.q[0]); else if (o.g === "rx" || o.g === "ry") s.apply1(rot(o.g, o.a), o.q[0]); else if (o.g === "rz") s.apply1([[Math.cos(o.a / 2), -Math.sin(o.a / 2)], [0, 0], [0, 0], [Math.cos(o.a / 2), Math.sin(o.a / 2)]], o.q[0]); else if (o.g === "cx") s.cx(...o.q); else if (o.g === "cz") s.cz(...o.q); else if (o.g === "ccz") s.ccz(...o.q); else if (o.g === "swap") s.swap(...o.q); else if (o.g === "cp") s.cp(o.q[0], o.q[1], o.a); } return s; }
const api = { State, parse, run, G1, bytes: (n, single) => Math.pow(2, n) * (single ? 8 : 16) };
if (typeof module !== "undefined" && module.exports) module.exports = api; else root.QSIM = api;
})(typeof window !== "undefined" ? window : globalThis);
