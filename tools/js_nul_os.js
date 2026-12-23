// Boot a NUL-OS ISO on the browser simulator under Node. Usage: node tools/js_nul_os.js image.iso "line 1" "line 2" ...  -> prints JSON {out, n}
const path = require("path"), fs = require("fs"), A = path.join(__dirname, "../site/public/assets/");
const N = require(A + "nulcore.js"), O = require(A + "nulos.js");
const r = O.session(N, O.parseISO(new Uint8Array(fs.readFileSync(process.argv[2]))), process.argv.slice(3));
console.log(JSON.stringify({ out: r.out, n: r.core.n }));
