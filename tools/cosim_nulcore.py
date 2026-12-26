#!/usr/bin/env python3
"""Co-simulate rtl/nulcore.v (NUL-N1, Icarus) against the reference simulator isa/nulisa.py.
For every program the RTL must end with identical: 32 registers, all 65,536 memory words, retired-instruction count,
hardware loop-back count, final pc, and no trap. Programs: every isa/programs/*.nul (plain and optimized), plus random programs
(all ALU/shift/bitfield/select/multiply/dot/bit ops, byte-half-word loads and stores, indexed and post-increment access,
forward branches, nested hardware loops). A set of deliberate RTL bugs must each be caught.
Usage: python3 tools/cosim_nulcore.py [--random N] [--seed S] [--no-mutants]"""
import argparse, glob, os, pathlib, random, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isa"))
import nulisa as N, nulasm
M = 0xFFFFFFFF
RTL = ROOT / "rtl/nulcore.v"; TB = ROOT / "rtl/tb/tb_nulcore.v"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="nulcore_"))

def build(rtl_text=None, name="sim"):
    src = WORK / f"{name}.v"
    src.write_text(rtl_text if rtl_text is not None else RTL.read_text())
    out = WORK / f"{name}.vvp"
    r = subprocess.run(["iverilog", "-g2012", "-Wall", "-o", str(out), str(TB), str(src)], capture_output=True, text=True)
    if r.returncode or "error" in r.stderr.lower(): raise SystemExit(r.stderr)
    return out

def image(core):
    return [int.from_bytes(core.mem[4 * i:4 * i + 4], "little") for i in range(N.RAM_SIZE // 4)]

def run_rtl(vvp, words, data, tag):
    core0 = N.Core(words, data)
    memf, outf = WORK / f"{tag}.mem", WORK / f"{tag}.out"
    memf.write_text("\n".join(f"{w:08x}" for w in image(core0)) + "\n")
    subprocess.run(["vvp", str(vvp), f"+mem={memf}", f"+out={outf}", "+max=3000000"], check=True, capture_output=True, text=True)
    L = outf.read_text().split("\n")
    head = list(map(int, L[0].split()))
    regs = [int(x, 16) for x in L[1:33]]; mem = [int(x, 16) for x in L[33:33 + 65536]]
    return head, regs, mem

def run_iss(words, data):
    c = N.Core(words, data); n = c.run(3_000_000); return c, n

def compare(vvp, words, data, tag):
    """-> (ok, message)"""
    try: c, n = run_iss(words, data)
    except AssertionError as e: return None, f"iss: {e}"
    head, regs, mem = run_rtl(vvp, words, data, tag)
    retired, lb, trap, halted, pc = head
    msgs = []
    if retired != n: msgs.append(f"retired rtl={retired} iss={n}")
    if lb != c.loop_jumps: msgs.append(f"loopbacks rtl={lb} iss={c.loop_jumps}")
    if trap or not halted: msgs.append(f"trap={trap} halted={halted}")
    if pc != c.pc: msgs.append(f"pc rtl={pc:#x} iss={c.pc:#x}")
    bad = [i for i in range(32) if regs[i] != c.r[i]]
    if bad: msgs.append("regs " + ", ".join(f"r{i} rtl={regs[i]:#x} iss={c.r[i]:#x}" for i in bad[:4]))
    im = image(c); badm = [i for i in range(len(im)) if im[i] != mem[i]]
    if badm: msgs.append(f"mem {len(badm)} words differ, first at {N.BASE + 4 * badm[0]:#x} rtl={mem[badm[0]]:#x} iss={im[badm[0]]:#x}")
    return (not msgs), "; ".join(msgs) or f"{n} instructions, {lb} loop-backs"

# ------------------------------------------------------------------ random programs
R3 = "add sub and or xor andn orn slt sltu mul udiv sdiv urem srem".split()
RV = "lslv lsrv asrv rorv".split()
UN = "clz ctz popcnt bswap sextb sexth".split()
IM = "addi slti sltiu andi ori xori".split()

def rnd_text(rng, with_loops=True):
    L = []; lab = [0]
    dst = lambda: f"r{rng.randrange(1, 25)}"
    src = lambda: f"r{rng.randrange(0, 25)}"
    def newlab():
        lab[0] += 1; return f"L{lab[0]}"
    # random 32-bit values in r1..r24, memory bases in r27/r28/r29, loop counters r25/r26
    for r in range(1, 25):
        v = rng.getrandbits(32) if rng.random() < .7 else rng.choice([0, 1, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF, rng.randrange(0, 40)])
        L.append(f"li r{r}, {v}")
    L += ["li r29, 0x80010000", "li r27, 0x80012000", f"li r28, {4 * rng.randrange(0, 40)}"]
    def alu():
        k = rng.random()
        if k < .28:
            sft = f", {rng.choice(['lsl', 'lsr', 'asr', 'ror'])} {rng.randrange(32)}" if rng.random() < .5 else ""
            return f"{rng.choice(R3)} {dst()}, {src()}, {src()}{sft}"
        if k < .38: return f"{rng.choice(RV)} {dst()}, {src()}, {src()}"
        if k < .43: return f"{rng.choice(['padd8', 'psub8', 'paddsat8', 'pmax8'])} {dst()}, {src()}, {src()}"
        if k < .445: return f"phsum8 {dst()}, {src()}"
        if k < .46: return f"{rng.choice(['csel', 'madd', 'sdot4'])} {dst()}, {src()}, {src()}, {src()}"
        if k < .54: return f"{rng.choice(UN)} {dst()}, {src()}"
        if k < .62:
            lsb = rng.randrange(32); w = rng.randrange(1, 33 - lsb); return f"{rng.choice(['ubfx', 'sbfx'])} {dst()}, {src()}, {lsb}, {w}"
        if k < .74:
            m = rng.choice(IM); v = rng.randrange(-32768, 32768) if m in ("addi", "slti", "sltiu") else rng.randrange(65536)
            return f"{m} {dst()}, {src()}, {v}"
        if k < .78: return f"movhi {dst()}, {rng.randrange(65536)}"
        # memory (aligned, inside the 8 KiB data window)
        if rng.random() < .08: return f"{rng.choice(['cas', 'amoadd', 'amoswap'])} {dst()}, r29, {src()}"   # Za atomics on the first data word
        if rng.random() < .15:                    # Zmm: several registers at once (range inside r1..r24, base r29 or a balanced r27 push/pop pair)
            f0 = rng.randrange(1, 24); l0 = min(24, f0 + rng.randrange(0, 8)); f1 = rng.randrange(1, 24); l1 = f1 + (l0 - f0)
            if l1 > 24: f1, l1 = 1, 1 + (l0 - f0)
            k = rng.random()
            if k < .35: return f"stm r29, r{f0}, r{l0}"
            if k < .6: return f"ldm r29, r{f0}, r{l0}"
            if k < .8: return f"stm r27!, r{f0}, r{l0}\n    ldm r27!, r{f1}, r{l1}"
            return f"ldm r29, r{f0}, r{l0}"
        m = rng.choice(["lw", "lh", "lhu", "lb", "lbu", "sw", "sh", "sb", "lwx", "swx", "lwp", "swp"])
        sz = {"lw": 4, "sw": 4, "lh": 2, "lhu": 2, "sh": 2}.get(m, 1)
        if m in ("lwx", "swx"): return f"{m} {dst()}, [r29, r28, lsl {rng.randrange(0, 2)}]"
        if m in ("lwp", "swp"): return f"{m} {dst()}, [r27], {rng.choice([4, 8, -4, 0])}"
        return f"{m} {dst()}, [r29, #{sz * rng.randrange(0, 1000 // sz)}]"
    def body(n): return [alu() for _ in range(n)]
    i = 0
    while i < rng.randrange(18, 40):
        i += 1
        k = rng.random()
        if k < .55: L += body(rng.randrange(1, 4))
        elif k < .75:            # forward branch over a few instructions
            t = newlab(); br = rng.choice(["beq", "bne", "blt", "bge", "bltu", "bgeu"])
            k = rng.random()
            if k < .5: L.append(f"{br} {src()}, {src()}, {t}")
            elif k < .75: L.append(f"{rng.choice(['cbz', 'cbnz'])} {src()}, {t}")
            else:
                bi = rng.choice(["beqi", "bnei", "blti", "bgei", "bltui", "bgeui"]); u = bi.endswith("ui")
                L.append(f"{bi} {src()}, {rng.choice([0, 1, 255, 254, 127, 128] if u else [0, 1, -1, -128, 127, 5, -5])}, {t}")
            L += body(rng.randrange(1, 4)); L.append(f"{t}:")
        elif with_loops:
            cnt = rng.randrange(0, 5); e = newlab()
            L.append(f"li r25, {cnt}")
            if rng.random() < .5:   # nested: loop0 outer, loop1 inner (r25 and r26 are the counts)
                e0 = e; e1 = newlab(); c1 = rng.randrange(0, 4)
                L.append(f"li r26, {c1}"); L.append(f"loop0 r25, {e0}")
                L += body(rng.randrange(1, 3)); L.append(f"loop1 r26, {e1}")
                L += body(rng.randrange(1, 4)); L.append(f"{e1}:")
                if rng.random() < .6: L += body(rng.randrange(1, 3))
                L.append(f"{e0}:")
            else:
                L.append(f"loop{rng.randrange(2)} r25, {e}"); L += body(rng.randrange(1, 5)); L.append(f"{e}:")
    L.append("hlt")
    return "\n".join(x for x in L if x)

def rnd_prog(rng):
    return nulasm_assemble(rnd_text(rng))

def nulasm_assemble(text):
    words, items, labels = N.assemble(text)
    return words

# ------------------------------------------------------------------ mutants (each must make some test fail)
RTL_SKIP = {"priv_paging.nul"}      # paging needs a multi-cycle page walker; the single-cycle NUL-N1 core has none
MUTANTS = [
    ("cas writes even when the expectation fails", "wire        amo_st  = amo_ok && (fn4 != 4'd0 || cas_hit);", "wire        amo_st  = amo_ok;"),
    ("amoadd stores the old value", "(fn4 == 4'd1) ? dmem_rdata + rb : rb;", "(fn4 == 4'd1) ? dmem_rdata : rb;"),
    ("saturating add clamps high at 126", "? 8'h7F :", "? 8'h7E :"),
    ("horizontal sum zero-extends lanes", "{{24{pa0[7]}}, pa0} + {{24{pa1[7]}}, pa1} + {{24{pa2[7]}}, pa2} + {{24{pa3[7]}}, pa3}", "{24'b0, pa0} + {24'b0, pa1} + {24'b0, pa2} + {24'b0, pa3}"),
    ("stm write-back stores the wrong base", "rf[fs1] <= is_stm ? m_base : m_base + {24'b0, m_n, 2'b00};", "rf[fs1] <= is_stm ? ra : m_base + {24'b0, m_n, 2'b00};"),
    ("ldm write-back one word too far", "rf[fs1] <= is_stm ? m_base : m_base + {24'b0, m_n, 2'b00};", "rf[fs1] <= is_stm ? m_base : m_base + {24'b0, m_n, 2'b00} + 32'd4;"),
    ("timer ignores IE", "wire irq        = c_status[0] &&", "wire irq        = 1'b1 &&"),
    ("eret does not restore mode", "c_status <= {1'b0, c_status[3], 1'b1, c_status[1]};", "c_status <= {1'b0, c_status[2], 1'b1, c_status[1]};"),
    ("syscall saves its own address", "c_epc <= pc + 4; c_cause <= 32'd1;", "c_epc <= pc; c_cause <= 32'd1;"),
    ("user mode may use control registers", "wire priv_ill   = is_priv_op && (!c_status[2] || csr_bad);", "wire priv_ill   = is_priv_op && (csr_bad);"),
    ("loop count off by one", "if (n_lc1 > 1) begin", "if (n_lc1 > 2) begin"),
    ("outer loop not checked after inner finishes", "if (!jumped && n_lv0", "if (1'b0 && n_lv0"),
    ("clz counts from wrong end", "clz_v = 31 - i;", "clz_v = 30 - i;"),
    ("sdot4 treats bytes as unsigned", "wire signed [7:0] b0 = rb[7:0]", "wire [7:0] b0 = rb[7:0]"),
    ("sub becomes add", "4'd1: wr = ra - x;", "4'd1: wr = ra + x;"),
    ("slt unsigned", "4'd7: wr = {31'b0, sa < sx_};", "4'd7: wr = {31'b0, ra < x};"),
    ("asr is logical", "2'd2:    shifter = $signed(v) >>> n;", "2'd2:    shifter = v >> n;"),
    ("lh not sign extended", "6'h11: ld_v = {{16{rsh[15]}}, rsh[15:0]};", "6'h11: ld_v = {16'b0, rsh[15:0]};"),
    ("post-increment base not updated", "if (we_base) rf[fs1] <= base_new;", ""),
    ("bl links wrong address", "6'h29: begin wr_en = 1; wr = pc + 4; end", "6'h29: begin wr_en = 1; wr = pc + 8; end"),
    ("branch offset not scaled", "wire [31:0] boff = {{14{imm[15]}}, imm, 2'b00};", "wire [31:0] boff = {{16{imm[15]}}, imm};"),
    ("sbfx not sign extended", "wire [31:0] bf_s   = bf_u | ((bf_sh[bf_wm1]) ? ~bf_mask : 32'b0);", "wire [31:0] bf_s   = bf_u;"),
    ("csel inverted", "6'd0: wr = (rc != 0) ? ra : rb;", "6'd0: wr = (rc != 0) ? rb : ra;"),
    ("blti compares unsigned", "6'h32: bi_taken = ($signed(rd_v) < $signed(bimm_s));", "6'h32: bi_taken = (rd_v < bimm_s);"),
    ("beqi immediate not sign extended", "wire [31:0] bimm_s = {{24{inst[20]}}, inst[20:13]};", "wire [31:0] bimm_s = {24'b0, inst[20:13]};"),
    ("bgeui inverted sense", "6'h35: bi_taken = !(rd_v < bimm_u);", "6'h35: bi_taken = (rd_v < bimm_u);"),
    ("byte store lane ignored", "assign dmem_wdata = rd_v << {lane, 3'b000};", "assign dmem_wdata = rd_v;"),
]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--random", type=int, default=120); ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--no-mutants", action="store_true"); ap.add_argument("--only", help="run only mutants whose name contains this text"); a = ap.parse_args()
    fails = 0
    vvp = build()
    progs = []
    for p in sorted(glob.glob(str(ROOT / "isa/programs/*.nul"))) + sorted(glob.glob(str(ROOT / "isa/programs_ext/*.nul"))):
        if os.path.basename(p) in RTL_SKIP: print(f"  skip {os.path.basename(p)}: paging is not in the RTL yet"); continue
        nm = os.path.basename(p)[:-4]; text = open(p).read()
        for opt in (False, True):
            pr = nulasm.assemble(text, nm, optimize=opt); progs.append((f"{nm}{' -O' if opt else ''}", pr.words, pr.data))
    for nm, w, d in progs:
        ok, msg = compare(vvp, w, d, "p")
        print(f"  {nm:16s} {'ok  ' if ok else 'FAIL'} {msg}"); fails += not ok
    rng = random.Random(a.seed); good = skipped = 0; rnd = []
    while len(rnd) < a.random:
        t = rnd_text(rng)
        try: w = nulasm_assemble(t)
        except Exception: continue
        rnd.append((w, bytes(rng.getrandbits(8) for _ in range(0x3000))))   # random initial data window
    for k, (w, dat) in enumerate(rnd):
        ok, msg = compare(vvp, w, dat, "r")
        if ok is None: skipped += 1; continue
        good += ok
        if not ok: fails += 1; print(f"  random {k}: FAIL {msg}")
    print(f"  random programs: {good}/{a.random - skipped} identical ({skipped} skipped: reference simulator rejected them)")
    if not a.no_mutants:
        src = RTL.read_text(); caught = 0
        tests = [(nm, w, d) for nm, w, d in progs if nm in ("loops_nested", "dot_hw", "bits", "calls", "fib", "bsort", "bytesum", "priv_timer", "priv_illegal", "zmm_basic", "zp_basic", "za_basic", "kernel_rr_zmm")] + [(f"r{k}", w, dat) for k, (w, dat) in enumerate(rnd[:25])]
        for desc, old, new in [m for m in MUTANTS if not a.only or a.only in m[0]]:
            if src.count(old) != 1: print(f"  mutant '{desc}': pattern not found exactly once"); fails += 1; continue
            mv = build(src.replace(old, new), "mut")
            hit = False
            for nm, w, d in tests:
                ok, _ = compare(mv, w, d, "m")
                if ok is False: hit = True; break
            caught += hit; print(f"  mutant {desc:46s} {'caught' if hit else 'SURVIVED'}"); fails += not hit
        print(f"  mutants caught: {caught}/{len(MUTANTS)}")
    print("ALL OK" if not fails else f"{fails} FAILURE(S)")
    return fails

if __name__ == "__main__":
    try: sys.exit(1 if main() else 0)
    finally: shutil.rmtree(WORK, ignore_errors=True)
