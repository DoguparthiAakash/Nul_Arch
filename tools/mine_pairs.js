// Instruction-pair miner: compiles the C examples (all optimizations except Zbi, to show what Zbi would save) and counts, while they run,
// which instruction executes right after which. Frequent pairs are candidates for a fused instruction.
// Usage: node tools/mine_pairs.js [--bimm]
const path = require("path"), A = path.join(__dirname, "../site/public/assets/");
const C = require(A + "nulcc.js"), N = require(A + "nulcore.js"), ex = require(A + "c_examples.json");
const opt = { hwloops: true, strength: true, indexed: true, invert: true, bimm: process.argv.includes("--bimm") };
const pairs = {}, single = {}; let tot = 0;
for (const e of ex) {
  const r = C.compile(e.src, opt), a = N.assemble(r.asm), c = new N.Core(a.words, a.data); let prev = null, n = 0;
  while (!c.halted && n < 3e6) {
    const o = c.pc - N.BASE, w = (c.mem[o] | c.mem[o + 1] << 8 | c.mem[o + 2] << 16 | c.mem[o + 3] << 24) >>> 0, d = N.decode(w), k = d.mn === "or" && d.rs1 === 0 ? "mov" : d.mn === "addi" && d.rs1 === 0 ? "li" : d.mn;
    c.step(); n++; tot++; single[k] = (single[k] || 0) + 1; if (prev) { const p = prev + " -> " + k; pairs[p] = (pairs[p] || 0) + 1; } prev = k;
  }
}
const top = (o, m) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, m).map(([k, v]) => k.padEnd(20) + (100 * v / tot).toFixed(1).padStart(5) + "%").join("\n");
console.log("executed instructions:", tot, opt.bimm ? "(with Zbi)" : "(without Zbi)"); console.log("\nmost executed:\n" + top(single, 10)); console.log("\nmost frequent pairs:\n" + top(pairs, 12));
