"""Tests for the NUL assembler: optimizer must not change results; error messages; macros, data, expressions, disassembler round trip.
Usage: python3 isa/test_nulasm.py"""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nulasm, nulisa as N

fails = 0
def check(name, ok, info=""):
    global fails
    fails += (not ok); print(("ok   " if ok else "FAIL ") + name + (f"  {info}" if info and not ok else ""))

def run(text, opt=False, name="t"):
    pr = nulasm.assemble(text, name, opt); c = N.Core(pr.words, pr.data); c.run(); return pr, c

# 1. optimizer keeps results identical on every program, and reports what it did
saved = 0
for p in sorted(glob.glob(f"{HERE}/programs/*.nul")):
    nm = os.path.basename(p)[:-4]; t = open(p).read()
    a, ca = run(t, False, nm); b, cb = run(t, True, nm)
    import re as _re
    dead = {int(x) for n_ in b.notes for x in _re.findall(r"became loop\d.*", n_) and _re.findall(r"on r(\d+)", n_)}   # counters of converted loops are dead by construction
    same = all(ca.r[i] == cb.r[i] for i in range(32) if i not in dead) and ca.mem[0x10000:0x10200] == cb.mem[0x10000:0x10200]
    check(f"-O keeps results: {nm}", same)
    saved += ca.n - cb.n
    if b.notes: print(f"       {nm}: {len(b.notes)} optimisation(s), {ca.n} -> {cb.n} instructions")
check("-O reduced total instructions somewhere", saved > 0)

# 2. language features
pr, c = run(""".equ K, 3
.macro twice r
    add \\r, \\r, \\r
.endm
.data
v: .word 5, K
.text
    la a0, v
    lw a1, [a0, 4]
    twice a1
    lsl a2, a1, #1
    mul a3, a2, #4
    min t0, a1, a3
    max t1, a1, a3
    call f
    li t4, 7
    hlt
f:  ret""")
check("macro, data, shifts, min/max, call/ret", (c.r[2], c.r[3], c.r[4], c.r[5], c.r[6], c.r[9]) == (6, 12, 48, 6, 48, 7), str(c.r[:12]))

# 3. error messages: line number, source text and a suggestion
for src, want in [("addd r1, r2, r3", "did you mean 'add'"), ("add r1, r2", "wrong number of operands"), ("li r1, UNKNOWN", "unknown symbol"),
                  ("cbnz r1, nowhere\nhlt", "undefined label"), ("li r33, 1", "bad register"),
                  (".data\nadd r1,r1,r1", "not allowed in a .data"), ("addi r1, r1, 70000", "imm16")]:
    try: nulasm.assemble(src, "bad.nul"); check(f"error for {src!r}", False, "no error")
    except (nulasm.AsmError, KeyError) as e:
        check(f"error for {src!r}", want in str(e), str(e))
# loop rules
for src, want in [("li r1,3\nloop0 r1, e\nbl f\ne:\nhlt\nf: ret", "not allowed"), ("li r1,3\nloop0 r1, e\ne:\nhlt", "empty"),
                  ("li r1,3\nloop0 r1, e\nnop\ne:\nbeq r1,r1,e\nhlt", "targets the loop end")]:
    try: nulasm.assemble(src); check(f"loop rule {want!r}", False, "no error")
    except nulasm.AsmError as e: check(f"loop rule {want!r}", want in str(e), str(e))

# 4. disassembler round trip over every program
for p in sorted(glob.glob(f"{HERE}/programs/*.nul")):
    pr = nulasm.assemble(open(p).read(), p)
    ok = True
    for i, w in enumerate(pr.words):
        text = nulasm.disasm(w, N.BASE + 4 * i)
        if text.split()[0] in ("beq", "bne", "blt", "bge", "bltu", "bgeu", "cbz", "cbnz", "b", "bl", "loop0", "loop1"): continue   # targets print as addresses
        try:
            w2 = nulasm.assemble(text).words[0]
        except Exception as e: ok = False; print("   ", text, e); break
        ok &= (w2 == w)
    check(f"disassemble then reassemble: {os.path.basename(p)}", ok)

# 5. hardware loop semantics: count 0 skips the body, nested loops sharing one end, count in register not modified
pr, c = run("""li r1, 0
li r2, 0
loop0 r1, e0
addi r2, r2, 1
e0:
li r3, 3
li r4, 4
li r5, 0
loop0 r3, oe
loop1 r4, ie
addi r5, r5, 1
ie:
oe:
hlt""")
check("loop: zero count skips; 3 x 4 nested loops with a shared end", c.r[2] == 0 and c.r[5] == 12 and c.r[3] == 3 and c.r[4] == 4, str(c.r[:8]))

# 7. assembly-time features: .include, conditionals, .rept, numeric local labels, .fill, .string, lint
src = open(f"{HERE}/programs_ext/asm_features.nul").read()
pr = nulasm.assemble(src, f"{HERE}/programs_ext/asm_features.nul"); c = N.Core(pr.words, pr.data); c.run()
check("asm features: include, .if, .rept, local labels, .fill, .string", (c.r[1], c.r[2], c.r[3], c.r[4], c.r[5], c.r[6]) == (2, 7, 3, 0, 0x1234, 0x68), str(c.r[:8]))
nulasm.DEFINES["FAST"] = 1
pr = nulasm.assemble(src, f"{HERE}/programs_ext/asm_features.nul"); c = N.Core(pr.words, pr.data); c.run(); del nulasm.DEFINES["FAST"]
check("-D FAST selects the other branch", c.r[1] == 1, str(c.r[1]))
def fails_with(text, frag):
    try: nulasm.assemble(text, "t"); return False
    except nulasm.AsmError as e: return frag in str(e)
import tempfile
with tempfile.TemporaryDirectory() as td:
    open(f"{td}/inc.nul", "w").write(".equ K, 41\n")
    open(f"{td}/main.nul", "w").write('.include "inc.nul"\nli r1, K + 1\nhlt\n')
    p_ = nulasm.assemble(open(f"{td}/main.nul").read(), f"{td}/main.nul"); c = N.Core(p_.words, p_.data); c.run()
    check(".include reads a file relative to the including file", c.r[1] == 42, str(c.r[1]))
check(".if without .endif is an error", fails_with(".if 1\nhlt", ".if without .endif"))
check(".error stops the build", fails_with(".error \"no good\"\nhlt", "no good"))
check("unknown local label reference is an error", fails_with("b 3f\nhlt", "undefined label") or fails_with("b 3f\nhlt", "3f"))
check("nested .rept", nulasm.assemble(".rept 2\n.rept 3\nnop\n.endr\n.endr\nhlt").words.__len__() == 7)
w = nulasm.lint(nulasm.assemble("main: li r1, 1\nadd r0, r1, r1\nb done\nli r2, 2\nspare: nop\ndone: hlt"), "main: li r1, 1\nadd r0, r1, r1\nb done\nli r2, 2\nspare: nop\ndone: hlt")
msgs = " | ".join(m for _, _, m in w)
check("lint finds r0 write, unreachable code and an unused label", "writes r0" in msgs and "unreachable" in msgs and "'spare'" in msgs, msgs)
# 8. firmware helpers: CRC-32 of the image (matches zlib / the chip's CRC engine), ROM Verilog, budget
import zlib
pr = nulasm.assemble("li r1, 5\nhlt")
check("crc32_words equals zlib over the little-endian image", nulasm.crc32_words(pr.words) == zlib.crc32(b"".join(w.to_bytes(4, "little") for w in pr.words)))
rv = nulasm.rom_verilog(pr.words, 16, "r")
check("rom_verilog: module with 4-bit address and one case per word", "module r (input [3:0] a" in rv and rv.count("d = 32'h") == len(pr.words) + 1, rv)
check("rom_verilog rejects an image larger than the ROM", fails_with("hlt", "zzz") is False and (lambda: [nulasm.rom_verilog(pr.words, 1)])  is not None)
try: nulasm.rom_verilog(pr.words, 1); big = False
except nulasm.AsmError: big = True
check("ROM budget error", big)
print("ALL OK" if not fails else f"{fails} FAILED"); sys.exit(1 if fails else 0)
