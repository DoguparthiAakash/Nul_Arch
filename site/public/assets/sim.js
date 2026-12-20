/* NUL visual chip simulator: viewer for nulcore.js.
   The layout is an illustrative floorplan of a NUL-ISA core drawn in the style of a layout viewer. It is NOT the routed GDS of NXD-0 and
   no NUL-ISA core exists in RTL yet. Activity is driven by an instruction-accurate simulator, so the phases shown within one instruction are
   a teaching animation, not measured cycle timing. */
(function () {
"use strict";
const N = window.NUL;
const $ = id => document.getElementById(id);
const hex = N.hex, REGN = i => (i === 30 ? "lr" : i === 31 ? "sp" : "r" + i);

/* ---------- floorplan ---------- */
const COL = { bg: "#060a14", m1: "#4aa3ff", m2: "#c77dff", poly: "#ff6b6b", diff: "#3ddc84", via: "#ffd34a", dim: "#1b2540", text: "#cfe0ff", hot: "#ffb703" };
const BLOCKS = [
  { id: "imem", name: "Instruction memory", x: 20, y: 30, w: 230, h: 330, layer: "diff", desc: "Holds the program. The row for the current program counter is lit." },
  { id: "pc", name: "Program counter", x: 20, y: 380, w: 230, h: 70, layer: "poly", desc: "Address of the next instruction. A taken branch, a call or a loop-back replaces the next value." },
  { id: "loop", name: "Hardware loop controller", x: 20, y: 470, w: 230, h: 130, layer: "m2", desc: "Two loop slots. A slot repeats the code up to its end address a set number of times, with no counting or branch instruction." },
  { id: "dec", name: "Decoder", x: 300, y: 30, w: 150, h: 120, layer: "poly", desc: "Splits the 32-bit word into fields and picks the unit that will do the work." },
  { id: "reg", name: "Register file", x: 300, y: 180, w: 290, h: 250, layer: "m1", desc: "32 registers of 32 bits. r0 always reads zero. r30 is the link register and r31 the stack pointer." },
  { id: "branch", name: "Branch unit", x: 300, y: 460, w: 150, h: 70, layer: "poly", desc: "Compares two registers (or one against zero) and decides whether to branch." },
  { id: "lsu", name: "Load and store unit", x: 470, y: 460, w: 150, h: 70, layer: "m2", desc: "Forms the address (base + offset, scaled index or post-increment) and moves data to and from memory." },
  { id: "shift", name: "Shifter", x: 650, y: 30, w: 130, h: 56, layer: "diff", desc: "Shifts or rotates the second operand before the ALU uses it, so shift-and-add is one instruction." },
  { id: "alu", name: "ALU", x: 650, y: 100, w: 130, h: 66, layer: "diff", desc: "Add, subtract, logic, compare and immediate forms." },
  { id: "mul", name: "Multiplier", x: 650, y: 180, w: 130, h: 56, layer: "diff", desc: "32-bit multiply and multiply-add." },
  { id: "dot", name: "Dot-4 unit", x: 650, y: 250, w: 130, h: 56, layer: "diff", desc: "Four signed 8-bit products summed into a 32-bit accumulator in one instruction (sdot4)." },
  { id: "bit", name: "Bit unit", x: 650, y: 320, w: 130, h: 50, layer: "diff", desc: "Count leading and trailing zeros, population count, byte swap, sign extension and bit-field extract." },
  { id: "sel", name: "Select", x: 650, y: 384, w: 130, h: 46, layer: "diff", desc: "Conditional select (csel): picks one of two registers with no branch." },
  { id: "dmem", name: "Data memory", x: 810, y: 30, w: 190, h: 570, layer: "diff", desc: "RAM. Click the address box below the picture to move the window. The row last read or written is lit." },
];
const B = Object.fromEntries(BLOCKS.map(b => [b.id, b]));
const WIRES = [
  ["pc", "imem", "pc_imem"], ["imem", "dec", "imem_dec"], ["dec", "reg", "dec_reg"], ["reg", "shift", "reg_exec"], ["reg", "lsu", "reg_lsu"], ["reg", "branch", "reg_br"],
  ["lsu", "dmem", "lsu_dmem"], ["branch", "pc", "br_pc"], ["loop", "pc", "loop_pc"], ["dec", "loop", "dec_loop"],
];
const mid = (b, s) => s === "r" ? [b.x + b.w, b.y + b.h / 2] : s === "l" ? [b.x, b.y + b.h / 2] : s === "t" ? [b.x + b.w / 2, b.y] : [b.x + b.w / 2, b.y + b.h];
const WPATH = {
  pc_imem: [[[135, 380], [135, 360]]],
  imem_dec: [[[250, 90], [300, 90]]],
  dec_reg: [[[375, 150], [375, 180]]],
  reg_exec: [[[590, 300], [620, 300]], [[620, 58], [620, 407]], [[620, 58], [650, 58]], [[620, 133], [650, 133]], [[620, 208], [650, 208]], [[620, 278], [650, 278]], [[620, 345], [650, 345]], [[620, 407], [650, 407]]],
  reg_lsu: [[[545, 430], [545, 460]]],
  reg_br: [[[375, 430], [375, 460]]],
  lsu_dmem: [[[620, 495], [715, 495], [715, 480], [810, 480]]],
  br_pc: [[[300, 495], [275, 495], [275, 415], [250, 415]]],
  loop_pc: [[[135, 470], [135, 450]]],
  dec_loop: [[[300, 120], [270, 120], [270, 535], [250, 535]]],
  wb: [[[780, 133], [800, 133], [800, 440], [445, 440], [445, 430]]],
};
const UNITBLOCK = { alu: ["alu"], shift: ["shift", "alu"], mul: ["mul"], dot: ["dot"], bit: ["bit"], sel: ["sel"], lsu: ["lsu"], branch: ["branch"], loop: ["loop"], sys: [] };
const PHASES = ["Fetch", "Decode and read", "Execute", "Memory", "Write back"];

/* ---------- state ---------- */
let core, prog = null, sourceLines = [], ev = null, before = null, phase = 4, shownPc = N.BASE;
let running = false, accum = 0, phaseTimer = 0, memBase = N.DATA_BASE, memFocus = null, trace = [], selected = null, tab = "listing";
const heat = {}, wheat = {}, regHeat = new Array(32).fill(0);
let regRead = [], regWrite = -1, memRow = -1;
const view = { s: 1, x: 0, y: 0, fit: true };
const opts = { labels: true, wires: true, glow: true };
const cv = $("chip"), ctx = cv.getContext("2d");
let dpr = 1;

function loadSource(text, name) {
  try {
    prog = N.assemble(text); $("err").hidden = true;
  } catch (e) {
    $("err").hidden = false; $("err").textContent = e.format ? e.format(name || "program") : e.message; return false;
  }
  sourceLines = text.split("\n");
  reset(); buildListing(); return true;
}
function reset() {
  if (!prog) return;
  running = false; core = new N.Core(prog.words, prog.data); ev = null; before = null; phase = 4; shownPc = core.pc; trace = []; memFocus = null; memRow = -1;
  regRead = []; regWrite = -1; for (const k in heat) heat[k] = 0; for (const k in wheat) wheat[k] = 0; regHeat.fill(0);
  $("run").textContent = "Run"; $("trace").innerHTML = ""; setStatus("Ready. Press Step or Run."); updateAll();
}
function setStatus(t) { $("status").textContent = t; }

/* ---------- execution ---------- */
function doInstruction() {
  if (!core || core.halted) return false;
  try { before = core.r.slice(); ev = core.step(); }
  catch (e) { running = false; $("run").textContent = "Run"; setStatus("Fault at " + hex(core.pc) + ": " + e.message); $("err").hidden = false; $("err").textContent = "Fault: " + e.message + " (the instruction was not executed; press Back or Reset)"; return false; }
  $("err").hidden = true;
  regRead = ev.reads.filter(r => r !== undefined); regWrite = ev.wreg !== null && ev.wreg !== 0 ? ev.wreg : -1;
  if (ev.base) regWrite = ev.base;
  if (ev.mem) { memFocus = ev.mem.addr; memRow = ev.mem.addr; }
  addTrace(ev); return true;
}
function effect(e) {
  const p = [];
  if (e.wreg !== null && e.wreg !== 0) p.push(`${REGN(e.wreg)} = ${hex(e.wval)}`);
  if (e.mem) p.push(e.mem.store ? `mem[${hex(e.mem.addr)}] = ${hex(e.mem.value, e.mem.size * 2)}` : `read mem[${hex(e.mem.addr)}]`);
  if (e.branch) p.push(e.branch.taken ? `jump to ${hex(e.branch.target)}` : "not taken");
  if (e.loopset) p.push(e.loopset.skipped ? "count is 0, body skipped" : `loop ${e.loopset.slot}: ${e.loopset.count} times`);
  if (e.loopback) p.push(`loop-back (slot ${e.loopSlot})`);
  if (e.mn === "hlt") p.push("halt");
  return p.join("; ");
}
function addTrace(e) {
  const eff = effect(e); trace.unshift({ n: core.n, e, eff });
  if (trace.length > 300) trace.pop();
  const tr = document.createElement("tr");
  tr.innerHTML = `<td class="num">${core.n}</td><td>${hex(e.pc)}</td><td>${hex(e.word)}</td><td>${e.text}</td><td>${eff}</td>`;
  const tb = $("trace"); tb.insertBefore(tr, tb.firstChild); while (tb.children.length > 300) tb.removeChild(tb.lastChild);
}
function light(phase_) {
  if (!ev) return;
  const on = (id, v = 1) => { heat[id] = Math.max(heat[id] || 0, v); };
  const wire = (id, v = 1) => { wheat[id] = Math.max(wheat[id] || 0, v); };
  if (phase_ === 0) { on("pc"); on("imem"); wire("pc_imem"); wire("imem_dec"); }
  if (phase_ === 1) { on("dec"); on("reg"); wire("dec_reg"); if (ev.mn.startsWith("loop")) { wire("dec_loop"); on("loop"); } ev.reads.forEach(r => regHeat[r] = 1); }
  if (phase_ === 2) {
    for (const b of UNITBLOCK[ev.unit] || []) on(b);
    wire(ev.unit === "lsu" ? "reg_lsu" : ev.unit === "branch" ? "reg_br" : "reg_exec");
  }
  if (phase_ === 3 && ev.mem) { on("lsu"); on("dmem"); wire("lsu_dmem"); }
  if (phase_ === 4) {
    if (regWrite >= 0) { on("reg"); regHeat[regWrite] = 1; wire("wb"); }
    on("pc"); if (ev.branch && ev.branch.taken) wire("br_pc"); if (ev.loopback || ev.loopset) { on("loop"); wire("loop_pc"); }
  }
}
function stepPhase() {
  if (phase >= 4) { if (!doInstruction()) return; phase = 0; shownPc = ev.pc; }
  else phase++;
  light(phase);
  if (phase === 4) shownPc = core.pc;
  updateAll();
}
function stepInstruction() {
  if (!core || core.halted) return;
  if (phase < 4) { for (let p = phase + 1; p <= 4; p++) light(p); phase = 4; shownPc = core.pc; updateAll(); return; }
  if (!doInstruction()) return;
  for (let p = 0; p <= 4; p++) light(p); phase = 4; shownPc = core.pc; updateAll();
}
function back() {
  if (!core) return; running = false; $("run").textContent = "Run";
  if (core.back()) { trace.shift(); const tb = $("trace"); if (tb.firstChild) tb.removeChild(tb.firstChild); ev = null; phase = 4; shownPc = core.pc; regRead = []; regWrite = -1; setStatus("Stepped back one instruction."); updateAll(); }
}

/* ---------- panels ---------- */
function updateAll() { updateRegs(); updateStats(); updateMem(); highlightListing(); draw(); }
function updateStats() {
  if (!core) return;
  $("s_n").textContent = core.n; $("s_pc").textContent = hex(phase < 4 ? shownPc : core.pc); $("s_br").textContent = core.taken; $("s_lb").textContent = core.loopJumps;
  $("s_e").textContent = N.energy(core).toFixed(1);
  const lp = core.loops.map((l, i) => l ? `slot ${i}: ${l[0]} left, ends ${hex(l[2])}` : `slot ${i}: idle`).join("  |  "); $("s_loops").textContent = lp;
  if (core.halted) setStatus(`Halted after ${core.n} instructions.`);
  else if (ev) setStatus(`${ev.text}   (phase: ${PHASES[phase]})`);
}
let regsBuilt = false;
function updateRegs() {
  const t = $("regs");
  if (!regsBuilt) {
    t.innerHTML = ""; for (let i = 0; i < 32; i++) { const d = document.createElement("div"); d.className = "reg"; d.id = "rg" + i; d.innerHTML = `<b>${REGN(i)}</b><span></span>`; t.appendChild(d); } regsBuilt = true;
  }
  const show = phase < 4 && before ? before : core.r;
  for (let i = 0; i < 32; i++) {
    const d = $("rg" + i), v = show[i]; d.lastChild.textContent = hex(v);
    d.classList.toggle("chg", phase === 4 && before && ev && before[i] !== core.r[i]); d.classList.toggle("zero", v === 0);
  }
}
function updateMem() {
  if (!core) return;
  const base = memFocus !== null ? Math.floor((memFocus - N.DATA_BASE) / 64) * 64 + N.DATA_BASE : memBase;
  if (memFocus !== null) { memBase = base; $("membase").value = hex(base); }
  let h = "";
  for (let r = 0; r < 16; r++) {
    const a = memBase + r * 16; let row = `<span class="ad">${hex(a)}</span>`;
    for (let k = 0; k < 4; k++) {
      const aa = a + 4 * k; let v = "--------";
      try { v = hex(core.ld(aa, 4, false)); } catch (e) { }
      row += `<span class="${memRow >= 0 && (memRow & ~3) === aa ? "hit" : ""}">${v}</span>`;
    }
    h += `<div>${row}</div>`;
  }
  $("mem").innerHTML = h;
}
function buildListing() {
  const out = []; const labAt = {};
  Object.entries(prog.labels).forEach(([l, i]) => (labAt[i] = labAt[i] || []).push(l));
  prog.words.forEach((w, i) => {
    (labAt[i] || []).forEach(l => out.push(`<div class="lb">${l}:</div>`));
    out.push(`<div class="ins" id="li${i}"><span class="ad">${hex(N.BASE + 4 * i)}</span><span>${hex(w)}</span><span>${N.disasm(w, N.BASE + 4 * i)}</span><span class="src">line ${prog.lines[i]}</span></div>`);
  });
  $("listing").innerHTML = out.join("") + `<p class="note">${prog.words.length} instructions, ${prog.data.length} bytes of data at ${hex(N.DATA_BASE)}.</p>`;
}
let lastHi = null;
function highlightListing() {
  if (!prog) return;
  const pc = phase < 4 ? shownPc : core.pc, i = (pc - N.BASE) / 4;
  if (lastHi) lastHi.classList.remove("cur");
  const el = $("li" + i); if (el) { el.classList.add("cur"); lastHi = el; const box = $("listing"); const top = el.offsetTop - box.offsetTop; if (top < box.scrollTop || top > box.scrollTop + box.clientHeight - 30) box.scrollTop = top - 60; }
}

/* ---------- drawing ---------- */
const pat = {};
function pattern(color) {
  if (pat[color]) return pat[color];
  const c = document.createElement("canvas"); c.width = c.height = 8; const g = c.getContext("2d");
  g.strokeStyle = color; g.globalAlpha = 0.35; g.lineWidth = 1; g.beginPath(); g.moveTo(0, 8); g.lineTo(8, 0); g.moveTo(-2, 2); g.lineTo(2, -2); g.moveTo(6, 10); g.lineTo(10, 6); g.stroke();
  return (pat[color] = ctx.createPattern(c, "repeat"));
}
function fit() {
  const w = cv.clientWidth, h = cv.clientHeight; view.s = Math.min(w / 1020, h / 620); view.x = (w - 1020 * view.s) / 2; view.y = (h - 620 * view.s) / 2;
}
function resize() {
  dpr = Math.min(window.devicePixelRatio || 1, 2); const w = cv.clientWidth, h = cv.clientHeight;
  cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); if (view.fit) fit(); draw();
}
function mix(hot, base) { return hot; }
function draw() {
  if (!core) return;
  const w = cv.clientWidth, h = cv.clientHeight;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = COL.bg; ctx.fillRect(0, 0, w, h);
  ctx.save(); ctx.translate(view.x, view.y); ctx.scale(view.s, view.s);
  // faint grid like a layout viewer
  ctx.strokeStyle = "#0e1730"; ctx.lineWidth = 1 / view.s; ctx.beginPath();
  for (let x = 0; x <= 1020; x += 20) { ctx.moveTo(x, 0); ctx.lineTo(x, 620); } for (let y = 0; y <= 620; y += 20) { ctx.moveTo(0, y); ctx.lineTo(1020, y); } ctx.stroke();
  // wires
  if (opts.wires) for (const k in WPATH) {
    const a = wheat[k] || 0; ctx.beginPath();
    for (const p of WPATH[k]) { ctx.moveTo(p[0][0], p[0][1]); for (let i = 1; i < p.length; i++) ctx.lineTo(p[i][0], p[i][1]); }
    ctx.strokeStyle = a > 0.05 ? COL.hot : "#2a4a86"; ctx.globalAlpha = a > 0.05 ? 0.35 + 0.65 * a : 1; ctx.lineWidth = 3; ctx.lineJoin = "round";
    if (opts.glow && a > 0.05) { ctx.shadowColor = COL.hot; ctx.shadowBlur = 10 * a; }
    ctx.stroke(); ctx.shadowBlur = 0; ctx.globalAlpha = 1;
  }
  for (const b of BLOCKS) drawBlock(b);
  ctx.restore();
}
function drawBlock(b) {
  const a = heat[b.id] || 0, col = COL[b.layer];
  ctx.fillStyle = "#0b1226"; ctx.fillRect(b.x, b.y, b.w, b.h);
  ctx.fillStyle = pattern(col); ctx.fillRect(b.x, b.y, b.w, b.h);
  if (a > 0.02) { ctx.fillStyle = COL.hot; ctx.globalAlpha = 0.28 * a; ctx.fillRect(b.x, b.y, b.w, b.h); ctx.globalAlpha = 1; }
  ctx.lineWidth = selected === b.id ? 3 : 1.6; ctx.strokeStyle = a > 0.05 ? COL.hot : col;
  if (opts.glow && a > 0.05) { ctx.shadowColor = COL.hot; ctx.shadowBlur = 14 * a; }
  ctx.strokeRect(b.x, b.y, b.w, b.h); ctx.shadowBlur = 0;
  if (opts.labels) { ctx.fillStyle = COL.text; ctx.font = "600 12px IBM Plex Sans, DejaVu Sans, sans-serif"; ctx.textAlign = "left"; ctx.fillText(b.name, b.x + 8, b.y + 16); }
  ctx.font = "10px IBM Plex Mono, DejaVu Sans Mono, monospace";
  if (b.id === "imem") {
    const pc = phase < 4 ? shownPc : core.pc, idx = Math.floor((pc - N.BASE) / 4), n = prog.words.length;
    const first = Math.max(0, Math.min(Math.max(0, n - 18), idx - 6));
    for (let r = 0; r < 18; r++) {
      const i = first + r, y = b.y + 30 + r * 16; if (i >= n) break;
      if (i === idx) { ctx.fillStyle = COL.hot; ctx.globalAlpha = 0.35 + 0.3 * (heat.imem || 0); ctx.fillRect(b.x + 4, y - 11, b.w - 8, 15); ctx.globalAlpha = 1; }
      ctx.fillStyle = i === idx ? "#fff" : "#7f93bd"; ctx.fillText(hex(N.BASE + 4 * i).slice(4) + " " + N.disasm(prog.words[i], N.BASE + 4 * i).slice(0, 26), b.x + 8, y);
    }
  } else if (b.id === "pc") {
    ctx.fillStyle = "#fff"; ctx.font = "600 16px IBM Plex Mono, DejaVu Sans Mono, monospace"; ctx.fillText(hex(phase < 4 ? shownPc : core.pc), b.x + 8, b.y + 46);
    ctx.font = "10px IBM Plex Mono, monospace"; ctx.fillStyle = "#7f93bd"; ctx.fillText("instruction " + Math.max(0, (core.pc - N.BASE) / 4), b.x + 130, b.y + 46);
  } else if (b.id === "loop") {
    for (let s = 0; s < 2; s++) {
      const l = core.loops[s], y = b.y + 34 + s * 44;
      ctx.strokeStyle = l ? COL.via : "#2a4a86"; ctx.lineWidth = 1.2; ctx.strokeRect(b.x + 8, y, b.w - 16, 36);
      ctx.fillStyle = l ? "#fff" : "#7f93bd"; ctx.fillText(`slot ${s}  ${l ? "count " + l[0] + "  end " + hex(l[2]).slice(4) : "idle"}`, b.x + 14, y + 22);
    }
  } else if (b.id === "dec") {
    if (ev) { ctx.fillStyle = "#fff"; ctx.font = "600 12px IBM Plex Mono, monospace"; ctx.fillText(ev.mn, b.x + 8, b.y + 42); ctx.font = "10px IBM Plex Mono, monospace"; ctx.fillStyle = "#7f93bd"; ctx.fillText(hex(ev.word), b.x + 8, b.y + 60); ctx.fillText("format " + ev.d.fmt, b.x + 8, b.y + 76); ctx.fillText("unit " + ev.unit, b.x + 8, b.y + 92); }
  } else if (b.id === "reg") {
    const show = phase < 4 && before ? before : core.r;
    for (let i = 0; i < 32; i++) {
      const cx = b.x + 8 + (i % 4) * 70, cy = b.y + 28 + Math.floor(i / 4) * 27, a2 = regHeat[i] || 0;
      const isW = regWrite === i && phase === 4, isR = regRead.includes(i) && (phase === 1 || phase === 2);
      ctx.fillStyle = isW ? "#ff9f1c" : isR ? "#3ddc84" : "#0f1a38"; ctx.globalAlpha = isW || isR ? 0.65 : 1; ctx.fillRect(cx, cy, 66, 23); ctx.globalAlpha = 1;
      if (a2 > 0.05) { ctx.fillStyle = COL.hot; ctx.globalAlpha = 0.35 * a2; ctx.fillRect(cx, cy, 66, 23); ctx.globalAlpha = 1; }
      ctx.strokeStyle = "#2a4a86"; ctx.lineWidth = 1; ctx.strokeRect(cx, cy, 66, 23);
      ctx.fillStyle = "#9fb4e0"; ctx.font = "9px IBM Plex Mono, monospace"; ctx.fillText(REGN(i), cx + 3, cy + 9);
      ctx.fillStyle = show[i] ? "#fff" : "#5a6c93"; ctx.font = "10px IBM Plex Mono, monospace"; ctx.fillText(hex(show[i]), cx + 3, cy + 20);
    }
  } else if (b.id === "dmem") {
    const base = memBase;
    for (let r = 0; r < 28; r++) {
      const a = base + r * 8, y = b.y + 32 + r * 19.4;
      const hit = memRow >= 0 && (memRow & ~7) === a;
      if (hit) { ctx.fillStyle = COL.hot; ctx.globalAlpha = 0.45; ctx.fillRect(b.x + 4, y - 12, b.w - 8, 17); ctx.globalAlpha = 1; }
      let v0 = "--------", v1 = "--------"; try { v0 = hex(core.ld(a, 4, false)); v1 = hex(core.ld(a + 4, 4, false)); } catch (e) { }
      ctx.fillStyle = hit ? "#fff" : "#7f93bd"; ctx.fillText(hex(a).slice(4), b.x + 8, y); ctx.fillText(v0 + " " + v1, b.x + 38, y);
    }
  } else if (ev && b.id === "lsu" && ev.mem) { ctx.fillStyle = "#fff"; ctx.fillText((ev.mem.store ? "store " : "load ") + hex(ev.mem.addr), b.x + 8, b.y + 44); ctx.fillStyle = "#7f93bd"; ctx.fillText(hex(ev.mem.value, ev.mem.size * 2), b.x + 8, b.y + 58); }
  else if (ev && b.id === "branch" && ev.branch) { ctx.fillStyle = "#fff"; ctx.fillText(ev.branch.taken ? "taken" : "not taken", b.x + 8, b.y + 44); ctx.fillStyle = "#7f93bd"; ctx.fillText("to " + hex(ev.branch.target), b.x + 8, b.y + 58); }
}
function decay() { for (const k in heat) heat[k] *= 0.93; for (const k in wheat) wheat[k] *= 0.93; for (let i = 0; i < 32; i++) regHeat[i] *= 0.93; }

/* ---------- main loop ---------- */
let last = 0;
function speedValue() { const v = +$("speed").value; return Math.round(Math.pow(10, v / 25)); }   // 1 .. 10000 instructions per second
function frame(t) {
  const dt = Math.min(0.1, (t - last) / 1000); last = t;
  if (running && core && !core.halted) {
    const sp = speedValue();
    if (sp <= 8) {                                   // slow: animate the five phases of each instruction
      phaseTimer += dt * sp * 5;
      while (phaseTimer >= 1 && running) { phaseTimer -= 1; stepPhase(); if (core.halted && phase === 4) running = false; }
    } else {
      accum += dt * sp; let n = Math.floor(accum); accum -= n;
      while (n-- > 0 && !core.halted) { if (phase < 4) { phase = 4; } if (!doInstruction()) break; for (let p = 0; p <= 4; p++) light(p); phase = 4; }
      shownPc = core.pc; updateAll();
    }
    if (core.halted) { running = false; $("run").textContent = "Run"; setStatus(`Halted after ${core.n} instructions.`); }
  }
  decay(); draw(); requestAnimationFrame(frame);
}

/* ---------- interaction ---------- */
function toWorld(ev_) { const r = cv.getBoundingClientRect(); return [(ev_.clientX - r.left - view.x) / view.s, (ev_.clientY - r.top - view.y) / view.s]; }
let drag = null;
cv.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false }; cv.setPointerCapture(e.pointerId); });
cv.addEventListener("pointermove", e => { if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true; if (drag.moved) { view.x = drag.vx + dx; view.y = drag.vy + dy; view.fit = false; draw(); } });
cv.addEventListener("pointerup", e => {
  if (drag && !drag.moved) { const [x, y] = toWorld(e); const b = BLOCKS.find(b => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h); selected = b ? b.id : null; showInfo(b); draw(); }
  drag = null;
});
cv.addEventListener("wheel", e => { e.preventDefault(); const f = e.deltaY < 0 ? 1.15 : 1 / 1.15, r = cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top; view.x = mx - (mx - view.x) * f; view.y = my - (my - view.y) * f; view.s *= f; view.fit = false; draw(); }, { passive: false });
function showInfo(b) {
  const el = $("info");
  if (!b) { el.textContent = "Click a block to see what it does. Drag to pan, scroll to zoom."; return; }
  let extra = "";
  if (ev && (UNITBLOCK[ev.unit] || []).includes(b.id)) extra = ` Current instruction uses it: ${ev.text}.`;
  el.textContent = `${b.name}: ${b.desc}${extra}`;
}
function selectTab(t) {
  tab = t; for (const k of ["listing", "trace", "memory", "source"]) { $("tab_" + k).setAttribute("aria-selected", k === t); $("pane_" + k).hidden = k !== t; }
}
function init() {
  fetch("assets/examples.json").then(r => r.json()).then(ex => {
    const sel = $("example");
    for (const e of ex) { const o = document.createElement("option"); o.value = e.id; o.textContent = `${e.title} (${e.level})`; sel.appendChild(o); }
    window.__examples = ex; const first = new URLSearchParams(location.search).get("p") || "sum_hw"; sel.value = ex.find(e => e.id === first) ? first : ex[0].id; chooseExample();
  });
  $("example").addEventListener("change", chooseExample);
  $("step").onclick = () => { running = false; $("run").textContent = "Run"; stepInstruction(); };
  $("phase").onclick = () => { running = false; $("run").textContent = "Run"; stepPhase(); };
  $("back").onclick = back; $("reset").onclick = () => { reset(); };
  $("run").onclick = () => { if (!core || core.halted) return; running = !running; $("run").textContent = running ? "Stop" : "Run"; };
  $("assemble").onclick = () => { if (loadSource($("src").value, "program")) { setStatus("Assembled and loaded."); selectTab("listing"); } };
  $("fit").onclick = () => { view.fit = true; fit(); draw(); };
  $("speed").addEventListener("input", () => { $("speedv").textContent = speedValue() + " instructions per second"; });
  $("speedv").textContent = speedValue() + " instructions per second";
  for (const k of ["labels", "wires", "glow"]) $("o_" + k).addEventListener("change", e => { opts[k] = e.target.checked; draw(); });
  for (const k of ["listing", "trace", "memory", "source"]) $("tab_" + k).onclick = () => selectTab(k);
  $("membase").addEventListener("change", e => { const v = parseInt(e.target.value, 16); if (!isNaN(v)) { memBase = (v & ~15) >>> 0; memFocus = null; updateMem(); draw(); } });
  document.addEventListener("keydown", e => { if (e.target.tagName === "TEXTAREA" || e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return; if (e.key === " ") { e.preventDefault(); $("step").click(); } if (e.key === "p") $("phase").click(); if (e.key === "r") $("run").click(); if (e.key === "b") $("back").click(); });
  window.addEventListener("resize", resize); showInfo(null); selectTab("listing");
}
function chooseExample() {
  const e = window.__examples.find(x => x.id === $("example").value); $("src").value = e.source; $("about").textContent = e.about;
  if (loadSource(e.source, e.id)) { resize(); setStatus("Loaded: " + e.title + ". Press Step or Run."); }
}
window.NULSIM = { get core() { return core; }, loadSource, stepInstruction, reset, get ev() { return ev; } };
init(); requestAnimationFrame(frame);
})();
