#!/usr/bin/env python3
"""NULCC function pointers: variables, tables, struct members, typedefs, callbacks, calls with four arguments, registers spilled around the call,
two-file programs (object mode). Output must equal the host gcc build at three optimization settings; misuse must be rejected."""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulisa as N, nulelf, nucc
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)
PROGS = {
"basic": """
int add(int a, int b) { return a + b; }
int mul(int a, int b) { return a * b; }
int (*gp)(int, int) = mul;
int main(void) {
    int (*fp)(int, int) = add; int (*fq)(int, int);
    print(fp(3, 4)); print((*fp)(5, 6)); print(gp(3, 4));
    fq = &mul; print(fq(7, 8)); fp = fq; print(fp(2, 9)); print(fp == mul); print(fp != add);
    fp = 0; print(fp == 0); if (!fp) print(77);
    return add(1, 2);
}""",
"tables": """
typedef int (*binop)(int, int);
int add(int a, int b) { return a + b; }
int sub(int a, int b) { return a - b; }
int mul(int a, int b) { return a * b; }
binop ops[3] = { add, sub, mul };
const binop ro[2] = { mul, add };
int apply(binop f, int x, int y) { return f(x, y); }
int main(void) {
    int i, t = 0;
    for (i = 0; i < 3; i++) { t = t * 10 + ops[i](9, 4); print(apply(ops[i], i + 3, 2)); }
    print(t); print(ro[0](6, 7) + ro[1](6, 7));
    return 0;
}""",
"members": """
typedef int (*cb)(int);
struct handler { cb f; int bias; };
int dbl(int x) { return 2 * x; }
int neg(int x) { return -x; }
struct handler hs[2] = { { dbl, 1 }, { neg, 2 } };
int run(struct handler *h, int v) { return h->f(v) + h->bias; }
int main(void) {
    struct handler loc; int i;
    loc.f = neg; loc.bias = 100;
    for (i = 0; i < 2; i++) print(run(&hs[i], 10 + i));
    print(run(&loc, 5)); print(hs[0].f(hs[1].f(3)));
    return 0;
}""",
"fourargs": """
int f4(int a, int b, int c, int d) { return a * 1000 + b * 100 + c * 10 + d; }
void bump(int *p) { *p += 1; }
int g;
int main(void) {
    int (*p)(int, int, int, int) = f4; void (*q)(int *) = bump;
    int a = 1, b = 2, c = 3, d = 4, e = 5, f = 6, h = 7, i = 8;
    int r = p(a + b, c + d, e + f, h + i);
    q(&g); q(&g); print(r); print(g); print(a + b + c + d + e + f + h + i);
    return 0;
}""",
"recursion": """
int fact(int n);
int (*self)(int) = fact;
int fact(int n) { if (n <= 1) return 1; return n * self(n - 1); }
int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }
int main(void) {
    int (*f)(int) = fib;
    print(fact(6)); print(f(12)); print((*self)(5));
    return 0;
}""",
}
def run_nul(files, flags):
    prog = nucc.build(files, flags, stdlib=False)
    w, d, _ = nulelf.load_elf(nulelf.to_elf(prog, entry_sym="_start")); c = N.Core(w, d); c.run(3_000_000)
    k = (c.r[28] - 0x80038000) // 4
    out = [int.from_bytes(c.mem[0x38000 + 4 * i:][:4], "little") for i in range(k)]
    return [v - (1 << 32) if v >> 31 else v for v in out], c.r[1]
def run_gcc(srcs):
    with tempfile.TemporaryDirectory() as td:
        fs = []
        for i, src in enumerate(srcs):
            open(f"{td}/m{i}.c", "w").write("void print(int);\n" + src.replace("int main(void)", "int nul_main(void)")); fs.append(f"{td}/m{i}.c")
        open(f"{td}/h.c", "w").write('#include <stdio.h>\nint nul_main(void);\nint main(void){ int r = nul_main(); printf("RET %d\\n", r); return 0; }\nvoid print(int x){printf("%d\\n",x);}\n')
        r = subprocess.run(["gcc", "-O1", "-fwrapv", "-w", "-o", f"{td}/t", f"{td}/h.c"] + fs, capture_output=True, text=True)
        if r.returncode: return None, r.stderr
        lines = subprocess.run([f"{td}/t"], capture_output=True, text=True).stdout.split("\n")
        return [int(x) for x in lines if x and not x.startswith("RET")], int([x for x in lines if x.startswith("RET")][0].split()[1])
for name, src in PROGS.items():
    exp, er = run_gcc([src]); ok(exp is not None, f"{name}: gcc failed {er}")
    if exp is None: continue
    for flags in ([], ["--O1"], ["--O1", "--zmm"]):
        with tempfile.TemporaryDirectory() as td:
            open(f"{td}/m.c", "w").write(src)
            try: out, ret = run_nul([f"{td}/m.c"], flags)
            except Exception as e: ok(False, f"{name} {flags}: {e}"); continue
        ok(out == exp, f"{name} {flags}: NUL {out} vs gcc {exp}"); ok(ret == er, f"{name} {flags}: return {ret} vs {er}")
    print(f"{name}: {exp}")
# two files: a library sorts with a comparison callback and a visitor; the table lives in the other file
LIB = "typedef int (*cmp)(int, int);\nvoid sort(int *a, int n, cmp c) { int i, j, t; for (i = 1; i < n; i++) for (j = i; j > 0 && c(a[j - 1], a[j]) > 0; j--) { t = a[j]; a[j] = a[j - 1]; a[j - 1] = t; } }\nint visit(int *a, int n, int (*f)(int, int), int acc) { int i; for (i = 0; i < n; i++) acc = f(acc, a[i]); return acc; }\n"
APP = "typedef int (*cmp)(int, int);\nvoid sort(int *a, int n, cmp c);\nint visit(int *a, int n, int (*f)(int, int), int acc);\nint asc(int x, int y) { return x - y; }\nint desc(int x, int y) { return y - x; }\nint addf(int acc, int x) { return acc + x; }\nint data[6] = { 5, 2, 9, 1, 7, 3 };\nint main(void) { int i; sort(data, 6, asc); for (i = 0; i < 6; i++) print(data[i]); sort(data, 6, desc); print(data[0]); print(visit(data, 6, addf, 100)); return 0; }\n"
exp, er = run_gcc([APP, LIB]); ok(exp is not None, "two-file gcc build failed")
if exp:
    for flags in ([], ["--O1"]):
        with tempfile.TemporaryDirectory() as td:
            open(f"{td}/a.c", "w").write(APP); open(f"{td}/l.c", "w").write(LIB)
            out, ret = run_nul([f"{td}/a.c", f"{td}/l.c"], flags); ok(out == exp, f"two files {flags}: NUL {out} vs gcc {exp}")
    print("two files:", exp)
BAD = {"call a non-function": "int main(void){ int x = 3; return x(2); }", "wrong argument count": "int f(int a){ return a; }\nint main(void){ int (*p)(int) = f; return p(1, 2); }",
       "call through a struct": "struct s { int v; };\nint main(void){ struct s a; return a.v(1); }", "five arguments": "int f(int a, int b, int c, int d, int e){ return a; }\nint main(void){ return f(1,2,3,4,5); }"}
for label, src in BAD.items():
    with tempfile.TemporaryDirectory() as td:
        open(f"{td}/b.c", "w").write(src); r = subprocess.run(["node", ROOT + "/tools/nulcc_cli.js", f"{td}/b.c", f"{td}/b.s"], capture_output=True, text=True)
        ok(r.returncode != 0 and r.stderr.strip() != "", f"'{label}' must be rejected with a message (rc {r.returncode})")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
