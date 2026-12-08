"""Transistor budget for NXD-1 storage arrays + datapath building blocks.
Counts only. Bit-cell and ROM assumptions are stated; logic gate-equivalents
for control/pipeline are NOT estimated here (take them from synthesis)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import blocks as B

KIB = 1024 * 8  # bits per KiB
ARRAYS = [  # name, KiB, transistors per bit, assumption
    ("Boot ROM", 64, 1, "NOR ROM, 1T/bit programmed"),
    ("Private SRAM", 64, 6, "6T cell"),
    ("Shared SRAM", 64, 6, "6T cell"),
    ("NUL-D scratchpad", 32, 6, "6T cell"),
    ("I$ data array", 16, 6, "6T cell"),
    ("D$ data array", 16, 6, "6T cell"),
    ("NUL-D operand buffer", 8, 6, "6T cell"),
]


def table():
    rows, total = [], 0
    for name, kib, tpb, note in ARRAYS:
        t = kib * KIB * tpb
        rows.append((name, kib, kib * KIB, tpb, t, note))
        total += t
    return rows, total


def datapath():
    out = [("64-bit ripple adder", B.ripple_adder(64).count),
           ("64-bit ALU (AND/OR/XOR/ADD)", B.alu(64).count),
           ("64-bit Kogge-Stone adder", B.prefix_adder(64).count),
           ("64x64 -> 128 array multiplier", B.array_multiplier(64).count),
           ("64-bit barrel shifter (left)", B.barrel_shift_left(64).count),
           ("64-bit equality comparator", B.equal_comparator(64).count),
           ("64-bit enable register", B.enable_register(64).count),
           ("32x64 flop register file", B.register_file(32, 64).count)]
    return out


if __name__ == "__main__":
    rows, total = table()
    print("| Array | KiB | bits | T/bit | transistors | assumption |\n|---|---:|---:|---:|---:|---|")
    for r in rows:
        print(f"| {r[0]} | {r[1]} | {r[2]:,} | {r[3]} | {r[4]:,} | {r[5]} |")
    print(f"| **Total** | | | | **{total:,}** | |")
    print()
    for n, c in datapath():
        print(f"| {n} | {c:,} |")
