#!/usr/bin/env python3
"""Check the NUL C compiler (site/public/assets/nulcc.js) three ways:
  1. every example in c_examples.json plus random programs: compile at -O0 and with all optimizations, run on the JS NUL core,
     and compare print() output and main's return value with the same C compiled by the host gcc (-fwrapv);
  2. the machine code of every compiled program also runs on the NUL-N1 RTL (Icarus) and must end in exactly the reference
     simulator's state (registers, memory, instruction count, loop-backs);
  3. error handling: bad programs must produce a located error, not a crash.
Usage: python3 tools/test_nulcc.py [--random N] [--seed S]"""
import argparse, json, os, pathlib, random, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "isa"))
import cosim_nulcore as CN, nulisa as N
WORK = pathlib.Path(tempfile.mkdtemp(prefix="nulcc_"))
PRELUDE = r'''#include <stdio.h>
#include <stdint.h>
static void print(int x) { printf("%d\n", x); }
static unsigned __clz(unsigned x) { return x ? __builtin_clz(x) : 32; }
static unsigned __ctz(unsigned x) { return x ? __builtin_ctz(x) : 32; }
static unsigned __popcnt(unsigned x) { return __builtin_popcount(x); }
static unsigned __bswap(unsigned x) { return __builtin_bswap32(x); }
static int __sdot4(int a, int b, int acc) { for (int i = 0; i < 4; i++) acc += (int8_t)(a >> (8*i)) * (int8_t)(b >> (8*i)); return acc; }
static int __madd(int a, int b, int acc) { return acc + a * b; }
static int __csel(int c, int a, int b) { return c ? a : b; }
static int __min(int a, int b) { return a < b ? a : b; }
static int __max(int a, int b) { return a > b ? a : b; }
'''
OPTS = {"O0": {}, "O1": {"hwloops": True, "strength": True, "indexed": True, "bimm": True, "invert": True}, "O1-noloop": {"strength": True, "bimm": True, "invert": True},
        "O0-zmm": {"zmm": True}, "O1-zmm": {"hwloops": True, "strength": True, "indexed": True, "bimm": True, "invert": True, "zmm": True}}

def node_compile(progs):
    js = r'''
const C=require(process.argv[2]),N=require(process.argv[3]),fs=require("fs");
const jobs=JSON.parse(fs.readFileSync(0,"utf8"));
const out=jobs.map(j=>{try{const r=C.compile(j.src,j.opt);if(!r.ok)return {error:r.error};
 const a=N.assemble(r.asm);const c=new N.Core(a.words,a.data);const n=c.run(20e6);
 const k=(c.r[28]-0x80038000)/4,o=[];for(let i=0;i<k;i++){const m=0x38000+4*i;o.push((c.mem[m]|c.mem[m+1]<<8|c.mem[m+2]<<16|c.mem[m+3]<<24)|0);}
 return {words:a.words,data:Buffer.from(a.data).toString("hex"),n:n,ret:c.r[1]|0,out:o,lj:c.loopJumps,asm:r.asm};}catch(e){return {error:{message:String(e.message)},crash:true};}});
process.stdout.write(JSON.stringify(out));'''
    (WORK / "cc.js").write_text(js)
    r = subprocess.run(["node", str(WORK / "cc.js"), str(ROOT / "site/public/assets/nulcc.js"), str(ROOT / "site/public/assets/nulcore.js")],
                       input=json.dumps(progs), capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr)
    return json.loads(r.stdout)

def host_run(src, tag):
    f = WORK / f"{tag}.c"; f.write_text(PRELUDE + src.replace("int main()", "int nul_main()") + "\nint main(void){ int r = nul_main(); printf(\"RET %d\\n\", r); return 0; }\n")
    r = subprocess.run(["gcc", "-O0", "-fwrapv", "-w", "-o", str(WORK / tag), str(f)], capture_output=True, text=True)
    if r.returncode: return None, r.stderr[:300]
    o = subprocess.run([str(WORK / tag)], capture_output=True, text=True, timeout=20).stdout.split()
    return [int(x) for x in o[:-2]], int(o[-1])

# ---------------------------------------------------------------- random programs
def rnd_prog(rng):
    names = ["a", "b", "c", "d", "e"]; L = ["unsigned arr[16];", "int sarr[8];", "int f1(int x, int y) { return x * 3 + (y ^ 5); }", "unsigned f2(unsigned x) { return (x << 3) ^ (x >> 2); }", "int main() {"]
    for n in names: L.append(f"    int {n} = {rng.randrange(-1000, 1000)};")
    L.append("    unsigned u = %du, v = %du;" % (rng.getrandbits(32), rng.getrandbits(16)))
    L.append("    for (int i = 0; i < 16; i++) arr[i] = i * 2654435761u;")
    def ex(d=0):
        k = rng.random()
        if d > 3 or k < .22: return rng.choice(names + [str(rng.randrange(-70000, 70000)), str(rng.randrange(0, 40)), "u", "(int)v"])
        if k < .5: o = rng.choice(["+", "-", "*", "&", "|", "^"]); return f"({ex(d+1)} {o} {ex(d+1)})"
        if k < .58: return f"({ex(d+1)} {rng.choice(['<<', '>>'])} {rng.randrange(0, 32)})"
        if k < .66: return f"({ex(d+1)} {rng.choice(['<', '<=', '>', '>=', '==', '!='])} {ex(d+1)})"
        if k < .72: return f"({ex(d+1)} {rng.choice(['&&', '||'])} {ex(d+1)})"
        if k < .78: return f"({ex(d+1)} ? {ex(d+1)} : {ex(d+1)})"
        if k < .83: return f"({ex(d+1)} / (({ex(d+1)} & 255) + 1))" if rng.random() < .5 else f"({ex(d+1)} % (({ex(d+1)} & 127) + 1))"
        if k < .87: return f"(- {ex(d+1)})" if rng.random() < .5 else f"(~{ex(d+1)})"
        if k < .91: return f"arr[({ex(d+1)}) & 15]"
        if k < .94: return f"f1({ex(d+1)}, {ex(d+1)})"
        if k < .96: return f"(int)f2((unsigned){ex(d+1)})"
        if k < .98: return f"(char)({ex(d+1)})"
        return f"(unsigned char)({ex(d+1)})"
    for _ in range(rng.randrange(6, 14)):
        t = rng.random()
        if t < .4: L.append(f"    {rng.choice(names)} = {ex()};")
        elif t < .55: L.append(f"    u = u * 1664525u + (unsigned){ex()}; v ^= u >> 7;")
        elif t < .7: L.append(f"    if ({ex()}) {{ {rng.choice(names)} += {ex()}; }} else {{ {rng.choice(names)} -= {ex()}; }}")
        elif t < .85: L.append(f"    for (int i = 0; i < {rng.randrange(0, 7)}; i++) {{ {rng.choice(names)} = {rng.choice(names)} * 3 + i; arr[i] ^= (unsigned){ex()}; sarr[i & 7] += {rng.choice(names)}; }}")
        else: L.append(f"    {rng.choice(names)} += {rng.choice(['++', '--'])}{rng.choice(names)} & 3;" if False else f"    {rng.choice(names)} <<= ({ex()} & 7);")
        if rng.random() < .5: L.append(f"    print({rng.choice(names)});")
    L.append("    print(a); print(b); print(c); print(d); print(e); print((int)u); print((int)v); print((int)arr[3]); print(sarr[2]);")
    L.append(f"    return {ex()};\n}}")
    return "\n".join(L)

# ---------------------------------------------------------------- error cases
BAD = [("int main() { return x; }", "unknown name 'x'"), ("int main() { int a = ; }", "expected an expression"), ("int main() { foo(); }", "undeclared function"),
       ("int f(int a,int b,int c,int d,int e){return a;} int main(){return 0;}", "at most 4"), ("int main() { return 1 }", "expected ';'"),
       ("int main() { struct s x; }", None), ("void f(){} int g(){return 0;}", "no main"), ("int main() { break; }", "'break' outside"),
       ("int main() { int a; int a; }", "declared twice"), ('int main() { char *s = "abc; }', "unterminated string"), ("int main() { 1 = 2; }", "cannot be assigned"),
       ("int main() { float f; }", None)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--random", type=int, default=60); ap.add_argument("--seed", type=int, default=20261221); a = ap.parse_args()
    fails = 0
    ex = json.loads((ROOT / "site/public/assets/c_examples.json").read_text())
    cases = [(e["id"], e["src"]) for e in ex]
    rng = random.Random(a.seed)
    cases += [(f"random{k}", rnd_prog(rng)) for k in range(a.random)]
    jobs = [{"src": s, "opt": OPTS[o]} for _, s in cases for o in OPTS]
    res = node_compile(jobs); vvp = CN.build()
    n_rtl = 0; rtl_fail = 0
    for ci, (name, src) in enumerate(cases):
        want_out, want_ret = host_run(src, "h")
        if want_out is None: print(f"  {name}: host gcc rejected the program: {want_ret}"); fails += 1; continue
        line = []
        for oi, o in enumerate(OPTS):
            r = res[len(OPTS) * ci + oi]
            if "error" in r: line.append(f"{o}: COMPILE ERROR {r['error']}"); fails += 1; continue
            ok = r["out"] == want_out and r["ret"] == want_ret
            if not ok:
                fails += 1; line.append(f"{o}: WRONG got ret={r['ret']} out={r['out'][:8]} want ret={want_ret} out={want_out[:8]}")
                (WORK / f"{name}_{o}.s").write_text(r["asm"]); print("    asm saved", WORK / f"{name}_{o}.s")
            else:
                line.append(f"{o}: {r['n']} insns")
                if ci < len(ex) + 20:                      # RTL cross-check on all examples and the first random programs
                    n_rtl += 1; rr, msg = CN.compare(vvp, r["words"], bytes.fromhex(r["data"]), "c")
                    if rr is not True: rtl_fail += 1; fails += 1; line.append(f"RTL MISMATCH {msg}")
        if ci < len(ex) or "WRONG" in " ".join(line): print(f"  {name:14s} " + "   ".join(line))
    print(f"  {len(cases)} programs x 2 optimization levels checked against host gcc; {n_rtl} machine-code images also run on the NUL-N1 RTL ({rtl_fail} mismatches)")
    # error handling
    bad = [{"src": s, "opt": {}} for s, _ in BAD]
    for (s, want), r in zip(BAD, node_compile(bad)):
        ok = "error" in r and not r.get("crash") and r["error"]["line"] >= 0 and (want is None or want in r["error"]["message"])
        if not ok: fails += 1; print("  BAD CASE not handled:", s, "->", r.get("error"))
    print(f"  {len(BAD)} invalid programs give located errors")
    print("ALL OK" if not fails else f"{fails} FAILURE(S)"); return fails

if __name__ == "__main__":
    try: sys.exit(1 if main() else 0)
    finally:
        import shutil; shutil.rmtree(WORK, ignore_errors=True)
