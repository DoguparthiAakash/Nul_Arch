#!/usr/bin/env python3
"""NULCC structs: layout, members, pointers, nesting, arrays, initializers, separate compilation. Every program runs on the NUL simulator at
three optimization settings and must print exactly what the host gcc build prints; unsupported uses must be rejected with a clear message."""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulisa as N, nulelf, nucc
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

HDR = "struct point { int x; int y; };\nstruct rec { char c; int n; short s; struct point p; char name[5]; };\nstruct node { int v; struct node *next; };\n"
PROGS = {
"layout": HDR + """
int main(void) {
    struct rec r; struct point pts[3];
    print(sizeof(struct point)); print(sizeof(struct rec)); print(sizeof(pts));
    r.c = 'A'; r.n = 1000; r.s = -5; r.p.x = 7; r.p.y = 8; r.name[0] = 'h'; r.name[4] = 'z';
    print(r.c + r.n + r.s + r.p.x * r.p.y + r.name[0] + r.name[4]);
    print((char*)&r.n - (char*)&r); print((char*)&r.s - (char*)&r); print((char*)&r.p - (char*)&r); print((char*)r.name - (char*)&r);
    return 0;
}""",
"list": HDR + """
struct node pool[6];
int sum(struct node *h) { int s = 0; while (h) { s += h->v; h = h->next; } return s; }
int main(void) {
    int i; struct node *head = 0;
    for (i = 0; i < 6; i++) { pool[i].v = (i + 1) * 3; pool[i].next = head; head = &pool[i]; }
    print(sum(head)); print(head->v); print(head->next->next->v);
    head->next->next->v = 100; print(sum(head));
    return sum(head) & 255;
}""",
"nested": HDR + """
struct line { struct point a; struct point b; int w; };
struct line L[2];
int len2(struct line *l) { int dx = l->b.x - l->a.x, dy = l->b.y - l->a.y; return dx * dx + dy * dy; }
int main(void) {
    int i;
    for (i = 0; i < 2; i++) { L[i].a.x = i; L[i].a.y = 2 * i; L[i].b.x = 3 + i; L[i].b.y = 4 + 3 * i; L[i].w = i + 10; }
    print(len2(&L[0])); print(len2(&L[1])); print(L[1].w + L[0].w);
    L[1].b.y += 5; L[1].a.x++; --L[0].b.x; print(L[1].b.y * 100 + L[1].a.x * 10 + L[0].b.x);
    { struct point *pp = &L[1].b; pp->x = pp->x * 2; print(L[1].b.x); print((int)(&L[1].b.y) - (int)&L[1]); }
    return 0;
}""",
"init": HDR + """
struct point origin = {3, 4};
struct rec recs[2] = { {'a', 10, 20, {1, 2}, "abcd"}, {'b', 30, 40, {5, 6}, "wxyz"} };
const struct point limits[2] = { {100, 200}, {300, 400} };
int main(void) {
    print(origin.x * 10 + origin.y); print(recs[0].n + recs[1].s + recs[1].p.y + recs[0].name[3]);
    print(recs[1].c); print(limits[0].y + limits[1].x);
    recs[0].p.x = 99; print(recs[0].p.x + recs[1].p.x);
    return 0;
}""",
"sizeofexpr": HDR + """
int main(void) {
    struct rec r; struct rec *p = &r; struct point q[4];
    print(sizeof(r)); print(sizeof(*p)); print(sizeof(q[0])); print(sizeof(r.name)); print(sizeof(p->p));
    return 0;
}""",
}
def run_nul(src, flags):
    with tempfile.TemporaryDirectory() as td:
        open(f"{td}/m.c", "w").write(src); prog = nucc.build([f"{td}/m.c"], flags, stdlib=False)
        w, d, _ = nulelf.load_elf(nulelf.to_elf(prog, entry_sym="_start")); c = N.Core(w, d); c.run(3_000_000)
        k = (c.r[28] - 0x80038000) // 4
        out = [int.from_bytes(c.mem[0x38000 + 4 * i:][:4], "little") for i in range(k)]
        return [v - (1 << 32) if v >> 31 else v for v in out], c.r[1]
def run_gcc(src):
    with tempfile.TemporaryDirectory() as td:
        open(f"{td}/m.c", "w").write('#include <stdio.h>\nstatic void print(int x){printf("%d\\n",x);}\n' + src.replace("int main(void)", "int nul_main(void)") + '\nint main(void){ int r = nul_main(); printf("RET %d\\n", r); return 0; }\n')
        r = subprocess.run(["gcc", "-O1", "-fwrapv", "-w", "-o", f"{td}/t", f"{td}/m.c"], capture_output=True, text=True)
        if r.returncode: return None, r.stderr
        r = subprocess.run([f"{td}/t"], capture_output=True, text=True); lines = r.stdout.split("\n")
        return [int(x) for x in lines if x and not x.startswith("RET")], int([x for x in lines if x.startswith("RET")][0].split()[1])
for name, src in PROGS.items():
    exp, er = run_gcc(src); ok(exp is not None, f"{name}: gcc failed {er}")
    if exp is None: continue
    for flags in ([], ["--O1"], ["--O1", "--zmm"]):
        try: out, ret = run_nul(src, flags)
        except Exception as e: ok(False, f"{name} {flags}: {e}"); continue
        ok(out == exp, f"{name} {flags}: NUL {out} vs gcc {exp}")
        ok(ret == er, f"{name} {flags}: return {ret} vs {er}")
    print(f"{name}: {exp}")
# a struct holding a pointer is 8 bytes on NUL (32-bit pointers); the host is 64-bit, so this one is checked here, not against gcc
out, _ = run_nul(HDR + "int main(void){ print(sizeof(struct node)); return 0; }", []); ok(out == [8], f"sizeof(struct node) on NUL {out}")
# separate compilation: struct passed by pointer between two files
A = HDR + "int total(struct node *h);\nstruct node n3 = {30, 0};\nstruct node n2 = {20, &n3};\n"
MAINC = HDR + "int total(struct node *h);\nextern struct node n2;\nint main(void) { return total(&n2); }\n"
UTILC = HDR + "struct node n3 = {30, 0};\nstruct node n2 = {20, 0};\nint total(struct node *h) { int s = 0; n2.next = &n3; while (h) { s += h->v; h = h->next; } return s; }\n"
with tempfile.TemporaryDirectory() as td:
    open(f"{td}/m.c", "w").write(MAINC); open(f"{td}/u.c", "w").write(UTILC)
    prog = nucc.build([f"{td}/m.c", f"{td}/u.c"], [], stdlib=False); w, d, _ = nulelf.load_elf(nulelf.to_elf(prog, entry_sym="_start")); c = N.Core(w, d); c.run(100000)
    ok(c.r[1] == 50, f"two-file struct program returned {c.r[1]}")
# unsupported or wrong uses are rejected, not miscompiled
BAD = {"copy by value": HDR + "int main(void){ struct point a, b; a.x = 1; b = a; return 0; }", "no such member": HDR + "int main(void){ struct point a; a.z = 1; return 0; }",
       "arrow on non-pointer": HDR + "int main(void){ struct point a; a->x = 1; return 0; }", "incomplete": "struct q; int main(void){ struct q a; return 0; }",
       "redefinition": "struct a { int x; };\nstruct a { int y; };\nint main(void){ return 0; }", "dot on pointer": HDR + "int main(void){ struct point a; struct point *p = &a; p.x = 1; return 0; }",
       "duplicate member": "struct d { int x; int x; };\nint main(void){ struct d v; return 0; }"}
for label, src in BAD.items():
    with tempfile.TemporaryDirectory() as td:
        open(f"{td}/b.c", "w").write(src); r = subprocess.run(["node", ROOT + "/tools/nulcc_cli.js", f"{td}/b.c", f"{td}/b.s"], capture_output=True, text=True)
        ok(r.returncode != 0 and r.stderr.strip() != "", f"'{label}' must be rejected with a message (got rc {r.returncode})")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
