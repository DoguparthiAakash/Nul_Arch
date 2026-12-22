(function () {
"use strict";
const $ = id => document.getElementById(id); let emu = null, timer = null, last = 0, lastT = 0;
function status(t) { $("ost").textContent = t; }
function stop() { if (timer) clearInterval(timer); timer = null; if (emu) { try { emu.destroy(); } catch (_) {} emu = null; } $("ostate").textContent = "stopped"; }
function stats() {
  if (!emu) return; try { const s = emu.get_statistics ? emu.get_statistics() : null; const n = s && s.cpu ? s.cpu.instruction_counter : (emu.v86 && emu.v86.cpu ? emu.v86.cpu.instruction_counter[0] : null);
    if (n != null) { const t = performance.now(); if (last) $("ips").textContent = (((n - last) >>> 0) / ((t - lastT) / 1000) / 1e6).toFixed(1) + " million"; last = n; lastT = t; $("icnt").textContent = (n / 1e6).toFixed(0) + " million"; } } catch (_) {}
}
$("boot").onclick = () => {
  stop(); const f = $("iso").files[0]; const mem = (+$("mem").value) * 1024 * 1024;
  const A = "assets/v86/", cfg = { wasm_path: A + "v86.wasm", memory_size: mem, vga_memory_size: 8 * 1024 * 1024, screen_container: $("scr"), bios: { url: A + "seabios.bin" }, vga_bios: { url: A + "vgabios.bin" }, autostart: true };
  if (f) cfg.cdrom = { buffer: f }; else status("No ISO chosen: the emulated PC will start and report that it has nothing to boot.");
  try { emu = new V86(cfg); } catch (e) { status("Could not start: " + e.message); return; }
  if (f) status("Booting " + f.name + " (" + (f.size / 1048576).toFixed(0) + " MB). Click the screen to type; press Ctrl+Alt to release the mouse.");
  emu.add_listener("emulator-ready", () => { $("ostate").textContent = "running"; });
  emu.add_listener("screen-set-size", s => { $("smode").textContent = s[0] + " x " + s[1]; });
  last = 0; timer = setInterval(stats, 1000);
};
$("stop").onclick = () => { stop(); status("Stopped."); };
$("bench").onclick = () => {
  const src = "int fib(int n){ if(n<2) return n; return fib(n-1)+fib(n-2); } int main(){ return fib(24); }";
  const r = window.NULCC.compile(src, { hwloops: true, strength: true, indexed: true, bimm: true, invert: true }); const a = window.NUL.assemble(r.asm), c = new window.NUL.Core(a.words, a.data);
  const t0 = performance.now(); c.run(50e6); const s = (performance.now() - t0) / 1000;
  $("bstats").innerHTML = `<div>Program<b>fib(24) from C</b></div><div>NUL instructions<b>${c.n.toLocaleString()}</b></div><div>Wall time here<b>${(s * 1000).toFixed(0)} ms</b></div><div>Simulated speed<b>${(c.n / s / 1e6).toFixed(1)} million/s</b></div><div>Result r1 (expect 46368)<b>${c.r[1]}</b></div>`;
};
})();
