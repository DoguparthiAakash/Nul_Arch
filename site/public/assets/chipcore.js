/* NXD-0 gate-level model: evaluates the real synthesized NUL-mini netlist (SKY130 HD cells) cell by cell, with the SoC wrapper
   (boot ROM, 32x8 RAM, GPIO 0x80, cycle counter 0x84) written to mirror rtl/nxd0_soc.v and rtl/nxd0_top.v.
   Zero-delay logic function only: no timing, no glitches. Works in the browser (window.ChipCore) and in Node (module.exports). */
(function (root) {
  "use strict";
  function bus(map, base, n) { var a = []; for (var i = 0; i < n; i++) a.push(n === 1 ? map[base] : map[base + "[" + i + "]"]); return a; }

  function Chip(data) {
    this.d = data;
    this.nn = data.nets.length;
    this.v = new Uint8Array(this.nn);
    var body = "";
    for (var i = 0; i < data.expr.length; i++) body += "v[" + data.expr[i][0] + "]=" + data.expr[i][1] + ";";
    this.comb = new Function("v", body);
    this.flops = data.flops;
    var io = Object.assign({}, data.inputs, data.outputs);
    this.io = io;
    this.clk = io["clk"]; this.rst = io["rst"];
    this.inst = bus(io, "inst", 32); this.rdata = bus(io, "dmem_rdata", 8); this.sel = bus(io, "dbg_sel", 3);
    this.pc = bus(io, "pc", 8); this.addr = bus(io, "dmem_addr", 8); this.wdata = bus(io, "dmem_wdata", 8);
    this.we = io["dmem_we"]; this.dbg = bus(io, "dbg_reg", 8);
    this.netIndex = {}; for (var k = 0; k < this.nn; k++) this.netIndex[data.nets[k].n] = k;
    this.rom = new Uint32Array(64); this.ram = new Uint8Array(32);
    this.reset_state();
  }
  Chip.prototype.reset_state = function () {
    this.v.fill(0); this.ram.fill(0); this.gpio = 0; this.cyc = 0; this.cycles = 0; this.clkv = 0; this.rstv = 1; this.dbgsel = 0;
    this.v[1] = 1;
    this.settle();
  };
  Chip.prototype.loadRom = function (words) { this.rom.fill(0); for (var i = 0; i < words.length && i < 64; i++) this.rom[i] = words[i] >>> 0; };
  Chip.prototype.get = function (nets) { var x = 0; for (var i = 0; i < nets.length; i++) x |= this.v[nets[i]] << i; return x >>> 0; };
  Chip.prototype.set = function (nets, x) { for (var i = 0; i < nets.length; i++) this.v[nets[i]] = (x >>> i) & 1; };
  Chip.prototype.mmioRead = function (a) {
    if (a & 0x80) { var s = (a >> 2) & 3; return s === 0 ? this.gpio : s === 1 ? this.cyc : 0; }
    return this.ram[(a >> 2) & 31];
  };
  Chip.prototype.settle = function () {
    var v = this.v, d = this.d;
    for (var t = 0; t < d.ties.length; t++) v[d.ties[t][0]] = d.ties[t][1];
    v[1] = 1; v[0] = 0; v[this.clk] = this.clkv; v[this.rst] = this.rstv; this.set(this.sel, this.dbgsel);
    for (var it = 0; it < 6; it++) {
      var i0 = this.get(this.inst), r0 = this.get(this.rdata);
      this.set(this.inst, this.rom[(this.get(this.pc) >> 2) & 63]);
      this.comb(v);
      this.set(this.rdata, this.mmioRead(this.get(this.addr)));
      this.comb(v);
      if (it > 0 && this.get(this.inst) === i0 && this.get(this.rdata) === r0) break;
    }
  };
  /* one clock edge: rising (clk 0->1) latches state; falling just drops the clock */
  Chip.prototype.halfStep = function () {
    var v = this.v;
    if (this.clkv === 0) {
      var nxt = [], f = this.flops, i;
      for (i = 0; i < f.length; i++) {
        var q = v[f[i][0]];
        nxt.push(f[i][2] >= 0 ? (v[f[i][2]] ? v[f[i][1]] : q) : v[f[i][1]]);
      }
      var a = this.get(this.addr), we = v[this.we], wd = this.get(this.wdata), mmio = (a >> 7) & 1;
      var ncyc = this.rstv ? 0 : (this.cyc + 1) & 255, ngpio = this.gpio;
      if (this.rstv) ngpio = 0; else if (we && mmio && ((a >> 2) & 3) === 0) ngpio = wd;
      if (we && !mmio) this.ram[(a >> 2) & 31] = wd;
      for (i = 0; i < f.length; i++) v[f[i][0]] = nxt[i];
      this.cyc = ncyc; this.gpio = ngpio; this.clkv = 1; this.cycles++;
    } else this.clkv = 0;
    this.settle();
  };
  Chip.prototype.cycle = function () { this.halfStep(); this.halfStep(); };
  Chip.prototype.regs = function () {   // x0..x7 from the architectural register nets rf[i][b]
    var r = [0], i, b, x;
    for (i = 1; i < 8; i++) { x = 0; for (b = 0; b < 8; b++) { var k = this.netIndex["rf[" + i + "][" + b + "]"]; if (k !== undefined) x |= this.v[k] << b; } r.push(x); }
    return r;
  };
  Chip.prototype.pcValue = function () { return this.get(this.pc); };
  Chip.prototype.instValue = function () { return this.get(this.inst); };

  /* ---------------- RV-lite assembler (the subset NUL-mini implements; 8 registers x0..x7, 8-bit data) ---------------- */
  var RN = { zero: 0, ra: 1, sp: 2 };
  function reg(s, ln) {
    s = s.trim().toLowerCase(); if (s in RN) return RN[s];
    var m = /^x([0-7])$/.exec(s); if (!m) throw new Error("line " + ln + ": register '" + s + "' (this core has x0..x7)");
    return +m[1];
  }
  function pnum(s) { s = s.trim(); var neg = s[0] === "-"; if (neg || s[0] === "+") s = s.slice(1); var v = /^0x/i.test(s) ? parseInt(s, 16) : parseInt(s, 10); return neg ? -v : v; }
  var R3 = { add: [0, 0], sub: [0x20, 0], and: [0, 7], or: [0, 6], xor: [0, 4] };
  var I3 = { addi: 0, andi: 7, ori: 6, xori: 4 };
  var B3 = { beq: 0, bne: 1, blt: 4, bge: 5, bltu: 6, bgeu: 7 };
  function assemble(src) {
    var lines = src.split(/\r?\n/), items = [], labels = {}, pc = 0, ln = 0, out = [], errs = [];
    // pass 1: expand pseudos, find labels
    lines.forEach(function (raw, k) {
      ln = k + 1;
      var s = raw.replace(/(#|;|\/\/).*$/, "").trim(); if (!s) return;
      var m; while ((m = /^([A-Za-z_]\w*):\s*(.*)$/.exec(s))) { labels[m[1]] = pc; s = m[2].trim(); }
      if (!s) return;
      var mm = /^(\.?\w+)\s*(.*)$/.exec(s), op = mm[1].toLowerCase(), args = mm[2] ? mm[2].split(",").map(function (x) { return x.trim(); }) : [];
      var list = [];
      if (op === "nop") list.push(["addi", "x0", "x0", "0"]);
      else if (op === "mv") list.push(["addi", args[0], args[1], "0"]);
      else if (op === "not") list.push(["xori", args[0], args[1], "-1"]);
      else if (op === "neg") list.push(["sub", args[0], "x0", args[1]]);
      else if (op === "j") list.push(["jal", "x0", args[0]]);
      else if (op === "jr") list.push(["jalr", "x0", "0(" + args[0] + ")"]);
      else if (op === "ret") list.push(["jalr", "x0", "0(x1)"]);
      else if (op === "li") {
        var iv; try { iv = pnum(args[1]); } catch (e) { iv = NaN; }
        if (isNaN(iv)) errs.push("line " + ln + ": li needs a number");
        else if (iv >= -2048 && iv <= 2047) list.push(["addi", args[0], "x0", String(iv)]);
        else { var lo = ((iv << 20) >> 20), hi = ((iv - lo) >>> 12) & 0xfffff; list.push(["lui", args[0], String(hi)]); if (lo) list.push(["addi", args[0], args[0], String(lo)]); }
      } else if (op === ".word") list.push([".word", args[0]]);
      else list.push([op].concat(args));
      list.forEach(function (it) { items.push({ it: it, pc: pc, ln: ln, src: raw.trim() }); pc += 4; });
    });
    if (errs.length) throw new Error(errs[0]);
    // pass 2: encode
    items.forEach(function (x) {
      var it = x.it, op = it[0], L = x.ln, w, rd, rs1, rs2, imm, m;
      function memarg(a) { m = /^(.*)\((\s*\w+\s*)\)$/.exec(a); if (!m) throw new Error("line " + L + ": expected imm(reg)"); return [pnum(m[1] || "0"), reg(m[2], L)]; }
      function chk(v, lo, hi, what) { if (v < lo || v > hi) throw new Error("line " + L + ": " + what + " " + v + " out of range"); }
      if (op === ".word") w = pnum(it[1]) >>> 0;
      else if (op in R3) { rd = reg(it[1], L); rs1 = reg(it[2], L); rs2 = reg(it[3], L); w = (R3[op][0] << 25) | (rs2 << 20) | (rs1 << 15) | (R3[op][1] << 12) | (rd << 7) | 0x33; }
      else if (op in I3) { rd = reg(it[1], L); rs1 = reg(it[2], L); imm = pnum(it[3]); chk(imm, -2048, 2047, "immediate"); w = ((imm & 0xfff) << 20) | (rs1 << 15) | (I3[op] << 12) | (rd << 7) | 0x13; }
      else if (op === "lw") { rd = reg(it[1], L); var a = memarg(it[2]); chk(a[0], -2048, 2047, "offset"); w = ((a[0] & 0xfff) << 20) | (a[1] << 15) | (2 << 12) | (rd << 7) | 0x03; }
      else if (op === "sw") { rs2 = reg(it[1], L); var b = memarg(it[2]); chk(b[0], -2048, 2047, "offset"); w = (((b[0] >> 5) & 0x7f) << 25) | (rs2 << 20) | (b[1] << 15) | (2 << 12) | ((b[0] & 31) << 7) | 0x23; }
      else if (op in B3) {
        rs1 = reg(it[1], L); rs2 = reg(it[2], L); imm = isNaN(+it[3]) && !/^-?(0x)/i.test(it[3]) ? lab(it[3]) - x.pc : pnum(it[3]);
        chk(imm, -4096, 4094, "branch offset"); if (imm & 1) throw new Error("line " + L + ": odd branch offset");
        w = (((imm >> 12) & 1) << 31) | (((imm >> 5) & 0x3f) << 25) | (rs2 << 20) | (rs1 << 15) | (B3[op] << 12) | (((imm >> 1) & 15) << 8) | (((imm >> 11) & 1) << 7) | 0x63;
      } else if (op === "lui") { rd = reg(it[1], L); imm = pnum(it[2]); chk(imm, 0, 0xfffff, "lui immediate"); w = (imm << 12) | (rd << 7) | 0x37; }
      else if (op === "jal") {
        rd = reg(it[1], L); imm = (isNaN(+it[2]) && !/^-?(0x)/i.test(it[2])) ? lab(it[2]) - x.pc : pnum(it[2]);
        chk(imm, -1048576, 1048574, "jump offset"); if (imm & 1) throw new Error("line " + L + ": odd jump offset");
        w = (((imm >> 20) & 1) << 31) | (((imm >> 1) & 0x3ff) << 21) | (((imm >> 11) & 1) << 20) | (((imm >> 12) & 0xff) << 12) | (rd << 7) | 0x6f;
      } else if (op === "jalr") { rd = reg(it[1], L); var c = memarg(it[2]); chk(c[0], -2048, 2047, "offset"); w = ((c[0] & 0xfff) << 20) | (c[1] << 15) | (rd << 7) | 0x67; }
      else throw new Error("line " + L + ": unknown instruction '" + op + "' (supported: add sub and or xor addi andi ori xori lw sw beq bne blt bge bltu bgeu lui jal jalr; pseudos li mv nop j jr ret not neg)");
      function lab(n) { if (!(n in labels)) throw new Error("line " + L + ": unknown label '" + n + "'"); return labels[n]; }
      out.push({ pc: x.pc, word: w >>> 0, src: x.src, line: x.ln });
    });
    if (out.length > 64) throw new Error("program is " + out.length + " words; the NXD-0 boot ROM holds 64");
    return { words: out.map(function (o) { return o.word; }), items: out, labels: labels };
  }
  root.ChipCore = { Chip: Chip, assemble: assemble };
  if (typeof module !== "undefined" && module.exports) module.exports = root.ChipCore;
})(typeof window !== "undefined" ? window : globalThis);
