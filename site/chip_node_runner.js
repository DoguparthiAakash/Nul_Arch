// Node helper for tools/test_chipcore.py: assemble sources / run the gate-level model and print per-cycle traces as JSON.
const fs = require("fs"), path = require("path");
const CC = require("./public/assets/chipcore.js");
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "public/assets/chipdata.json"), "utf8"));
const job = JSON.parse(fs.readFileSync(0, "utf8"));
const out = [];
for (const j of job) {
  if (j.src !== undefined) { try { out.push({ words: CC.assemble(j.src).words }); } catch (e) { out.push({ error: String(e.message) }); } continue; }
  const chip = new CC.Chip(data); chip.loadRom(j.words); chip.reset_state();
  const tr = [];
  for (let c = 0; c < j.cycles; c++) {
    chip.rstv = c < 2 ? 1 : 0; chip.dbgsel = c & 7; chip.settle();
    chip.halfStep();                                   // rising edge
    tr.push([chip.pcValue(), chip.gpio, chip.get(chip.dbg), chip.cyc, chip.ram[0], chip.ram[1]]);
    chip.halfStep();                                   // falling edge
  }
  out.push({ trace: tr });
}
process.stdout.write(JSON.stringify(out));
