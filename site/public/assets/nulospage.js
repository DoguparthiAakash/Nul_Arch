(function () {
"use strict";
const $ = id => document.getElementById(id), N = window.NUL, O = window.NULOS;
let m = null, raf = 0, shown = "", win = [], lastShow = 0;
function paint() { const t = $("term"), atEnd = t.scrollTop + t.clientHeight >= t.scrollHeight - 4; t.textContent = shown + "\u2588"; if (atEnd) t.scrollTop = t.scrollHeight; }
function put(s) { for (const ch of s) { if (ch === "\b") shown = shown.slice(0, -1); else shown += ch; } if (shown.length > 20000) shown = shown.slice(-16000); }
function stop() { cancelAnimationFrame(raf); raf = 0; m = null; $("s_state").textContent = "off"; }
function boot(bytes) {
  stop(); shown = ""; win = [];
  try { m = new O.Machine(N, O.parseISO(bytes)); } catch (e) { $("term").textContent = "Cannot boot: " + e.message; return; }
  $("s_state").textContent = "running"; $("term").focus(); loop();
}
function loop() {
  if (!m) return;
  const t0 = performance.now(); let did = 0;
  if (!m.core.halted && !m.idle()) did = m.run(150000);
  const out = m.read(); if (out) put(out); const now = performance.now();
  win.push([now, m.core.n]); while (win.length > 2 && now - win[0][0] > 1000) win.shift();
  if (now - lastShow > 200) {
    lastShow = now; paint(); const mhz = +$("mhz").value || 100, a = win[0], b = win[win.length - 1], dt = (b[0] - a[0]) / 1000, ips = dt > 0 ? (b[1] - a[1]) / dt : 0;
    $("s_n").textContent = m.core.n.toLocaleString(); $("s_busy").textContent = (100 * Math.min(1, ips / (mhz * 1e6))).toFixed(ips > 0 && ips / (mhz * 1e6) < 0.001 ? 3 : 1) + " %";
    $("s_sim").textContent = did ? (did / ((performance.now() - t0) / 1000) / 1e6).toFixed(1) + " M/s" : "waiting for input"; $("s_state").textContent = m.core.halted ? "halted" : m.idle() ? "waiting for input" : "running";
  }
  raf = requestAnimationFrame(loop);
}
function send(text) { if (!m || m.core.halted) return; m.type(text); }
$("bundled").onclick = async () => { try { const r = await fetch("assets/nul-os-0.1.iso"); if (!r.ok) throw new Error("HTTP " + r.status); boot(new Uint8Array(await r.arrayBuffer())); } catch (e) { $("term").textContent = "Could not load the bundled ISO: " + e.message; } };
$("isof").onchange = async e => { const f = e.target.files[0]; if (f) boot(new Uint8Array(await f.arrayBuffer())); };
$("reset").onclick = () => { stop(); $("term").textContent = "Powered off."; };
$("term").addEventListener("keydown", e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === "Enter") { send("\r"); e.preventDefault(); } else if (e.key === "Backspace") { send("\b"); e.preventDefault(); } else if (e.key.length === 1) { send(e.key); e.preventDefault(); }
});
document.querySelectorAll("[data-cmd]").forEach(b => b.onclick = () => { if (!m) return; send(b.dataset.cmd + "\r"); $("term").focus(); });
})();
