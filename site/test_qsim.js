// Checks of the statevector simulator against known results. Run: node site/test_qsim.js
const Q = require("./public/assets/qsim.js"); let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log("FAIL", m); } };
const near = (a, b, e = 1e-12) => Math.abs(a - b) < e;
let s = Q.run(2, Q.parse("h 0\ncx 0 1", 2)), p = s.prob(); ok(near(p[0], .5) && near(p[3], .5) && near(p[1], 0) && near(p[2], 0), "bell");
s = Q.run(5, Q.parse("h 0;cx 0 1;cx 1 2;cx 2 3;cx 3 4", 5)); p = s.prob(); ok(near(p[0], .5) && near(p[31], .5), "ghz");
const G = "x 1;ccz 0 1 2;x 1;h 0;h 1;h 2;x 0;x 1;x 2;ccz 0 1 2;x 0;x 1;x 2;h 0;h 1;h 2;"; s = Q.run(3, Q.parse("h 0;h 1;h 2;" + G + G, 3)); p = s.prob(); ok(near(p[5], 0.9453125, 1e-9), "grover " + p[5]);
const st = new Q.State(3); st.re[0] = 0; st.re[5] = 1; for (const o of Q.parse("h 2;cp 1 2 pi/2;cp 0 2 pi/4;h 1;cp 0 1 pi/2;h 0;swap 0 2", 3)) { if (Q.G1[o.g]) st.apply1(Q.G1[o.g], o.q[0]); else if (o.g === "cp") st.cp(o.q[0], o.q[1], o.a); else st.swap(...o.q); }
let err = 0; for (let k = 0; k < 8; k++) { err = Math.max(err, Math.abs(st.re[k] - Math.cos(2 * Math.PI * 5 * k / 8) / Math.sqrt(8)), Math.abs(st.im[k] - Math.sin(2 * Math.PI * 5 * k / 8) / Math.sqrt(8))); } ok(err < 1e-12, "qft " + err);
s = Q.run(1, Q.parse("h 0;rz 0 pi;h 0", 1)); ok(near(s.prob()[1], 1), "rz");
s = Q.run(1, Q.parse("ry 0 pi", 1)); ok(near(s.prob()[1], 1), "ry");
s = Q.run(1, Q.parse("h 0;s 0;s 0;h 0", 1)); ok(near(s.prob()[1], 1), "s*s=z");
s = Q.run(1, Q.parse("h 0;t 0;tdg 0;h 0", 1)); ok(near(s.prob()[0], 1), "t tdg");
s = Q.run(12, Q.parse(Array.from({ length: 12 }, (_, i) => "h " + i + ";rx " + i + " 0.3").join(";"), 12)); ok(near(s.norm(), 1, 1e-10), "norm 12");
for (const bad_ of ["foo 0", "h 9", "cx 0 0", "h"]) { let thrown = false; try { Q.run(2, Q.parse(bad_, 2)); } catch (_) { thrown = true; } ok(thrown, "error " + bad_); }
console.log(bad ? bad + " FAILED" : "ALL OK"); process.exit(bad ? 1 : 0);
