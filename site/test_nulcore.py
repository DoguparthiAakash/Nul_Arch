"""Checks the JavaScript simulator (site/public/assets/nulcore.js) against the Python one (isa/nulasm.py, isa/nulisa.py).
For every program in isa/programs (plain and optimized) and every example on the simulator page:
  1. JS runs the Python-assembled words: registers, memory, instruction count, taken branches, loop-backs, energy must match.
  2. For sources without macros, the JS assembler must produce the same words and data as the Python assembler.
Run: python3 site/test_nulcore.py   (needs node)"""
import sys, json, subprocess, pathlib, re, tempfile, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isa"))
import nulasm, nulisa as N

progs = {}
for f in sorted((ROOT / "isa/programs").glob("*.nul")) + sorted((ROOT / "isa/programs_ext").glob("*.nul")):
    if not f.stem.startswith("asm_features"): progs[f.stem] = f.read_text()   # asm_features needs the Python assembler (.if, .rept, local labels, .fill)
      # programs_ext: instructions the QEMU/RISC-V cross-check cannot translate
ex = ROOT / "site/public/assets/examples.json"
if ex.exists():
    for e in json.loads(ex.read_text()): progs["example:" + e["id"]] = e["source"]
cases = []
for name, text in progs.items():
    for opt in (False, True):
        if name.startswith("example:") and opt: continue
        try: pr = nulasm.assemble(text, name, optimize=opt)
        except Exception as e: print("python assembler failed", name, e); sys.exit(1)
        c = N.Core(pr.words, pr.data); c.run()
        cases.append(dict(name=name + (" -O" if opt else ""), src=text if "macro" not in text and not opt else None, words=pr.words,
                          data=pr.data.hex(), r=c.r, n=c.n, taken=c.taken, lj=c.loop_jumps, energy=round(nulasm.energy(c), 6),
                          mem=hashlib.sha256(bytes(c.mem)).hexdigest()))
js = r'''
const N=require(process.argv[2]); const fs=require("fs"); const crypto=require("crypto");
const cases=JSON.parse(fs.readFileSync(process.argv[3])); let bad=0;
for(const c of cases){
  const data=Uint8Array.from(Buffer.from(c.data,"hex")); const core=new N.Core(c.words,data); core.run();
  const mem=crypto.createHash("sha256").update(Buffer.from(core.mem)).digest("hex");
  const e=N.energy(core); const ok=JSON.stringify(core.r)===JSON.stringify(c.r)&&core.n===c.n&&core.taken===c.taken&&core.loopJumps===c.lj&&mem===c.mem&&Math.abs(e-c.energy)<1e-6;
  let asm="skipped";
  if(c.src){ try{ const a=N.assemble(c.src); asm=(JSON.stringify(a.words)===JSON.stringify(c.words)&&Buffer.from(a.data).toString("hex")===c.data)?"same":"DIFFERENT"; }catch(x){ asm="ERROR "+x.message; } }
  if(!ok||asm==="DIFFERENT"||asm.startsWith("ERROR")){bad++;console.log("FAIL",c.name,ok?"":"(run differs)",asm);}
  else console.log("ok  ",c.name.padEnd(26),core.n+" insns","asm:"+asm);
}
console.log(bad?"FAILED":"ALL OK"); process.exit(bad?1:0);
'''
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "cases.json").write_text(json.dumps(cases)); (d / "run.js").write_text(js)
    r = subprocess.run(["node", str(d / "run.js"), str(ROOT / "site/public/assets/nulcore.js"), str(d / "cases.json")], capture_output=True, text=True)
print(r.stdout + r.stderr, end="")
sys.exit(r.returncode)
