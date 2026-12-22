"""Translate assembled NUL-ISA programs to RV32IM+Zbb assembly so QEMU can execute them.
Each NUL instruction becomes one or more RV instructions; NUL r0..r31 map to RV x0..x31 and
x24..x28 are scratch (NUL programs run through this translator must not use r24..r28).
Code addresses differ after expansion, so values derived from lr / code addresses are not comparable."""
import nulisa as N

T0, T1, T2 = "x24", "x25", "x26"
X = lambda r: f"x{r}"


def fits12(v): return -2048 <= v < 2048


LOOP_REG = {0: "x27", 1: "x28"}     # hardware-loop counters (NUL programs must not use r27, r28)


def translate(items, labels, data=b""):
    out = [".text", ".globl _start", "_start:"] + [f"mv x{r}, x0" for r in range(1, 32) if not 24 <= r <= 28]   # zero-init like the ISS (boot ROM leaves values)
    for k in range(0, len(data) - len(data) % 4 + (4 if len(data) % 4 else 0), 4):            # initial data image
        v = int.from_bytes(data[k:k + 4].ljust(4, b"\0"), "little")
        if v: out += [f"li x24, {N.DATA_BASE + k}", f"li x25, {v}", "sw x25, 0(x24)"]
    at = {}
    for name, i in labels.items(): at.setdefault(i, []).append(name)
    ends = {}                                      # loop end index -> [(slot, loop index)]
    for i, it in enumerate(items):
        if it["mn"] in ("loop0", "loop1"): ends.setdefault(labels[it["target"]], []).append((int(it["mn"][-1]), i))

    def latches(e):
        o = []
        for slot, i in sorted(ends.get(e, []), reverse=True):             # inner loop (slot 1) first
            o += [f"addi {LOOP_REG[slot]}, {LOOP_REG[slot]}, -1", f"bnez {LOOP_REG[slot]}, __lps_{i}", f"__lpe_{i}:"]
        return o
    for i, it in enumerate(items):
        for l in at.get(i, []): out.append(f"{l}:")
        out += latches(i)
        if it["mn"] in ("loop0", "loop1"):
            slot = int(it["mn"][-1]); out += [f"mv {LOOP_REG[slot]}, {X(it['rb1'] if 'rb1' in it else it['rs1'])}", f"beqz {LOOP_REG[slot]}, __lpe_{i}", f"__lps_{i}:"]
        else: out += tr(it)
    for l in at.get(len(items), []): out.append(f"{l}:")
    out += latches(len(items))
    return "\n".join(out) + "\n"


def tr(it):
    mn = it["mn"]; f = N.ISA[mn][0]; g = lambda k: X(it[k]) if k in it else None
    rd, a, b = g("rd"), g("rs1"), g("rs2")
    if f == "R":
        pre, o2 = [], b
        if it["sh"] or it["st"]:
            op = {0: "slli", 1: "srli", 2: "srai", 3: "rori"}[it["st"]]
            pre, o2 = [f"{op} {T0}, {b}, {it['sh']}"], T0
        return pre + [f"{mn} {rd}, {a}, {o2}"]
    if f == "RV": return [f"{ {'lslv':'sll','lsrv':'srl','asrv':'sra','rorv':'ror'}[mn] } {rd}, {a}, {b}"]
    if f == "R4":
        rc = g("rc")
        if mn == "csel":
            return [f"snez {T0}, {rc}", f"neg {T0}, {T0}", f"xor {T1}, {a}, {b}", f"and {T1}, {T1}, {T0}",
                    f"xor {T1}, {b}, {T1}", f"mv {rd}, {T1}"]
        if mn == "madd": return [f"mul {T0}, {a}, {b}", f"add {rd}, {rc}, {T0}"]
        o = [f"mv {T2}, {rc}"]
        for i in range(4):
            o += [f"slli {T0}, {a}, {24 - 8 * i}", f"srai {T0}, {T0}, 24", f"slli {T1}, {b}, {24 - 8 * i}",
                  f"srai {T1}, {T1}, 24", f"mul {T0}, {T0}, {T1}", f"add {T2}, {T2}, {T0}"]
        return o + [f"mv {rd}, {T2}"]
    if f == "U":
        return [f"{ {'clz':'clz','ctz':'ctz','popcnt':'cpop','bswap':'rev8','sextb':'sext.b','sexth':'sext.h'}[mn] } {rd}, {a}"]
    if f == "BF":
        return [f"slli {T0}, {a}, {32 - it['lsb'] - it['w']}", f"{'srai' if mn == 'sbfx' else 'srli'} {rd}, {T0}, {32 - it['w']}"]
    if f == "I":
        v = it["imm"]
        if fits12(v): return [f"{mn} {rd}, {a}, {v}"]
        rr = {"addi": "add", "slti": "slt", "sltiu": "sltu", "andi": "and", "ori": "or", "xori": "xor"}[mn]
        return [f"li {T0}, {v}", f"{rr} {rd}, {a}, {T0}"]
    if f == "MOVHI": return [f"li {rd}, {it['imm'] << 16}"]
    if f in ("LD", "ST"):
        v = it["imm"]
        if fits12(v): return [f"{mn} {rd}, {v}({a})"]
        return [f"li {T0}, {v}", f"add {T0}, {a}, {T0}", f"{mn} {rd}, 0({T0})"]
    if f in ("LDX", "STX"):
        return [f"slli {T0}, {b}, {it['sh']}", f"add {T0}, {a}, {T0}", f"{'lw' if f == 'LDX' else 'sw'} {rd}, 0({T0})"]
    if f in ("LDP", "STP"):
        v = it["imm"]; op = "lw" if f == "LDP" else "sw"
        o = [f"{op} {rd}, 0({a})"]
        return o + ([f"addi {a}, {a}, {v}"] if fits12(v) else [f"li {T0}, {v}", f"add {a}, {a}, {T0}"])
    if f == "B": return [f"{mn} {a}, {b}, {it['target']}"]
    if f == "CB": return [f"{'beqz' if mn == 'cbz' else 'bnez'} {a}, {it['target']}"]
    if f == "BI": return [f"li {T0}, {it['imm']}", f"{mn[:-1]} {a}, {T0}, {it['target']}"]
    if f == "J": return [f"{'j' if mn == 'b' else 'jal x30,'} {it['target']}"]
    if f == "JR": return [f"jr {a}" if mn == "jr" else f"jalr x30, 0({a})"]
    if f == "SYS": return ["j nul_dump"]
    raise ValueError(mn)
