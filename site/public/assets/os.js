(function () {
"use strict";
const $ = id => document.getElementById(id); let emu = null, timer = null, last = 0, lastT = 0;
function status(t) { $("ost").textContent = t; }
function stop() { if (timer) clearInterval(timer); timer = null; if (emu) { try { emu.destroy(); } catch (_) {} emu = null; } $("ostate").textContent = "stopped"; }
function stats() {
  if (!emu) return; try { const s = emu.get_statistics ? emu.get_statistics() : null; const n = s && s.cpu ? s.cpu.instruction_counter : (emu.v86 && emu.v86.cpu ? emu.v86.cpu.instruction_counter[0] : null);
    if (n != null) { const t = performance.now(); if (last) $("ips").textContent = (((n - last) >>> 0) / ((t - lastT) / 1000) / 1e6).toFixed(1) + " million"; last = n; lastT = t; $("icnt").textContent = (n / 1e6).toFixed(0) + " million"; } } catch (_) {}
}
let relFile = null;
$("relbtn").onclick = async () => {
  const u = "https://github.com/DoguparthiAakash/Nul_Arch/releases/download/test-isos/linux-x86-test.iso";
  status("Downloading the Linux test ISO (about 25 MB)...");
  try { const r = await fetch(u); if (!r.ok) throw new Error("HTTP " + r.status); relFile = new File([await r.blob()], "linux-x86-test.iso"); status("Downloaded. Press Boot."); }
  catch (e) { relFile = null; status("The browser could not fetch it directly (" + e.message + "). Download linux-x86-test.iso from the releases page, then choose it with the file box."); }
};
$("boot").onclick = () => {
  stop(); const f = $("iso").files[0] || relFile; const mem = (+$("mem").value) * 1024 * 1024;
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
$("kern").onclick = async () => {
  const src = await (await fetch("assets/kernel_rr.nul")).text(), N = window.NUL, a = N.assemble(src), c = new N.Core(a.words, a.data);
  const t0 = performance.now(); c.run(5e6); const ms = performance.now() - t0, B = N.BASE;
  const w = x => { const o = x - B; return (c.mem[o] | c.mem[o + 1] << 8 | c.mem[o + 2] << 16 | c.mem[o + 3] << 24) >>> 0; };
  const end = w(0x80010000 + 12), n = (end - 0x80038000) / 4, out = []; for (let i = 0; i < n; i++) out.push(w(0x80038000 + 4 * i));
  const rep = out.slice(-7), tasks = rep.slice(0, 3), sum = tasks[0] + tasks[1] + tasks[2], kern = c.n - sum;
  $("kstats").innerHTML = `<div>Instructions in total<b>${c.n.toLocaleString()}</b></div><div>Context switches<b>${rep[6]}</b></div><div>Timer interrupts and system calls<b>${c.traps}</b></div><div>Kernel share<b>${(100 * kern / c.n).toFixed(1)}%</b></div>`;
  const names = ["task 0 (sum of 1..1500)", "task 1 (squares, prints)", "task 2 (recurrence, yields)", "kernel"], vals = [...tasks, kern];
  $("kbars").innerHTML = vals.map((v, i) => `<div style="display:grid;grid-template-columns:14em minmax(0,1fr) 9em;gap:8px;align-items:center;font:12px 'IBM Plex Mono',monospace;margin:2px 0"><span>${names[i]}</span><i style="display:block;height:10px;background:var(--blue,#003AAB);width:${Math.max(1, 100 * v / c.n)}%"></i><span>${v.toLocaleString()} (${(100 * v / c.n).toFixed(1)}%)</span></div>`).join("");
  $("kout").textContent = "Console: " + out.slice(0, -7).join(", ") + "\nTask results: " + rep.slice(3, 6).join(", ") + "   (expected 1125750, 21413400, 16381)\nSimulated in " + ms.toFixed(0) + " ms on this device.";
};
})();
