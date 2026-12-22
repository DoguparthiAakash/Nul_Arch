(function () {
"use strict";
const $ = id => document.getElementById(id), Q = window.QSIM;
const GROV = "x 1;ccz 0 1 2;x 1;h 0;h 1;h 2;x 0;x 1;x 2;ccz 0 1 2;x 0;x 1;x 2;h 0;h 1;h 2;".split(";").filter(Boolean).join("\n");
const EX = [
 { name: "Bell pair", n: 2, src: "h 0\ncx 0 1", note: "" },
 { name: "GHZ, 5 qubits", n: 5, src: "h 0\ncx 0 1\ncx 1 2\ncx 2 3\ncx 3 4" },
 { name: "Grover, find 101", n: 3, src: "h 0\nh 1\nh 2\n" + GROV + "\n" + GROV },
 { name: "QFT of 5 (3 qubits)", n: 3, src: "x 0\nx 2\nh 2\ncp 1 2 pi/2\ncp 0 2 pi/4\nh 1\ncp 0 1 pi/2\nh 0\nswap 0 2" },
 { name: "Random-looking, 16 qubits", n: 16, src: Array.from({ length: 16 }, (_, i) => "h " + i).concat(Array.from({ length: 15 }, (_, i) => "cp " + i + " " + (i + 1) + " pi/3"), Array.from({ length: 16 }, (_, i) => "rx " + i + " 0.7")).join("\n") }
];
const fmt = b => b < 1024 ? b + " B" : b < 2 ** 20 ? (b / 1024).toFixed(0) + " KiB" : b < 2 ** 30 ? (b / 2 ** 20).toFixed(0) + " MiB" : b < 2 ** 40 ? (b / 2 ** 30).toFixed(0) + " GiB" : b < 2 ** 50 ? (b / 2 ** 40).toFixed(0) + " TiB" : (b / 2 ** 50).toFixed(0) + " PiB";
function go() {
  const e = $("qerr"); e.hidden = true; const n = +$("qn").value, shots = Math.max(1, Math.min(1e5, +$("qshots").value | 0));
  try {
    const ops = Q.parse($("qsrc").value, n); const t0 = performance.now(), s = Q.run(n, ops), ms = performance.now() - t0;
    const p = s.prob(), idx = Array.from(p.keys()).sort((a, b) => p[b] - p[a]).filter(i => p[i] > 1e-9).slice(0, 16), lab = i => i.toString(2).padStart(n, "0");
    $("qbars").innerHTML = idx.map(i => `<div class="qb"><span>|${lab(i)}&gt;</span><i style="width:${Math.max(0.5, 100 * p[i])}%"></i><span>${(100 * p[i]).toFixed(2)}%</span></div>`).join("") + (idx.length === 16 ? '<p class="note">Top 16 of the outcomes with non-zero probability.</p>' : "");
    let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296; const h = s.sample(shots, rnd);
    $("qcounts").innerHTML = Object.entries(h).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `<div class="qb"><span>|${lab(+k)}&gt;</span><i style="width:${100 * v / shots}%"></i><span>${v}</span></div>`).join("") + '<p class="note">Sampled with a fixed seed so the run repeats.</p>';
    const cyc = s.cmul, mhz = 500;
    $("qstats").innerHTML = `<div>Gates<b>${s.gates}</b></div><div>Complex multiplies<b>${s.cmul.toLocaleString()}</b></div><div>State memory (double)<b>${fmt(Q.bytes(n))}</b></div><div>Norm (should be 1)<b>${s.norm().toFixed(12)}</b></div><div>This browser, this device<b>${ms.toFixed(2)} ms</b></div><div>Modeled: one multiply per cycle at an assumed ${mhz} MHz<b>${(cyc / (mhz * 1e6) * 1e3).toFixed(3)} ms</b></div>`;
  } catch (x) { e.hidden = false; e.textContent = x.message; }
}
function pick() { const x = EX[$("qex").selectedIndex]; $("qn").value = x.n; $("qsrc").value = x.src; go(); }
EX.forEach((x, i) => { const o = document.createElement("option"); o.textContent = x.name; $("qex").appendChild(o); });
$("qex").onchange = pick; $("qrun").onclick = go; $("qn").onchange = go;
let t = ""; for (const n of [10, 20, 30, 40, 50, 60]) t += `<tr><td>${n}</td><td class="num">${(2 ** n).toLocaleString("en-US")}</td><td class="num">${fmt(Q.bytes(n))}</td><td class="num">${fmt(Q.bytes(n, 1))}</td></tr>`;
$("qtab").innerHTML = t; pick();
})();
