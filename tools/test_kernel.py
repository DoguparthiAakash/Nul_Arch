"""Checks the tiny NUL kernel (isa/programs_ext/kernel_rr.nul): task results, and that the instruction counts the kernel reports for each task
equal the true counts taken from a trace of the reference simulator. Also runs the program on the browser simulator and compares."""
import sys, subprocess, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa")
import nulasm, nulisa as N
KFILE = sys.argv[1] if len(sys.argv) > 1 else "kernel_rr.nul"      # kernel_rr_zmm.nul is the Zmm variant
src = open(ROOT + "/isa/programs_ext/" + KFILE).read(); pr = nulasm.assemble(src, "k", False)
lab = {k: N.BASE + 4 * v for k, v in pr.labels.items()}
erets = {N.BASE + 4 * i for i, w in enumerate(pr.words) if w >> 26 == 0x39}
c = N.Core(pr.words, pr.data); true = [0, 0, 0]; cur = 0; start = None; slice_start = None
# true per-task instruction counts: instructions retired in user mode, by task (task id read from the kernel's own variable)
def word(a): o = a - N.BASE; return int.from_bytes(c.mem[o:o + 4], "little")
curid_addr = N.DATA_BASE + 4   # second word in .data
while not c.halted and c.n < 2_000_000:
    user = not (c.csr["status"] & N.ST_K)
    tid = word(curid_addr)
    k = user; pre = c.n; c.step()
    if k and c.n > pre: true[tid] += 1
cons = [word(0x80038000 + 4 * i) for i in range(16)]
rep = cons[-7:] if cons[-1] == 0 else cons[-7:]
# the report is the last 7 words written before the console pointer
end = word(N.DATA_BASE + 12); n = (end - 0x80038000) // 4; cons = [word(0x80038000 + 4 * i) for i in range(n)]; rep = cons[-7:]
exp0 = sum(range(1, 1501)); exp1 = sum(i * i for i in range(1, 401)); x = 1
for _ in range(12): x = x * 2 + 3
bad = 0
def ok(cond, msg):
    global bad
    if not cond: bad += 1; print("FAIL", msg)
ok(rep[3:6] == [exp0, exp1, x], f"task results {rep[3:6]} vs {[exp0, exp1, x]}")
ok(cons[:4] == [sum(i * i for i in range(1, m + 1)) for m in (100, 200, 300, 400)], f"task 1 prints {cons[:4]}")
ok(rep[0:3] == true, f"kernel-reported instructions {rep[0:3]} vs traced {true}")
ok(rep[6] > 10, "context switches")
print(f"kernel ok={not bad}: results {rep[3:6]}, task instructions {rep[0:3]}, context switches {rep[6]}, timer interrupts+syscalls {c.traps}, total instructions {c.n}")
# browser simulator
js = f"""const N=require("{ROOT}/site/public/assets/nulcore.js"),fs=require("fs");
const a=N.assemble(fs.readFileSync("{ROOT}/isa/programs_ext/{KFILE}","utf8"));const c=new N.Core(a.words,a.data);c.run(2e6);
const w=x=>{{const o=x-N.BASE;return (c.mem[o]|c.mem[o+1]<<8|c.mem[o+2]<<16|c.mem[o+3]<<24)>>>0}};
const e=w(0x80010000+12),n=(e-0x80038000)/4,o=[];for(let i=0;i<n;i++)o.push(w(0x80038000+4*i));console.log(JSON.stringify({{n:c.n,traps:c.traps,out:o}}));"""
r = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
ok(r["n"] == c.n and r["traps"] == c.traps and r["out"] == cons, f"browser simulator differs: {r['n']} vs {c.n}")
print("ALL OK" if not bad else f"{bad} FAILURE(S)"); sys.exit(1 if bad else 0)
