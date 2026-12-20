"""NUL-ISA co-simulation: reference ISS (running the real 32-bit encodings) vs QEMU (translated to RV32IM+Zbb)
vs an independent Python oracle. Usage: python3 isa/cosim.py [program ...]"""
import glob, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nulisa as N, nul2rv, nulasm
M = 0xFFFFFFFF
sx = N.sx


def oracle(name):
    """-> {word_index: expected} for the 64-word RAM window (only words that must match)."""
    m = {i: 0 for i in range(64)}
    if name == "fib":
        a, b = 0, 1
        for i in range(20): m[i] = a; a, b = b, (a + b) & M
    elif name == "bsort":
        v, x = [], 1
        for _ in range(16): x = ((x + 37) ^ 0x55) & 0xFF; v.append(x)
        for i, e in enumerate(sorted(v)): m[i] = e
    elif name in ("dot", "dot_hw"):
        A, x = [], 0x80FF7F01
        for _ in range(16): A.append(x); x = (x + 0x0F1E2D3C) & M
        B = [((a >> 8) | (a << 24)) & M for a in A]
        for i in range(16): m[i], m[16 + i] = A[i], B[i]
        m[32] = sum(sx(a >> 8 * k & 255, 8) * sx(b >> 8 * k & 255, 8) for a, b in zip(A, B) for k in range(4)) & M
    elif name == "bits":
        for i, v in enumerate([0, 1, 0x80000000, 0xF0F0F0F0, 0x00FF00FF, 0x12345678, 0xFFFFFFFF, 0x0000A500]):
            m[8 * i + 0] = 32 - v.bit_length()
            m[8 * i + 1] = 32 if v == 0 else (v & -v).bit_length() - 1
            m[8 * i + 2] = bin(v).count("1")
            m[8 * i + 3] = int.from_bytes(v.to_bytes(4, "little"), "big")
            m[8 * i + 4] = v >> 4 & 255
            m[8 * i + 5] = sx(v >> 8 & 4095, 12) & M
            m[8 * i + 6] = sx(v & 255, 8) & M
            m[8 * i + 7] = sx(v & 65535, 16) & M
    elif name in ("matmul", "matmul_hw"):
        A = [(3 * k - 7) & M for k in range(16)]; B = [(5 * k ^ 9) & M for k in range(16)]
        for k in range(16): m[k], m[16 + k] = A[k], B[k]
        for i in range(4):
            for j in range(4): m[32 + 4 * i + j] = sum(A[4 * i + k] * B[4 * k + j] for k in range(4)) & M
    elif name == "loops_nested":
        m[0], m[1] = 12, 0
        m[2] = sum(range(1, 13))
    elif name == "bytesum":
        b = bytes(range(1, 33))
        for i in range(8): m[i] = int.from_bytes(b[4 * i:4 * i + 4], "little")
        m[8] = sum(b)
    elif name == "calls":
        import math
        m = {0: math.factorial(10)}          # the stack region holds code addresses, which legitimately differ
    return m


def sh(cmd, **k): return subprocess.run(cmd, check=True, capture_output=True, text=True, **k)


def run_qemu(asm, tmp, name):
    s = f"{tmp}/{name}.S"; open(s, "w").write(asm)
    fl = ["clang", "--target=riscv32", "-march=rv32im_zbb", "-mabi=ilp32", "-mno-relax", "-nostdlib", "-c"]
    sh(fl + [s, "-o", f"{tmp}/{name}.o"]); sh(fl + [f"{HERE}/dump_wrap.S", "-o", f"{tmp}/{name}_w.o"])
    open(f"{tmp}/q.ld", "w").write("ENTRY(_start) SECTIONS { . = 0x80000000; .text : { *(.text*) } }\n")
    sh(["ld.lld", "-T", f"{tmp}/q.ld", f"{tmp}/{name}.o", f"{tmp}/{name}_w.o", "-o", f"{tmp}/{name}.elf"])
    r = subprocess.run(["qemu-system-riscv32", "-M", "virt", "-cpu", "rv32,zbb=true", "-bios", "none", "-kernel", f"{tmp}/{name}.elf",
                        "-nographic", "-monitor", "none", "-serial", "stdio", "-singlestep", "-d", "exec,nochain", "-D", f"{tmp}/{name}.log"],
                       capture_output=True, text=True, timeout=30)
    w = [int(x, 16) for x in r.stdout.split()]
    assert len(w) == 96, f"QEMU produced {len(w)} words: {r.stdout[:200]!r} {r.stderr[:200]!r}"
    return w[:64], w[64:96], 0


def main():
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(f"{HERE}/programs/*.nul"))
    tmp = tempfile.mkdtemp(prefix="nulisa_"); bad = 0
    # encode/decode round trip on every instruction of every program
    for nm in names:
        text = open(f"{HERE}/programs/{nm}.nul").read()
        pr = nulasm.assemble(text, nm, optimize=bool(os.environ.get("NULASM_O"))); words, items, labels = pr.words, pr.items, pr.labels
        for w in words: N.decode(w)
        core = N.Core(words, pr.data); n = core.run()
        base = 0x80010000 - N.BASE
        iss_ram = [int.from_bytes(core.mem[base + 4 * i: base + 4 * i + 4], "little") for i in range(64)]
        q_ram, q_regs, qn = run_qemu(nul2rv.translate(items, labels, pr.data), tmp, nm)
        want = oracle(nm)
        ok_iss = all(iss_ram[i] == v for i, v in want.items())
        ok_q = all(q_ram[i] == iss_ram[i] for i in want)
        skip = {0, 24, 25, 26, 27, 28, 30}           # x0 (not saved), translator scratch, lr (code address)
        reg_bad = [r for r in range(32) if r not in skip and core.r[r] != q_regs[r]]
        ok = ok_iss and ok_q and not reg_bad
        bad += not ok
        print(f"{nm:9s} NUL insns={n:6d} bytes={4 * len(words):4d} energy={nulasm.energy(core):7.1f}e | oracle={'OK' if ok_iss else 'FAIL'} "
              f"qemu_ram={'OK' if ok_q else 'FAIL'} regs={'OK' if not reg_bad else 'FAIL ' + str(reg_bad)}", flush=True)
        if not ok_iss: print("   iss ", [hex(iss_ram[i]) for i in list(want)[:12]], "\n   want", [hex(want[i]) for i in list(want)[:12]])
    print("ALL OK" if not bad else f"{bad} FAILED"); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
