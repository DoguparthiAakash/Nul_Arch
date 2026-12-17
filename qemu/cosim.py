"""Three-way check of NUL-mini rev 3 against QEMU and a Python oracle.

For each kernel (qemu/kernels/*.S, written in the NUL-mini subset, a valid RV32I program):
  1. build a NUL image (loaded at 0) and a QEMU image (loaded at 0x80000000) from the same source;
  2. run the NUL image on rtl/nulmini.v (XLEN=32, Yosys CXXRTL, cycle-accurate RTL, zero-delay);
  3. run the QEMU image on qemu-system-riscv32 -M virt (functional emulation, real RV32I decoder);
  4. compare final RAM words and registers x1..x6 across RTL, QEMU and an independent Python oracle,
     and compare retired-instruction counts (QEMU trace vs RTL cycles; the core is single-cycle).
Needs: qemu-system-riscv32, clang + ld.lld + llvm-objcopy/nm, g++, pip install yowasp-yosys.
Usage: python3 qemu/cosim.py [kernel ...]
"""
import glob, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import yowasp_yosys
INC = os.path.join(os.path.dirname(yowasp_yosys.__file__), "share/include/backends/cxxrtl/runtime")
CC = ["clang", "--target=riscv32", "-march=rv32i", "-mabi=ilp32", "-mno-relax", "-nostdlib", "-c"]
M32 = 0xFFFFFFFF


def oracle(name):
    """Independent expected results: (RAM words 0..31, [x1..x6] or None to skip regs)."""
    m = [0] * 32
    if name == "fib":
        a, b = 0, 1
        for i in range(20):
            m[i] = a; a, b = b, (a + b) & M32
    elif name == "checksum":
        v = [(3 + 7 * i) for i in range(16)]
        m[:16] = v; x = 0
        for e in v: x ^= e
        m[16], m[17] = x, sum(v) & M32
    elif name == "bsort":
        v, x = [], 1
        for _ in range(16):
            x = ((x + 37) ^ 0x55) & 0xFF; v.append(x)
        m[:16] = sorted(v)
    elif name == "gcd":
        import math
        for i, (a, b) in enumerate([(48, 18), (17, 5), (100, 75), (81, 27), (7, 7), (1000, 462)]):
            m[i] = math.gcd(a, b)
    elif name == "mulloop":
        for i, (a, b) in enumerate([(3, 4), (12, 13), (25, 9), (100, 7), (0, 5), (31, 31), (64, 2), (255, 3)]):
            m[i] = a * b
    elif name == "primes":
        pr = [n for n in range(2, 100) if all(n % d for d in range(2, n))]
        m[0], m[1] = len(pr), pr[-1]
    elif name == "calls":
        m[0] = sum(i * i for i in range(1, 9))
    return m


def sh(cmd, **k):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **k)


def build(name, tmp, qemu):
    o = f"{tmp}/{name}_{'q' if qemu else 'n'}"
    flags = ["-DQEMU"] if qemu else []
    sh(CC + flags + [f"{HERE}/kernels/{name}.S", "-o", o + "_k.o"])
    sh(CC + [f"{HERE}/{'qemu' if qemu else 'nul'}_wrap.S", "-o", o + "_w.o"])
    sh(["ld.lld", "-T", f"{HERE}/{'qemu' if qemu else 'nul'}.ld", o + "_k.o", o + "_w.o", "-o", o + ".elf"])
    syms = {l.split()[2]: int(l.split()[0], 16) for l in sh(["llvm-nm", o + ".elf"]).stdout.splitlines() if len(l.split()) == 3}
    return o + ".elf", syms


DRIVER = r'''
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include "core.cc"
int main(int argc, char** argv) {
  unsigned done = strtoul(argv[1], 0, 0), maxc = atoi(argv[2]);
  unsigned rom[256] = {0}, ram[64] = {0};
  { std::ifstream f("prog.hex"); for (int i = 0; i < 256 && (f >> std::hex >> rom[i]); i++) {} }
  cxxrtl_design::p_nulmini top;
  auto drive = [&]() {
    top.p_inst.set<unsigned>(rom[(top.p_pc.get<unsigned>() >> 2) & 255]); top.step();
    top.p_dmem__rdata.set<unsigned>(ram[(top.p_dmem__addr.get<unsigned>() >> 2) & 63]); top.step();
  };
  auto tick = [&]() {
    top.p_clk.set<bool>(false); drive();
    bool we = top.p_dmem__we.get<bool>();
    unsigned a = (top.p_dmem__addr.get<unsigned>() >> 2) & 63, d = top.p_dmem__wdata.get<unsigned>();
    top.p_clk.set<bool>(true); top.step();
    if (we) ram[a] = d;
    drive();
  };
  top.p_clk.set<bool>(false); top.p_rst.set<bool>(true); drive();
  tick(); top.p_rst.set<bool>(false); drive();
  unsigned c = 0;
  while (top.p_pc.get<unsigned>() != done && c < maxc) { tick(); c++; }
  printf("CYCLES %u PC %u\n", c, top.p_pc.get<unsigned>());
  for (int r = 1; r <= 6; r++) { top.p_dbg__sel.set<unsigned>(r); top.step(); printf("%08x\n", top.p_dbg__reg.get<unsigned>()); }
  for (int i = 0; i < 32; i++) printf("%08x\n", ram[i]);
  return 0;
}
'''


def run_rtl(name, elf, syms, tmp):
    raw = f"{tmp}/{name}.bin"
    sh(["llvm-objcopy", "-O", "binary", elf, raw])
    data = open(raw, "rb").read(); data += b"\0" * (-len(data) % 4)
    d = f"{tmp}/rtl_{name}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/prog.hex", "w").write("\n".join(f"{int.from_bytes(data[i:i+4], 'little'):08x}" for i in range(0, len(data), 4)) + "\n")
    open(f"{d}/drv.cc", "w").write(DRIVER)
    core = f"{tmp}/core.cc"
    if not os.path.exists(core):
        lib = os.environ.get("GATE_LIB")    # set to a SKY130 liberty file to simulate the synthesized netlist instead
        if lib:
            import shutil; shutil.copy(lib, f"{tmp}/cells.lib")
            sh(["yowasp-yosys", "-q", "-p", "read_liberty -ignore_miss_func cells.lib; proc; write_verilog -noattr cells.v"], cwd=tmp)
            ys = f"read_verilog cells.v; read_verilog {ROOT}/prototype/synth_nulmini_32.v; hierarchy -top nulmini; proc; flatten; opt; write_cxxrtl -header core.cc"
        else:
            ys = f"read_verilog {ROOT}/rtl/nulmini.v; chparam -set XLEN 32 nulmini; hierarchy -top nulmini; proc; flatten; write_cxxrtl -header core.cc"
        sh(["yowasp-yosys", "-p", ys], cwd=tmp)
    sh(["g++", "-std=c++17", "-O1", f"-I{INC}", f"-I{tmp}", f"{d}/drv.cc", "-o", f"{d}/sim"])
    out = sh([f"{d}/sim", str(syms["kernel_done"]), "200000"], cwd=d).stdout.split("\n")
    m = re.match(r"CYCLES (\d+) PC (\d+)", out[0])
    cyc, pc = int(m[1]), int(m[2])
    vals = [int(x, 16) for x in out[1:39]]
    return cyc, pc == syms["kernel_done"], vals[6:], vals[:6]   # ram, regs


def run_qemu(name, elf, syms, tmp):
    log = f"{tmp}/{name}.qlog"
    r = subprocess.run(["qemu-system-riscv32", "-M", "virt", "-bios", "none", "-kernel", elf, "-nographic", "-monitor", "none",
                        "-serial", "stdio", "-singlestep", "-d", "exec,nochain", "-D", log],
                       capture_output=True, text=True, timeout=120)
    words = [int(w, 16) for w in r.stdout.split()]
    lo, hi = 0x80000000, syms["kernel_done"]
    n = 0
    for l in open(log):
        m = re.search(r"\[[0-9a-f]+/([0-9a-f]+)/", l)
        if m and lo <= int(m[1], 16) < hi:
            n += 1
    return n, words[:32], words[32:38]


def main():
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-2] for p in glob.glob(f"{HERE}/kernels/*.S"))
    tmp = tempfile.mkdtemp(prefix="nulq_")
    rows, bad = [], 0
    for nm in names:
        nelf, nsyms = build(nm, tmp, False)
        qelf, qsyms = build(nm, tmp, True)
        cyc, parked, rram, rregs = run_rtl(nm, nelf, nsyms, tmp)
        qn, qram, qregs = run_qemu(nm, qelf, qsyms, tmp)
        want = oracle(nm)
        ok_ram = rram == qram == want
        ok_regs = rregs == qregs
        ok_cnt = qn == cyc
        ok = ok_ram and ok_regs and ok_cnt and parked
        bad += not ok
        rows.append({"kernel": nm, "static_insns": (nsyms["kernel_done"]) // 4, "dyn_insns_qemu": qn, "rtl_cycles": cyc,
                     "ram_match_rtl_qemu_oracle": ok_ram, "regs_match_rtl_qemu": ok_regs, "count_match": ok_cnt})
        print(f"{nm:9s} insns(QEMU)={qn:6d} cycles(RTL)={cyc:6d} ram={'OK' if ok_ram else 'FAIL'} regs={'OK' if ok_regs else 'FAIL'} "
              f"count={'OK' if ok_cnt else 'FAIL'}", flush=True)
        if not ok and not ok_ram:
            print("  rtl ", [hex(x) for x in rram[:20]]); print("  qemu", [hex(x) for x in qram[:20]]); print("  want", [hex(x) for x in want[:20]])
    json.dump(rows, open(f"{HERE}/results.json", "w"), indent=1)
    print("ALL OK" if not bad else f"{bad} kernel(s) FAILED")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
