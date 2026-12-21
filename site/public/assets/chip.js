/* NXD-0 gate-level chip viewer. Drawing + controls for the real synthesized netlist (see chipcore.js for the logic model). */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var cv = $("die"), ctx = cv.getContext("2d");
  var D, chip, EX, prog = null, view = { s: 1, tx: 0, ty: 0 }, dpr = 1;
  var heat, prevV, toggles, sel = null, running = false, lastT = 0, acc = 0, trace = [], lastRegs = [0, 0, 0, 0, 0, 0, 0, 0], changed = {};
  var opts = { wires: true, glow: true, labels: true };
  var segIndex = [];      // flat segment list for hit testing: [x1,y1,x2,y2,layer,net]
  var rng = function (seed) { var s = seed >>> 0 || 1; return function () { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };
  var cellArt = [];       // per cell: precomputed pseudo-random artwork
  var kind = function (t) { return /^e?dfxtp/.test(t) ? "ff" : /^mux/.test(t) ? "mux" : /^(clk)?inv/.test(t) ? "inv" : /^(xor|xnor|maj)/.test(t) ? "xor" : "gate"; };
  var TINT = { ff: "rgba(150,90,255,", mux: "rgba(255,150,60,", inv: "rgba(120,200,255,", xor: "rgba(255,90,150,", gate: "rgba(90,220,150," };

  function fit() {
    var r = cv.getBoundingClientRect(); dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
    var s = Math.min(r.width / D.W, r.height / D.H) * 0.96;
    view.s = s; view.tx = (r.width - D.W * s) / 2; view.ty = (r.height - D.H * s) / 2; draw();
  }
  function W2S(x, y) { return [x * view.s + view.tx, y * view.s + view.ty]; }

  function prepArt() {
    D.cells.forEach(function (c, i) {
      var r = rng(i * 2654435761 + 7), n = Math.max(2, Math.round(c.w)), poly = [], m1 = [], ct = [];
      for (var k = 0; k < n; k++) {
        poly.push((k + 0.5) * c.w / n);
        if (r() < 0.7) ct.push([(k + 1) * c.w / n, r() < 0.5 ? 1.6 : 4.2]);
      }
      var nb = 1 + Math.floor(r() * 3);
      for (k = 0; k < nb; k++) { var a = r() * c.w * 0.5, b = a + c.w * (0.25 + r() * 0.4); m1.push([a, Math.min(b, c.w - 0.3), 1.3 + Math.floor(r() * 3) * 1.2]); }
      cellArt.push({ poly: poly, m1: m1, ct: ct });
    });
  }

  /* ------------------------------------------------------------------ drawing */
  function draw() {
    if (!D) return;
    var W = cv.width, H = cv.height, s = view.s, v = chip.v, i, c;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#04070d"; ctx.fillRect(0, 0, W, H);
    ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * view.tx, dpr * view.ty);
    var vw = cv.width / dpr / s, x0 = -view.tx / s, y0 = -view.ty / s, x1 = x0 + vw, y1 = y0 + cv.height / dpr / s;
    // die, seal ring, core
    ctx.fillStyle = "#0a1020"; ctx.fillRect(0, 0, D.W, D.H);
    ctx.strokeStyle = "#2c3a63"; ctx.lineWidth = 1.2; ctx.strokeRect(0.6, 0.6, D.W - 1.2, D.H - 1.2);
    ctx.strokeStyle = "#1c2748"; ctx.lineWidth = 0.6; ctx.strokeRect(2.5, 2.5, D.W - 5, D.H - 5);
    var core = D.core; ctx.strokeStyle = "#233055"; ctx.lineWidth = 0.5; ctx.strokeRect(core[0] - 2, core[1] - 2, core[2] - core[0] + 4, core[3] + 4);
    // rows
    for (i = 0; i < D.rows.length; i++) {
      var R = D.rows[i]; if (R.y > y1 || R.y + R.h < y0) continue;
      ctx.fillStyle = "#0d1628"; ctx.fillRect(core[0], R.y, core[2] - core[0], R.h);
    }
    // standard cells
    var lod = s < 1.6 ? 0 : s < 4.2 ? 1 : 2;
    for (i = 0; i < D.cells.length; i++) {
      c = D.cells[i]; if (c.x > x1 || c.x + c.w < x0 || c.y > y1 || c.y + c.h < y0) continue;
      var hi = v[c.o], k = kind(c.t), art = cellArt[i];
      ctx.fillStyle = "#101b32"; ctx.fillRect(c.x, c.y, c.w, c.h);
      if (lod >= 1) {
        var top = c.flip ? 3.4 : 0.9, bot = c.flip ? 0.9 : 3.4;   // p-side (nwell) toward the VDD rail
        ctx.fillStyle = "#1a1d2e"; ctx.fillRect(c.x, c.y + (c.flip ? 3 : 0.5), c.w, 2.5);
        ctx.fillStyle = "#14563f"; ctx.fillRect(c.x + 0.25, c.y + top + 0.2, c.w - 0.5, 1.5); ctx.fillRect(c.x + 0.25, c.y + bot + 0.4, c.w - 0.5, 1.5);
        ctx.fillStyle = "#c13a3a"; for (var p = 0; p < art.poly.length; p++) ctx.fillRect(c.x + art.poly[p] - 0.15, c.y + 0.7, 0.3, 4.6);
        ctx.fillStyle = "#3dbb7e"; for (p = 0; p < art.poly.length; p++) { ctx.fillRect(c.x + art.poly[p] - 0.15, c.y + top + 0.2, 0.3, 1.5); ctx.fillRect(c.x + art.poly[p] - 0.15, c.y + bot + 0.4, 0.3, 1.5); }
      }
      if (lod >= 2) {
        ctx.fillStyle = "#3d6fe0"; for (p = 0; p < art.m1.length; p++) ctx.fillRect(c.x + art.m1[p][0], c.y + art.m1[p][2], art.m1[p][1] - art.m1[p][0], 0.5);
        ctx.fillStyle = "#e8d44d"; for (p = 0; p < art.ct.length; p++) ctx.fillRect(c.x + art.ct[p][0] - 0.2, c.y + art.ct[p][1], 0.4, 0.4);
      }
      // rails
      ctx.fillStyle = c.flip ? "#2c58b8" : "#b8453d"; ctx.fillRect(c.x, c.y, c.w, 0.6);
      ctx.fillStyle = c.flip ? "#b8453d" : "#2c58b8"; ctx.fillRect(c.x, c.y + c.h - 0.6, c.w, 0.6);
      if (hi && opts.glow) { ctx.fillStyle = TINT[k] + (lod === 0 ? "0.55)" : "0.30)"); ctx.fillRect(c.x, c.y + 0.6, c.w, c.h - 1.2); }
      else if (lod === 0) { ctx.fillStyle = "rgba(30,50,90,.5)"; ctx.fillRect(c.x, c.y + 0.6, c.w, c.h - 1.2); }
      if (sel && sel.cell === i) { ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 0.35; ctx.strokeRect(c.x - 0.2, c.y - 0.2, c.w + 0.4, c.h + 0.4); }
      if (opts.labels && s > 9) { ctx.fillStyle = "rgba(255,255,255,.8)"; ctx.font = "1.1px 'IBM Plex Mono',monospace"; ctx.fillText(c.t.replace(/_\d$/, ""), c.x + 0.25, c.y + c.h - 0.9); }
    }
    // wires
    if (opts.wires) {
      var lw2 = 0.38, lw3 = 0.42, layer, hot, pass;
      for (pass = 0; pass < 4; pass++) {          // 0 low m2, 1 low m3, 2 high m2, 3 high m3
        hot = pass >= 2; layer = (pass & 1) ? 3 : 2;
        ctx.beginPath();
        for (var n = 0; n < segIndex.length; n++) {
          var sg = segIndex[n]; if (sg[4] !== layer || (v[sg[5]] === 1) !== hot) continue;
          if (Math.max(sg[0], sg[2]) < x0 || Math.min(sg[0], sg[2]) > x1 || Math.max(sg[1], sg[3]) < y0 || Math.min(sg[1], sg[3]) > y1) continue;
          ctx.moveTo(sg[0], sg[1]); ctx.lineTo(sg[2], sg[3]);
        }
        ctx.lineWidth = layer === 2 ? lw2 : lw3;
        ctx.globalAlpha = hot ? 1 : 0.7; ctx.strokeStyle = hot ? (layer === 2 ? "#5ff0ff" : "#ffd35a") : (layer === 2 ? "#27468a" : "#3a2f6e");
        ctx.stroke(); ctx.globalAlpha = 1;
      }
      // flashes for nets that just changed
      ctx.lineCap = "butt";
      for (n = 0; n < segIndex.length; n++) {
        var h = heat[segIndex[n][5]]; if (h < 0.06) continue; sg = segIndex[n];
        if (Math.max(sg[0], sg[2]) < x0 || Math.min(sg[0], sg[2]) > x1 || Math.max(sg[1], sg[3]) < y0 || Math.min(sg[1], sg[3]) > y1) continue;
        ctx.strokeStyle = "rgba(255,255,255," + (h * 0.55).toFixed(2) + ")"; ctx.lineWidth = 0.55; ctx.beginPath(); ctx.moveTo(sg[0], sg[1]); ctx.lineTo(sg[2], sg[3]); ctx.stroke();
      }
      if (s > 3.5) { ctx.fillStyle = "#c9b8ff"; for (n = 0; n < segIndex.length; n++) { sg = segIndex[n]; if (sg[4] !== 2 || sg[0] < x0 || sg[0] > x1) continue; ctx.fillRect(sg[0] - 0.22, sg[3] - 0.22, 0.44, 0.44); } }
    }
    if (sel && sel.net != null) {       // highlight selected net
      ctx.strokeStyle = "#ff4fa3"; ctx.lineWidth = 0.9; ctx.beginPath();
      for (n = 0; n < segIndex.length; n++) { sg = segIndex[n]; if (sg[5] === sel.net) { ctx.moveTo(sg[0], sg[1]); ctx.lineTo(sg[2], sg[3]); } }
      ctx.stroke();
    }
    // pads and ring
    for (i = 0; i < D.pads.length; i++) {
      var pd = D.pads[i], on = v[pd.net] === 1, py = pd.side === "t" ? 3.5 : D.H - 10.5;
      ctx.fillStyle = on ? "#ffd35a" : "#8f7a2a"; ctx.fillRect(pd.x - 2.6, py, 5.2, 7);
      ctx.fillStyle = on ? "#fff3c2" : "#463a12"; ctx.fillRect(pd.x - 1.6, py + 1, 3.2, 5);
      ctx.strokeStyle = on ? "#ffd35a" : "#5b4d18"; ctx.lineWidth = 0.35; ctx.beginPath(); ctx.moveTo(pd.x, pd.side === "t" ? py + 7 : py); ctx.lineTo(pd.x, pd.side === "t" ? D.pad_h + 5 : D.H - D.pad_h - 5); ctx.stroke();
      if (opts.labels && s > 3.2) {
        ctx.save(); ctx.translate(pd.x + 0.5, pd.side === "t" ? 2.8 : D.H - 2.8); ctx.rotate(-Math.PI / 2); ctx.fillStyle = on ? "#ffe9a8" : "#a0a9c0";
        ctx.font = "3px 'IBM Plex Mono',monospace"; ctx.textAlign = pd.side === "t" ? "right" : "left"; ctx.fillText(pd.n, pd.side === "t" ? 0 : 0, 0); ctx.restore();
      }
      if (sel && sel.net === pd.net) { ctx.strokeStyle = "#ff4fa3"; ctx.lineWidth = 0.6; ctx.strokeRect(pd.x - 3, py - 0.4, 6, 7.8); }
    }
    ctx.textAlign = "left";
    ctx.fillStyle = "#a0a9c0"; ctx.font = "5px 'IBM Plex Sans',sans-serif";
    if (s * 5 > 7) { ctx.fillText("inputs: clk, rst, inst[31:0] (boot ROM), dmem_rdata (RAM, GPIO), dbg_sel", core[0], D.pad_h + 7.5); }
  }

  /* ------------------------------------------------------------------ simulation control */
  function reset() {
    stop(); chip.reset_state(); chip.loadRom(prog.words); chip.reset_state(); edges = 0; chip.rstv = 1; chip.settle();
    heat.fill(0); toggles.fill(0); prevV = chip.v.slice(); trace = []; changed = {}; lastRegs = chip.regs(); sel = sel && sel.net != null ? sel : null; refresh();
  }
  var edges = 0;
  function halfStep() {
    var wasLow = chip.clkv === 0;
    if (wasLow) { chip.rstv = edges < 2 ? 1 : 0; chip.settle(); edges++; }
    chip.halfStep();
    var v = chip.v;
    for (var i = 0; i < v.length; i++) if (v[i] !== prevV[i]) { heat[i] = 1; toggles[i]++; prevV[i] = v[i]; }
    if (wasLow) recordCycle();
  }
  function cycle() { if (chip.clkv === 1) halfStep(); halfStep(); halfStep(); }
  function manual(fn) { heat.fill(0); fn(); }   // a manual step flashes only what that step switched
  function recordCycle() {
    var r = chip.regs(); changed = {};
    for (var i = 0; i < 8; i++) if (r[i] !== lastRegs[i]) changed[i] = true;
    var pcPrev = trace.length ? trace[trace.length - 1].nextpc : 0;
    trace.push({ n: chip.cycles, pc: pcPrev, inst: prevInst, nextpc: chip.pcValue(), gpio: chip.gpio, regs: r });
    if (trace.length > 400) trace.shift();
    lastRegs = r;
  }
  var prevInst = 0;
  var _hs = halfStep; halfStep = function () { prevInst = chip.instValue(); _hs(); };

  function stop() { running = false; $("run").textContent = "Run"; }
  function toggleRun() { if (running) { stop(); return; } running = true; $("run").textContent = "Stop"; lastT = performance.now(); acc = 0; requestAnimationFrame(loop); }
  function rate() { var v = +$("speed").value; return v === 0 ? 0.5 : Math.round(Math.pow(10, v / 100 * 3.3) * 0.8 * 10) / 10; }   // cycles per second
  function loop(t) {
    if (!running) return;
    var dt = Math.min(0.1, (t - lastT) / 1000); lastT = t; acc += dt * rate();
    var n = Math.floor(acc); acc -= n; n = Math.min(n, 400);
    for (var i = 0; i < n; i++) cycle();
    for (i = 0; i < heat.length; i++) if (heat[i] > 0) heat[i] *= 0.86;
    if (n) refresh(); else draw();
    requestAnimationFrame(loop);
  }

  /* ------------------------------------------------------------------ panels */
  function hex(x, n) { return ("00000000" + (x >>> 0).toString(16)).slice(-n); }
  function refresh() {
    var regs = chip.regs(), i;
    $("s_cyc").textContent = chip.cycles; $("s_pc").textContent = "0x" + hex(chip.pcValue(), 2);
    $("s_clk").textContent = chip.clkv ? "high" : "low"; $("s_rst").textContent = chip.rstv ? "asserted" : "released";
    var cur = prog.items[chip.pcValue() >> 2]; $("s_inst").textContent = cur ? cur.src.replace(/\s+/g, " ").slice(0, 38) : "(empty ROM word)";
    var html = ""; for (i = 0; i < 8; i++) html += '<div class="reg' + (regs[i] === 0 ? " zero" : "") + (changed[i] ? " chg" : "") + '"><b>x' + i + '</b><span>' + hex(regs[i], 2) + "</span></div>";
    $("regs").innerHTML = html;
    var led = ""; for (i = 7; i >= 0; i--) led += '<i class="led' + ((chip.gpio >> i) & 1 ? " on" : "") + '" title="GPIO bit ' + i + '"></i>';
    $("leds").innerHTML = led; $("gpiov").textContent = "0x" + hex(chip.gpio, 2) + " = " + chip.gpio;
    var act = 0; for (i = 0; i < heat.length; i++) if (heat[i] > 0.5) act++;
    $("s_tog").textContent = act;
    renderTabs(); renderSel(); draw();
  }
  var tab = "listing";
  function renderTabs() {
    var el = $("pane"), pc = chip.pcValue() >> 2, h = "", i;
    if (tab === "listing") {
      prog.items.forEach(function (it, k) { h += '<div class="ins' + (k === pc ? " cur" : "") + '" data-k="' + k + '"><span class="ad">' + hex(it.pc, 2) + '</span><span>' + hex(it.word, 8) + '</span><span>' + it.src.replace(/</g, "&lt;") + "</span></div>"; });
      el.innerHTML = h || "(empty)"; var cur = el.querySelector(".cur"); if (cur && !running) cur.scrollIntoView({ block: "nearest" });
    } else if (tab === "trace") {
      h = "<table id='trace'><tr><th align=left>cycle</th><th align=left>pc</th><th align=left>word</th><th align=left>next pc</th><th align=left>gpio</th></tr>";
      for (i = trace.length - 1; i >= Math.max(0, trace.length - 60); i--) { var t = trace[i]; h += "<tr><td>" + t.n + "</td><td>" + hex(t.pc, 2) + "</td><td>" + hex(t.inst, 8) + "</td><td>" + hex(t.nextpc, 2) + "</td><td>" + hex(t.gpio, 2) + "</td></tr>"; }
      el.innerHTML = h + "</table>";
    } else if (tab === "ram") {
      h = ""; for (i = 0; i < 32; i += 4) h += "<div class='mrow'><span class='ad'>" + hex(i * 4, 2) + "</span>" + [0, 1, 2, 3].map(function (j) { return "<span>" + hex(chip.ram[i + j], 2) + "</span>"; }).join("") + "</div>";
      h += "<div class='mrow'><span class='ad'>80</span><span>" + hex(chip.gpio, 2) + "</span><span>" + hex(chip.cyc, 2) + "</span><span>--</span><span>--</span></div><p class='note'>Word addresses 0x00-0x7C are RAM. 0x80 is GPIO_OUT, 0x84 is the cycle counter.</p>";
      el.innerHTML = h;
    }
  }
  function describeNet(id) {
    var net = D.nets[id], drv = null, sinks = [], i, j;
    for (i = 0; i < D.cells.length; i++) {
      var c = D.cells[i];
      for (j = 0; j < c.pins.length; j++) if (c.pins[j][1] === id) { if (c.pins[j][4] === "o") drv = { c: c, i: i, p: c.pins[j][0] }; else sinks.push(c.n + "." + c.pins[j][0]); }
    }
    var pad = D.pads.filter(function (p) { return p.net === id; })[0];
    return { net: net, drv: drv, sinks: sinks, pad: pad };
  }
  function renderSel() {
    var el = $("node");
    if (!sel) { el.innerHTML = "<p class='note'>Click a wire, a cell or a pad on the die to inspect it.</p>"; return; }
    var id = sel.net, info = describeNet(id), v = chip.v[id], h = "<b class='mono'>" + info.net.n.replace(/</g, "&lt;") + "</b> = <b class='mono'>" + v + "</b> (" + (v ? "high" : "low") + ")<br>";
    if (info.drv) { var k = D.cells[info.drv.i]; h += "Driven by <span class='mono'>" + k.n + "</span>, a " + k.t.replace(/_\d$/, "") + " cell" + (k.f ? " (flip-flop: updates on the rising clock edge)" : "") + "<br>"; }
    else if (info.pad && info.pad.d === "i") h += "Driven from outside the core: " + (/^inst/.test(info.net.n) ? "boot ROM output" : /rdata/.test(info.net.n) ? "RAM / GPIO read data" : "test input") + "<br>";
    else h += "Constant tie<br>";
    h += "Fan-out: " + info.sinks.length + (info.sinks.length ? " (" + info.sinks.slice(0, 4).join(", ") + (info.sinks.length > 4 ? ", ..." : "") + ")" : "") + (info.pad && info.pad.d === "o" ? " + output pad" : "") + "<br>Toggles so far: " + toggles[id];
    if (sel.cell != null) { var c = D.cells[sel.cell]; h += "<br>Cell " + c.n + ": " + c.t + ", " + c.w.toFixed(1) + " tracks wide"; }
    el.innerHTML = h;
  }

  /* ------------------------------------------------------------------ interaction */
  function toWorld(e) { var r = cv.getBoundingClientRect(); return [(e.clientX - r.left - view.tx) / view.s, (e.clientY - r.top - view.ty) / view.s]; }
  function pick(e) {
    var w = toWorld(e), tol = 5 / view.s, best = null, bd = tol, i, sg;
    for (i = 0; i < segIndex.length; i++) {
      sg = segIndex[i];
      var dx = sg[2] - sg[0], dy = sg[3] - sg[1], L = dx * dx + dy * dy, t = L ? ((w[0] - sg[0]) * dx + (w[1] - sg[1]) * dy) / L : 0; t = Math.max(0, Math.min(1, t));
      var d = Math.hypot(w[0] - (sg[0] + t * dx), w[1] - (sg[1] + t * dy)); if (d < bd) { bd = d; best = sg[5]; }
    }
    var cell = null; for (i = 0; i < D.cells.length; i++) { var c = D.cells[i]; if (w[0] >= c.x && w[0] <= c.x + c.w && w[1] >= c.y && w[1] <= c.y + c.h) { cell = i; break; } }
    for (i = 0; i < D.pads.length; i++) { var p = D.pads[i]; if (Math.abs(w[0] - p.x) < 3 && Math.abs(w[1] - (p.side === "t" ? 7 : D.H - 7)) < 6) { sel = { net: p.net, cell: null }; return; } }
    if (best != null && (cell == null || bd < tol * 0.6)) sel = { net: best, cell: cell };
    else if (cell != null) sel = { net: D.cells[cell].o, cell: cell };
    else sel = null;
  }
  var ptrs = {}, drag = null, pinch = null, moved = 0;
  cv.addEventListener("pointerdown", function (e) { cv.setPointerCapture(e.pointerId); ptrs[e.pointerId] = [e.clientX, e.clientY]; moved = 0; drag = { x: e.clientX, y: e.clientY, tx: view.tx, ty: view.ty }; if (Object.keys(ptrs).length === 2) { var a = Object.values(ptrs); pinch = { d: Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]), s: view.s }; } });
  cv.addEventListener("pointermove", function (e) {
    if (!(e.pointerId in ptrs)) return; ptrs[e.pointerId] = [e.clientX, e.clientY];
    if (pinch && Object.keys(ptrs).length === 2) { var a = Object.values(ptrs), d = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); zoomAt((a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2, pinch.s * d / pinch.d / view.s); return; }
    if (!drag) return; var dx = e.clientX - drag.x, dy = e.clientY - drag.y; moved += Math.abs(dx) + Math.abs(dy); if (moved > 4) { view.tx = drag.tx + dx; view.ty = drag.ty + dy; draw(); }
  });
  cv.addEventListener("pointerup", function (e) { delete ptrs[e.pointerId]; if (Object.keys(ptrs).length < 2) pinch = null; if (drag && moved <= 4) { pick(e); refresh(); } if (!Object.keys(ptrs).length) drag = null; });
  cv.addEventListener("pointercancel", function (e) { delete ptrs[e.pointerId]; pinch = null; drag = null; });
  function zoomAt(cx, cy, f) {
    var r = cv.getBoundingClientRect(), px = cx - r.left, py = cy - r.top, ns = Math.max(0.3, Math.min(60, view.s * f)); f = ns / view.s;
    view.tx = px - (px - view.tx) * f; view.ty = py - (py - view.ty) * f; view.s = ns; draw();
  }
  cv.addEventListener("wheel", function (e) { e.preventDefault(); zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
  document.addEventListener("keydown", function (e) {
    if (/^(textarea|input|select)$/i.test(e.target.tagName)) return;
    if (e.key === " ") { e.preventDefault(); stop(); manual(cycle); refresh(); } else if (e.key === "h") { stop(); manual(halfStep); refresh(); } else if (e.key === "r") toggleRun(); else if (e.key === "f") fit();
  });

  /* ------------------------------------------------------------------ setup */
  function loadSource(src, name) {
    try { prog = ChipCore.assemble(src); } catch (e) { $("err").hidden = false; $("err").textContent = e.message; return false; }
    $("err").hidden = true; chip.loadRom(prog.words); return true;
  }
  function useExample(id) {
    var ex = EX.filter(function (e) { return e.id === id; })[0]; $("src").value = ex.src; $("about").textContent = ex.desc;
    if (loadSource(ex.src)) reset();
  }
  function init() {
    segIndex = []; D.nets.forEach(function (n, id) { n.s.forEach(function (s) { segIndex.push([s[0], s[1], s[2], s[3], s[4], id]); }); });
    heat = new Float32Array(D.nets.length); toggles = new Uint32Array(D.nets.length);
    chip = new ChipCore.Chip(D); prepArt();
    EX.forEach(function (e) { var o = document.createElement("option"); o.value = e.id; o.textContent = e.name; $("example").appendChild(o); });
    $("example").onchange = function () { useExample(this.value); };
    $("reset").onclick = function () { if (prog) reset(); };
    $("half").onclick = function () { stop(); manual(halfStep); refresh(); };
    $("step").onclick = function () { stop(); manual(cycle); refresh(); };
    $("run").onclick = toggleRun;
    $("speed").oninput = function () { $("speedv").textContent = rate() + " cycles/s"; }; $("speed").oninput();
    $("fit").onclick = fit;
    $("asm").onclick = function () { stop(); if (loadSource($("src").value)) { $("about").textContent = "Your program: " + prog.words.length + " words."; reset(); setTab("listing"); } };
    ["wires", "glow", "labels"].forEach(function (k) { $("o_" + k).onchange = function () { opts[k] = this.checked; draw(); }; });
    document.querySelectorAll(".tabs button").forEach(function (b) { b.onclick = function () { setTab(b.dataset.t); }; });
    $("pane").addEventListener("click", function (e) { });
    window.addEventListener("resize", fit);
    var st = D.stats; $("facts").textContent = st.cells + " cells, " + st.types + " cell types, " + st.flops + " flip-flops, " + st.nets + " nets";
    $("loading").hidden = true;
    useExample("count"); fit();
  }
  function setTab(t) {
    tab = t; document.querySelectorAll(".tabs button").forEach(function (b) { b.setAttribute("aria-selected", b.dataset.t === t); });
    $("pane").hidden = t === "edit"; $("editor").hidden = t !== "edit"; renderTabs();
  }
  Promise.all([fetch("assets/chipdata.json").then(function (r) { return r.json(); }), fetch("assets/chip_examples.json").then(function (r) { return r.json(); })]).then(function (a) { D = a[0]; EX = a[1]; init(); })
    .catch(function (e) { $("loading").textContent = "Could not load the chip data: " + e.message; });
})();
