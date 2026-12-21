#!/usr/bin/env python3
"""Verify the browser gate-level model (site/public/assets/chipcore.js + chipdata.json) three ways:
  1. JS RV-lite assembler vs clang (riscv32) machine words, for every example in chip_examples.json
  2. JS gate-level simulation of the real synthesized netlist vs Icarus Verilog simulation of rtl/ (nxd0_top), cycle by cycle
     (pc, GPIO, debug register port, cycle counter, RAM words) for every example and for random programs
  3. mutation checks: damaging one cell function or one flop enable in the data must make step 2 fail.
Run:  python3 tools/test_chipcore.py"""
import json, os, pathlib, random, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNNER = ROOT / "site/chip_node_runner.js"
EX = json.loads((ROOT / "site/public/assets/chip_examples.json").read_text())
WORK = pathlib.Path(tempfile.mkdtemp(prefix="chiptest_"))
fails = 0

def node(job, env=None):
    r = subprocess.run(["node", str(RUNNER)], input=json.dumps(job), capture_output=True, text=True, env=env)
    if r.returncode: raise SystemExit("node failed: " + r.stderr)
    return json.loads(r.stdout)

# ---------------------------------------------------------------- 1. assembler vs clang
def clang_words(src):
    s = WORK / "a.s"; s.write_text(".text\n" + src)
    r = subprocess.run(["clang", "--target=riscv32", "-march=rv32i", "-mabi=ilp32", "-mno-relax", "-c", str(s), "-o", str(WORK / "a.o")], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[:600])
    subprocess.run(["llvm-objcopy", "-O", "binary", "--only-section=.text", str(WORK / "a.o"), str(WORK / "a.bin")], check=True)
    b = (WORK / "a.bin").read_bytes()
    return [int.from_bytes(b[i:i + 4], "little") for i in range(0, len(b), 4)]

def test_asm():
    global fails
    res = node([{"src": e["src"]} for e in EX])
    for e, r in zip(EX, res):
        ref = clang_words(e["src"])
        ok = r.get("words") == ref
        print(f"  asm  {e['id']:9s} {len(ref):3d} words  {'ok' if ok else 'MISMATCH'}")
        if not ok:
            fails += 1; print("     js   ", r); print("     clang", [hex(x) for x in ref])
    # extra encodings (all formats, edge immediates, negative offsets), compared to clang
    extra = """
add x1,x2,x3
sub x7,x6,x5
and x1,x1,x1
or x4,x5,x6
xor x0,x1,x2
addi x3,x4,-2048
addi x3,x4,2047
andi x1,x2,-1
ori x1,x2,0x7f
xori x5,x5,-1
lw x1,-4(x2)
lw x7,2044(x0)
sw x1,-8(x2)
sw x3,2047(x4)
lui x1,0x12345
lui x2,0xfffff
Lone: beq x1,x2,Lone
bne x1,x2,Lone
blt x3,x4,Ltwo
bge x3,x4,Ltwo
bltu x5,x6,Ltwo
bgeu x5,x6,Ltwo
Ltwo: jal x1,Lone
jal x0,Lthree
Lthree: jalr x1,-4(x2)
jalr x0,0(x1)
li x1,300
li x2,-5
li x3,0x12345
li x4,-100000
nop
mv x1,x2
not x1,x2
neg x1,x2
ret
.word 0xdeadbeef
"""
    r = node([{"src": extra}])[0]; ref = clang_words(extra)
    ok = r.get("words") == ref
    print(f"  asm  {'all formats':9s} {len(ref):3d} words  {'ok' if ok else 'MISMATCH'}")
    if not ok:
        fails += 1
        if "words" in r:
            for i, (a, b) in enumerate(zip(r["words"], ref)):
                if a != b: print("     first diff at word", i, hex(a), hex(b)); break
        else: print("    ", r)

# ---------------------------------------------------------------- 2. gate sim vs Icarus
TB = r"""
module tb;
  reg clk = 0, rst = 1; reg [2:0] sel = 0; wire [7:0] pc, dbg, gpio; integer c, i, N;
  nxd0_top #(.XLEN(8)) dut(.clk(clk), .rst(rst), .dbg_sel(sel), .pc(pc), .dbg_reg(dbg), .gpio_out(gpio));
  initial begin
    if (!$value$plusargs("N=%d", N)) N = 100;
    for (i = 0; i < 32; i = i + 1) dut.soc.ram[i] = 0;
    for (i = 0; i < 8; i = i + 1) dut.soc.core.rf[i] = 0;   // power-up state is undefined in silicon; both models start from 0
    for (c = 0; c < N; c = c + 1) begin
      rst = (c < 2); sel = c & 7; #1;
      clk = 1; #1;
      $display("%0d %0d %0d %0d %0d %0d", pc, gpio, dbg, dut.soc.cyc, dut.soc.ram[0], dut.soc.ram[1]);
      clk = 0; #1;
    end
    $finish;
  end
endmodule
"""
(WORK / "tb.v").write_text(TB)
subprocess.run(["iverilog", "-g2012", "-o", str(WORK / "sim.vvp"), str(WORK / "tb.v"), *(str(ROOT / "rtl" / f) for f in ("nxd0_top.v", "nxd0_soc.v", "nulmini.v"))], check=True)

def icarus(words, n):
    (WORK / "prog.hex").write_text("\n".join(f"{(words[i] if i < len(words) else 0):08x}" for i in range(64)) + "\n")
    r = subprocess.run(["vvp", str(WORK / "sim.vvp"), f"+N={n}"], capture_output=True, text=True, cwd=WORK)
    rows = [list(map(int, l.split())) for l in r.stdout.splitlines() if re.fullmatch(r"[0-9 ]+", l.strip() or "x")]
    if len(rows) != n: raise SystemExit(f"icarus produced {len(rows)} rows (X values?) for {n} cycles\n" + r.stdout[:300])
    return rows

def compare(label, words, n=300, env=None, quiet=False, expect_fail=False):
    global fails
    ref = icarus(words, n); js = node([{"words": words, "cycles": n}], env)[0]["trace"]
    bad = next((i for i in range(min(len(ref), len(js))) if ref[i] != js[i]), None)
    ok = bad is None and len(ref) == len(js) == n
    if not quiet: print(f"  gate {label:24s} {n} cycles  {'identical' if ok else 'DIFFERS at cycle ' + str(bad)}")
    if not ok and not expect_fail:
        fails += 1
        if bad is not None: print("     rtl", ref[bad], "\n     gate", js[bad])
    return ok

def rnd_prog(rng):
    def R(): return rng.randrange(8)
    w = []
    for _ in range(rng.randrange(20, 64)):
        k = rng.random()
        if k < .25: f3, f7 = rng.choice([(0, 0), (0, 0x20), (7, 0), (6, 0), (4, 0)]); w.append((f7 << 25) | (R() << 20) | (R() << 15) | (f3 << 12) | (R() << 7) | 0x33)
        elif k < .45: w.append(((rng.randrange(-40, 40) & 0xfff) << 20) | (R() << 15) | (rng.choice([0, 7, 6, 4]) << 12) | (R() << 7) | 0x13)
        elif k < .55: o = rng.choice([0, 4, 8, 12, 124, 128, 132, 136, 140, rng.randrange(0, 256)]); w.append(((o & 0xfff) << 20) | (R() << 15) | (2 << 12) | (R() << 7) | 0x03)
        elif k < .65: o = rng.choice([0, 4, 8, 12, 124, 128, 132, rng.randrange(0, 256)]); w.append((((o >> 5) & 0x7f) << 25) | (R() << 20) | (R() << 15) | (2 << 12) | ((o & 31) << 7) | 0x23)
        elif k < .8:
            im = rng.choice([4, 8, 12, 16, -4, -8, 20]); f3 = rng.choice([0, 1, 4, 5, 6, 7])
            w.append((((im >> 12) & 1) << 31) | (((im >> 5) & 0x3f) << 25) | (R() << 20) | (R() << 15) | (f3 << 12) | (((im >> 1) & 15) << 8) | (((im >> 11) & 1) << 7) | 0x63)
        elif k < .86: w.append((rng.randrange(0, 1 << 20) << 12) | (R() << 7) | 0x37)
        elif k < .92:
            im = rng.choice([4, 8, 12, -4, -8, 16]); w.append((((im >> 20) & 1) << 31) | (((im >> 1) & 0x3ff) << 21) | (((im >> 11) & 1) << 20) | (R() << 7) | 0x6f)
        elif k < .96: w.append(((rng.randrange(-8, 8) & 0xfff) << 20) | (R() << 15) | (R() << 7) | 0x67)
        else: w.append(rng.getrandbits(32))   # arbitrary word: unimplemented encodings must behave the same in RTL and netlist
    return w

def test_gate():
    res = node([{"src": e["src"]} for e in EX])
    for e, r in zip(EX, res): compare(e["id"], r["words"], 400)
    boot = [int(l, 16) for l in (ROOT / "prototype/prog.hex").read_text().split()]
    compare("boot ROM prog.hex", boot, 400)
    rng = random.Random(20261221)
    ok = 0
    for k in range(80):
        if compare(f"random {k}", rnd_prog(rng), 250, quiet=True): ok += 1
    print(f"  gate random programs: {ok}/80 identical over 250 cycles each")

# ---------------------------------------------------------------- 3. mutation checks
def test_mutants():
    global fails
    d = json.loads((ROOT / "site/public/assets/chipdata.json").read_text())
    good = (ROOT / "site/public/assets/chipdata.json")
    backup = good.read_text()
    rng = random.Random(7); n_caught = 0; tries = 12
    words = [int(l, 16) for l in (ROOT / "prototype/prog.hex").read_text().split()]
    sums = node([{"src": EX[4]["src"]}])[0]["words"]
    try:
        for t in range(tries):
            m = json.loads(backup)
            if t % 4 == 3:
                f = rng.choice(m["flops"]); f[2] = -1          # remove a flop enable (becomes always-load)
                desc = "flop enable removed"
            else:
                e = rng.choice(m["expr"]); e[1] = e[1].replace("&", "|", 1) if "&" in e[1] else e[1].replace("|", "&", 1) if "|" in e[1] else e[1].replace("!", "", 1)
                desc = "cell function altered"
            good.write_text(json.dumps(m))
            caught = any(not compare("m", w, 300, quiet=True, expect_fail=True) for w in (sums, words, rnd_prog(rng), rnd_prog(rng), rnd_prog(rng), rnd_prog(rng)))
            n_caught += caught
    finally:
        good.write_text(backup)
    print(f"  mutants caught: {n_caught}/{tries}")
    if n_caught < tries - 2: fails += 1; print("  too many surviving mutants (weak test)")

if __name__ == "__main__":
    try:
        print("assembler vs clang"); test_asm()
        print("gate-level JS vs RTL (Icarus)"); test_gate()
        print("mutation checks"); test_mutants()
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    print("ALL OK" if not fails else f"{fails} FAILURE(S)")
    sys.exit(1 if fails else 0)
