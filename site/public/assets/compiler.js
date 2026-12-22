(function () {
"use strict";
const $ = id => document.getElementById(id), N = window.NUL, C = window.NULCC;
const esc = s => String(s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const PRESETS = { O0: {}, O1: { hwloops: 1, strength: 1, indexed: 1, bimm: 1, invert: 1 } }, KEYS = ["hwloops", "strength", "indexed", "bimm", "invert"];
const FIELDS = {
  R: [["op", 6], ["rd", 5], ["rs1", 5], ["rs2", 5], ["st", 2], ["sh", 5], ["fn", 4]], R4: [["op", 6], ["rd", 5], ["rs1", 5], ["rs2", 5], ["rc", 5], ["fn", 6]],
  I: [["op", 6], ["rd", 5], ["rs1", 5], ["imm16", 16]], B: [["op", 6], ["rsA", 5], ["rsB", 5], ["off16", 16]], CB: [["op", 6], ["rs", 5], ["0", 5], ["off16", 16]],
  BI: [["op", 6], ["rs", 5], ["imm8", 8], ["off13", 13]], J: [["op", 6], ["off26", 26]]
};
const famOf = f => ({ R: "R", RV: "R", R4: "R4", B: "B", CB: "CB", BI: "BI", J: "J" }[f] || (f === "SYS" || f === "JR" ? "I" : "I"));
let res = null, img = null, run = null, tab = "run", hlLine = 0;

function opts() { const o = {}; for (const k of KEYS) o[k] = $("o_" + k).checked; return o; }
function setOpts(p) { for (const k of KEYS) $("o_" + k).checked = !!p[k]; }
function exec(opt) {
  const r = C.compile($("csrc").value, opt); if (!r.ok) return { r };
  const a = N.assemble(r.asm), c = new N.Core(a.words, a.data); c.run(20e6);
  const out = [], k = (c.r[28] - 0x80038000) / 4;
  for (let i = 0; i < k; i++) { const m = 0x38000 + 4 * i; out.push((c.mem[m] | c.mem[m + 1] << 8 | c.mem[m + 2] << 16 | c.mem[m + 3] << 24) | 0); }
  return { r, a, c, out };
}
function build() {
  const e = $("cerr"); e.hidden = true;
  let x; try { x = exec(opts()); } catch (ex) { e.hidden = false; e.textContent = "Run error: " + ex.message; return; }
  if (!x.r.ok) { e.hidden = false; e.textContent = `Line ${x.r.error.line}, column ${x.r.error.col}: ${x.r.error.message}`; res = null; show(); return; }
  res = x.r; img = x.a; run = x;
  // baseline at the other extreme for comparison
  const base = {}; try { const b = exec(PRESETS.O0); run.o0 = b.c; } catch (_) { run.o0 = null; }
  show();
}
function lineMap() { // word index -> asm line index -> C line
  const m = []; img.items.forEach((it, i) => { m.push(it.s ? it.s.ln : 0); });
  return m;
}
function cLineOfWord(i) { const ln = lineMap()[i]; const L = res.asmLines; const cand = L.filter(l => 0); return ln; }
function hl(line) { hlLine = line; document.querySelectorAll("[data-c]").forEach(el => el.classList.toggle("hl", +el.dataset.c === line && line > 0)); const s = $("csrc"); }
function wire() { document.querySelectorAll("[data-c]").forEach(el => { el.onmouseenter = () => hl(+el.dataset.c); el.onclick = () => hl(+el.dataset.c); }); }

function tabAsm() {
  let h = ""; for (const l of res.asmLines) { const k = l.k === "label" ? "lab" : l.k === "comment" ? "cm" : ""; h += `<div class="al ${k}" data-c="${l.c}"><span class="cl">${l.c || ""}</span><span>${esc(l.t)}</span></div>`; }
  return `<p class="cn" style="margin:0 0 6px">Left column: the C line each assembly line came from.</p>` + h;
}
function bitsHtml(w, fam) {
  let pos = 32, h = '<span class="bits">'; FIELDS[fam].forEach(([n, b], i) => { pos -= b; const v = (w >>> pos) & ((1 << b) - 1 >>> 0 || 0xFFFFFFFF); const s = (w >>> pos & (b === 32 ? -1 : (1 << b) - 1)).toString(2).padStart(b, "0"); h += `<span class="f${i}" title="${n} [${pos + b - 1}:${pos}]">${s}</span>`; }); return h + "</span>";
}
function tabMc() {
  const words = img.words; let h = '<p class="cn" style="margin:0 0 6px">Address, word, C line, then the word split into fields by format. Hover a field for its name and bit range.</p>';
  words.forEach((w, i) => {
    const it = img.items[i], pc = N.BASE + 4 * i, d = N.decode(w), fam = d ? famOf(N.ISA[d.mn][0]) : "I", ln = it && it.s ? it.s.ln : 0, cl = ln && res.asmLines[ln - 1] ? res.asmLines[ln - 1].c : 0;
    h += `<div class="mc" data-c="${cl}"><span>${(pc >>> 0).toString(16).padStart(8, "0")}</span><span>${(w >>> 0).toString(16).padStart(8, "0")}</span><span class="cl" style="color:#9aa6bd">${cl || ""}</span><span>${bitsHtml(w, fam)} ${esc(N.disasm(w, pc))}</span></div>`;
  });
  return h;
}
function tabText(t) { return `<pre>${esc(t)}</pre>`; }
function tabTok() { return `<p class="cn" style="margin:0 0 6px">${res.tokens.length} tokens</p><table><tbody>` + res.tokens.map(t => `<tr><td class="n">${t.line}:${t.col}</td><td>${t.t}</td><td>${esc(t.v)}</td></tr>`).join("") + "</tbody></table>"; }

function bars(entries, tot) { return entries.map(([k, v]) => `<div class="bar"><span>${esc(k)}</span><i style="width:${Math.max(1, 100 * v / tot)}%"></i><span>${(100 * v / tot).toFixed(1)}%</span></div>`).join(""); }
function pairs() {
  const c = new N.Core(img.words, img.data), P = {}; let prev = null, n = 0;
  while (!c.halted && n < 3e6) { const o = c.pc - N.BASE, w = (c.mem[o] | c.mem[o + 1] << 8 | c.mem[o + 2] << 16 | c.mem[o + 3] << 24) >>> 0, d = N.decode(w); const k = d.mn === "or" && d.rs1 === 0 ? "mov" : d.mn; c.step(); n++; if (prev) { const p = prev + " then " + k; P[p] = (P[p] || 0) + 1; } prev = k; }
  return [Object.entries(P).sort((a, b) => b[1] - a[1]).slice(0, 8), n];
}
function tabRun() {
  const c = run.c, n = c.n, ret = c.r[1] | 0, mhz = +($("mhz") ? $("mhz").value : 100) || 100;
  const hist = Object.entries(c.hist).sort((a, b) => b[1] - a[1]), E = N.energy(c), E0 = run.o0 ? N.energy(run.o0) : 0;
  const regs = new Array(32).fill(0); const cc = new N.Core(img.words, img.data); let m = 0; while (!cc.halted && m++ < 3e6) { const o = cc.pc - N.BASE, w = (cc.mem[o] | cc.mem[o + 1] << 8 | cc.mem[o + 2] << 16 | cc.mem[o + 3] << 24) >>> 0, d = N.decode(w); cc.step(); }
  const used = {}; img.items.forEach(it => it.ops && it.ops.forEach(o => { if (/^r\d+$/.test(o)) used[+o.slice(1)] = (used[+o.slice(1)] || 0) + 1; }));
  const mx = Math.max(1, ...Object.values(used)); let heat = ""; for (let i = 0; i < 32; i++) { const u = used[i] || 0; heat += `<div style="background:rgba(0,58,171,${(0.08 + 0.6 * u / mx).toFixed(2)});color:${u / mx > .5 ? "#fff" : "inherit"}">r${i}<br>${u}</div>`; }
  const [pr, pn] = pairs();
  const t = n / (mhz * 1e6);
  let h = `<div class="cstats"><div>Instructions run (= cycles)<b>${n.toLocaleString()}</b></div><div>Machine words<b>${img.words.length}</b></div><div>Return value (r1)<b>${ret}</b></div><div>Halted<b>${c.halted ? "yes" : "no: stopped at limit"}</b></div><div>Taken branches<b>${c.taken}</b></div><div>Loop-backs<b>${c.loopJumps}</b></div><div>Relative energy, assumed<b>${E.toFixed(0)}</b></div><div>Spills<b>${res.regstats.spills}</b></div></div>`;
  h += `<p class="cn">Assumed clock <input id="mhz" type="number" min="1" max="5000" value="${mhz}" style="width:5em"> MHz &rarr; <b>${(t * 1e6).toFixed(2)} microseconds</b>, ${mhz.toFixed(0)} MIPS at one instruction per cycle. This is arithmetic on a number you chose, not a measurement.</p>`;
  h += `<h4 style="margin:10px 0 4px">Console output</h4><pre>${run.out.length ? esc(run.out.join("\n")) : "(nothing printed)"}</pre>`;
  if (run.o0) h += `<h4 style="margin:10px 0 4px">Against unoptimized (O0)</h4><table><tbody><tr><td>Instructions run</td><td class="n">${run.o0.n.toLocaleString()}</td><td class="n">${n.toLocaleString()}</td><td class="n">${(100 * (1 - n / run.o0.n)).toFixed(1)}% fewer</td></tr><tr><td>Relative energy</td><td class="n">${E0.toFixed(0)}</td><td class="n">${E.toFixed(0)}</td><td class="n">${(100 * (1 - E / E0)).toFixed(1)}% less</td></tr></tbody></table><p class="cn">Columns: O0, then the options you selected.</p>`;
  h += `<h4 style="margin:10px 0 4px">Instruction mix</h4>` + bars(hist.slice(0, 10), n);
  h += `<h4 style="margin:10px 0 4px">Registers named in the code</h4><div class="heat">${heat}</div>`;
  h += `<h4 style="margin:10px 0 4px">Most frequent instruction pairs</h4><p class="cn" style="margin:0 0 4px">Candidates for fusing into one instruction.</p>` + bars(pr, pn);
  return h;
}
function show() {
  document.querySelectorAll(".ctabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.t === tab));
  const p = $("cpane"); if (!res) { p.innerHTML = '<p class="cn">Fix the error on the left.</p>'; return; }
  p.innerHTML = { run: tabRun, mc: tabMc, asm: tabAsm, ir: () => tabText(res.irText), ast: () => tabText(res.astText), tok: tabTok }[tab]();
  wire(); const m = $("mhz"); if (m) m.onchange = () => { show(); };
}
function level() { const o = opts(); for (const [k, p] of Object.entries(PRESETS)) if (KEYS.every(x => !!p[x] === o[x])) return k; return "custom"; }
function init() {
  fetch("assets/c_examples.json").then(r => r.json()).then(ex => {
    const s = $("cex"); window.__cex = ex; ex.forEach(e => { const o = document.createElement("option"); o.value = e.id; o.textContent = e.name; s.appendChild(o); });
    const q = new URLSearchParams(location.search).get("p"); s.value = ex.find(e => e.id === q) ? q : ex[0].id; pick(); });
  $("cex").onchange = pick; $("cbuild").onclick = build;
  $("clevel").onchange = e => { if (PRESETS[e.target.value]) setOpts(PRESETS[e.target.value]); build(); };
  for (const k of KEYS) $("o_" + k).onchange = () => { $("clevel").value = level(); build(); };
  document.querySelectorAll(".ctabs button").forEach(b => b.onclick = () => { tab = b.dataset.t; show(); });
  setOpts(PRESETS.O1);
}
function pick() { const e = window.__cex.find(x => x.id === $("cex").value); $("csrc").value = e.src; $("cdesc").textContent = e.desc; build(); }
init();
})();
