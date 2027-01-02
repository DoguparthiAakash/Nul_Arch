"""NUL-ISA v0.1: assembler, encoder/decoder and reference instruction-set simulator.
A clean-sheet 32-bit fixed-width load/store ISA with its own encoding (not RISC-V, not ARM compatible).
Spec: docs/architecture/NUL_ISA.md.
"""
import re

M32 = 0xFFFFFFFF
BASE = 0x80000000          # program load address; data window convention: 0x80010000
RAM_SIZE = 0x40000
DATA_BASE = 0x80010000     # data window (assembler .data section starts here)
ALIAS = {"lr": 30, "sp": 31}

# mnemonic -> (format, opcode, fn)
ISA = {}
for i, m in enumerate("add sub and or xor andn orn slt sltu mul udiv sdiv urem srem".split()): ISA[m] = ("R", 0x00, i)
for i, m in enumerate("lslv lsrv asrv rorv".split()): ISA[m] = ("RV", 0x01, i)
for i, m in enumerate("csel madd sdot4".split()): ISA[m] = ("R4", 0x02, i)
for i, m in enumerate("clz ctz popcnt bswap sextb sexth".split()): ISA[m] = ("U", 0x03, i)
ISA["ubfx"] = ("BF", 0x04, 0); ISA["sbfx"] = ("BF", 0x05, 0)
for i, m in enumerate("addi slti sltiu andi ori xori".split()): ISA[m] = ("I", 0x08 + i, 0)
ISA["movhi"] = ("MOVHI", 0x0E, 0)
for i, m in enumerate("lw lh lhu lb lbu".split()): ISA[m] = ("LD", 0x10 + i, 0)
for i, m in enumerate("sw sh sb".split()): ISA[m] = ("ST", 0x15 + i, 0)
ISA["lwx"] = ("LDX", 0x18, 0); ISA["swx"] = ("STX", 0x19, 0)
ISA["lwp"] = ("LDP", 0x1A, 0); ISA["swp"] = ("STP", 0x1B, 0)
for i, m in enumerate("beq bne blt bge bltu bgeu".split()): ISA[m] = ("B", 0x20 + i, 0)
ISA["cbz"] = ("CB", 0x26, 0); ISA["cbnz"] = ("CB", 0x27, 0)
ISA["b"] = ("J", 0x28, 0); ISA["bl"] = ("J", 0x29, 0)
ISA["jr"] = ("JR", 0x2A, 0); ISA["blr"] = ("JR", 0x2B, 0)
for i, m in enumerate("beqi bnei blti bgei bltui bgeui".split()): ISA[m] = ("BI", 0x30 + i, 0)   # extension Zbi: compare with an 8-bit immediate and branch
ISA["loop0"] = ("CB", 0x2C, 0); ISA["loop1"] = ("CB", 0x2D, 0)   # zero-overhead hardware loops (outer, inner)
for i, m in enumerate("padd8 psub8 paddsat8 pmax8".split()): ISA[m] = ("R", 0x1C, i)     # extension Zp: four signed 8-bit lanes in a register
ISA["phsum8"] = ("U", 0x1C, 8)
for i, m in enumerate("cas amoadd amoswap".split()): ISA[m] = ("R", 0x1D, i)   # extension Za: atomic word operations on [rs1] (docs/architecture/NUL_ZA.md)
ISA["stm"] = ("MM", 0x3A, 0); ISA["ldm"] = ("MM", 0x3B, 0)   # extension Zmm: store / load several registers in one instruction (docs/architecture/NUL_ZMM.md)
ISA["hlt"] = ("SYS", 0x3F, 0)
# NUL-PRIV level 1 (extension Zpriv): control registers, system call, trap return. See docs/architecture/NUL_PRIV.md
ISA["csrr"] = ("CSRR", 0x36, 0); ISA["csrw"] = ("CSRW", 0x37, 0); ISA["syscall"] = ("SYS", 0x38, 0); ISA["eret"] = ("SYS", 0x39, 0)
ISA["wfi"] = ("SYS", 0x3C, 0)   # Zpriv: sleep until the timer interrupt (kernel only; no-op if interrupts are off, no timer is set, or inside a hardware loop)
CSR = {"status": 0, "cause": 1, "epc": 2, "tvec": 3, "scratch": 4, "time": 5, "timecmp": 6, "ptbase": 7, "tval": 8}
CSR_NAMES = ("status", "cause", "epc", "tvec", "scratch", "time", "timecmp", "ptbase", "tval")
CAUSE_IFAULT, CAUSE_LFAULT, CAUSE_SFAULT = 3, 4, 5
PTE_V, PTE_R, PTE_W, PTE_X = 1, 2, 4, 8
ST_IE, ST_PIE, ST_K, ST_PK = 1, 2, 4, 8
CAUSE_TIMER, CAUSE_SYSCALL, CAUSE_ILLEGAL = 0x80000001, 1, 2
BY_KEY = {(f if f in ("R", "RV", "R4", "U") else None, op, fn if f in ("R", "RV", "R4", "U") else 0): m
          for m, (f, op, fn) in ISA.items()}
ST = {"lsl": 0, "lsr": 1, "asr": 2, "ror": 3}
SIGNED_IMM = {"addi", "slti", "sltiu"}


def reg(t):
    t = t.strip().lower()
    if t in ALIAS: return ALIAS[t]
    m = re.fullmatch(r"r(\d+)", t)
    if not m or int(m[1]) > 31: raise ValueError(f"bad register {t!r}")
    return int(m[1])


def num(t):
    return int(t.strip().lstrip("#"), 0)


def parse(text):
    """-> list of dict(mn, args, label_refs...) with labels resolved later. Pseudo-ops expanded here."""
    items, labels = [], {}
    for ln, raw in enumerate(text.splitlines(), 1):
        line = raw.split(";")[0].split("//")[0].strip()
        while True:
            m = re.match(r"([A-Za-z_.][\w.]*):\s*(.*)", line)
            if not m: break
            labels[m[1]] = len(items); line = m[2]
        if not line: continue
        mn, _, rest = line.partition(" ")
        mn = mn.lower(); rest = rest.strip()
        ops = [o.strip() for o in re.split(r",\s*(?![^\[]*\])", rest)] if rest else []
        try:
            items += expand(mn, ops, ln)
        except Exception as e:
            raise ValueError(f"line {ln}: {raw.strip()!r}: {e}")
    return items, labels


def expand(mn, ops, ln):
    I = lambda mn, **k: dict(mn=mn, ln=ln, **k)
    if mn == "nop": return [I("add", rd=0, rs1=0, rs2=0, st=0, sh=0)]
    if mn == "mov": return [I("or", rd=reg(ops[0]), rs1=0, rs2=reg(ops[1]), st=0, sh=0)]
    if mn == "ret": return [I("jr", rs1=30)]
    if mn in ("pushm", "popm"):                               # pseudo: stm sp!, first, last / ldm sp!, first, last
        a, b = reg(ops[0]), reg(ops[1]); assert a <= b, "first register must not be above the last"
        return [I("stm" if mn == "pushm" else "ldm", rd=a, rs1=31, rs2=b, wb=1)]
    if mn == "li":
        rd, v = reg(ops[0]), num(ops[1]) & M32
        sv = v - (1 << 32) if v >> 31 else v
        if -32768 <= sv < 32768: return [I("addi", rd=rd, rs1=0, imm=sv)]
        out = [I("movhi", rd=rd, imm=v >> 16)]
        if v & 0xFFFF: out.append(I("ori", rd=rd, rs1=rd, imm=v & 0xFFFF))
        return out
    f = ISA[mn][0] if mn in ISA else None
    if f is None: raise ValueError(f"unknown mnemonic {mn}")
    if f == "R":
        st, sh = 0, 0
        if len(ops) == 4:
            t, _, n = ops[3].partition(" "); st, sh = ST[t.lower()], num(n)
        assert 0 <= sh < 32
        return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), rs2=reg(ops[2]), st=st, sh=sh)]
    if f == "RV": return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), rs2=reg(ops[2]))]
    if f == "R4": return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), rs2=reg(ops[2]), rc=reg(ops[3]))]
    if f == "U": return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]))]
    if f == "BF":
        lsb, w = num(ops[2]), num(ops[3]); assert w >= 1 and lsb + w <= 32
        return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), lsb=lsb, w=w)]
    if f == "I" and ops[2].startswith("@"): return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), imm=0, lab=ops[2][1:])]       # @hi:label / @lo:label, patched after layout
    if f == "MOVHI" and ops[1].startswith("@"): return [I(mn, rd=reg(ops[0]), imm=0, lab=ops[1][1:])]
    if f == "I": return [I(mn, rd=reg(ops[0]), rs1=reg(ops[1]), imm=chk_imm(mn, num(ops[2])))]
    if f == "MOVHI": return [I(mn, rd=reg(ops[0]), imm=num(ops[1]) & 0xFFFF)]
    if f in ("LD", "ST"):
        m = re.fullmatch(r"\[\s*(\w+)\s*(?:,\s*#?(-?\w+))?\s*\]", ops[1]); assert m, "bad address"
        return [I(mn, rd=reg(ops[0]), rs1=reg(m[1]), imm=chk_imm("addi", num(m[2]) if m[2] else 0))]
    if f in ("LDX", "STX"):
        m = re.fullmatch(r"\[\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*lsl\s*#?(\d+))?\s*\]", ops[1], re.I); assert m, "bad address"
        return [I(mn, rd=reg(ops[0]), rs1=reg(m[1]), rs2=reg(m[2]), sh=int(m[3] or 0))]
    if f in ("LDP", "STP"):
        m = re.fullmatch(r"\[\s*(\w+)\s*\]", ops[1]); assert m and len(ops) == 3, "bad address"
        d, b = reg(ops[0]), reg(m[1]); assert d != b, "rd == base is reserved"
        return [I(mn, rd=d, rs1=b, imm=chk_imm("addi", num(ops[2])))]
    if f == "B": return [I(mn, rs1=reg(ops[0]), rs2=reg(ops[1]), target=ops[2])]
    if f == "CB": return [I(mn, rs1=reg(ops[0]), target=ops[1])]
    if f == "BI":
        v = num(ops[1]); lo, hi = (0, 255) if mn in ("bltui", "bgeui") else (-128, 127)
        assert lo <= v <= hi, f"{mn}: immediate {v} out of range {lo}..{hi}"
        return [I(mn, rs1=reg(ops[0]), imm=v, target=ops[2])]
    if f == "J": return [I(mn, target=ops[0])]
    if f == "JR": return [I(mn, rs1=reg(ops[0]))]
    if f == "SYS": return [I(mn)]
    if f == "MM":                                               # stm rb[!], first, last   (rb! = write the base back)
        wb = ops[0].strip().endswith("!"); b = reg(ops[0].strip().rstrip("!")); a, z = reg(ops[1]), reg(ops[2])
        assert a <= z, "first register must not be above the last"; assert not (wb and a <= b <= z), "base register inside the list with write-back is reserved"
        return [I(mn, rd=a, rs1=b, rs2=z, wb=int(wb))]
    if f == "CSRR": return [I(mn, rd=reg(ops[0]), imm=csrnum(ops[1]))]
    if f == "CSRW": return [I(mn, rs1=reg(ops[1]), imm=csrnum(ops[0]))]


def csrnum(t):
    t = t.strip().lower(); v = CSR[t] if t in CSR else num(t)
    assert 0 <= v < 9, f"unknown control register {t}"; return v


def chk_imm(mn, v):
    if mn in SIGNED_IMM or mn == "addi":
        assert -32768 <= v < 32768, "imm16 out of range"; return v
    assert 0 <= v < 65536, "imm16 out of range"; return v


def encode(it, pc, labels):
    mn = it["mn"]; f, op, fn = ISA[mn]
    w = op << 26
    def off(bits):
        t = labels[it["target"]] * 4 - pc; assert t % 4 == 0
        o = t // 4; assert -(1 << (bits - 1)) <= o < (1 << (bits - 1)), "branch out of range"
        return o & ((1 << bits) - 1)
    if f == "R": w |= it["rd"] << 21 | it["rs1"] << 16 | it["rs2"] << 11 | it["st"] << 9 | it["sh"] << 4 | fn
    elif f == "RV": w |= it["rd"] << 21 | it["rs1"] << 16 | it["rs2"] << 11 | fn
    elif f == "R4": w |= it["rd"] << 21 | it["rs1"] << 16 | it["rs2"] << 11 | it["rc"] << 6 | fn
    elif f == "U": w |= it["rd"] << 21 | it["rs1"] << 16 | fn
    elif f == "BF": w |= it["rd"] << 21 | it["rs1"] << 16 | (it["w"] - 1) << 5 | it["lsb"]
    elif f in ("I", "LD", "ST", "LDP", "STP"): w |= it["rd"] << 21 | it["rs1"] << 16 | (it["imm"] & 0xFFFF)
    elif f == "MOVHI": w |= it["rd"] << 21 | it["imm"]
    elif f == "CSRR": w |= it["rd"] << 21 | it["imm"]
    elif f == "CSRW": w |= it["rs1"] << 16 | it["imm"]
    elif f in ("LDX", "STX"): w |= it["rd"] << 21 | it["rs1"] << 16 | it["rs2"] << 11 | it["sh"] << 4
    elif f == "B": w |= it["rs1"] << 21 | it["rs2"] << 16 | off(16)
    elif f == "CB": w |= it["rs1"] << 21 | off(16)
    elif f == "BI": w |= it["rs1"] << 21 | (it["imm"] & 0xFF) << 13 | off(13)
    elif f == "J": w |= off(26)
    elif f == "JR": w |= it["rs1"] << 16
    elif f == "MM": w |= it["rd"] << 21 | it["rs1"] << 16 | it["rs2"] << 11 | it["wb"]
    return w


def assemble(text):
    items, labels = parse(text)
    return [encode(it, 4 * i, labels) for i, it in enumerate(items)], items, labels


def sx(v, b):
    return v - (1 << b) if v >> (b - 1) & 1 else v


def decode(w):
    op = w >> 26
    d = dict(op=op, rd=w >> 21 & 31, rs1=w >> 16 & 31, rs2=w >> 11 & 31)
    f = None
    for m, (fm, o, fn) in ISA.items():
        if o != op: continue
        if fm in ("R", "RV"): 
            if fn == (w & 15 if fm == "R" else w & 3): f = m
        elif fm == "R4": 
            if fn == (w & 63): f = m
        elif fm == "U":
            if fn == (w & 15): f = m
        else: f = m
        if f: break
    if f is None: raise ValueError(f"illegal instruction {w:08x}")
    d["mn"] = f
    d.update(st=w >> 9 & 3, sh=w >> 4 & 31, rc=w >> 6 & 31, imm=w & 0xFFFF, lsb=w & 31, w_=(w >> 5 & 31) + 1)
    d["rb1"] = w >> 21 & 31     # B/CB first source
    d["off16"] = sx(w & 0xFFFF, 16); d["off26"] = sx(w & 0x3FFFFFF, 26)
    d["wb"] = w & 1; d["bi_imm"] = w >> 13 & 0xFF; d["bi_off"] = sx(w & 0x1FFF, 13)
    return d


def udiv(a, b): return 0 if b == 0 else a // b                                   # x / 0 = 0 (as Arm)
def sdiv(a, b):
    a, b = s32(a), s32(b)
    if b == 0: return 0
    q = abs(a) // abs(b); return -q if (a < 0) != (b < 0) else q                  # truncates toward zero (C); INT_MIN / -1 wraps to INT_MIN
def urem(a, b): return a if b == 0 else a % b                                    # x % 0 = x, so (a / b) * b + a % b == a always
def srem(a, b):
    q = sdiv(a, b); a, b = s32(a), s32(b)
    return a if b == 0 else a - q * b                                    # sign follows the dividend (C)
def s32(v): return v - (1 << 32) if v >> 31 else v
def ror(v, n): n &= 31; return ((v >> n) | (v << (32 - n))) & M32 if n else v


def shifted(v, st, sh):
    if st == 0: return (v << sh) & M32
    if st == 1: return v >> sh
    if st == 2: return (s32(v) >> sh) & M32
    return ror(v, sh)


class PageFault(Exception):
    def __init__(self, cause, va): self.cause, self.va = cause, va


class Core:
    """Reference ISS. Misaligned or out-of-range accesses raise (reserved in v0.1)."""
    def __init__(self, words, data=b"", ram_size=RAM_SIZE):
        self.ram_size = ram_size; self.mem = bytearray(ram_size); self.mmio = None
        for i, w in enumerate(words): self.mem[4 * i:4 * i + 4] = w.to_bytes(4, "little")
        o = DATA_BASE - BASE; assert o + len(data) <= ram_size, "data too large"
        self.mem[o:o + len(data)] = data
        self.r = [0] * 32; self.pc = BASE; self.n = 0; self.halted = False
        self.hist = {}; self.taken = 0; self.loops = [None, None]; self.loop_jumps = 0
        self.prog_end = BASE + 4 * len(words)
        self.csr = dict(status=ST_K, cause=0, epc=0, tvec=0, scratch=0, timecmp=M32, ptbase=0, tval=0); self.traps = 0; self.idle_cycles = 0; self.slept = False; self.walks = 0; self.extra_cycles = 0; self.mm_words = 0

    def xlate(self, va, kind):
        """User-mode address translation: two levels, 10+10+12 bits. Kernel mode and ptbase = 0 use physical addresses."""
        c = self.csr
        if (c["status"] & ST_K) or c["ptbase"] == 0: return va
        cause = {"x": CAUSE_IFAULT, "r": CAUSE_LFAULT, "w": CAUSE_SFAULT}[kind]
        def phys_word(pa):
            o = pa - BASE; assert 0 <= o <= self.ram_size - 4 and pa % 4 == 0, f"bad page-table address {pa:#x}"
            return int.from_bytes(self.mem[o:o + 4], "little")
        self.walks += 1
        p1 = phys_word(c["ptbase"] + 4 * (va >> 22))
        if not p1 & PTE_V: raise PageFault(cause, va)
        p2 = phys_word((p1 & ~0xFFF & M32) + 4 * ((va >> 12) & 0x3FF))
        need = {"x": PTE_X, "r": PTE_R, "w": PTE_W}[kind]
        if not (p2 & PTE_V) or not (p2 & need): raise PageFault(cause, va)
        return ((p2 & ~0xFFF) & M32) | (va & 0xFFF)

    def ld(self, a, size, signed, kind="r"):
        if self.mmio is not None and a >= 0xF0000000 and a % size == 0 and (self.csr["status"] & ST_K) and self.mmio.hit(a):
            v = self.mmio.read(a, size); return (sx(v, 8 * size) & M32) if signed else v
        if a % size == 0: a = self.xlate(a, kind)
        o = a - BASE; assert 0 <= o <= self.ram_size - size and a % size == 0, f"bad access {a:#x}"
        v = int.from_bytes(self.mem[o:o + size], "little")
        return (sx(v, 8 * size) & M32) if signed else v

    def st(self, a, v, size):
        if self.mmio is not None and a >= 0xF0000000 and a % size == 0 and (self.csr["status"] & ST_K) and self.mmio.hit(a):
            self.mmio.write(a, v & ((1 << 8 * size) - 1), size); return
        if a % size == 0: a = self.xlate(a, "w")
        o = a - BASE; assert 0 <= o <= self.ram_size - size and a % size == 0, f"bad access {a:#x}"
        assert not (o < 4 * ((self.prog_end - BASE) // 4)), "store into code"
        self.mem[o:o + size] = (v & ((1 << 8 * size) - 1)).to_bytes(size, "little")

    def trap(self, cause, epc):
        c = self.csr; c["epc"] = epc; c["cause"] = cause; st = c["status"]
        st = (st & ~(ST_IE | ST_PIE | ST_PK)) | (ST_PIE if st & ST_IE else 0) | (ST_PK if st & ST_K else 0) | ST_K
        c["status"] = st; self.pc = c["tvec"]; self.traps += 1

    def step(self):
        try: self.step_inner()
        except PageFault as f:                       # not retired; the instruction runs again after the handler maps the page
            self.csr["tval"] = f.va; self.trap(f.cause, self.pc)

    def step_inner(self):
        c = self.csr
        if c["status"] & ST_IE and (self.n & M32) >= c["timecmp"] and self.loops == [None, None]:
            self.trap(CAUSE_TIMER, (self.pc + 4) & M32 if self.slept else self.pc); self.slept = False; return          # asynchronous: taken between instructions, not retired
        w = self.ld(self.pc, 4, False, "x"); d = decode(w); mn = d["mn"]; R = self.r
        rd, a, b = d["rd"], R[d["rs1"]], R[d["rs2"]]; nxt = (self.pc + 4) & M32; wr = None
        if mn in ("add", "sub", "and", "or", "xor", "andn", "orn", "slt", "sltu", "mul", "udiv", "sdiv", "urem", "srem"):
            x = shifted(b, d["st"], d["sh"])
            wr = {"add": a + x, "sub": a - x, "and": a & x, "or": a | x, "xor": a ^ x, "andn": a & ~x, "orn": a | ~x,
                  "slt": int(s32(a) < s32(x)), "sltu": int(a < x), "mul": a * x,
                  "udiv": udiv(a, x), "sdiv": sdiv(a, x), "urem": urem(a, x), "srem": srem(a, x)}[mn] & M32
        elif mn in ("lslv", "lsrv", "asrv", "rorv"):
            n = b & 31; wr = {"lslv": a << n, "lsrv": a >> n, "asrv": s32(a) >> n, "rorv": ror(a, n)}[mn] & M32
        elif mn in ("padd8", "psub8", "paddsat8", "pmax8"):
            la = [sx(a >> 8 * i & 255, 8) for i in range(4)]; lb = [sx(b >> 8 * i & 255, 8) for i in range(4)]
            f = {"padd8": lambda x, y: x + y, "psub8": lambda x, y: x - y, "paddsat8": lambda x, y: max(-128, min(127, x + y)), "pmax8": max}[mn]
            wr = sum((f(x, y) & 255) << 8 * i for i, (x, y) in enumerate(zip(la, lb)))
        elif mn in ("cas", "amoadd", "amoswap"):
            assert a % 4 == 0, f"misaligned {mn}"
            old = self.ld(a, 4, False, "w")                                         # needs write permission; one retirement, so nothing can intervene
            new = {"cas": b if old == R[rd] else old, "amoadd": (old + b) & M32, "amoswap": b}[mn]
            if new != old or mn != "cas": self.st(a, new, 4)
            wr = old
        elif mn == "phsum8": wr = sum(sx(a >> 8 * i & 255, 8) for i in range(4)) & M32
        elif mn == "csel": wr = a if R[d["rc"]] else b
        elif mn == "madd": wr = (R[d["rc"]] + a * b) & M32
        elif mn == "sdot4":
            acc = R[d["rc"]]
            for i in range(4): acc += sx(a >> 8 * i & 255, 8) * sx(b >> 8 * i & 255, 8)
            wr = acc & M32
        elif mn == "clz": wr = 32 - a.bit_length()
        elif mn == "ctz": wr = 32 if a == 0 else (a & -a).bit_length() - 1
        elif mn == "popcnt": wr = bin(a).count("1")
        elif mn == "bswap": wr = int.from_bytes(a.to_bytes(4, "little"), "big")
        elif mn == "sextb": wr = sx(a & 255, 8) & M32
        elif mn == "sexth": wr = sx(a & 65535, 16) & M32
        elif mn in ("ubfx", "sbfx"):
            v = (a >> d["lsb"]) & ((1 << d["w_"]) - 1); wr = (sx(v, d["w_"]) & M32) if mn == "sbfx" else v
        elif mn in ("addi", "slti", "sltiu", "andi", "ori", "xori"):
            i = d["imm"]; si = sx(i, 16) & M32
            wr = {"addi": a + si, "slti": int(s32(a) < s32(si)), "sltiu": int(a < si), "andi": a & i, "ori": a | i, "xori": a ^ i}[mn] & M32
        elif mn == "movhi": wr = d["imm"] << 16
        elif mn in ("lw", "lh", "lhu", "lb", "lbu"):
            sz = {"lw": 4, "lh": 2, "lhu": 2, "lb": 1, "lbu": 1}[mn]
            wr = self.ld((a + sx(d["imm"], 16)) & M32, sz, mn in ("lh", "lb"))
        elif mn in ("sw", "sh", "sb"):
            self.st((a + sx(d["imm"], 16)) & M32, R[rd], {"sw": 4, "sh": 2, "sb": 1}[mn])
        elif mn == "lwx": wr = self.ld((a + (b << d["sh"])) & M32, 4, False)
        elif mn == "swx": self.st((a + (b << d["sh"])) & M32, R[rd], 4)
        elif mn == "lwp":
            v = self.ld(a, 4, False); R[d["rs1"]] = (a + sx(d["imm"], 16)) & M32; wr = v
        elif mn == "swp":
            self.st(a, R[rd], 4); R[d["rs1"]] = (a + sx(d["imm"], 16)) & M32
        elif mn in ("stm", "ldm"):
            first, last, base, wbit = rd, d["rs2"], d["rs1"], w & 1
            assert (w >> 1 & 0x3FF) == 0 and first <= last and not (wbit and first <= base <= last), f"reserved {mn} encoding"
            n = last - first + 1; a0 = (R[base] - 4 * n) & M32 if (wbit and mn == "stm") else R[base]
            assert a0 % 4 == 0, "misaligned multi-register access is reserved"
            for i in range(n): self.xlate(a0 + 4 * i, "w" if mn == "stm" else "r")        # page faults first: no partial effect
            if mn == "stm":
                for i in range(n): self.st(a0 + 4 * i, R[first + i], 4)
            else:
                vals = [self.ld(a0 + 4 * i, 4, False) for i in range(n)]
                for i in range(n):
                    if first + i: R[first + i] = vals[i]
            if wbit and base: R[base] = a0 if mn == "stm" else (a0 + 4 * n) & M32
            self.extra_cycles += n - 1; self.mm_words += n
        elif mn in ("beq", "bne", "blt", "bge", "bltu", "bgeu", "cbz", "cbnz"):
            x, y = R[d["rb1"]], R[d["rs1"]] if mn not in ("cbz", "cbnz") else 0
            x, y = R[d["rb1"]], (R[d["rs1"]] if mn not in ("cbz", "cbnz") else 0)
            # B format: first source in [25:21], second in [20:16] (decode names it rs1)
            c = {"beq": x == y, "bne": x != y, "blt": s32(x) < s32(y), "bge": s32(x) >= s32(y), "bltu": x < y, "bgeu": x >= y,
                 "cbz": x == 0, "cbnz": x != 0}[mn]
            if c: nxt = (self.pc + 4 * d["off16"]) & M32; self.taken += 1
        elif mn in ("beqi", "bnei", "blti", "bgei", "bltui", "bgeui"):
            x = R[d["rb1"]]; k = d["bi_imm"]
            if mn in ("beqi", "bnei", "blti", "bgei"): k = k - 256 if k >= 128 else k           # signed 8-bit immediate
            c = {"beqi": s32(x) == k, "bnei": s32(x) != k, "blti": s32(x) < k, "bgei": s32(x) >= k, "bltui": x < k, "bgeui": x >= k}[mn]
            if c: nxt = (self.pc + 4 * d["bi_off"]) & M32; self.taken += 1
        elif mn == "b": nxt = (self.pc + 4 * d["off26"]) & M32
        elif mn == "bl": R[30] = nxt; nxt = (self.pc + 4 * d["off26"]) & M32
        elif mn == "jr": nxt = R[d["rs1"]]
        elif mn == "blr": t = R[d["rs1"]]; R[30] = nxt; nxt = t
        elif mn in ("loop0", "loop1"):
            # loopN rs, end: run the code up to (not including) `end` rs times with no branch instructions.
            # Rules: enter only through this instruction, leave only by falling through to `end`; the count register is not changed.
            cnt = R[d["rb1"]]; end = (self.pc + 4 * d["off16"]) & M32
            assert end > self.pc + 4, "empty loop body"
            if cnt == 0: nxt = end
            else: self.loops[int(mn[-1])] = [cnt, self.pc + 4, end]
        elif mn == "hlt": self.halted = True
        elif mn in ("csrr", "csrw", "eret", "syscall", "wfi"):
            k = bool(c["status"] & ST_K)
            if mn == "syscall":
                assert self.loops == [None, None], "syscall inside a hardware loop is reserved"
                self.trap(CAUSE_SYSCALL, nxt); nxt = self.pc
            elif not k or (mn == "eret" and False) or (mn in ("csrr", "csrw") and d["imm"] > 8):
                self.trap(CAUSE_ILLEGAL, self.pc); nxt = self.pc          # user mode or unknown register: illegal instruction
            elif mn == "wfi":
                tc = c["timecmp"]
                if c["status"] & ST_IE and tc != M32 and (self.n & M32) < tc and self.loops == [None, None]:
                    self.idle_cycles += tc - (self.n & M32); self.n = tc - 1; nxt = self.pc; self.slept = True     # sleep: time jumps to the compare value, the interrupt is taken next
            elif mn == "eret":
                st = c["status"]; nxt = c["epc"]
                st = (st & ~(ST_IE | ST_PIE | ST_K | ST_PK)) | (ST_IE if st & ST_PIE else 0) | ST_PIE | (ST_K if st & ST_PK else 0)
                c["status"] = st
            elif mn == "csrr":
                name = CSR_NAMES[d["imm"]]
                wr = (self.n & M32) if name == "time" else c[name]
            else:
                name = CSR_NAMES[d["imm"]]
                if name == "status": c[name] = R[d["rs1"]] & 15
                elif name != "time": c[name] = R[d["rs1"]]
        if wr is not None and rd: R[rd] = wr & M32
        for sl in (1, 0):                     # innermost loop first; a loop-back costs no instruction
            lp = self.loops[sl]
            if lp and nxt == lp[2]:
                if lp[0] > 1: lp[0] -= 1; nxt = lp[1]; self.loop_jumps += 1; break
                self.loops[sl] = None
        self.hist[mn] = self.hist.get(mn, 0) + 1
        R[0] = 0; self.pc = nxt & M32; self.n += 1

    def run(self, limit=5_000_000):
        while not self.halted and self.n < limit: self.step()
        assert self.halted, "step limit"
        return self.n
