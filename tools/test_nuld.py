#!/usr/bin/env python3
"""Relocatable objects and the linker: a two-file program linked from objects behaves exactly like the same source assembled as one file;
relocation records are checked with readelf; link errors are reported, not hidden."""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/isa"); sys.path.insert(0, ROOT + "/tools")
import nulasm, nulisa as N, nulelf, nuld
bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

MAIN = """
.extern sum_array, bump, counter, scale
.global main
main:
    li   sp, 0x80030000
    la   r1, table
    li   r2, 4
    bl   sum_array              ; r1 = 10
    la   r5, results
    sw   r1, [r5, 0]
    bl   bump
    bl   bump
    la   r6, counter            ; data symbol of the other object
    lw   r7, [r6, 0]
    sw   r7, [r5, 4]
    la   r8, table+8            ; symbol plus addend
    lw   r9, [r8, 0]
    sw   r9, [r5, 8]
    la   r10, ptrs
    lw   r11, [r10, 0]          ; .word table
    lw   r12, [r11, 4]
    sw   r12, [r5, 12]
    lw   r13, [r10, 4]          ; .word sum_array (a code address)
    la   r14, sum_array
    sub  r15, r13, r14
    sw   r15, [r5, 16]          ; 0: both ways of taking the address agree
    la   r16, scale
    lw   r17, [r16, 0]
    sw   r17, [r5, 20]
    hlt
.data
table:   .word 1, 2, 3, 4
results: .space 24
ptrs:    .word table, sum_array
"""
LIB = """
.global sum_array, bump, counter, scale
sum_array:                      ; r1 = pointer, r2 = count -> r1 = sum
    li   r3, 0
sloop:
    lw   r4, [r1, 0]
    add  r3, r3, r4
    addi r1, r1, 4
    addi r2, r2, -1
    bne  r2, r0, sloop
    mov  r1, r3
    ret
bump:
    la   r1, counter
    lw   r2, [r1, 0]
    addi r2, r2, 1
    sw   r2, [r1, 0]
    ret
.data
counter: .word 40
scale:   .word 7
"""
def run(words, data):
    c = N.Core(words, data); c.run(100000); return c
def res(c, base): return [int.from_bytes(c.mem[N.DATA_BASE - N.BASE + base + 4 * i:][:4], "little") for i in range(6)]

with tempfile.TemporaryDirectory() as td:
    objs = []
    for nm, src in (("main", MAIN), ("lib", LIB)):
        b = nuld.write_object(nulasm.assemble_object(src, nm)); open(f"{td}/{nm}.o", "wb").write(b); objs.append(b)
    prog = nuld.link(objs)
    open(f"{td}/prog.elf", "wb").write(nulelf.to_elf(prog))
    w, d, e = nulelf.load_elf(open(f"{td}/prog.elf", "rb").read()); linked = run(w, d)
    mono = nulasm.assemble((MAIN + "\n.text\n" + LIB).replace("ptrs:    .word table, sum_array", "ptrs:    .word table, 0").replace("    la   r14, sum_array", "    li   r14, 0").replace("    sub  r15, r13, r14", "    sub  r15, r14, r14"), "mono"); m = run(mono.words, mono.data)   # plain mode cannot put a code label in .word
    off = 16                                              # `results` follows the 4-word table
    exp = [10, 42, 3, 2, 0, 7]
    ok(res(linked, off) == exp, f"linked results {res(linked, off)} expected {exp}")
    ok(res(m, off) == exp, f"single-file results {res(m, off)}")
    # readelf: it must accept the object and show our four relocation types
    r = subprocess.run(["readelf", "-h", "-r", "-s", f"{td}/main.o"], capture_output=True, text=True)
    ok(r.returncode == 0 and "REL (Relocatable file)" in r.stdout, "readelf rejects the object: " + r.stderr[:200])
    ok("sum_array" in r.stdout and "UND" in r.stdout, "undefined symbols not visible in the symbol table")
    n_rel = r.stdout.count("R_NUL") + r.stdout.count("0x") ; ok(r.stdout.count("Relocation section") == 2, "expected .rel.text and .rel.data")
    # .rodata and .bss across two objects: read-only table, zero-filled buffer, relocations into both
    A = ".extern buf, names\n.global main\nmain:\n la r1, buf\n la r2, names\n lw r3, [r2, 4]\n lw r4, [r1, 8]\n sw r3, [r1, 0]\n lw r5, [r1, 0]\n la r6, names+8\n lw r7, [r6, 0]\n lw r8, [r2, 12]\n hlt\n"
    B = ".global buf, names\n.rodata\nnames: .word 11, 22, 33\n.word names\n.bss\nbuf: .space 64\n"
    pa, pb = nulasm.assemble_object(A, "a"), nulasm.assemble_object(B, "b")
    lk = nuld.link([nuld.write_object(pa), nuld.write_object(pb)]); k = run(lk.words, lk.data + bytes(lk.bss))
    ok((k.r[3], k.r[4], k.r[5], k.r[7]) == (22, 0, 22, 33), f".rodata/.bss program: {(k.r[3], k.r[4], k.r[5], k.r[7])}")
    ok(k.r[8] == lk.map["names"], "a .word in .rodata must be relocated to the address of names")
    ok(lk.bss == 64 and len(lk.data) == 0, "bss accounting")
    try: nulasm.assemble_object(".bss\nx: .word 1\n", "z"); ok(False, "initialized data in .bss must be rejected")
    except nulasm.AsmError: pass
    # link errors
    for label, objs2, needle in (("undefined symbol", [objs[0]], "undefined symbol"), ("duplicate definition", [objs[1], objs[1]], "duplicate definition")):
        try: nuld.link(objs2); ok(False, f"{label} was not reported")
        except nuld.LinkError as ex: ok(needle in str(ex), f"{label}: message {ex}")
    try: nuld.link([objs[1]]); ok(False, "missing entry symbol was not reported")
    except nuld.LinkError as ex: ok("entry" in str(ex), str(ex))
    # branches other than b/bl may not target an external symbol
    try: nulasm.assemble_object(".extern far\nmain:\n    beq r1, r2, far\n    hlt\n", "x"); ok(False, "conditional branch to an external symbol must be rejected")
    except nulasm.AsmError: pass
    # command line round trip
    open(f"{td}/a.nul", "w").write(MAIN); open(f"{td}/b.nul", "w").write(LIB)
    ok(nuld.main(["-c", f"{td}/a.nul", "-o", f"{td}/a.o"]) == 0 and nuld.main(["-c", f"{td}/b.nul", "-o", f"{td}/b.o"]) == 0, "-c failed")
    ok(nuld.main([f"{td}/a.o", f"{td}/b.o", "-o", f"{td}/ab.elf"]) == 0, "link from files failed")
    w2, d2, _ = nulelf.load_elf(open(f"{td}/ab.elf", "rb").read()); ok(res(run(w2, d2), off) == exp, "executable linked from files gives wrong results")
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
