/**
 * Node.js test suite for js/nulcpu.js (ISA port + NUL-Q quantum extension).
 * Run: node test_nulcpu_js.js
 */
"use strict";
const NC = require("./js/nulcpu.js");

let pass = 0, fail = 0;
function eq(name, got, want, tol) {
  const ok = tol ? Math.abs(got - want) <= tol : got === want;
  if (ok) { pass++; console.log("  ok  " + name); }
  else { fail++; console.log("FAIL  " + name + ": got " + got + ", want " + want); }
}

// ---------- 1. Assembler round-trip vs Python reference encodings ----------
console.log("== assembler / encoder ==");
// li r1, 0x12345678 -> movhi r1,0x1234 + ori r1,r1,0x5678
const asm1 = NC.assemble([
  "start:",
  "  li r1, 0x12345678",
  "  add r2, r1, r1, lsl #2",
  "  mov r3, r1",
  "  nop",
  "  hlt",
  "",
].join("\n"));
const words = asm1.words;
eq("li movhi", words[0], (0x0e << 26) | (1 << 21) | 0x1234);
eq("li ori", words[1], ((0x0c << 26) | (1 << 21) | (1 << 16) | 0x5678) >>> 0);
// add r2,r1,r1,lsl#2 : op 0, rd=2 rs1=1 rs2=1 st=0(lsl) sh=2 fn=0
eq("add shifted", words[2], (0x00 << 26) | (2 << 21) | (1 << 16) | (1 << 11) | (0 << 9) | (2 << 4) | 0);
eq("mov->or", words[3], ((0x00 << 26) | (3 << 21) | (0 << 16) | (1 << 11) | 3) >>> 0);
eq("nop->add r0", words[4], (0x00 << 26));
eq("hlt", words[5], (0x3f << 26) >>> 0);

// ---------- 2. ALU / execution smoke test with MMIO console ----------
console.log("== execution ==");
const prog = `
  li r1, 6
  li r2, 7
  mul r3, r1, r2        ; 42
  ; console MMIO = BASE + RAM_SIZE - 0x100 = 0x8003FF00
  li r6, 0x8003FF00
  li r7, 52             ; '4'
  sb r7, [r6]
  li r7, 50             ; '2'
  sb r7, [r6]
  hlt
`;
const c = new NC.Core(NC.assemble(prog).words);
c.run();
eq("mul 6*7", c.r[3] >>> 0, 42);
eq("console out", c.out.join(""), "42");

// division / signed semantics
const d = new NC.Core(NC.assemble(`
  li r1, -7
  li r2, 2
  sdiv r3, r1, r2       ; -3 (truncate toward zero)
  srem r4, r1, r2       ; -1 (sign follows dividend)
  li r6, 0
  udiv r7, r6, r6       ; 0/0 = 0
  hlt
`).words);
d.run();
eq("sdiv -7/2", d.r[3] | 0, -3);
eq("srem -7%2", d.r[4] | 0, -1);
eq("udiv x/0", d.r[7] >>> 0, 0);

// loop instruction: sum 1..5 = 15 via zero-overhead loop
const lp = new NC.Core(NC.assemble(`
  li r1, 0     ; sum
  li r2, 5     ; count
  li r3, 0     ; i
loop:
  loop0 r2, loopend
  addi r3, r3, 1
  add r1, r1, r3
loopend:
  hlt
`).words);
lp.run();
eq("loop sum 1..5", lp.r[1] >>> 0, 15);
eq("loop jumps counted", lp.loopJumps, 4);

// ---------- 3. NUL-Q quantum extension ----------
console.log("== NUL-Q quantum ==");
// Bell state: qh q0; qcx q0,q1 -> 50/50 correlated
const bell = NC.assemble(`
  qinit 2
  qh 0
  qcx 0, 1
  qprob r10, 0     ; P(q0=1) should be ~0.5 -> 32768
  qmeas r11, 0
  qmeas r12, 1     ; after collapsing q0, q1 must equal q0
  hlt
`).words;
const bc = new NC.Core(bell);
bc.run();
eq("bell P(q0=1) ~ 32768", bc.r[10] >>> 0, 32768, 200);
eq("bell correlated q0==q1", bc.r[11] >>> 0, bc.r[12] >>> 0);
eq("q ops executed", bc.q.ops, 2);

// X gate flip: qinit 1; qx 0 -> P(1) = 1.0
const xg = NC.assemble(`
  qinit 1
  qx 0
  qprob r1, 0
  qmeas r2, 0
  hlt
`).words;
const xgC = new NC.Core(xg);
xgC.run();
eq("X gate P(1)=65536", xgC.r[1] >>> 0, 65536);
eq("X gate meas=1", xgC.r[2] >>> 0, 1);

// H then Z on |+> stays |+> ; H on |0> gives 50/50
const hz = NC.assemble(`
  qinit 1
  qh 0
  qprob r1, 0      ; ~32768
  qz 0             ; Z|+> = |-> ; probabilities unchanged
  qprob r2, 0      ; ~32768
  hlt
`).words;
const hzC = new NC.Core(hz);
hzC.run();
eq("H P ~ 0.5", hzC.r[1] >>> 0, 32768, 200);
eq("H+Z P ~ 0.5", hzC.r[2] >>> 0, 32768, 200);

// Rx(pi) on |0> = |i> -> P(1)=1
const rx = NC.assemble(`
  qinit 1
  qrx 0, 32768     ; theta = 32768/65536 * 2pi = pi
  qprob r1, 0
  hlt
`).words;
const rxC = new NC.Core(rx);
rxC.run();
eq("Rx(pi) P(1)=1", rxC.r[1] >>> 0, 65536, 400);

// 8-qubit init resets amplitudes correctly, qprob on untouched qubit = 0
const big = NC.assemble(`
  qinit 8
  qh 7
  qprob r1, 7
  qprob r2, 3
  hlt
`).words;
const bigC = new NC.Core(big);
bigC.run();
eq("8q H(q7) P ~ 0.5", bigC.r[1] >>> 0, 32768, 200);
eq("8q untouched q3 P=0", bigC.r[2] >>> 0, 0);

// Grover-style 1-qubit phase flip trick: X H Z H X on |0> -> |1>
const or = NC.assemble(`
  qinit 1
  qx 0
  qh 0
  qz 0
  qh 0
  qx 0
  qprob r1, 0
  hlt
`).words;
const orC = new NC.Core(or);
orC.run();
eq("phase-flip P(1)=1", orC.r[1] >>> 0, 65536, 200);

// ---------- 4. QuantumUnit direct API ----------
console.log("== QuantumUnit API ==");
const qu = new NC.QuantumUnit();
qu.reset(3);
qu.h(0); qu.cx(0, 1); qu.cx(1, 2);
// |GHZ-like> |000>+|111>
const p = qu.probabilities();
eq("GHZ p000 ~ .5", p[0], 0.5, 1e-9);
eq("GHZ p111 ~ .5", p[7], 0.5, 1e-9);
eq("GHZ p001 = 0", p[1], 0);
const m0 = qu.measure(0, function () { return 0.25; }); // deterministic collapse
const after = qu.probabilities();
eq("collapse norm sum", after.reduce(function (a, b) { return a + b; }, 0), 1, 1e-9);

// qswap test: X on q0, SWAP q0<->q1 -> q1 is now 1
const qu2 = new NC.QuantumUnit();
qu2.reset(2);
qu2.x(0);
qu2.swap(0, 1);
eq("swap p(q1=1)", qu2.probOne(1), 1, 1e-9);
eq("swap p(q0=1)", qu2.probOne(0), 0, 1e-9);

console.log("");
console.log(pass + " passed, " + fail + " failed");
if (fail > 0) process.exit(1);
