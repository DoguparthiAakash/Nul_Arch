#!/usr/bin/env python3
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path.cwd()
UPSTREAM = ROOT / "build/riscv-tests"
ADAPTER = ROOT / "build/nul-rv32ui-adapter"
BIN = ROOT / "build/nul_core/Vnul_soc"
GCC = "riscv64-unknown-elf-gcc"
OBJCOPY = "riscv64-unknown-elf-objcopy"
TESTS = "simple add addi and andi auipc beq bge bgeu blt bltu bne fence_i jal jalr lb lbu lh lhu lw ld_st lui ma_data or ori sb sh sw st_ld sll slli slt slti sltiu sltu sra srai srl srli sub xor xori".split()

ADAPTER.mkdir(parents=True, exist_ok=True)
results = []
for name in TESTS:
    stem = ADAPTER / name
    src = UPSTREAM / "isa" / "rv32ui" / f"{name}.S"
    elf, raw, image, trace = (stem.with_suffix(s) for s in (".elf", ".bin", ".hex", ".csv"))
    march = "rv32i_zifencei" if name == "fence_i" else "rv32i"
    compile_result = subprocess.run([
        GCC, f"-march={march}", "-mabi=ilp32", "-nostdlib", "-nostartfiles", "-static",
        "-mcmodel=medany", "-fvisibility=hidden", "-Wl,--no-relax", "-Wl,--no-warn-rwx-segments",
        f"-Wl,-T,{ADAPTER / 'link.ld'}", f"-I{ADAPTER / 'include'}",
        f"-I{UPSTREAM / 'isa/macros/scalar'}", str(src), "-o", str(elf)
    ], text=True, capture_output=True)
    if compile_result.returncode:
        results.append((name, "FAIL", "compile: " + compile_result.stderr.strip().replace("\n", " | ")))
        continue
    extract = subprocess.run([OBJCOPY, "-O", "binary", str(elf), str(raw)], text=True, capture_output=True)
    if extract.returncode:
        results.append((name, "FAIL", "objcopy: " + extract.stderr.strip().replace("\n", " | ")))
        continue
    data = bytearray(raw.read_bytes())
    if len(data) < 0x200:
        data.extend(b"\x00" * (0x200 - len(data)))
    # The adapter's only startup instruction is the jump at PC 0. Fill its
    # wrong-path/padding region (including the data-only tohost words) with NOPs.
    for offset in range(4, 0x200, 4):
        data[offset:offset + 4] = b"\x13\x00\x00\x00"
    data.extend(b"\x00" * (-len(data) % 4))
    words = struct.unpack("<" + "I" * (len(data) // 4), data)
    image.write_text("".join(f"{word:08x}\n" for word in words), encoding="ascii")
    sim = subprocess.run([
        str(BIN), "--program", str(image), "--trace-out", str(trace),
        "--expect", "1", "--expect-illegal-count", "0", "--max-cycles", "30000"
    ], text=True, capture_output=True)
    output = (sim.stdout + sim.stderr).strip().replace("\n", " | ")
    status = "PASS" if sim.returncode == 0 else "FAIL"
    results.append((name, status, output))
    print(f"{status:4} rv32ui-{name}: {output}", flush=True)

failed = sum(status != "PASS" for _, status, _ in results)
summary = ["test,status,details"]
summary.extend(f"rv32ui-{name},{status},{detail}" for name, status, detail in results)
summary.append(f"TOTAL,{len(results)-failed} PASS,{failed} FAIL")
(ADAPTER / "results.csv").write_text("\n".join(summary) + "\n", encoding="utf-8")
print(f"RV32UI RESULT: {len(results)-failed}/{len(results)} PASS; {failed} FAIL")
sys.exit(1 if failed else 0)
