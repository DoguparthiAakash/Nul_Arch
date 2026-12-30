/* NUL-ISA v0.1 in JavaScript: assembler, disassembler and instruction-accurate simulator.
   Mirrors isa/nulisa.py and the core of isa/nulasm.py. Checked against the Python simulator by site/test_nulcore.js.
   Works in browsers and in Node (module.exports). Instruction-accurate, not cycle-accurate. */
(function (root) {
"use strict";
const BASE = 0x80000000, RAM_SIZE = 0x40000, DATA_BASE = 0x80010000, STACK_TOP = 0x80030000;
const ISA = {};
"add sub and or xor andn orn slt sltu mul udiv sdiv urem srem".split(" ").forEach((m, i) => ISA[m] = ["R", 0x00, i]);
"lslv lsrv asrv rorv".split(" ").forEach((m, i) => ISA[m] = ["RV", 0x01, i]);
"csel madd sdot4".split(" ").forEach((m, i) => ISA[m] = ["R4", 0x02, i]);
"clz ctz popcnt bswap sextb sexth".split(" ").forEach((m, i) => ISA[m] = ["U", 0x03, i]);
ISA.ubfx = ["BF", 0x04, 0]; ISA.sbfx = ["BF", 0x05, 0];
"addi slti sltiu andi ori xori".split(" ").forEach((m, i) => ISA[m] = ["I", 0x08 + i, 0]);
ISA.movhi = ["MOVHI", 0x0E, 0];
"lw lh lhu lb lbu".split(" ").forEach((m, i) => ISA[m] = ["LD", 0x10 + i, 0]);
"sw sh sb".split(" ").forEach((m, i) => ISA[m] = ["ST", 0x15 + i, 0]);
ISA.lwx = ["LDX", 0x18, 0]; ISA.swx = ["STX", 0x19, 0]; ISA.lwp = ["LDP", 0x1A, 0]; ISA.swp = ["STP", 0x1B, 0];
"beq bne blt bge bltu bgeu".split(" ").forEach((m, i) => ISA[m] = ["B", 0x20 + i, 0]);
"beqi bnei blti bgei bltui bgeui".split(" ").forEach((m, i) => ISA[m] = ["BI", 0x30 + i, 0]);   // extension Zbi
ISA.cbz = ["CB", 0x26, 0]; ISA.cbnz = ["CB", 0x27, 0]; ISA.b = ["J", 0x28, 0]; ISA.bl = ["J", 0x29, 0];
ISA.jr = ["JR", 0x2A, 0]; ISA.blr = ["JR", 0x2B, 0]; ISA.loop0 = ["CB", 0x2C, 0]; ISA.loop1 = ["CB", 0x2D, 0];
["padd8", "psub8", "paddsat8", "pmax8"].forEach((m, i) => ISA[m] = ["R", 0x1C, i]); ISA.phsum8 = ["U", 0x1C, 8]; ["cas", "amoadd", "amoswap"].forEach((m, i) => ISA[m] = ["R", 0x1D, i]);   // extension Za: atomics     // extension Zp
ISA.stm = ["MM", 0x3A, 0]; ISA.ldm = ["MM", 0x3B, 0];   // extension Zmm: several registers in one instruction
ISA.hlt = ["SYS", 0x3F, 0];
ISA.csrr = ["CSRR", 0x36, 0]; ISA.csrw = ["CSRW", 0x37, 0]; ISA.syscall = ["SYS", 0x38, 0]; ISA.eret = ["SYS", 0x39, 0]; ISA.wfi = ["SYS", 0x3C, 0];   // NUL-PRIV level 1 (Zpriv)
const CSR = { status: 0, cause: 1, epc: 2, tvec: 3, scratch: 4, time: 5, timecmp: 6, ptbase: 7, tval: 8 }, CSRN = ["status", "cause", "epc", "tvec", "scratch", "time", "timecmp", "ptbase", "tval"];
const CAUSE_IFAULT = 3, CAUSE_LFAULT = 4, CAUSE_SFAULT = 5, PTE_V = 1, PTE_R = 2, PTE_W = 4, PTE_X = 8;
class PF { constructor(cause, va) { this.cause = cause; this.va = va; } }
const ST_IE = 1, ST_PIE = 2, ST_K = 4, ST_PK = 8, CAUSE_TIMER = 0x80000001, CAUSE_SYSCALL = 1, CAUSE_ILLEGAL = 2;
const ST = { lsl: 0, lsr: 1, asr: 2, ror: 3 };
const ALIAS = { lr: 30, sp: 31, zero: 0, s8: 29 };
["a0", "a1", "a2", "a3"].forEach((n, i) => ALIAS[n] = 1 + i);
for (let i = 0; i <= 10; i++) ALIAS["t" + i] = 5 + i;
for (let i = 0; i <= 7; i++) ALIAS["s" + i] = 16 + i;
const SHIFTS = ["lsl", "lsr", "asr", "ror"];
const ALUI = { add: "addi", and: "andi", or: "ori", xor: "xori", slt: "slti", sltu: "sltiu" };

const s32 = v => v | 0;
const sx = (v, b) => (v >>> (b - 1)) & 1 ? v - 2 ** b : v;
const ror = (v, n) => { n &= 31; return n ? ((v >>> n) | (v << (32 - n))) >>> 0 : v >>> 0; };
const shifted = (v, st, sh) => st === 0 ? (v << sh) >>> 0 : st === 1 ? v >>> sh : st === 2 ? (s32(v) >> sh) >>> 0 : ror(v, sh);
const hex = (v, n = 8) => (v >>> 0).toString(16).padStart(n, "0");

class AsmError extends Error {
  constructor(msg, line, src) { super(msg); this.line = line; this.src = src; }
  format(name = "program") { return `${name}:${this.line}: error: ${this.message}` + (this.src ? `\n    ${this.src.trim()}` : ""); }
}

/* ---------- expressions ---------- */
function evaluate(text, syms) {
  const toks = text.match(/0[xX][0-9a-fA-F]+|0[bB][01]+|\d+|[A-Za-z_.][\w.]*|<<|>>|[-+*()&|^~,]/g) || [];
  if (toks.join("").length !== text.replace(/\s+/g, "").length) throw new Error(`cannot read expression '${text.trim()}'`);
  let i = 0;
  const peek = () => toks[i], next = () => toks[i++];
  function prim() {
    const t = next();
    if (t === undefined) throw new Error("incomplete expression");
    if (t === "-") return -prim();
    if (t === "+") return prim();
    if (t === "~") return ~prim();
    if (t === "(") { const v = or_(); if (next() !== ")") throw new Error("missing ')'"); return v; }
    if (/^\d|^0[xXbB]/.test(t)) return Number(t);
    if ((t === "hi" || t === "lo") && peek() === "(") {
      next(); const v = or_(); if (next() !== ")") throw new Error("missing ')'");
      return t === "hi" ? (v >>> 16) & 0xFFFF : v & 0xFFFF;
    }
    if (t in syms) return syms[t];
    throw new Error(`unknown name '${t}'`);
  }
  function mul() { let v = prim(); while (peek() === "*") { next(); v = Math.imul(v, prim()); } return v; }
  function add() { let v = mul(); while (peek() === "+" || peek() === "-") v = next() === "+" ? v + mul() : v - mul(); return v; }
  function sh() { let v = add(); while (peek() === "<<" || peek() === ">>") v = next() === "<<" ? v << add() : v >> add(); return v; }
  function and_() { let v = sh(); while (peek() === "&") { next(); v &= sh(); } return v; }
  function xor_() { let v = and_(); while (peek() === "^") { next(); v ^= and_(); } return v; }
  function or_() { let v = xor_(); while (peek() === "|") { next(); v |= xor_(); } return v; }
  const v = or_();
  if (i < toks.length) throw new Error(`unexpected '${toks[i]}'`);
  return v;
}

function splitOps(s) {
  const out = []; let depth = 0, cur = "";
  for (const ch of s) {
    if (ch === "[" || ch === "(") depth++;
    if (ch === "]" || ch === ")") depth--;
    if (ch === "," && depth === 0) { out.push(cur.trim()); cur = ""; } else cur += ch;
  }
  if (cur.trim() || out.length) out.push(cur.trim());
  return out.filter(x => x !== "");
}
function lev(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return d[a.length][b.length];
}
const PSEUDO = ["ret", "nop", "mov", "li", "la", "clr", "neg", "not", "inc", "dec", "push", "pop", "call", "beqz", "bnez", "bgt", "ble", "bgtu", "bleu", "min", "max", "lal", ...SHIFTS];
function didYouMean(mn) {
  let best = null, bd = 3;
  for (const c of [...Object.keys(ISA), ...PSEUDO]) { const d = lev(mn, c); if (d < bd) { bd = d; best = c; } }
  return best;
}
function regNum(t) {
  t = t.trim().toLowerCase();
  if (t in ALIAS) return ALIAS[t];
  const m = /^r(\d+)$/.exec(t);
  if (!m || +m[1] > 31) throw new Error(`bad register '${t}'`);
  return +m[1];
}
const isReg = t => { try { regNum(t); return true; } catch (e) { return false; } };

/* ---------- assembler ---------- */
function assemble(text) {
  const lines = text.split(/\r?\n/);
  const syms = { DATA_BASE, STACK_TOP };
  const src = [];
  lines.forEach((raw, i) => {
    let t = raw.split(";")[0].split("//")[0].trim();
    if (t) src.push({ ln: i + 1, t, raw });
  });
  const fail = (e, s) => { throw e instanceof AsmError ? e : new AsmError(e.message || String(e), s.ln, s.raw); };
  const ev = (e, s) => { try { return evaluate(e, syms); } catch (x) { return fail(x, s); } };
  const peel = s => { const labs = []; let t = s.t, m; while ((m = /^([A-Za-z_.][\w.]*):\s*(.*)$/.exec(t))) { labs.push(m[1]); t = m[2]; } return [labs, t]; };
  for (const s of src) {                          // constants first, so order does not matter
    const m = /^\.(?:equ|set)\s+(\w+)\s*,\s*(.+)$/i.exec(peel(s)[1]);
    if (m) syms[m[1]] = ev(m[2], s);
  }
  let section = "text"; const data = [];
  for (const s of src) {                          // data layout
    const [labs, t] = peel(s);
    if (section === "data") for (const l of labs) syms[l] = DATA_BASE + data.length;
    const d = /^\.(\w+)\s*(.*)$/.exec(t);
    if (!d) continue;
    const dn = d[1].toLowerCase(), rest = d[2];
    if (dn === "text" || dn === "data") section = dn;
    else if (dn === "equ" || dn === "set") continue;
    else if (section !== "data") fail(new Error(["word", "half", "byte", "space", "ascii", "asciz", "align"].includes(dn) ? `.${dn} is only allowed in a .data section` : `unknown directive .${dn}`), s);
    else if (["word", "half", "byte"].includes(dn)) {
      const sz = { word: 4, half: 2, byte: 1 }[dn];
      for (const e of splitOps(rest)) { const v = ev(e, s) >>> 0; for (let k = 0; k < sz; k++) data.push((v >>> (8 * k)) & 255); }
    } else if (dn === "space") { const n = ev(rest, s); for (let k = 0; k < n; k++) data.push(0); }
    else if (dn === "align") { const a = 1 << ev(rest, s); while (data.length % a) data.push(0); }
    else if (dn === "ascii" || dn === "asciz") {
      const m = /^"(.*)"$/.exec(rest.trim()); if (!m) fail(new Error("expected a quoted string"), s);
      for (const ch of m[1].replace(/\\n/g, "\n").replace(/\\t/g, "\t").replace(/\\0/g, "\0")) data.push(ch.charCodeAt(0) & 255);
      if (dn === "asciz") data.push(0);
    } else fail(new Error(`unknown directive .${dn}`), s);
  }
  const items = [], labels = {}, lineOf = [];
  section = "text";
  const emit = (s, mn, ...ops) => { items.push({ mn, ops, s }); };
  for (const s of src) {                          // code
    const [labs, t] = peel(s);
    if (section === "text") for (const l of labs) { if (l in labels) fail(new Error(`label '${l}' defined twice`), s); labels[l] = items.length; }
    if (!t) continue;
    if (t.startsWith(".")) { const dn = t.slice(1).split(/\s/)[0].toLowerCase(); if (dn === "text" || dn === "data") section = dn; continue; }
    if (section === "data") fail(new Error("instructions are not allowed in a .data section"), s);
    const sp = t.search(/\s/), mn = (sp < 0 ? t : t.slice(0, sp)).toLowerCase(), ops = splitOps(sp < 0 ? "" : t.slice(sp));
    try { lower(mn, ops, (...a) => emit(s, ...a), e => evaluate(e, syms)); }
    catch (x) {
      if (x instanceof AsmError) throw x;
      let msg = x.message;
      if (!(mn in ISA) && !PSEUDO.includes(mn)) { const n = didYouMean(mn); msg = `unknown instruction '${mn}'` + (n ? ` (did you mean '${n}'?)` : ""); }
      else if (x instanceof TypeError || /undefined/.test(msg)) msg = `wrong number of operands for '${mn}'`;
      throw new AsmError(msg, s.ln, s.raw);
    }
  }
  CURSYMS = syms;
  const words = items.map((it, i) => {
    try { return encode(it, 4 * i, labels); } catch (x) { throw new AsmError(x.message, it.s.ln, it.s.raw); }
  });
  return { words, items, labels, data: Uint8Array.from(data), syms, lines: items.map(it => it.s.ln) };
}

function lower(mn, ops, E, imm) {
  const R = o => "r" + regNum(o);
  if (mn === "li" || mn === "la") {
    const v = imm(ops[1]) >>> 0, sv = s32(v);
    if (sv >= -32768 && sv < 32768) return E("addi", R(ops[0]), "r0", String(sv));
    E("movhi", R(ops[0]), String(v >>> 16));
    if (v & 0xFFFF) E("ori", R(ops[0]), R(ops[0]), String(v & 0xFFFF));
    return;
  }
  if (mn === "lal") { E("movhi", R(ops[0]), "@hi:" + ops[1]); return E("ori", R(ops[0]), R(ops[0]), "@lo:" + ops[1]); }
  if (mn === "ret") return E("jr", "r30");
  if (mn === "nop") return E("add", "r0", "r0", "r0");
  if (mn === "mov") return E("or", R(ops[0]), "r0", R(ops[1]));
  if (mn === "clr") return E("add", R(ops[0]), "r0", "r0");
  if (mn === "neg") return E("sub", R(ops[0]), "r0", R(ops[1]));
  if (mn === "not") return E("orn", R(ops[0]), "r0", R(ops[1]));
  if (mn === "inc" || mn === "dec") { const k = ops.length > 1 ? imm(ops[1]) : 1; return E("addi", R(ops[0]), R(ops[0]), String(mn === "inc" ? k : -k)); }
  if (mn === "push") { const rs = ops.map(R); E("addi", "r31", "r31", String(-4 * rs.length)); rs.forEach((r, k) => E("sw", r, `[r31, ${4 * k}]`)); return; }
  if (mn === "pop") { const rs = ops.map(R); rs.forEach((r, k) => E("lw", r, `[r31, ${4 * k}]`)); return E("addi", "r31", "r31", String(4 * rs.length)); }
  if (mn === "pushm" || mn === "popm") return E(mn === "pushm" ? "stm" : "ldm", "r31!", R(ops[0]), R(ops[1]));
  if (mn === "stm" || mn === "ldm") { const wb = ops[0].trim().endsWith("!"); return E(mn, R(ops[0].trim().replace(/!$/, "")) + (wb ? "!" : ""), R(ops[1]), R(ops[2])); }
  if (mn === "call") return E("bl", ops[0]);
  if (mn === "beqz") return E("cbz", R(ops[0]), ops[1]);
  if (mn === "bnez") return E("cbnz", R(ops[0]), ops[1]);
  if (["bgt", "ble", "bgtu", "bleu"].includes(mn)) return E({ bgt: "blt", ble: "bge", bgtu: "bltu", bleu: "bgeu" }[mn], R(ops[1]), R(ops[0]), ops[2]);
  if (mn === "min" || mn === "max") {
    const d = R(ops[0]), a = R(ops[1]), b = R(ops[2]);
    if (d === a || d === b) throw new Error(`${mn}: destination must differ from both sources`);
    mn === "min" ? E("slt", d, b, a) : E("slt", d, a, b);
    return E("csel", d, b, a, d);
  }
  if (SHIFTS.includes(mn)) {
    if (isReg(ops[2])) return E({ lsl: "lslv", lsr: "lsrv", asr: "asrv", ror: "rorv" }[mn], R(ops[0]), R(ops[1]), R(ops[2]));
    const k = imm(ops[2]); if (!(k >= 0 && k < 32)) throw new Error("shift amount must be 0..31");
    return k ? E("add", R(ops[0]), "r0", R(ops[1]), `${mn} ${k}`) : E("or", R(ops[0]), "r0", R(ops[1]));
  }
  if ((mn in ALUI || mn === "sub" || mn === "mul") && ops.length === 3 && !isReg(ops[2])) {
    const k = imm(ops[2]);
    if (mn === "sub") return E("addi", R(ops[0]), R(ops[1]), String(-k));
    if (mn === "mul") {
      if (!(k > 0 && (k & (k - 1)) === 0)) throw new Error("multiply by an immediate needs a power of two; load the constant into a register");
      const n = Math.log2(k); return n ? E("add", R(ops[0]), "r0", R(ops[1]), `lsl ${n}`) : E("or", R(ops[0]), "r0", R(ops[1]));
    }
    return E(ALUI[mn], R(ops[0]), R(ops[1]), String(k));
  }
  if (mn === "ld" || mn === "st") return lower(mn === "ld" ? "lw" : "sw", ops, E, imm);
  if (!(mn in ISA)) throw new Error(`unknown instruction '${mn}'`);
  E(mn, ...ops.map((o, i) => o));
  // operand validation happens in encode()
}

let CURSYMS = { DATA_BASE, STACK_TOP };
function parseItem(it) {
  const mn = it.mn, [f] = ISA[mn], o = it.ops, d = { mn };
  const num = e => evaluate(e, CURSYMS);
  const R = regNum;
  const need = n => { if (o.length !== n) throw new Error(`wrong number of operands for '${mn}'`); };
  if (f === "R") {
    if (o.length === 4) { const m = /^(lsl|lsr|asr|ror)\s+#?(\w+)$/i.exec(o[3]); if (!m) throw new Error("bad shift operand (use lsl, lsr, asr or ror and a count)"); d.st = ST[m[1].toLowerCase()]; d.sh = num(m[2]); if (!(d.sh >= 0 && d.sh < 32)) throw new Error("shift amount must be 0..31"); }
    else { need(3); d.st = 0; d.sh = 0; }
    d.rd = R(o[0]); d.rs1 = R(o[1]); d.rs2 = R(o[2]);
  } else if (f === "RV") { need(3); d.rd = R(o[0]); d.rs1 = R(o[1]); d.rs2 = R(o[2]); }
  else if (f === "R4") { need(4); d.rd = R(o[0]); d.rs1 = R(o[1]); d.rs2 = R(o[2]); d.rc = R(o[3]); }
  else if (f === "U") { need(2); d.rd = R(o[0]); d.rs1 = R(o[1]); }
  else if (f === "BF") { need(4); d.rd = R(o[0]); d.rs1 = R(o[1]); d.lsb = num(o[2]); d.w = num(o[3]); if (!(d.w >= 1 && d.lsb >= 0 && d.lsb + d.w <= 32)) throw new Error("bit-field out of range"); }
  else if (f === "I" && o.length === 3 && o[2][0] === "@") { d.rd = R(o[0]); d.rs1 = R(o[1]); d.imm = 0; d.lab = o[2].slice(1); }
  else if (f === "MOVHI" && o.length === 2 && o[1][0] === "@") { d.rd = R(o[0]); d.imm = 0; d.lab = o[1].slice(1); }
  else if (f === "I") { need(3); d.rd = R(o[0]); d.rs1 = R(o[1]); d.imm = num(o[2]); chkImm(mn, d.imm); }
  else if (f === "MOVHI") { need(2); d.rd = R(o[0]); d.imm = num(o[1]) & 0xFFFF; }
  else if (f === "CSRR" || f === "CSRW") { need(2); const cs = t => { t = t.trim().toLowerCase(); const v = t in CSR ? CSR[t] : num(t); if (!(v >= 0 && v < 9)) throw new Error(`unknown control register ${t}`); return v; };
    if (f === "CSRR") { d.rd = R(o[0]); d.imm = cs(o[1]); } else { d.imm = cs(o[0]); d.rs1 = R(o[1]); } }
  else if (f === "LD" || f === "ST") {
    need(2); const m = /^\[\s*(\w+)\s*(?:,\s*#?(.+?))?\s*\]$/.exec(o[1]); if (!m) throw new Error("bad address (use [register, offset])");
    d.rd = R(o[0]); d.rs1 = R(m[1]); d.imm = m[2] ? num(m[2]) : 0; chkImm("addi", d.imm);
  } else if (f === "LDX" || f === "STX") {
    need(2); const m = /^\[\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*lsl\s*#?(\d+))?\s*\]$/i.exec(o[1]); if (!m) throw new Error("bad address (use [base, index, lsl n])");
    d.rd = R(o[0]); d.rs1 = R(m[1]); d.rs2 = R(m[2]); d.sh = +(m[3] || 0); if (d.sh > 31) throw new Error("shift amount must be 0..31");
  } else if (f === "LDP" || f === "STP") {
    need(3); const m = /^\[\s*(\w+)\s*\]$/.exec(o[1]); if (!m) throw new Error("bad address (use [register], offset)");
    d.rd = R(o[0]); d.rs1 = R(m[1]); if (d.rd === d.rs1) throw new Error("rd == base is reserved"); d.imm = num(o[2]); chkImm("addi", d.imm);
  } else if (f === "B") { need(3); d.rs1 = R(o[0]); d.rs2 = R(o[1]); d.target = o[2]; }
  else if (f === "CB") { need(2); d.rs1 = R(o[0]); d.target = o[1]; }
  else if (f === "BI") { need(3); d.rs1 = R(o[0]); d.imm = num(o[1]); const lo = /ui$/.test(mn) ? 0 : -128, hi = /ui$/.test(mn) ? 255 : 127; if (d.imm < lo || d.imm > hi) throw new Error(`${mn}: immediate ${d.imm} out of range ${lo}..${hi}`); d.target = o[2]; }
  else if (f === "MM") { need(3); d.wb = /!$/.test(o[0].trim()) ? 1 : 0; d.rs1 = R(o[0].trim().replace(/!$/, "")); d.rd = R(o[1]); d.rs2 = R(o[2]);
    if (d.rd > d.rs2) throw new Error("first register must not be above the last"); if (d.wb && d.rd <= d.rs1 && d.rs1 <= d.rs2) throw new Error("base register inside the list with write-back is reserved"); }
  else if (f === "J") { need(1); d.target = o[0]; }
  else if (f === "JR") { need(1); d.rs1 = R(o[0]); }
  else if (f === "SYS") need(0);
  return d;
}
function chkImm(mn, v) {
  if (["addi", "slti", "sltiu"].includes(mn)) { if (!(v >= -32768 && v < 32768)) throw new Error("immediate out of range (-32768 to 32767)"); }
  else if (!(v >= 0 && v < 65536)) throw new Error("immediate out of range (0 to 65535)");
}
function encode(it, pc, labels) {
  const d = parseItem(it), mn = it.mn, [f, op, fn] = ISA[mn];
  let w = op * 2 ** 26;
  const off = bits => {
    if (!(d.target in labels)) throw new Error(`unknown label '${d.target}'`);
    const o = labels[d.target] - pc / 4;
    if (!(o >= -(2 ** (bits - 1)) && o < 2 ** (bits - 1))) throw new Error("branch out of range");
    return o & (2 ** bits - 1);
  };
  if (d.lab) { const [k, nm] = d.lab.split(":"); if (!(nm in labels)) throw new Error(`unknown label '${nm}'`); const a = BASE + 4 * labels[nm]; d.imm = k === "hi" ? a >>> 16 : a & 0xFFFF; }
  const or = (x, sh) => { w += (x >>> 0) * 2 ** sh; };
  if (f === "R") { or(d.rd, 21); or(d.rs1, 16); or(d.rs2, 11); or(d.st, 9); or(d.sh, 4); or(fn, 0); }
  else if (f === "RV") { or(d.rd, 21); or(d.rs1, 16); or(d.rs2, 11); or(fn, 0); }
  else if (f === "R4") { or(d.rd, 21); or(d.rs1, 16); or(d.rs2, 11); or(d.rc, 6); or(fn, 0); }
  else if (f === "U") { or(d.rd, 21); or(d.rs1, 16); or(fn, 0); }
  else if (f === "BF") { or(d.rd, 21); or(d.rs1, 16); or(d.w - 1, 5); or(d.lsb, 0); }
  else if (["I", "LD", "ST", "LDP", "STP"].includes(f)) { or(d.rd, 21); or(d.rs1, 16); or(d.imm & 0xFFFF, 0); }
  else if (f === "MOVHI") { or(d.rd, 21); or(d.imm, 0); }
  else if (f === "CSRR") { or(d.rd, 21); or(d.imm, 0); }
  else if (f === "CSRW") { or(d.rs1, 16); or(d.imm, 0); }
  else if (f === "LDX" || f === "STX") { or(d.rd, 21); or(d.rs1, 16); or(d.rs2, 11); or(d.sh, 4); }
  else if (f === "B") { or(d.rs1, 21); or(d.rs2, 16); or(off(16), 0); }
  else if (f === "CB") { or(d.rs1, 21); or(off(16), 0); }
  else if (f === "BI") { or(d.rs1, 21); or(d.imm & 0xFF, 13); or(off(13), 0); }
  else if (f === "J") or(off(26), 0);
  else if (f === "JR") or(d.rs1, 16);
  else if (f === "MM") { or(d.rd, 21); or(d.rs1, 16); or(d.rs2, 11); or(d.wb, 0); }
  return w >>> 0;
}

/* ---------- decode / disassemble ---------- */
function decode(w) {
  const op = w >>> 26; let found = null;
  for (const [m, [f, o, fn]] of Object.entries(ISA)) {
    if (o !== op) continue;
    if (f === "R") { if (fn === (w & 15)) found = m; }
    else if (f === "RV") { if (fn === (w & 3)) found = m; }
    else if (f === "R4") { if (fn === (w & 63)) found = m; }
    else if (f === "U") { if (fn === (w & 15)) found = m; }
    else found = m;
    if (found) break;
  }
  if (!found) throw new Error(`illegal instruction ${hex(w)}`);
  return { mn: found, fmt: ISA[found][0], rd: (w >>> 21) & 31, rs1: (w >>> 16) & 31, rs2: (w >>> 11) & 31, rb1: (w >>> 21) & 31,
    st: (w >>> 9) & 3, sh: (w >>> 4) & 31, rc: (w >>> 6) & 31, imm: w & 0xFFFF, lsb: w & 31, wd: ((w >>> 5) & 31) + 1,
    off16: sx(w & 0xFFFF, 16), off26: sx(w & 0x3FFFFFF, 26), wb: w & 1, biImm: (w >>> 13) & 255, biOff: sx(w & 0x1FFF, 13) };
}
function disasm(w, pc) {
  const d = decode(w), r = n => "r" + n, m = d.mn, T = off => hex((pc + 4 * off) >>> 0);
  switch (d.fmt) {
    case "R": return `${m} ${r(d.rd)}, ${r(d.rs1)}, ${r(d.rs2)}` + (d.st || d.sh ? `, ${SHIFTS[d.st]} ${d.sh}` : "");
    case "RV": return `${m} ${r(d.rd)}, ${r(d.rs1)}, ${r(d.rs2)}`;
    case "R4": return `${m} ${r(d.rd)}, ${r(d.rs1)}, ${r(d.rs2)}, ${r(d.rc)}`;
    case "U": return `${m} ${r(d.rd)}, ${r(d.rs1)}`;
    case "BF": return `${m} ${r(d.rd)}, ${r(d.rs1)}, ${d.lsb}, ${d.wd}`;
    case "I": return `${m} ${r(d.rd)}, ${r(d.rs1)}, ${["addi", "slti", "sltiu"].includes(m) ? sx(d.imm, 16) : d.imm}`;
    case "MOVHI": return `${m} ${r(d.rd)}, ${d.imm}`;
    case "LD": case "ST": return `${m} ${r(d.rd)}, [${r(d.rs1)}, ${sx(d.imm, 16)}]`;
    case "LDX": case "STX": return `${m} ${r(d.rd)}, [${r(d.rs1)}, ${r(d.rs2)}, lsl ${d.sh}]`;
    case "LDP": case "STP": return `${m} ${r(d.rd)}, [${r(d.rs1)}], ${sx(d.imm, 16)}`;
    case "MM": return `${m} ${r(d.rs1)}${d.wb ? "!" : ""}, ${r(d.rd)}, ${r(d.rs2)}`;
    case "B": return `${m} ${r(d.rb1)}, ${r(d.rs1)}, ${T(d.off16)}`;
    case "CB": return `${m} ${r(d.rb1)}, ${T(d.off16)}`;
    case "BI": return `${m} ${r(d.rb1)}, ${/ui$/.test(m) || d.biImm < 128 ? d.biImm : d.biImm - 256}, ${T(d.biOff)}`;
    case "CSRR": return `csrr ${r(d.rd)}, ${d.imm}`;
    case "CSRW": return `csrw ${d.imm}, ${r(d.rs1)}`;
    case "J": return `${m} ${T(d.off26)}`;
    case "JR": return `${m} ${r(d.rs1)}`;
    default: return m;
  }
}

/* ---------- simulator ---------- */
function sdivJS(a, b) { a = s32(a); b = s32(b); if (b === 0) return 0; return Math.trunc(a / b) | 0; }   // INT_MIN / -1 wraps to INT_MIN (2^31 | 0)
function sremJS(a, b) { a = s32(a); b = s32(b); return b === 0 ? a : a - Math.imul(sdivJS(a, b), b); }
const UNIT = { add: "alu", sub: "alu", and: "alu", or: "alu", xor: "alu", andn: "alu", orn: "alu", slt: "alu", sltu: "alu", mul: "mul", udiv: "div", sdiv: "div", urem: "div", srem: "div", madd: "mul", sdot4: "dot",
  csel: "sel", clz: "bit", ctz: "bit", popcnt: "bit", bswap: "bit", sextb: "bit", sexth: "bit", ubfx: "bit", sbfx: "bit", movhi: "alu" };
function unitOf(d) {
  if (UNIT[d.mn]) return d.fmt === "R" && d.st ? "shift" : UNIT[d.mn];
  const f = d.fmt;
  if (["lslv", "lsrv", "asrv", "rorv"].includes(d.mn)) return "shift";
  if (f === "I") return "alu";
  if (["LD", "ST", "LDX", "STX", "LDP", "STP", "MM"].includes(f)) return "lsu";
  if (["B", "CB", "BI", "J", "JR"].includes(f)) return d.mn.startsWith("loop") ? "loop" : "branch";
  return "sys";
}
function readsOf(d) {
  switch (d.fmt) {
    case "R": case "RV": case "LDX": return d.fmt === "LDX" ? [d.rs1, d.rs2] : [d.rs1, d.rs2];
    case "R4": return [d.rs1, d.rs2, d.rc];
    case "U": case "BF": case "I": case "LD": case "LDP": case "JR": case "CSRW": return [d.rs1];
    case "ST": case "STP": return [d.rs1, d.rd];
    case "STX": return [d.rs1, d.rs2, d.rd];
    case "MM": { const l = [d.rs1]; if (d.mn === "stm") for (let i = d.rd; i <= d.rs2; i++) l.push(i); return l; }
    case "B": return [d.rb1, d.rs1];
    case "CB": case "BI": return [d.rb1];
    default: return [];
  }
}

const DCACHE = new Map();
class Core {
  constructor(words, data) {
    this.words = words.slice(); this.mem = new Uint8Array(RAM_SIZE);
    words.forEach((w, i) => { for (let k = 0; k < 4; k++) this.mem[4 * i + k] = (w >>> (8 * k)) & 255; });
    data = data || new Uint8Array(0);
    const o = DATA_BASE - BASE; if (o + data.length > RAM_SIZE) throw new Error("data too large");
    this.mem.set(data, o);
    this.initialData = data;
    this.r = new Array(32).fill(0); this.pc = BASE; this.n = 0; this.halted = false;
    this.taken = 0; this.loops = [null, null]; this.loopJumps = 0; this.hist = {};
    this.progEnd = BASE + 4 * words.length; this.undo = [];
    this.error = null; this.csr = { status: ST_K, cause: 0, epc: 0, tvec: 0, scratch: 0, timecmp: 0xFFFFFFFF, ptbase: 0, tval: 0 }; this.traps = 0; this.slept = false; this.walks = 0; this.extraCycles = 0; this.mmWords = 0;
  }
  xlate(va, kind) {   // user-mode translation, two levels of 10 + 10 + 12 bits; kernel mode and ptbase 0 use physical addresses
    const c = this.csr; if ((c.status & ST_K) || c.ptbase === 0) return va;
    const cause = kind === "x" ? CAUSE_IFAULT : kind === "r" ? CAUSE_LFAULT : CAUSE_SFAULT, need = kind === "x" ? PTE_X : kind === "r" ? PTE_R : PTE_W;
    const word = pa => { const o = pa - BASE; if (!(o >= 0 && o <= RAM_SIZE - 4 && pa % 4 === 0)) throw new Error(`bad page-table address ${hex(pa)}`); return (this.mem[o] | this.mem[o + 1] << 8 | this.mem[o + 2] << 16 | this.mem[o + 3] << 24) >>> 0; };
    this.walks++;
    const p1 = word(c.ptbase + 4 * (va >>> 22)); if (!(p1 & PTE_V)) throw new PF(cause, va);
    const p2 = word(((p1 & ~0xFFF) >>> 0) + 4 * ((va >>> 12) & 0x3FF)); if (!(p2 & PTE_V) || !(p2 & need)) throw new PF(cause, va);
    return (((p2 & ~0xFFF) >>> 0) | (va & 0xFFF)) >>> 0;
  }
  ld(a, size, signed, kind = "r") {
    if (a % size === 0) a = this.xlate(a, kind);
    const o = a - BASE;
    if (!(o >= 0 && o <= RAM_SIZE - size && a % size === 0)) throw new Error(`bad memory access at ${hex(a)}`);
    let v = 0; for (let k = size - 1; k >= 0; k--) v = v * 256 + this.mem[o + k];
    return signed ? sx(v, 8 * size) >>> 0 : v;
  }
  st(a, v, size, rec) {
    if (a % size === 0) a = this.xlate(a, "w");
    const o = a - BASE;
    if (!(o >= 0 && o <= RAM_SIZE - size && a % size === 0)) throw new Error(`bad memory access at ${hex(a)}`);
    if (o < 4 * ((this.progEnd - BASE) / 4)) throw new Error(`store into code at ${hex(a)}`);
    rec.mem.push([o, this.mem.slice(o, o + size)]);
    for (let k = 0; k < size; k++) this.mem[o + k] = (v >>> (8 * k)) & 255;
  }
  /* Executes one instruction. Returns an event describing what happened (used by the viewer). Throws on a fault. */
  trap(cause, epc) {
    const c = this.csr; c.epc = epc >>> 0; c.cause = cause >>> 0; let st = c.status;
    st = (st & ~(ST_IE | ST_PIE | ST_PK)) | (st & ST_IE ? ST_PIE : 0) | (st & ST_K ? ST_PK : 0) | ST_K; c.status = st; this.pc = c.tvec >>> 0; this.traps++;
  }
  step() {
    try { return this.stepInner(); }
    catch (e) {
      if (!(e instanceof PF)) throw e;
      const R = this.r, pc = this.pc, csr = this.csr;   // not retired: the instruction runs again after the handler maps the page
      const rec = this.fast ? { mem: [] } : { r: R.slice(), pc, n: this.n, halted: this.halted, loops: this.loops.map(l => l && l.slice()), taken: this.taken, lj: this.loopJumps, mem: [], hist: null, csr: { ...csr }, traps: this.traps };
      csr.tval = e.va >>> 0; this.trap(e.cause, pc); if (!this.fast) this.undo.push(rec);
      const nm = e.cause === CAUSE_IFAULT ? "instruction" : e.cause === CAUSE_LFAULT ? "load" : "store";
      return { pc, word: 0, mn: "(page fault)", d: { mn: "(page fault)", fmt: "SYS" }, unit: "sys", reads: [], wreg: null, wval: null, mem: null, branch: { taken: true, target: this.pc }, loopback: false, loopset: null, text: `${nm} page fault at ${hex(e.va)}: jump to the trap vector`, nextpc: this.pc, halted: false, interrupt: true };
    }
  }
  stepInner() {
    const R = this.r, pc = this.pc, csr = this.csr;
    if ((csr.status & ST_IE) && (this.n >>> 0) >= csr.timecmp && !this.loops[0] && !this.loops[1]) {
      const rec = this.fast ? { mem: [] } : { r: R.slice(), pc, n: this.n, halted: this.halted, loops: this.loops.map(l => l && l.slice()), taken: this.taken, lj: this.loopJumps, mem: [], hist: null, csr: { ...csr }, traps: this.traps };
      this.trap(CAUSE_TIMER, this.slept ? (pc + 4) >>> 0 : pc); this.slept = false; if (!this.fast) this.undo.push(rec);
      return { pc, word: 0, mn: "(timer interrupt)", d: { mn: "(timer interrupt)", fmt: "SYS" }, unit: "sys", reads: [], wreg: null, wval: null, mem: null, branch: { taken: true, target: this.pc }, loopback: false, loopset: null, text: "timer interrupt: jump to the trap vector", nextpc: this.pc, halted: false, interrupt: true };
    }
    const w = this.ld(pc, 4, false, "x"); let d = DCACHE.get(w); if (d === undefined) { d = decode(w); DCACHE.set(w, d); } const mn = d.mn, fast = this.fast;
    const rec = fast ? { mem: [] } : { r: R.slice(), pc, n: this.n, halted: this.halted, loops: this.loops.map(l => l && l.slice()), taken: this.taken, lj: this.loopJumps, mem: [], hist: mn, csr: { ...csr }, traps: this.traps };
    const rd = d.rd, a = R[d.rs1], b = R[d.rs2];
    let nxt = (pc + 4) >>> 0, wr = null; const ev = fast ? { mn, d, wreg: null, wval: null, mem: null, branch: null, loopback: false, loopset: null } : { pc, word: w, mn, d, unit: unitOf(d), reads: readsOf(d), wreg: null, wval: null, mem: null, branch: null, loopback: false, loopset: null, text: disasm(w, pc) };
    try {
      if (["add", "sub", "and", "or", "xor", "andn", "orn", "slt", "sltu", "mul", "udiv", "sdiv", "urem", "srem"].includes(mn)) {
        const x = shifted(b, d.st, d.sh);
        wr = ({ add: () => a + x, sub: () => a - x, and: () => a & x, or: () => a | x, xor: () => a ^ x, andn: () => a & ~x, orn: () => a | ~x,
          slt: () => +(s32(a) < s32(x)), sltu: () => +(a < x), mul: () => Math.imul(a, x),
          udiv: () => (x === 0 ? 0 : Math.floor(a / x)), sdiv: () => sdivJS(a, x), urem: () => (x === 0 ? a : a % x), srem: () => sremJS(a, x) })[mn]() >>> 0;
      } else if (["lslv", "lsrv", "asrv", "rorv"].includes(mn)) {
        const n = b & 31; wr = ({ lslv: () => a << n, lsrv: () => a >>> n, asrv: () => s32(a) >> n, rorv: () => ror(a, n) })[mn]() >>> 0;
      } else if (mn === "padd8" || mn === "psub8" || mn === "paddsat8" || mn === "pmax8") {
        wr = 0; for (let i = 0; i < 4; i++) { const x = sx((a >>> 8 * i) & 255, 8), y = sx((b >>> 8 * i) & 255, 8);
          const v = mn === "padd8" ? x + y : mn === "psub8" ? x - y : mn === "paddsat8" ? Math.max(-128, Math.min(127, x + y)) : Math.max(x, y); wr |= (v & 255) << 8 * i; } wr >>>= 0;
      } else if (mn === "cas" || mn === "amoadd" || mn === "amoswap") {
        if (a % 4 !== 0) throw new Error(`misaligned ${mn} at ${hex(a)}`);
        const old = this.ld(a, 4, false, "w"), nw = mn === "cas" ? (old === R[rd] ? b : old) : mn === "amoadd" ? (old + b) >>> 0 : b;
        if (nw !== old || mn !== "cas") this.st(a, nw, 4, rec); ev.mem = { addr: a, size: 4, store: true, value: nw }; wr = old;
      } else if (mn === "phsum8") { let t = 0; for (let i = 0; i < 4; i++) t += sx((a >>> 8 * i) & 255, 8); wr = t >>> 0;
      } else if (mn === "csel") wr = R[d.rc] ? a : b;
      else if (mn === "madd") wr = (R[d.rc] + Math.imul(a, b)) >>> 0;
      else if (mn === "sdot4") { let acc = R[d.rc]; for (let i = 0; i < 4; i++) acc += sx((a >>> 8 * i) & 255, 8) * sx((b >>> 8 * i) & 255, 8); wr = acc >>> 0; }
      else if (mn === "clz") wr = Math.clz32(a);
      else if (mn === "ctz") wr = a === 0 ? 32 : 31 - Math.clz32(a & -a);
      else if (mn === "popcnt") { let v = a, c = 0; while (v) { c += v & 1; v >>>= 1; } wr = c; }
      else if (mn === "bswap") wr = (((a & 255) << 24) | ((a & 0xFF00) << 8) | ((a >>> 8) & 0xFF00) | (a >>> 24)) >>> 0;
      else if (mn === "sextb") wr = sx(a & 255, 8) >>> 0;
      else if (mn === "sexth") wr = sx(a & 65535, 16) >>> 0;
      else if (mn === "ubfx" || mn === "sbfx") { const v = Math.floor(a / 2 ** d.lsb) % 2 ** d.wd; wr = mn === "sbfx" ? sx(v, d.wd) >>> 0 : v; }
      else if (["addi", "slti", "sltiu", "andi", "ori", "xori"].includes(mn)) {
        const i = d.imm, si = sx(i, 16) >>> 0;
        wr = ({ addi: () => a + si, slti: () => +(s32(a) < s32(si)), sltiu: () => +(a < si), andi: () => a & i, ori: () => a | i, xori: () => a ^ i })[mn]() >>> 0;
      } else if (mn === "movhi") wr = (d.imm << 16) >>> 0;
      else if (["lw", "lh", "lhu", "lb", "lbu"].includes(mn)) {
        const sz = { lw: 4, lh: 2, lhu: 2, lb: 1, lbu: 1 }[mn], addr = (a + sx(d.imm, 16)) >>> 0;
        wr = this.ld(addr, sz, mn === "lh" || mn === "lb"); ev.mem = { addr, size: sz, store: false, value: wr };
      } else if (["sw", "sh", "sb"].includes(mn)) {
        const sz = { sw: 4, sh: 2, sb: 1 }[mn], addr = (a + sx(d.imm, 16)) >>> 0; this.st(addr, R[rd], sz, rec); ev.mem = { addr, size: sz, store: true, value: R[rd] };
      } else if (mn === "lwx") { const addr = (a + (b << d.sh)) >>> 0; wr = this.ld(addr, 4, false); ev.mem = { addr, size: 4, store: false, value: wr }; }
      else if (mn === "swx") { const addr = (a + (b << d.sh)) >>> 0; this.st(addr, R[rd], 4, rec); ev.mem = { addr, size: 4, store: true, value: R[rd] }; }
      else if (mn === "lwp") { const v = this.ld(a, 4, false); ev.mem = { addr: a, size: 4, store: false, value: v }; R[d.rs1] = (a + sx(d.imm, 16)) >>> 0; ev.base = d.rs1; wr = v; }
      else if (mn === "swp") { this.st(a, R[rd], 4, rec); ev.mem = { addr: a, size: 4, store: true, value: R[rd] }; R[d.rs1] = (a + sx(d.imm, 16)) >>> 0; ev.base = d.rs1; }
      else if (mn === "stm" || mn === "ldm") {
        const first = rd, last = d.rs2, base = d.rs1, wbit = w & 1;
        if (((w >>> 1) & 0x3FF) !== 0 || first > last || (wbit && first <= base && base <= last)) throw new Error(`reserved ${mn} encoding`);
        const n = last - first + 1, a0 = (wbit && mn === "stm") ? (a - 4 * n) >>> 0 : a;
        if (a0 % 4) throw new Error("misaligned multi-register access is reserved");
        for (let i = 0; i < n; i++) this.xlate((a0 + 4 * i) >>> 0, mn === "stm" ? "w" : "r");          // page faults first: no partial effect
        if (mn === "stm") { for (let i = 0; i < n; i++) this.st((a0 + 4 * i) >>> 0, R[first + i], 4, rec); }
        else { const vals = []; for (let i = 0; i < n; i++) vals.push(this.ld((a0 + 4 * i) >>> 0, 4, false)); for (let i = 0; i < n; i++) if (first + i) R[first + i] = vals[i]; }
        if (wbit && base) R[base] = mn === "stm" ? a0 : (a0 + 4 * n) >>> 0;
        this.extraCycles += n - 1; this.mmWords += n; rec.mmn = n; ev.mem = { addr: a0, size: 4 * n, store: mn === "stm", value: R[first] };
      }
      else if (["beq", "bne", "blt", "bge", "bltu", "bgeu", "cbz", "cbnz"].includes(mn)) {
        const x = R[d.rb1], y = (mn === "cbz" || mn === "cbnz") ? 0 : R[d.rs1];
        const c = ({ beq: x === y, bne: x !== y, blt: s32(x) < s32(y), bge: s32(x) >= s32(y), bltu: x < y, bgeu: x >= y, cbz: x === 0, cbnz: x !== 0 })[mn];
        if (c) { nxt = (pc + 4 * d.off16) >>> 0; this.taken++; }
        ev.branch = { taken: c, target: (pc + 4 * d.off16) >>> 0 };
      } else if (/^b(eq|ne|lt|ge|ltu|geu)i$/.test(mn)) {
        const x = R[d.rb1], k = /ui$/.test(mn) ? d.biImm : (d.biImm >= 128 ? d.biImm - 256 : d.biImm);
        const c = ({ beqi: s32(x) === k, bnei: s32(x) !== k, blti: s32(x) < k, bgei: s32(x) >= k, bltui: x < k, bgeui: x >= k })[mn];
        if (c) { nxt = (pc + 4 * d.biOff) >>> 0; this.taken++; }
        ev.branch = { taken: c, target: (pc + 4 * d.biOff) >>> 0 };
      } else if (mn === "b") { nxt = (pc + 4 * d.off26) >>> 0; ev.branch = { taken: true, target: nxt }; }
      else if (mn === "bl") { R[30] = nxt; nxt = (pc + 4 * d.off26) >>> 0; ev.branch = { taken: true, target: nxt }; ev.wreg = 30; ev.wval = R[30]; }
      else if (mn === "jr") { nxt = R[d.rs1]; ev.branch = { taken: true, target: nxt }; }
      else if (mn === "blr") { const t = R[d.rs1]; R[30] = nxt; nxt = t; ev.branch = { taken: true, target: nxt }; ev.wreg = 30; ev.wval = R[30]; }
      else if (mn === "loop0" || mn === "loop1") {
        const cnt = R[d.rb1], end = (pc + 4 * d.off16) >>> 0;
        if (!(end > pc + 4)) throw new Error("empty loop body");
        if (cnt === 0) { nxt = end; ev.loopset = { slot: +mn[4], count: 0, end, skipped: true }; }
        else { this.loops[+mn[4]] = [cnt, pc + 4, end]; ev.loopset = { slot: +mn[4], count: cnt, end, skipped: false }; }
      } else if (mn === "hlt") this.halted = true;
      else if (mn === "csrr" || mn === "csrw" || mn === "eret" || mn === "syscall" || mn === "wfi") {
        if (mn === "syscall") { if (this.loops[0] || this.loops[1]) throw new Error("syscall inside a hardware loop is reserved"); this.trap(CAUSE_SYSCALL, nxt); nxt = this.pc; }
        else if (!(csr.status & ST_K) || ((mn === "csrr" || mn === "csrw") && d.imm > 8)) { this.trap(CAUSE_ILLEGAL, pc); nxt = this.pc; }
        else if (mn === "wfi") { const tc = csr.timecmp; if ((csr.status & ST_IE) && tc !== 0xFFFFFFFF && (this.n >>> 0) < tc && !this.loops[0] && !this.loops[1]) { this.n = tc - 1; nxt = this.pc; this.slept = true; } }
        else if (mn === "eret") { let st = csr.status; nxt = csr.epc; st = (st & ~(ST_IE | ST_PIE | ST_K | ST_PK)) | (st & ST_PIE ? ST_IE : 0) | ST_PIE | (st & ST_PK ? ST_K : 0); csr.status = st; }
        else if (mn === "csrr") { const nm = CSRN[d.imm]; wr = nm === "time" ? this.n >>> 0 : csr[nm]; }
        else { const nm = CSRN[d.imm]; if (nm === "status") csr.status = R[d.rs1] & 15; else if (nm !== "time") csr[nm] = R[d.rs1] >>> 0; }
      }
      if (wr !== null && rd) { R[rd] = wr >>> 0; ev.wreg = rd; ev.wval = R[rd]; }
      for (const sl of [1, 0]) {
        const lp = this.loops[sl];
        if (lp && nxt === lp[2]) { if (lp[0] > 1) { lp[0]--; nxt = lp[1]; this.loopJumps++; ev.loopback = true; ev.loopSlot = sl; break; } this.loops[sl] = null; }
      }
    } catch (e) { if (!fast) this.restore(rec); if (!(e instanceof PF)) this.error = e.message; throw e; }
    this.hist[mn] = (this.hist[mn] || 0) + 1;
    R[0] = 0; this.pc = nxt >>> 0; this.n++;
    ev.nextpc = this.pc; ev.halted = this.halted;
    if (!fast) { this.undo.push(rec); if (this.undo.length > 20000) this.undo.shift(); }
    return ev;
  }
  restore(rec) {
    for (let i = rec.mem.length - 1; i >= 0; i--) this.mem.set(rec.mem[i][1], rec.mem[i][0]);
    if (rec.csr) { this.csr = rec.csr; this.traps = rec.traps; }
    this.r = rec.r; this.pc = rec.pc; this.n = rec.n; this.halted = rec.halted; this.loops = rec.loops; this.taken = rec.taken; this.loopJumps = rec.lj;
  }
  back() {
    const rec = this.undo.pop(); if (!rec) return false;
    this.restore(rec); if (rec.mmn) { this.mmWords -= rec.mmn; this.extraCycles -= rec.mmn - 1; } if (rec.hist) { this.hist[rec.hist]--; if (!this.hist[rec.hist]) delete this.hist[rec.hist]; } this.error = null; return true;
  }
  run(limit = 5e6) { const f = this.fast; this.fast = true; try { while (!this.halted && this.n < limit) this.step(); } finally { this.fast = f; } return this.n; }
}

/* Relative energy with ASSUMED weights (same as isa/nulasm.py, see docs/architecture/NUL_ASSEMBLER.md). For comparing programs only. */
const E_FETCH = 1.0, E_TAKEN = 0.5, E_LOOPBACK = 0.05;
const E_CLASS = { alu: 0.6, div: 6.0, mul: 2.0, sdot4: 3.0, bit: 0.8, csel: 0.8, mem: 2.0, memx: 2.2, memp: 2.4, memm: 0.0, br: 0.5, jump: 0.8, loop: 0.6, hlt: 0.0 };
function klass(mn) {
  const f = ISA[mn][0];
  if (mn === "cas" || mn === "amoadd" || mn === "amoswap") return "mem";
  if (mn === "mul" || mn === "madd") return "mul";
  if (mn === "udiv" || mn === "sdiv" || mn === "urem" || mn === "srem") return "div";
  if (mn === "sdot4") return "sdot4";
  if (mn === "csel") return "csel";
  if (f === "U" || f === "BF") return "bit";
  if (["R", "RV", "I", "MOVHI"].includes(f)) return "alu";
  if (f === "LD" || f === "ST") return "mem";
  if (f === "LDX" || f === "STX") return "memx";
  if (f === "LDP" || f === "STP") return "memp";
  if (f === "MM") return "memm";
  if (f === "B" || f === "CB" || f === "BI") return mn.startsWith("loop") ? "loop" : "br";
  if (f === "J" || f === "JR") return "jump";
  if (f === "CSRR" || f === "CSRW") return "alu";
  if (mn === "syscall" || mn === "eret") return "jump";
  return "hlt";
}
function energy(core) {
  let t = 0;
  for (const [mn, c] of Object.entries(core.hist)) t += c * (E_FETCH + E_CLASS[klass(mn)]);
  return t + core.mmWords * 2.0 + core.taken * E_TAKEN + core.loopJumps * E_LOOPBACK;
}

const api = { CSR, PF, BASE, RAM_SIZE, DATA_BASE, STACK_TOP, ISA, assemble, AsmError, decode, disasm, Core, energy, klass, hex, unitOf, readsOf, evaluate };
if (typeof module !== "undefined" && module.exports) module.exports = api; else root.NUL = api;
})(typeof self !== "undefined" ? self : this);
