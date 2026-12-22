/**
 * NUL CPU - JavaScript reference implementation (NUL-ISA v0.1 + NUL-Q quantum extension)
 *
 * Faithful port of isa/nulisa.py (assembler, encoder/decoder, reference ISS)
 * plus the NUL-Q quantum coprocessor (statevector simulator, opcode 0x3E).
 *
 * Evidence rules apply: this is a simulator. It makes no silicon power,
 * performance or heat claims. See docs/NUL_Q_SPEC.md.
 *
 * Works in Node.js and browsers (UMD-style export).
 */
"use strict";

(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.NulCPU = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const M32 = 0xFFFFFFFF >>> 0;
  const BASE = 0x80000000 >>> 0;        // program load address
  const RAM_SIZE = 0x40000;
  const DATA_BASE = 0x80010000 >>> 0;   // data window convention
  const ALIAS = { lr: 30, sp: 31 };

  // mnemonic -> [format, opcode, fn]  (identical to isa/nulisa.py)
  const ISA = {};
  "add sub and or xor andn orn slt sltu mul udiv sdiv urem srem".split(" ")
    .forEach((m, i) => (ISA[m] = ["R", 0x00, i]));
  "lslv lsrv asrv rorv".split(" ")
    .forEach((m, i) => (ISA[m] = ["RV", 0x01, i]));
  "csel madd sdot4".split(" ")
    .forEach((m, i) => (ISA[m] = ["R4", 0x02, i]));
  "clz ctz popcnt bswap sextb sexth".split(" ")
    .forEach((m, i) => (ISA[m] = ["U", 0x03, i]));
  ISA.ubfx = ["BF", 0x04, 0];
  ISA.sbfx = ["BF", 0x05, 0];
  "addi slti sltiu andi ori xori".split(" ")
    .forEach((m, i) => (ISA[m] = ["I", 0x08 + i, 0]));
  ISA.movhi = ["MOVHI", 0x0e, 0];
  "lw lh lhu lb lbu".split(" ")
    .forEach((m, i) => (ISA[m] = ["LD", 0x10 + i, 0]));
  "sw sh sb".split(" ")
    .forEach((m, i) => (ISA[m] = ["ST", 0x15 + i, 0]));
  ISA.lwx = ["LDX", 0x18, 0];
  ISA.swx = ["STX", 0x19, 0];
  ISA.lwp = ["LDP", 0x1a, 0];
  ISA.swp = ["STP", 0x1b, 0];
  "beq bne blt bge bltu bgeu".split(" ")
    .forEach((m, i) => (ISA[m] = ["B", 0x20 + i, 0]));
  ISA.cbz = ["CB", 0x26, 0];
  ISA.cbnz = ["CB", 0x27, 0];
  ISA.b = ["J", 0x28, 0];
  ISA.bl = ["J", 0x29, 0];
  ISA.jr = ["JR", 0x2a, 0];
  ISA.blr = ["JR", 0x2b, 0];
  ISA.loop0 = ["CB", 0x2c, 0];
  ISA.loop1 = ["CB", 0x2d, 0];
  "beqi bnei blti bgei bltui bgeui".split(" ")
    .forEach((m, i) => (ISA[m] = ["BI", 0x30 + i, 0]));
  ISA.hlt = ["SYS", 0x3f, 0];

  // ---- NUL-Q quantum extension: opcode 0x3E (Q format) ----------------
  // Encoding: op=0x3E, fn in [3:0], qa in [25:21], qb in [20:16].
  // qmeas/qprob: qa = destination GPR, qb = measured qubit.
  // qrx/qrz: theta16 in [15:0], angle = theta/65536 * 2*pi.
  const QISA = {
    qinit: 0,   // qinit n          : reset NUL-Q state to |0..0>, n = qubit count (1..16)
    qx: 1,      // qx a             : Pauli-X on qubit a
    qz: 2,      // qz a             : Pauli-Z on qubit a
    qh: 3,      // qh a             : Hadamard on qubit a
    qt: 4,      // qt a             : T (pi/8) gate on qubit a
    qrx: 5,     // qrx a, theta16   : Rx(theta)
    qrz: 6,     // qrz a, theta16   : Rz(theta)
    qcx: 7,     // qcx a, b         : CNOT, control a, target b
    qswap: 8,   // qswap a, b       : SWAP
    qmeas: 9,   // qmeas rd, a      : measure qubit a (destructive), result 0/1 into rd
    qprob: 10,  // qprob rd, a      : P(|a>=1>) * 65536 into rd (non-destructive)
  };
  const QMAX = 16; // statevector of 2^16 amplitudes max

  const ST = { lsl: 0, lsr: 1, asr: 2, ror: 3 };
  const SIGNED_IMM = new Set(["addi", "slti", "sltiu"]);

  function u32(v) { return v >>> 0; }
  function s32(v) { return v | 0; }
  function sx(v, b) { return v & (1 << (b - 1)) ? v - (1 << b) : v; }

  function reg(t) {
    t = String(t).trim().toLowerCase();
    if (t in ALIAS) return ALIAS[t];
    const m = /^r(\d+)$/.exec(t);
    if (!m || +m[1] > 31) throw new Error("bad register " + t);
    return +m[1];
  }
  function num(t) {
    return parseInt(String(t).trim().replace(/^#/, ""), 0);
  }

  // ------------------------------ Assembler ------------------------------
  function parse(text) {
    const items = [], labels = {};
    text.split(/\r?\n/).forEach((raw, idx) => {
      const ln = idx + 1;
      let line = raw.split(";")[0].split("//")[0].trim();
      for (;;) {
        const m = /^([A-Za-z_.][\w.]*):\s*(.*)$/.exec(line);
        if (!m) break;
        labels[m[1]] = items.length;
        line = m[2];
      }
      if (!line) return;
      const sp = line.indexOf(" ");
      const mn = (sp < 0 ? line : line.slice(0, sp)).toLowerCase();
      const rest = sp < 0 ? "" : line.slice(sp + 1).trim();
      const ops = rest ? rest.split(/,(?![^\[]*\])/).map(function (s) { return s.trim(); }) : [];
      try {
        items.push.apply(items, expand(mn, ops, ln));
      } catch (e) {
        throw new Error("line " + ln + ": " + JSON.stringify(raw.trim()) + ": " + e.message);
      }
    });
    return { items: items, labels: labels };
  }

  function chkImm(mn, v) {
    if (SIGNED_IMM.has(mn)) {
      if (!(v >= -32768 && v < 32768)) throw new Error("imm16 out of range");
      return v;
    }
    if (!(v >= 0 && v < 65536)) throw new Error("imm16 out of range");
    return v;
  }

  function expand(mn, ops, ln) {
    const I = function (o) { return Object.assign({ mn: mn, ln: ln }, o); };
    const memAddr = function (s) {
      const m = /^\[\s*(\w+)\s*(?:,\s*#?(-?\w+))?\s*\]$/.exec(s);
      if (!m) throw new Error("bad address");
      return { rs1: reg(m[1]), imm: chkImm("addi", m[2] ? num(m[2]) : 0) };
    };
    if (mn === "nop") return [I({ mn: "add", rd: 0, rs1: 0, rs2: 0, st: 0, sh: 0 })];
    if (mn === "mov") return [I({ mn: "or", rd: reg(ops[0]), rs1: 0, rs2: reg(ops[1]), st: 0, sh: 0 })];
    if (mn === "ret") return [I({ mn: "jr", rs1: 30 })];
    if (mn === "li") {
      const rd = reg(ops[0]);
      const v = num(ops[1]) >>> 0; // normalize to unsigned 32-bit
      const sv = v >>> 31 ? v - 4294967296 : v;
      if (sv >= -32768 && sv < 32768) return [I({ mn: "addi", rd: rd, rs1: 0, imm: sv })];
      const out = [I({ mn: "movhi", rd: rd, imm: (v >>> 16) & 0xffff })];
      if (v & 0xffff) out.push(I({ mn: "ori", rd: rd, rs1: rd, imm: v & 0xffff }));
      return out;
    }
    // NUL-Q asm sugar. Encoding: qa field [25:21] = qubit A (or destination GPR for
    // qmeas/qprob), qb field [20:16] = qubit B (or measured qubit), theta in [15:0].
    if (mn in QISA) {
      const fn = QISA[mn];
      if (mn === "qinit") return [I({ fn: fn, qa: num(ops[0]) & 31 })];
      if (mn === "qmeas" || mn === "qprob")
        return [I({ fn: fn, rd: reg(ops[0]), qb: num(ops[1]) & 31 })];
      if (mn === "qrx" || mn === "qrz")
        return [I({ fn: fn, qa: num(ops[0]) & 31, theta: num(ops[1]) & 0xffff })];
      return [I({ fn: fn, qa: num(ops[0]) & 31, qb: num(ops[1]) & 31 })];
    }
    const f = mn in ISA ? ISA[mn][0] : null;
    if (f === null) throw new Error("unknown mnemonic " + mn);
    if (f === "R") {
      let st = 0, sh = 0;
      if (ops.length === 4) {
        const m = /^(lsl|lsr|asr|ror)\s*#?(\d+)$/.exec(ops[3].trim());
        if (!m) throw new Error("bad shift operand");
        st = ST[m[1]]; sh = num(m[2]);
      }
      if (!(sh >= 0 && sh < 32)) throw new Error("shift out of range");
      return [I({ rd: reg(ops[0]), rs1: reg(ops[1]), rs2: reg(ops[2]), st: st, sh: sh })];
    }
    if (f === "RV") return [I({ rd: reg(ops[0]), rs1: reg(ops[1]), rs2: reg(ops[2]) })];
    if (f === "R4") return [I({ rd: reg(ops[0]), rs1: reg(ops[1]), rs2: reg(ops[2]), rc: reg(ops[3]) })];
    if (f === "U") return [I({ rd: reg(ops[0]), rs1: reg(ops[1]) })];
    if (f === "BF") {
      const lsb = num(ops[2]), w = num(ops[3]);
      if (!(w >= 1 && lsb + w <= 32)) throw new Error("bitfield out of range");
      return [I({ rd: reg(ops[0]), rs1: reg(ops[1]), lsb: lsb, w: w })];
    }
    if (f === "I") return [I({ rd: reg(ops[0]), rs1: reg(ops[1]), imm: chkImm(mn, num(ops[2])) })];
    if (f === "MOVHI") return [I({ rd: reg(ops[0]), imm: num(ops[1]) & 0xffff })];
    if (f === "LD" || f === "ST") {
      const a = memAddr(ops[1]);
      if (f === "ST") return [I({ rd: reg(ops[0]), rs1: a.rs1, imm: a.imm })]; // rd = value source
      return [I({ rd: reg(ops[0]), rs1: a.rs1, imm: a.imm })];
    }
    if (f === "LDX" || f === "STX") {
      const m = /^\[\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*lsl\s*#?(\d+))?\s*\]$/i.exec(ops[1]);
      if (!m) throw new Error("bad address");
      return [I({ rd: reg(ops[0]), rs1: reg(m[1]), rs2: reg(m[2]), sh: m[3] ? +m[3] : 0 })];
    }
    if (f === "LDP" || f === "STP") {
      const m = /^\[\s*(\w+)\s*\]$/.exec(ops[1]);
      if (!m || ops.length !== 3) throw new Error("bad address");
      const d = reg(ops[0]), b = reg(m[1]);
      if (d === b) throw new Error("rd == base is reserved");
      return [I({ rd: d, rs1: b, imm: chkImm("addi", num(ops[2])) })];
    }
    if (f === "B") return [I({ rb1: reg(ops[0]), rs1: reg(ops[1]), target: ops[2] })];
    if (f === "CB") return [I({ rb1: reg(ops[0]), target: ops[1] })];
    if (f === "BI") {
      const v = num(ops[1]);
      const un = mn === "bltui" || mn === "bgeui";
      const lo = un ? 0 : -128, hi = un ? 255 : 127;
      if (!(v >= lo && v <= hi)) throw new Error("immediate " + v + " out of range " + lo + ".." + hi);
      return [I({ rb1: reg(ops[0]), imm: v, target: ops[2] })];
    }
    if (f === "J") return [I({ target: ops[0] })];
    if (f === "JR") return [I({ rs1: reg(ops[0]) })];
    if (f === "SYS") return [I({})];
    throw new Error("unhandled format " + f);
  }

  function encode(it, pc, labels) {
    const q = QISA[it.mn];
    if (q !== undefined)
      return u32((0x3e << 26) | ((it.rd || it.qa || 0) << 21) | ((it.qb || 0) << 16) | ((it.theta || 0) << 0) | q);
    const spec = ISA[it.mn];
    const f = spec[0], op = spec[1], fn = spec[2];
    let w = op << 26;
    const off = function (bits) {
      const t = labels[it.target] * 4 - pc;
      if (t % 4 !== 0) throw new Error("misaligned target");
      const o = t / 4;
      if (!(o >= -(1 << (bits - 1)) && o < (1 << (bits - 1)))) throw new Error("branch out of range");
      return o & ((1 << bits) - 1);
    };
    if (f === "R") w |= it.rd << 21 | it.rs1 << 16 | it.rs2 << 11 | it.st << 9 | it.sh << 4 | fn;
    else if (f === "RV") w |= it.rd << 21 | it.rs1 << 16 | it.rs2 << 11 | fn;
    else if (f === "R4") w |= it.rd << 21 | it.rs1 << 16 | it.rs2 << 11 | it.rc << 6 | fn;
    else if (f === "U") w |= it.rd << 21 | it.rs1 << 16 | fn;
    else if (f === "BF") w |= it.rd << 21 | it.rs1 << 16 | (it.w - 1) << 5 | it.lsb;
    else if (["I", "LD", "ST", "LDP", "STP"].indexOf(f) >= 0)
      w |= it.rd << 21 | it.rs1 << 16 | (it.imm & 0xffff);
    else if (f === "MOVHI") w |= it.rd << 21 | it.imm;
    else if (f === "LDX" || f === "STX") w |= it.rd << 21 | it.rs1 << 16 | it.rs2 << 11 | it.sh << 4;
    else if (f === "B") w |= it.rb1 << 21 | it.rs1 << 16 | off(16);
    else if (f === "CB") w |= it.rb1 << 21 | off(16);
    else if (f === "BI") w |= it.rb1 << 21 | (it.imm & 0xff) << 13 | off(13);
    else if (f === "J") w |= off(26);
    else if (f === "JR") w |= it.rs1 << 16;
    return w >>> 0;
  }

  function assemble(text) {
    const parsed = parse(text);
    const words = parsed.items.map(function (it, i) { return encode(it, 4 * i, parsed.labels); });
    return { words: words, items: parsed.items, labels: parsed.labels };
  }

  // ------------------------------ Decoder ------------------------------
  const FN_TABLE = {}; // opcode -> {fn -> mnemonic} or {ANY: mnemonic}
  Object.keys(ISA).forEach(function (m) {
    const f = ISA[m][0], op = ISA[m][1], fn = ISA[m][2];
    FN_TABLE[op] = FN_TABLE[op] || {};
    if (f === "R" || f === "RV" || f === "R4" || f === "U") FN_TABLE[op][fn] = m;
    else FN_TABLE[op].ANY = m;
  });
  function decode(w) {
    w = w >>> 0;
    const op = w >>> 26;
    const d = { op: op, rd: (w >>> 21) & 31, rs1: (w >>> 16) & 31, rs2: (w >>> 11) & 31 };
    if (op === 0x3e) { // NUL-Q Q format
      const qfn = w & 15;
      let name = null;
      Object.keys(QISA).forEach(function (k) { if (QISA[k] === qfn) name = k; });
      if (!name) throw new Error("illegal instruction " + w.toString(16).padStart(8, "0"));
      d.mn = name;
      d.qfn = qfn;
      d.qa = d.rd;
      d.qb = d.rs1;
      d.theta = w & 0xffff; // 16-bit fixed-point angle for qrx/qrz
      return d;
    }
    const tab = FN_TABLE[op];
    if (!tab) throw new Error("illegal instruction " + w.toString(16).padStart(8, "0"));
    let mn = null;
    if (op === 0x00) mn = tab[w & 15];
    else if (op === 0x01) mn = tab[w & 3];
    else if (op === 0x02) mn = tab[w & 63];
    else if (op === 0x03) mn = tab[w & 15];
    else mn = tab.ANY;
    if (!mn) throw new Error("illegal instruction " + w.toString(16).padStart(8, "0"));
    d.mn = mn;
    d.st = (w >>> 9) & 3;
    d.sh = (w >>> 4) & 31;
    d.rc = (w >>> 6) & 31;
    d.imm = w & 0xffff;
    d.lsb = w & 31;
    d.w_ = ((w >>> 5) & 31) + 1;
    d.rb1 = (w >>> 21) & 31;
    d.off16 = sx(w & 0xffff, 16);
    d.off26 = sx(w & 0x3ffffff, 26);
    d.bi_imm = (w >>> 13) & 0xff;
    d.bi_off = sx(w & 0x1fff, 13);
    return d;
  }

  // ------------------------------ ALU helpers ------------------------------
  function ror(v, n) {
    n &= 31;
    return n ? (((v >>> n) | (v << (32 - n))) >>> 0) : v;
  }
  function shifted(v, st, sh) {
    if (st === 0) return u32(v << sh);
    if (st === 1) return v >>> sh;
    if (st === 2) return u32(s32(v) >> sh);
    return ror(v, sh);
  }
  function udiv(a, b) { return b === 0 ? 0 : Math.floor(a / b); }
  function sdiv(a, b) {
    a = s32(a); b = s32(b);
    if (b === 0) return 0;
    const q = Math.floor(Math.abs(a) / Math.abs(b));
    return (a < 0) !== (b < 0) ? -q : q;
  }
  function urem(a, b) { return b === 0 ? a : a % b; }
  function srem(a, b) {
    const q = sdiv(a, b);
    a = s32(a); b = s32(b);
    return b === 0 ? a : a - q * b;
  }
  function popcount(v) {
    v = u32(v);
    v = v - ((v >> 1) & 0x55555555);
    v = (v & 0x33333333) + ((v >> 2) & 0x33333333);
    return (((v + (v >> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24;
  }
  function clz(v) { return 32 - (v === 0 ? 0 : u32(v).toString(2).length); }
  function ctz(v) {
    if (v === 0) return 32;
    let n = 0;
    while (!(v & 1)) { v >>>= 1; n++; }
    return n;
  }

  // --------------------------- NUL-Q quantum unit ---------------------------
  // Statevector simulator, max 16 qubits. Amplitudes as re/im Float64Arrays.
  class QuantumUnit {
    constructor(maxQubits) {
      this.maxQubits = maxQubits || QMAX;
      this.reset(1);
    }
    reset(n) {
      if (!(n >= 1 && n <= this.maxQubits)) throw new Error("qubit count " + n + " out of range 1.." + this.maxQubits);
      this.n = n;
      const size = 1 << n;
      this.re = new Float64Array(size);
      this.im = new Float64Array(size);
      this.re[0] = 1; // |0...0>
      this.ops = 0;
      this.measures = 0;
    }
    _check(q) { if (!(q >= 0 && q < this.n)) throw new Error("qubit " + q + " out of range (n=" + this.n + ")"); }
    // single-qubit gate [[a,b],[c,d]] with complex 2-vectors a,b,c,d
    _gate1(q, a, b, c, dd) {
      this._check(q);
      const stride = 1 << q;
      const re = this.re, im = this.im;
      for (let i = 0; i < re.length; i++) {
        if (i & stride) continue;
        const j = i | stride;
        const x0r = re[i], x0i = im[i], x1r = re[j], x1i = im[j];
        re[i] = a[0] * x0r - a[1] * x0i + b[0] * x1r - b[1] * x1i;
        im[i] = a[0] * x0i + a[1] * x0r + b[0] * x1i + b[1] * x1r;
        re[j] = c[0] * x0r - c[1] * x0i + dd[0] * x1r - dd[1] * x1i;
        im[j] = c[0] * x0i + c[1] * x0r + dd[0] * x1i + dd[1] * x1r;
      }
      this.ops++;
    }
    h(q) { this._gate1(q, [Math.SQRT1_2, 0], [Math.SQRT1_2, 0], [Math.SQRT1_2, 0], [-Math.SQRT1_2, 0]); }
    x(q) { this._gate1(q, [0, 0], [1, 0], [1, 0], [0, 0]); }
    z(q) { this._gate1(q, [1, 0], [0, 0], [0, 0], [-1, 0]); }
    t(q) { this._gate1(q, [1, 0], [0, 0], [0, 0], [Math.SQRT1_2, Math.SQRT1_2]); }
    rx(q, theta) {
      const h = theta / 2, c = Math.cos(h), s = Math.sin(h);
      this._gate1(q, [c, 0], [0, -s], [0, -s], [c, 0]);
    }
    rz(q, theta) {
      const h = theta / 2, c = Math.cos(h), s = Math.sin(h);
      this._gate1(q, [c, s], [0, 0], [0, 0], [c, -s]);
    }
    cx(control, target) {
      this._check(control); this._check(target);
      if (control === target) throw new Error("cx control == target");
      const cs = 1 << control, ts = 1 << target;
      const re = this.re, im = this.im;
      for (let i = 0; i < re.length; i++) {
        if ((i & cs) === 0 || (i & ts) !== 0) continue;
        const j = i | ts;
        const tr = re[i], ti = im[i];
        re[i] = re[j]; im[i] = im[j];
        re[j] = tr; im[j] = ti;
      }
      this.ops++;
    }
    swap(a, b) {
      this._check(a); this._check(b);
      if (a === b) return;
      this.cx(a, b); this.cx(b, a); this.cx(a, b);
    }
    probOne(q) {
      this._check(q);
      const s = 1 << q;
      let p = 0;
      for (let i = 0; i < this.re.length; i++) if (i & s) p += this.re[i] * this.re[i] + this.im[i] * this.im[i];
      return p;
    }
    measure(q, rng) {
      if (!rng) rng = Math.random;
      this._check(q);
      const p1 = this.probOne(q);
      const outcome = rng() < p1 ? 1 : 0;
      const keep = outcome ? 1 : 0;
      const norm = Math.sqrt(keep ? p1 : 1 - p1) || 1;
      const s = 1 << q;
      const re = this.re, im = this.im;
      for (let i = 0; i < re.length; i++) {
        if ((i & s) !== (keep ? s : 0)) { re[i] = 0; im[i] = 0; }
        else { re[i] /= norm; im[i] /= norm; }
      }
      this.measures++;
      return outcome;
    }
    probabilities() {
      const out = new Float64Array(this.re.length);
      for (let i = 0; i < out.length; i++) out[i] = this.re[i] * this.re[i] + this.im[i] * this.im[i];
      return out;
    }
  }

  // ------------------------------ Core ------------------------------
  class Core {
    constructor(words, data) {
      data = data || new Uint8Array(0);
      if (data instanceof ArrayBuffer) data = new Uint8Array(data);
      this.mem = new Uint8Array(RAM_SIZE);
      const dv = new DataView(this.mem.buffer);
      words.forEach(function (w, i) { dv.setUint32(4 * i, w >>> 0, true); });
      const o = DATA_BASE - BASE;
      if (o + data.length > RAM_SIZE) throw new Error("data too large");
      this.mem.set(data, o);
      this.dv = dv;
      this.r = new Int32Array(32);
      this.pc = BASE;
      this.n = 0;
      this.halted = false;
      this.hist = Object.create(null);
      this.taken = 0;
      this.loops = [null, null];
      this.loopJumps = 0;
      this.progEnd = BASE + 4 * words.length;
      this.q = new QuantumUnit();
      this.qReady = false;
      this.out = []; // MMIO console buffer
    }
    ld(a, size, signed) {
      a = a >>> 0;
      const o = a - BASE;
      if (!(o >= 0 && o <= RAM_SIZE - size && a % size === 0)) throw new Error("bad access 0x" + a.toString(16));
      let v = 0;
      for (let i = size - 1; i >= 0; i--) v = (v << 8) | this.mem[o + i];
      if (signed) return sx(v, 8 * size) & M32;
      return v >>> 0;
    }
    st(a, v, size) {
      a = a >>> 0;
      const o = a - BASE;
      if (!(o >= 0 && o <= RAM_SIZE - size && a % size === 0)) throw new Error("bad access 0x" + a.toString(16));
      if (o < 4 * Math.floor((this.progEnd - BASE) / 4)) throw new Error("store into code");
      // MMIO console: byte stores into the top 256 bytes of RAM (0x8003FF00..0x8003FFFF)
      if (o >= RAM_SIZE - 0x100 && size === 1) { this.out.push(String.fromCharCode(v & 0xff)); return; }
      for (let i = 0; i < size; i++) this.mem[o + i] = (v >>> (8 * i)) & 0xff;
    }
    step() {
      const w = this.ld(this.pc, 4, false);
      const d = decode(w);
      const mn = d.mn;
      const R = this.r;
      const rd = d.rd, a = R[d.rs1] >>> 0, b = R[d.rs2] >>> 0;
      let nxt = (this.pc + 4) >>> 0;
      let wr = null;
      const RROP = { add: 1, sub: 1, and: 1, or: 1, xor: 1, andn: 1, orn: 1, slt: 1, sltu: 1, mul: 1, udiv: 1, sdiv: 1, urem: 1, srem: 1 };
      if (RROP[mn]) {
        const x = shifted(b, d.st, d.sh);
        switch (mn) {
          case "add": wr = a + x; break;
          case "sub": wr = a - x; break;
          case "and": wr = a & x; break;
          case "or": wr = a | x; break;
          case "xor": wr = a ^ x; break;
          case "andn": wr = a & ~x; break;
          case "orn": wr = a | ~x; break;
          case "slt": wr = s32(a) < s32(x) ? 1 : 0; break;
          case "sltu": wr = a < x ? 1 : 0; break;
          case "mul": wr = Math.imul(a, x); break;
          case "udiv": wr = udiv(a, x); break;
          case "sdiv": wr = sdiv(a, x); break;
          case "urem": wr = urem(a, x); break;
          case "srem": wr = srem(a, x); break;
        }
      } else if (mn === "lslv") wr = a << (b & 31);
      else if (mn === "lsrv") wr = a >>> (b & 31);
      else if (mn === "asrv") wr = s32(a) >> (b & 31);
      else if (mn === "rorv") wr = ror(a, b & 31);
      else if (mn === "csel") wr = R[d.rc] ? a : b;
      else if (mn === "madd") wr = R[d.rc] + Math.imul(a, b);
      else if (mn === "sdot4") {
        let acc = R[d.rc];
        for (let i = 0; i < 4; i++)
          acc += sx((a >>> (8 * i)) & 255, 8) * sx((b >>> (8 * i)) & 255, 8);
        wr = acc;
      } else if (mn === "clz") wr = clz(a);
      else if (mn === "ctz") wr = ctz(a);
      else if (mn === "popcnt") wr = popcount(a);
      else if (mn === "bswap") wr = ((a & 0xff) << 24) | ((a & 0xff00) << 8) | ((a >>> 8) & 0xff00) | ((a >>> 24) & 0xff);
      else if (mn === "sextb") wr = sx(a & 255, 8) & M32;
      else if (mn === "sexth") wr = sx(a & 65535, 16) & M32;
      else if (mn === "ubfx" || mn === "sbfx") {
        const v = (a >>> d.lsb) & ((1 << d.w_) - 1);
        wr = mn === "sbfx" ? sx(v, d.w_) & M32 : v;
      } else if (mn === "addi" || mn === "slti" || mn === "sltiu" || mn === "andi" || mn === "ori" || mn === "xori") {
        const i = d.imm, si = sx(i, 16) & M32;
        switch (mn) {
          case "addi": wr = a + si; break;
          case "slti": wr = s32(a) < s32(si) ? 1 : 0; break;
          case "sltiu": wr = a < si ? 1 : 0; break;
          case "andi": wr = a & i; break;
          case "ori": wr = a | i; break;
          case "xori": wr = a ^ i; break;
        }
      } else if (mn === "movhi") wr = d.imm << 16;
      else if (mn === "lw" || mn === "lh" || mn === "lhu" || mn === "lb" || mn === "lbu") {
        const sz = { lw: 4, lh: 2, lhu: 2, lb: 1, lbu: 1 }[mn];
        wr = this.ld((a + sx(d.imm, 16)) >>> 0, sz, mn === "lh" || mn === "lb");
      } else if (mn === "sw" || mn === "sh" || mn === "sb") {
        this.st((a + sx(d.imm, 16)) >>> 0, R[rd] >>> 0, { sw: 4, sh: 2, sb: 1 }[mn]);
      } else if (mn === "lwx") wr = this.ld((a + (b << d.sh)) >>> 0, 4, false);
      else if (mn === "swx") this.st((a + (b << d.sh)) >>> 0, R[rd] >>> 0, 4);
      else if (mn === "lwp") {
        wr = this.ld(a, 4, false);
        R[d.rs1] = (a + sx(d.imm, 16)) | 0;
      } else if (mn === "swp") {
        this.st(a, R[rd] >>> 0, 4);
        R[d.rs1] = (a + sx(d.imm, 16)) | 0;
      } else if (["beq", "bne", "blt", "bge", "bltu", "bgeu", "cbz", "cbnz"].indexOf(mn) >= 0) {
        const x = R[d.rb1] >>> 0;
        const y = mn === "cbz" || mn === "cbnz" ? 0 : R[d.rs1] >>> 0;
        const c = {
          beq: x === y, bne: x !== y,
          blt: s32(x) < s32(y), bge: s32(x) >= s32(y),
          bltu: x < y, bgeu: x >= y,
          cbz: x === 0, cbnz: x !== 0,
        }[mn];
        if (c) { nxt = (this.pc + 4 * d.off16) >>> 0; this.taken++; }
      } else if (["beqi", "bnei", "blti", "bgei", "bltui", "bgeui"].indexOf(mn) >= 0) {
        const x = R[d.rb1] >>> 0;
        let k = d.bi_imm;
        if (["beqi", "bnei", "blti", "bgei"].indexOf(mn) >= 0) k = k >= 128 ? k - 256 : k;
        const ks = k >>> 0;
        const c = {
          beqi: s32(x) === k, bnei: s32(x) !== k,
          blti: s32(x) < k, bgei: s32(x) >= k,
          bltui: x < ks, bgeui: x >= ks,
        }[mn];
        if (c) { nxt = (this.pc + 4 * d.bi_off) >>> 0; this.taken++; }
      } else if (mn === "b") nxt = (this.pc + 4 * d.off26) >>> 0;
      else if (mn === "bl") { R[30] = nxt | 0; nxt = (this.pc + 4 * d.off26) >>> 0; }
      else if (mn === "jr") nxt = R[d.rs1] >>> 0;
      else if (mn === "blr") { const t = R[d.rs1] >>> 0; R[30] = nxt | 0; nxt = t; }
      else if (mn === "loop0" || mn === "loop1") {
        const cnt = R[d.rb1] >>> 0;
        const end = (this.pc + 4 * d.off16) >>> 0;
        if (!(end > this.pc + 4)) throw new Error("empty loop body");
        if (cnt === 0) nxt = end;
        else this.loops[+mn.slice(-1)] = [cnt, (this.pc + 4) >>> 0, end];
      } else if (mn === "hlt") this.halted = true;
      else if (d.op === 0x3e) this.execQ(d, R);
      else throw new Error("unimplemented " + mn);

      if (wr !== null && rd) R[rd] = wr | 0;
      for (const sl of [1, 0]) {
        const lp = this.loops[sl];
        if (lp && nxt === lp[2]) {
          if (lp[0] > 1) { lp[0]--; nxt = lp[1]; this.loopJumps++; break; }
          this.loops[sl] = null;
        }
      }
      this.hist[mn] = (this.hist[mn] || 0) + 1;
      R[0] = 0;
      this.pc = nxt;
      this.n++;
    }
    execQ(d, R) {
      const Q = this.q;
      switch (d.qfn) {
        case QISA.qinit: Q.reset(d.qa === 0 ? 1 : d.qa); this.qReady = true; break;
        case QISA.qx: Q.x(d.qa); break;
        case QISA.qz: Q.z(d.qa); break;
        case QISA.qh: Q.h(d.qa); break;
        case QISA.qt: Q.t(d.qa); break;
        case QISA.qrx: Q.rx(d.qa, (d.theta / 65536) * 2 * Math.PI); break;
        case QISA.qrz: Q.rz(d.qa, (d.theta / 65536) * 2 * Math.PI); break;
        case QISA.qcx: Q.cx(d.qa, d.qb); break;
        case QISA.qswap: Q.swap(d.qa, d.qb); break;
        case QISA.qmeas:
          if (!this.qReady) throw new Error("qmeas before qinit");
          R[d.qa] = Q.measure(d.qb);
          break;
        case QISA.qprob:
          if (!this.qReady) throw new Error("qprob before qinit");
          R[d.qa] = Math.round(Q.probOne(d.qb) * 65536) | 0;
          break;
        default: throw new Error("illegal q function " + d.qfn);
      }
    }
    run(limit) {
      if (!limit) limit = 5e6;
      while (!this.halted && this.n < limit) this.step();
      if (!this.halted) throw new Error("step limit");
      return this.n;
    }
  }

  return {
    M32: M32, BASE: BASE, RAM_SIZE: RAM_SIZE, DATA_BASE: DATA_BASE,
    ISA: ISA, QISA: QISA,
    assemble: assemble, decode: decode, sx: sx, s32: s32,
    QuantumUnit: QuantumUnit,
    Core: Core,
    version: "0.2.0-js",
  };
});
