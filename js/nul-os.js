/**
 * NUL-OS 0.2.0 - a tiny operating-system shell that runs on the NUL JS CPU.
 *
 * The kernel (kernel.asm, NUL assembly) is assembled with the JS assembler and
 * booted on a fresh Core for every command. The host writes the command string
 * and arguments into the data window; the kernel executes them on the CPU and
 * writes its output to the MMIO console port.
 *
 * Node:  const { NulOS } = require("./nul-os.js");
 *        const os = new NulOS(fs.readFileSync("kernel.asm", "utf8"));
 *        os.run("help");
 * Browser: <script src="nulcpu.js"></script><script src="nul-os.js"></script>
 *          const os = new NulOS(kernelAsmText);
 *
 * This is a functional simulator, not a claim about physical hardware.
 */
"use strict";

(function (root, factory) {
  if (typeof module === "object" && module.exports)
    module.exports = factory(require("./nulcpu.js"));
  else root.NulOS = factory(root.NulCPU);
})(typeof self !== "undefined" ? self : this, function (NC) {
  "use strict";

  const DATA_BASE = NC.DATA_BASE; // 0x80010000
  const OFF_CMD = 0x0000;
  const OFF_ARGS = 0x0100;
  const BANNER =
    "NUL-OS 0.2.0 on NUL JS core (" + NC.version + ")\n" +
    "NUL-Q quantum coprocessor: online (statevector simulator)\n" +
    "Type 'help' for commands.\n";

  // Fixed string table written into the data window (see kernel.asm header).
  // Offsets are spaced far apart; help is the longest string (~470 bytes).
  const STRINGS = {
    0x0200: "Commands:\n" +
      "  help             show this list\n" +
      "  ver              kernel / core version\n" +
      "  calc <a> <b>     add and multiply two 32-bit integers on the CPU\n" +
      "  qbell            Bell pair on the NUL-Q quantum coprocessor\n" +
      "  qroll            quantum random byte (8 measured qubits)\n" +
      "  echo <text>      print text back\n" +
      "  clear            clear the screen (host-side)\n",
    0x0500: "NUL-OS kernel 0.2.0 / NUL core " + NC.version + " / NUL-Q qmax=16\n",
    0x0600: "unknown command (try 'help')\n",
    0x0700: "sum  = ",
    0x0740: "prod = ",
    0x0780: "P(q0=1) = ",
    0x07c0: "/65536\n",
    0x0800: "quantum roll: ",
    0x0840: "\n",
    0x0900: "help",
    0x0910: "ver",
    0x0920: "qbell",
    0x0930: "qroll",
    0x0940: "calc",
    0x0950: "echo ",
  };

  class NulOS {
    constructor(kernelAsmText) {
      this.words = NC.assemble(kernelAsmText).words;
      this.bootCount = 0;
    }
    _buildData(cmd, args) {
      const data = new Uint8Array(0x1000);
      const enc = new TextEncoder();
      const cmdBytes = enc.encode(cmd);
      if (cmdBytes.length > 255) throw new Error("command too long");
      data.set(cmdBytes, OFF_CMD); // rest stays zero (NUL-terminated)
      if (args) {
        const dv = new DataView(data.buffer);
        dv.setInt32(OFF_ARGS, args[0] | 0, true);
        dv.setInt32(OFF_ARGS + 4, args[1] | 0, true);
      }
      for (const [off, text] of Object.entries(STRINGS))
        data.set(enc.encode(text), Number(off));
      return data;
    }
    /** Run one command on a freshly booted CPU. Returns console output. */
    run(input) {
      input = String(input).trim();
      let cmd = input, args = null;
      const m = /^calc\s+(-?\d+)\s+(-?\d+)$/.exec(input);
      if (m) {
        cmd = "calc";
        const a = parseInt(m[1], 10), b = parseInt(m[2], 10);
        args = [
          (a >= 0 ? a : a + 0x100000000) >>> 0,
          (b >= 0 ? b : b + 0x100000000) >>> 0,
        ];
      }
      const core = new NC.Core(this.words, this._buildData(cmd, args));
      core.run();
      this.bootCount++;
      this.lastCore = core;
      let out = core.out.join("");
      if (cmd === "clear") out = "";
      return out;
    }
    banner() {
      return BANNER;
    }
  }

  return { NulOS: NulOS, BANNER: BANNER };
});
