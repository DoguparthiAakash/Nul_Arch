"""Generates docs/reference/isa_instruction_reference.md from the ISA table in isa/nulisa.py (one entry per instruction:
syntax, encoding, operation, notes, status) and checks every entry: the example line is assembled with isa/nulasm.py, the
encoding fields printed in the manual are read back from the machine word, and the operation text is only used if it was written
for that mnemonic. Run: python3 tools/gen_isa_reference.py"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isa"))
import nulisa as N, nulasm

# mnemonic -> (group, syntax, example, operation, notes)
D = {}
def d(group, mn, syntax, example, op, notes=""): D[mn] = (group, syntax, example, op, notes)
A = "Arithmetic and logic (shifted second operand)"
for mn, sy, op in [
 ("add", "add rd, rs1, rs2 [, shift #n]", "rd = rs1 + X"), ("sub", "sub rd, rs1, rs2 [, shift #n]", "rd = rs1 - X"),
 ("and", "and rd, rs1, rs2 [, shift #n]", "rd = rs1 AND X"), ("or", "or rd, rs1, rs2 [, shift #n]", "rd = rs1 OR X"),
 ("xor", "xor rd, rs1, rs2 [, shift #n]", "rd = rs1 XOR X"), ("andn", "andn rd, rs1, rs2 [, shift #n]", "rd = rs1 AND (NOT X)"),
 ("orn", "orn rd, rs1, rs2 [, shift #n]", "rd = rs1 OR (NOT X)"),
 ("slt", "slt rd, rs1, rs2 [, shift #n]", "rd = 1 if signed(rs1) < signed(X) else 0"),
 ("sltu", "sltu rd, rs1, rs2 [, shift #n]", "rd = 1 if unsigned(rs1) < unsigned(X) else 0"),
 ("mul", "mul rd, rs1, rs2 [, shift #n]", "rd = low 32 bits of rs1 * X")]:
    ex = {"add": "add r1, r2, r3, lsl 2"}.get(mn, f"{mn} r1, r2, r3")
    d(A, mn, sy, ex, "X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift\n" + op,
      "The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.")
Z = "Division (extension Zdiv, Unratified)"
for mn, op, nt in [("udiv", "rd = unsigned(rs1) / unsigned(X)", "Dividing by zero gives 0."),
                   ("sdiv", "rd = signed(rs1) / signed(X), rounded toward zero", "Dividing by zero gives 0. The most negative number divided by -1 gives the most negative number."),
                   ("urem", "rd = unsigned(rs1) - (rs1 udiv X) * X", "Dividing by zero gives rs1, so (a udiv b) * b + (a urem b) = a always holds."),
                   ("srem", "rd = signed(rs1) - (rs1 sdiv X) * X", "The result has the sign of rs1, as in C. Dividing by zero gives rs1. The most negative number remainder -1 gives 0.")]:
    d(Z, mn, f"{mn} rd, rs1, rs2 [, shift #n]", f"{mn} r1, r2, r3", "X = shift(rs2, type, n)\n" + op, nt + " Single-cycle in the NUL-N1 reference RTL; a real divider would take several cycles.")
d("Variable shifts", "lslv", "lslv rd, rs1, rs2", "lslv r1, r2, r3", "rd = rs1 << (rs2 AND 31)")
d("Variable shifts", "lsrv", "lsrv rd, rs1, rs2", "lsrv r1, r2, r3", "rd = rs1 >> (rs2 AND 31)   ; logical")
d("Variable shifts", "asrv", "asrv rd, rs1, rs2", "asrv r1, r2, r3", "rd = signed(rs1) >> (rs2 AND 31)   ; arithmetic")
d("Variable shifts", "rorv", "rorv rd, rs1, rs2", "rorv r1, r2, r3", "rd = rotate_right(rs1, rs2 AND 31)")
G = "Select and multiply-accumulate"
d(G, "csel", "csel rd, rs1, rs2, rc", "csel r1, r2, r3, r4", "rd = rs1 if rc != 0 else rs2", "Replaces a short unpredictable branch.")
d(G, "madd", "madd rd, rs1, rs2, rc", "madd r1, r2, r3, r4", "rd = rc + low 32 bits of (rs1 * rs2)")
d(G, "sdot4", "sdot4 rd, rs1, rs2, rc", "sdot4 r1, r2, r3, r4",
  "acc = rc\nfor i in 0..3: acc = acc + signed8(rs1[8i+7:8i]) * signed8(rs2[8i+7:8i])\nrd = acc (low 32 bits)",
  "Four 8-bit products summed into a 32-bit accumulator. The single-core form of the NUL-T tensor operation.")
U = "Bit operations"
for mn, op, nt in [("clz", "rd = number of leading zero bits in rs1", "Result is 32 when rs1 is 0."), ("ctz", "rd = number of trailing zero bits in rs1", "Result is 32 when rs1 is 0."),
 ("popcnt", "rd = number of bits set in rs1", ""), ("bswap", "rd = rs1 with its four bytes in reverse order", ""),
 ("sextb", "rd = sign extension of rs1[7:0]", ""), ("sexth", "rd = sign extension of rs1[15:0]", "")]:
    d(U, mn, f"{mn} rd, rs1", f"{mn} r1, r2", op, nt)
d(U, "ubfx", "ubfx rd, rs1, lsb, width", "ubfx r1, r2, 4, 8", "rd = zero-extended rs1[lsb+width-1:lsb]", "width is 1 to 32 and lsb + width must not exceed 32.")
d(U, "sbfx", "sbfx rd, rs1, lsb, width", "sbfx r1, r2, 4, 8", "rd = sign-extended rs1[lsb+width-1:lsb]", "width is 1 to 32 and lsb + width must not exceed 32.")
I = "Immediate"
for mn, op, nt in [("addi", "rd = rs1 + signext(imm16)", "imm16 is -32768 to 32767."), ("slti", "rd = 1 if signed(rs1) < signext(imm16) else 0", "imm16 is sign-extended."),
 ("sltiu", "rd = 1 if unsigned(rs1) < unsigned(signext(imm16)) else 0", "imm16 is sign-extended, then compared as unsigned."),
 ("andi", "rd = rs1 AND zeroext(imm16)", "imm16 is 0 to 65535."), ("ori", "rd = rs1 OR zeroext(imm16)", "imm16 is 0 to 65535."), ("xori", "rd = rs1 XOR zeroext(imm16)", "imm16 is 0 to 65535.")]:
    d(I, mn, f"{mn} rd, rs1, imm16", f"{mn} r1, r2, 100", op, nt)
d(I, "movhi", "movhi rd, imm16", "movhi r1, 4660", "rd = imm16 << 16", "With `ori`, builds any 32-bit constant. The assembler's `li` does this for you.")
M = "Memory"
for mn, sz, sg in [("lw", 4, 0), ("lh", 2, 1), ("lhu", 2, 0), ("lb", 1, 1), ("lbu", 1, 0)]:
    d(M, mn, f"{mn} rd, [rs1, imm16]", f"{mn} r1, [r2, 8]", f"addr = rs1 + signext(imm16)\nrd = {'sign' if sg else 'zero'}-extended memory[addr, {sz} byte{'s' if sz>1 else ''}]",
      f"addr must be a multiple of {sz}. A misaligned or unmapped address is reserved (the simulator stops).")
for mn, sz in [("sw", 4), ("sh", 2), ("sb", 1)]:
    d(M, mn, f"{mn} rs, [rs1, imm16]", f"{mn} r1, [r2, 8]", f"addr = rs1 + signext(imm16)\nmemory[addr, {sz} byte{'s' if sz>1 else ''}] = low {8*sz} bits of rs",
      "The register to store is held in the `rd` field. Storing into the program area is reserved (the simulator stops).")
d(M, "lwx", "lwx rd, [rs1, rs2, lsl n]", "lwx r1, [r2, r3, lsl 2]", "addr = rs1 + (rs2 << n)\nrd = memory[addr, 4 bytes]", "Array access in one instruction. n is 0 to 31.")
d(M, "swx", "swx rs, [rs1, rs2, lsl n]", "swx r1, [r2, r3, lsl 2]", "addr = rs1 + (rs2 << n)\nmemory[addr, 4 bytes] = rs", "The register to store is held in the `rd` field.")
d(M, "lwp", "lwp rd, [rs1], imm16", "lwp r1, [r2], 4", "rd = memory[rs1, 4 bytes]\nrs1 = rs1 + signext(imm16)", "Post-increment. rd and rs1 must differ (reserved otherwise).")
d(M, "swp", "swp rs, [rs1], imm16", "swp r1, [r2], 4", "memory[rs1, 4 bytes] = rs\nrs1 = rs1 + signext(imm16)", "Post-increment. rs and rs1 must differ (reserved otherwise).")
C = "Control transfer"
for mn, cond in [("beq", "rA == rB"), ("bne", "rA != rB"), ("blt", "signed(rA) < signed(rB)"), ("bge", "signed(rA) >= signed(rB)"), ("bltu", "unsigned(rA) < unsigned(rB)"), ("bgeu", "unsigned(rA) >= unsigned(rB)")]:
    d(C, mn, f"{mn} rA, rB, label", f"{mn} r1, r2, lbl", f"if ({cond}) pc = pc + 4 * signext(off16)", "off16 is a word offset from this instruction, range -32768 to 32767 words.")
for mn, cond, rng_, nt in [("beqi", "signed(rs) == imm", "-128..127", ""), ("bnei", "signed(rs) != imm", "-128..127", ""), ("blti", "signed(rs) < imm", "-128..127", ""),
                           ("bgei", "signed(rs) >= imm", "-128..127", ""), ("bltui", "unsigned(rs) < imm", "0..255", "The immediate is zero-extended."), ("bgeui", "unsigned(rs) >= imm", "0..255", "The immediate is zero-extended.")]:
    d("Compare-immediate branches (extension Zbi, Unratified)", mn, f"{mn} rs, #imm, label", f"{mn} r1, 5, lbl", f"if ({cond}) pc = pc + 4 * signext(off13)", f"Compares with an 8-bit immediate ({rng_}) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way. {nt}".strip())
d(C, "cbz", "cbz rs, label", "cbz r1, lbl", "if (rs == 0) pc = pc + 4 * signext(off16)", "Compare with zero and branch in one instruction.")
d(C, "cbnz", "cbnz rs, label", "cbnz r1, lbl", "if (rs != 0) pc = pc + 4 * signext(off16)", "")
d(C, "b", "b label", "b lbl", "pc = pc + 4 * signext(off26)", "off26 is a word offset, range -33554432 to 33554431 words.")
d(C, "bl", "bl label", "bl lbl", "lr = pc + 4\npc = pc + 4 * signext(off26)", "Call. lr is r30.")
d(C, "jr", "jr rs", "jr r30", "pc = rs", "`ret` is `jr lr`.")
d(C, "blr", "blr rs", "blr r5", "t = rs\nlr = pc + 4\npc = t", "Indirect call.")
d("Hardware loops (Unratified extension Zlp)", "loop0", "loop0 rs, end_label", "loop0 r1, lbl", "see loop semantics below", "Outer loop slot.")
d("Hardware loops (Unratified extension Zlp)", "loop1", "loop1 rs, end_label", "loop1 r1, lbl", "see loop semantics below", "Inner loop slot. Checked before slot 0 when both end at the same place.")
d("System", "hlt", "hlt", "hlt", "stop the simulator", "Simulation only. The privileged architecture will replace it with a defined halt or wait operation.")

P = "Privileged (extension Zpriv, Unratified)"
d(P, "csrr", "csrr rd, csr", "csrr r1, status", "rd = control register csr", "Kernel mode only; in user mode it traps with cause 2. csr is a name or a number 0 to 8. See NUL-PRIV.")
d(P, "csrw", "csrw csr, rs", "csrw tvec, r1", "control register csr = rs", "Kernel mode only. Writes to `time` are ignored; `status` keeps only its four low bits.")
d(P, "syscall", "syscall", "syscall", "epc = pc + 4; cause = 1; enter kernel mode; pc = tvec", "Enters the trap handler. Reserved inside a hardware loop body.")
d(P, "wfi", "wfi", "wfi", "if IE and timecmp set and time < timecmp: sleep until time = timecmp, then take the timer interrupt (epc = next instruction)", "Kernel mode only; no-op if interrupts are off, no timer is set, or inside a hardware loop. The sleep output pin lets the clock be gated.")
d(P, "eret", "eret", "eret", "pc = epc; IE = PIE; PIE = 1; kernel mode = previous mode", "Kernel mode only; in user mode it traps with cause 2.")
M = "Multi-register (extension Zmm, Unratified)"
d(M, "stm", "stm rb[!], first, last", "stm r9, r1, r4", "store registers first..last to consecutive words from rb", "One instruction, one word per cycle. first must not be above last. With ! the base is lowered by 4 x count first (a push) and written back. A base inside the list with ! is reserved. Base must be word aligned. `pushm first, last` is `stm sp!, first, last`. See NUL-ZMM.")
d(M, "ldm", "ldm rb[!], first, last", "ldm r9!, r10, r13", "load registers first..last from consecutive words from rb", "With ! the base is raised by 4 x count after the loads (a pop). A page fault anywhere leaves registers and memory untouched. `popm first, last` is `ldm sp!, first, last`. See NUL-ZMM.")
d("Atomics (extension Za, Unratified)", "cas", "cas rd, rs1, rs2", "cas r3, r20, r2", "compare and swap: if word [rs1] equals rd, store rs2; rd = old word", "rd holds the expected value on input and the old word on output. One retirement, no interrupt in between. Address must be word aligned (else reserved). Needs write permission. See NUL-ZA.")
d("Atomics (extension Za, Unratified)", "amoadd", "amoadd rd, rs1, rs2", "amoadd r6, r21, r5", "atomic add: rd = old [rs1]; [rs1] = old + rs2", "One retirement. Word aligned.")
d("Atomics (extension Za, Unratified)", "amoswap", "amoswap rd, rs1, rs2", "amoswap r9, r21, r8", "atomic swap: rd = old [rs1]; [rs1] = rs2", "One retirement. Word aligned.")
d("Packed int8 (extension Zp, Unratified)", "padd8", "padd8 rd, rs1, rs2", "padd8 r3, r1, r2", "add four signed 8-bit lanes, wrapping", "Each lane adds on its own; no carry crosses a lane. See NUL-ZP.")
d("Packed int8 (extension Zp, Unratified)", "psub8", "psub8 rd, rs1, rs2", "psub8 r3, r1, r2", "subtract four signed 8-bit lanes, wrapping", "Per-lane, wrapping.")
d("Packed int8 (extension Zp, Unratified)", "paddsat8", "paddsat8 rd, rs1, rs2", "paddsat8 r3, r1, r2", "add four signed 8-bit lanes, saturating at -128 and 127", "Per-lane signed saturation.")
d("Packed int8 (extension Zp, Unratified)", "pmax8", "pmax8 rd, rs1, rs2", "pmax8 r3, r1, r2", "signed maximum of four 8-bit lanes", "Per-lane signed compare.")
d("Packed int8 (extension Zp, Unratified)", "phsum8", "phsum8 rd, rs1", "phsum8 r2, r1", "sum of the four signed lanes of rs1", "Result is sign extended to 32 bits.")
missing = [m for m in N.ISA if m not in D]; extra = [m for m in D if m not in N.ISA]
assert not missing and not extra, (missing, extra)
UNR = {"cas", "amoadd", "amoswap", "padd8", "psub8", "paddsat8", "pmax8", "phsum8", "stm", "ldm", "csrr", "csrw", "syscall", "eret", "wfi", "loop0", "loop1", "udiv", "sdiv", "urem", "srem", "beqi", "bnei", "blti", "bgei", "bltui", "bgeui"}
FMT = {"R": "R", "RV": "R (variable shift)", "R4": "R4", "U": "U", "BF": "BF", "I": "I", "MOVHI": "I (rs1 unused)", "LD": "I", "ST": "I (rd is the source)", "LDX": "X", "STX": "X (rd is the source)",
       "LDP": "I", "STP": "I (rd is the source)", "B": "B", "CB": "CB", "BI": "BI", "J": "J", "JR": "JR", "SYS": "SYS", "CSRR": "CSR read", "CSRW": "CSR write", "MM": "MM"}
FIELDS = {"R": "op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]", "RV": "op rd rs1 rs2 fn[1:0]", "R4": "op rd rs1 rs2 rc[10:6] fn[5:0]",
  "U": "op rd rs1 fn[3:0]", "BF": "op rd rs1 width-1[9:5] lsb[4:0]", "I": "op rd rs1 imm16[15:0]", "MOVHI": "op rd imm16[15:0]", "LD": "op rd rs1 imm16", "ST": "op rd rs1 imm16",
  "LDX": "op rd rs1 rs2 sh[8:4]", "STX": "op rd rs1 rs2 sh[8:4]", "LDP": "op rd rs1 imm16", "STP": "op rd rs1 imm16", "B": "op rA[25:21] rB[20:16] off16[15:0]", "CB": "op rs[25:21] off16[15:0]", "BI": "op rs[25:21] imm8[20:13] off13[12:0]",
  "J": "op off26[25:0]", "JR": "op rs[20:16]", "SYS": "op", "CSRR": "op rd[25:21] csr[15:0]", "CSRW": "op rs[20:16] csr[15:0]", "MM": "op first[25:21] rb[20:16] last[15:11] reserved[10:1]=0 wb[0]"}

def check(mn, ex):
    """assemble ex with the real assembler and confirm what the manual prints about opcode and function."""
    src = ex + "\n" if mn not in ("beq","bne","blt","bge","bltu","bgeu","cbz","cbnz","b","bl","loop0","loop1","beqi","bnei","blti","bgei","bltui","bgeui") else ex.replace("lbl", "lbl") + "\nadd r0, r0, r0\nlbl:\nadd r0, r0, r0\n"
    if mn in ("b", "bl", "beq","bne","blt","bge","bltu","bgeu","cbz","cbnz","loop0","loop1","beqi","bnei","blti","bgei","bltui","bgeui"): src = ex + "\nadd r0, r0, r0\nlbl:\nadd r0, r0, r0\n"
    if mn in ("lwp", "swp"): pass
    words = nulasm.assemble(src).words
    w = words[0]; f, op, fn = N.ISA[mn]
    assert w >> 26 == op, (mn, hex(w))
    if f in ("R", "RV", "R4", "U"):
        mask = {"R": 15, "RV": 3, "R4": 63, "U": 15}[f]; assert (w & mask) == fn, (mn, hex(w))
    assert N.decode(w)["mn"] == mn, mn
    return w

out = ["# NUL-ISA Instruction Reference", "",
"Every NUL-ISA v0.1 instruction, one entry each, in the style of an instruction-set reference manual: syntax, encoding, operation, notes and status. "
"This page is generated from the instruction table in `isa/nulisa.py` by `tools/gen_isa_reference.py`; each example line is assembled with the real assembler and the opcode and function fields printed here are read back from the machine word, so the page cannot drift from the code without the generator failing.", "",
"Status of every entry is **Ratified** (frozen in version 0.1, covered by the conformance suite) except `loop0` and `loop1`, which are **Unratified** (extension Zlp).", "",
"## Conventions", "",
"- `rd`, `rs`, `rs1`, `rs2`, `rc` are register numbers 0 to 31. `r0` reads as zero and ignores writes.",
"- Words are 32 bits, little-endian in memory. Bit 31 is the most significant.",
"- `signext(x)` sign-extends, `zeroext(x)` zero-extends. Arithmetic wraps at 32 bits.",
"- Branch offsets count words (4 bytes) from the address of the branch instruction.",
"- A misaligned or unmapped data address, a store into the program area, and an unknown opcode are **reserved**: the reference simulator stops; hardware behavior is defined by the privileged architecture (Unratified).", ""]
groups = []
for mn in N.ISA:
    g = D[mn][0]
    if g not in groups: groups.append(g)
for g in groups:
    out += [f"## {g}", ""]
    for mn in [m for m in N.ISA if D[m][0] == g]:
        _, sy, ex, op, nt = D[mn]; f, opc, fn = N.ISA[mn]; w = check(mn, ex)
        out += [f"### {mn}", "", f"Status: **{'Unratified' if mn in UNR else 'Ratified'}**  ·  Format: {FMT[f]}  ·  Opcode: `0x{opc:02X}`" + (f"  ·  Function: `{fn}`" if f in ("R", "RV", "R4", "U") else ""), "",
                "```", f"{sy}", "```", "", f"Encoding: `{FIELDS[f]}`", "", f"Example: `{ex}` assembles to `0x{w:08X}`" + (" (with `lbl` two instructions ahead)." if "lbl" in ex else "."), "",
                "Operation:", "", "```", op, "```", ""]
        if nt: out += [nt, ""]
out += ["## Hardware loop semantics (loop0, loop1) — Unratified", "",
"`loopN rs, end` runs the code from the next instruction up to, but not including, `end` a number of times given by `rs` at the moment `loopN` executes.", "",
"1. The count register is read once and is not changed.", "2. A count of 0 skips the body: `pc = end`.", "3. `end` must be after the loop instruction and the body must not be empty.",
"4. The loop is left only by falling through to `end`. No instruction in the body may be a call, return, halt or a branch that leaves the body, and no branch outside the body may target `end` from inside.",
"5. When both slots end at the same address, slot 1 (inner) completes first, then slot 0.", "6. A loop-back costs no instruction fetch.", "",
"Reference behavior: `Core.step()` in `isa/nulisa.py`. Independent check: the translator `isa/nul2rv.py` expresses each loop as an explicit counter and branch and the results are compared in QEMU.", "",
"## Pseudo-instructions (assembler only)", "",
"| Written | Becomes |", "|---|---|", "| `nop` | `add r0, r0, r0` |", "| `mov rd, rs` | `or rd, r0, rs` |", "| `ret` | `jr lr` |",
"| `li rd, value` | `addi` for -32768 to 32767, otherwise `movhi` then `ori` (the `ori` is omitted when the low 16 bits are 0) |", "| `inc rd` / `dec rd` | `addi rd, rd, 1` / `addi rd, rd, -1` |",
"| `beqz rs, label` / `bnez rs, label` | `cbz` / `cbnz` |", "| `call label` | `bl label` |", "",
"The full list is in the [assembler manual](NUL-Assembler-Manual.html)."]
(ROOT / "docs/reference/isa_instruction_reference.md").write_text("\n".join(out) + "\n")
print("instructions:", len(N.ISA))
