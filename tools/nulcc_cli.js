#!/usr/bin/env node
// Compile a C file with NULCC. Usage: node tools/nulcc_cli.js in.c out.s [--pkg] [--O1] [--zmm]  (prelude files are pasted by the caller)
const fs = require("fs"), path = require("path");
const C = require(path.join(__dirname, "../site/public/assets/nulcc.js"));
const [, , src, out, ...flags] = process.argv;
if (!src || !out) { console.error("usage: nulcc_cli.js in.c out.s [--pkg] [--O1] [--zmm]"); process.exit(2); }
const o1 = flags.includes("--O1"), opt = { pkg: flags.includes("--pkg"), hwloops: o1, strength: o1, indexed: o1, bimm: o1, invert: o1, zmm: flags.includes("--zmm") };
const r = C.compile(fs.readFileSync(src, "utf8"), opt);
if (!r.ok) { console.error(`${src}:${r.error.line}:${r.error.col}: ${r.error.message}`); process.exit(1); }
fs.writeFileSync(out, r.asm + "\n");
