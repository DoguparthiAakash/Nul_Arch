#!/usr/bin/env python3
"""Separate compilation: C files compiled to objects by NULCC, linked with crt0 and libnul, run on the simulator, and compared with the same
files built by the host gcc (names of libnul functions are renamed with -D so they cannot clash with the host libc)."""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulisa as N, nulelf, nucc
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

MAIN = r"""
extern int counter;
extern int table[6];
int bump(int by);
int dot(int *a, int *b, int n);
char msg[] = "hello, nul";
char copy[16];
int scratch[200];                    /* uninitialized: goes to .bss, takes no space in the file */
const int primes[4] = {2, 3, 5, 7};   /* const with initializer: .rodata */
int main(void) {
    int i, v[4], w[4];
    print(strlen(msg));
    strcpy(copy, msg);
    print(strcmp(copy, msg));
    print(strcmp("abc", "abd"));
    print(strncmp("abcdef", "abcxyz", 3));
    memset(copy, 'z', 3);
    print(copy[0] + copy[3]);
    print(atoi("  -1234") + atoi("56"));
    print(abs(-9) + abs(9));
    print(memcmp("ab", "ac", 2));
    for (i = 0; i < 4; i++) { v[i] = i + 1; w[i] = 10 * (i + 1); }
    print(dot(v, w, 4));
    bump(5); bump(7);
    print(counter);
    print(table[2] + table[5]);
    for (i = 0; i < 200; i++) scratch[i] = i;
    print(scratch[199] + primes[3] + scratch[0]);
    return counter;
}
"""
UTIL = r"""
int counter = 100;
int table[6] = {10, 20, 30, 40, 50, 60};
static int hidden = 3;                       /* static: not visible to other files */
int bump(int by) { counter = counter + by + hidden - 3; return counter; }
int dot(int *a, int *b, int n) { int s = 0, i; for (i = 0; i < n; i++) s += a[i] * b[i]; return s; }
"""
NAMES = "strlen strcmp strncmp strcpy memcpy memset memcmp abs atoi".split()

def run_nul(files, flags):
    prog = nucc.build(files, flags)
    w, d, _ = nulelf.load_elf(nulelf.to_elf(prog, entry_sym="_start")); c = N.Core(w, d); c.run(2_000_000)
    k = (c.r[28] - 0x80038000) // 4
    out = [int.from_bytes(c.mem[0x38000 + 4 * i:][:4], "little") for i in range(k)]
    return [v - (1 << 32) if v >> 31 else v for v in out], c.r[1]

def run_gcc(td, mainsrc, utilsrc):
    open(f"{td}/shim.h", "w").write("#include <stdio.h>\n" + "".join(f"#define {n} nl_{n}\n" for n in NAMES) + "static void print(int x){printf(\"%d\\n\",x);}\n")
    lib = open(ROOT + "/lib/libnul.c").read()
    for n, s in (("main.c", mainsrc), ("util.c", utilsrc), ("libnul.c", lib)): open(f"{td}/{n}", "w").write(s)
    # prototypes for the library, as a C library header would provide them
    open(f"{td}/proto.h", "w").write("int strlen(char*);int strcmp(char*,char*);int strncmp(char*,char*,int);char*strcpy(char*,char*);char*memcpy(char*,char*,int);char*memset(char*,int,int);int memcmp(char*,char*,int);int abs(int);int atoi(char*);\n")
    cmd = ["gcc", "-O1", "-fwrapv", "-fno-builtin", "-w", "-include", f"{td}/shim.h", "-include", f"{td}/proto.h", "-o", f"{td}/t", f"{td}/main.c", f"{td}/util.c", f"{td}/libnul.c"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: return None, r.stderr
    r = subprocess.run([f"{td}/t"], capture_output=True, text=True); return [int(x) for x in r.stdout.split()], r.returncode

with tempfile.TemporaryDirectory() as td:
    open(f"{td}/main.c", "w").write(MAIN); open(f"{td}/util.c", "w").write(UTIL)
    # NULCC needs prototypes for library calls: provide them through a prelude included in main.c
    proto = "int strlen(char*);int strcmp(char*,char*);int strncmp(char*,char*,int);char*strcpy(char*,char*);char*memcpy(char*,char*,int);char*memset(char*,int,int);int memcmp(char*,char*,int);int abs(int);int atoi(char*);\n"
    open(f"{td}/main.c", "w").write(proto + MAIN)
    exp, rc = run_gcc(td, proto + MAIN, UTIL)
    ok(exp is not None, f"gcc build failed: {rc}")
    if exp is not None:
        ok(len(exp) == 12, f"host output {exp}")
        for flags in ([], ["--O1"], ["--O1", "--zmm"]):
            out, ret = run_nul([f"{td}/main.c", f"{td}/util.c"], flags)
            ok(out == exp, f"flags {flags}: NUL output {out} differs from host {exp}")
            ok(ret == 112, f"flags {flags}: main returned {ret}, expected 112")
        print("host output:", exp)
    # sections: .rodata and .bss exist in the object, and .bss takes no room in the file
    o = f"{td}/main.o"; nucc.main(["-c", f"{td}/main.c", "-o", o])
    r = subprocess.run(["readelf", "-S", o], capture_output=True, text=True).stdout
    ok(".rodata" in r and ".bss" in r and "NOBITS" in r, "object lacks .rodata/.bss: " + r[:300])
    prog = nucc.build([f"{td}/main.c", f"{td}/util.c"], [])
    ok(prog.bss >= 800 and len(prog.data) < 400, f"bss {prog.bss}, initialized data {len(prog.data)}")
    # errors: undefined function, duplicate definition
    open(f"{td}/bad.c", "w").write("int missing(int);\nint main(void){ return missing(1); }\n")
    ok(nucc.main([f"{td}/bad.c", "-o", f"{td}/bad.elf"]) == 1, "undefined function must fail to link")
    open(f"{td}/dup.c", "w").write("int bump(int b){ return b; }\n")
    ok(nucc.main([f"{td}/main.c", f"{td}/util.c", f"{td}/dup.c", "-o", f"{td}/dup.elf"]) == 1, "duplicate definition must fail to link")
    ok(nucc.main(["-c", f"{td}/util.c", "-o", f"{td}/util.o"]) == 0 and os.path.getsize(f"{td}/util.o") > 100, "-c failed")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
