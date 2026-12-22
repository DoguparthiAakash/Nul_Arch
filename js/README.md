# NUL CPU in JavaScript + NUL-OS

A browser-ready port of the NUL-ISA v0.1 reference simulator
(`isa/nulisa.py`) plus the **NUL-Q quantum coprocessor extension**
(opcode `0x3E`, see `docs/NUL_Q_SPEC.md`).

## Files

| File | Purpose |
| --- | --- |
| `nulcpu.js` | Assembler, encoder/decoder, reference core, NUL-Q statevector unit (UMD: Node + browser) |
| `kernel.asm` | NUL-OS kernel, written in NUL assembly, runs on the core |
| `nul-os.js` | NUL-OS shell host: builds the data image, boots the kernel per command |
| `index.html` | Browser terminal demo (serve this directory, open, type `help`) |
| `../test_nulcpu_js.js` | Node test suite (30 checks incl. quantum properties) |

## Quick start (Node)

```sh
node test_nulcpu_js.js
node -e '
const fs = require("fs");
const { NulOS } = require("./js/nul-os.js");
const os = new NulOS(fs.readFileSync("js/kernel.asm", "utf8"));
console.log(os.run("help"));
console.log(os.run("qbell"));
'
```

## Quick start (browser)

Serve the `js/` directory statically (`python3 -m http.server`) and open
`index.html`. The page assembles `kernel.asm` in the browser, boots it on the
NUL core and gives you a terminal: `help`, `ver`, `calc 123 456`, `qbell`,
`qroll`, `echo <text>`.

## Embedding the CPU in a website

```html
<script src="nulcpu.js"></script>
<script src="nul-os.js"></script>
<script>
  fetch("kernel.asm").then(r => r.text()).then(asm => {
    const os = new NulOS(asm);
    console.log(os.run("calc 6 7"));   // executed on the NUL core
  });
</script>
```

## Bit-exactness

The JS assembler was checked word-for-word against `isa/nulisa.py` on a
17-instruction program covering R/R4/I/shift/branch/jump/loop encodings:
bit-exact match.

## Evidence rules

This is a functional simulator. It makes no silicon, power, heat or
performance claims. NUL-Q executes quantum circuits by classical statevector
simulation; see docs/NUL_Q_SPEC.md section 5.
