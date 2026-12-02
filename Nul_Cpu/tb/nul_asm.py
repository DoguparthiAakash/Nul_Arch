#!/usr/bin/env python3
"""Small two-pass assembler for the NUL CISC V0 directed test program."""
from __future__ import annotations

import re
import sys
from pathlib import Path


REG = re.compile(r"R([0-7])$", re.IGNORECASE)
MEM = re.compile(r"\[\s*(R[0-7])\s*(?:([+-])\s*(0x[0-9a-f]+|\d+))?\s*\]$", re.IGNORECASE)
IDX_MEM = re.compile(
    r"\[\s*(R[0-7])\s*\+\s*(R[0-7])\s*(?:<<\s*([0-3]))?"
    r"\s*(?:([+-])\s*(0x[0-9a-f]+|\d+))?\s*\]$",
    re.IGNORECASE,
)
CONDITIONS = {"EQ": 0, "NE": 1, "LT": 2, "GE": 3, "LTU": 4, "GEU": 5, "GT": 6, "LE": 7}
ALU_OPS = {"ADD": 0x20, "SUB": 0x21, "AND": 0x22, "OR": 0x23,
           "XOR": 0x24, "CMP": 0x25, "SHL": 0x26, "SHR": 0x27, "SAR": 0x28}
RMEM_OPS = {"ADD": 0, "SUB": 1, "AND": 2, "OR": 3,
            "XOR": 4, "SHL": 5, "SHR": 6, "SAR": 7}
LOADS = {"LDB": 0x30, "LDH": 0x31, "LDW": 0x32, "LDBU": 0x33, "LDHU": 0x34}
STORES = {"STB": 0x38, "STH": 0x39, "STW": 0x3A}
TWO_WORD_OPS = {"LDIL", "CMPBRL"}


def number(text: str) -> int:
    return int(text, 0)


def reg(text: str) -> int:
    match = REG.fullmatch(text.strip())
    if not match:
        raise ValueError(f"expected R0..R7, got {text!r}")
    return int(match.group(1))


def memory(text: str) -> tuple[int, int]:
    match = MEM.fullmatch(text.strip())
    if not match:
        raise ValueError(f"expected [Rbase+displacement], got {text!r}")
    displacement = number(match.group(3)) if match.group(3) else 0
    if match.group(2) == "-":
        displacement = -displacement
    if not -4096 <= displacement <= 4095:
        raise ValueError("memory displacement must fit signed 13 bits")
    return reg(match.group(1)), displacement


def indexed_memory(text: str) -> tuple[int, int, int, int]:
    match = IDX_MEM.fullmatch(text.strip())
    if not match:
        raise ValueError(
            f"expected [Rbase+Rindex<<scale+displacement], got {text!r}"
        )
    base = reg(match.group(1))
    index = reg(match.group(2))
    scale = int(match.group(3)) if match.group(3) else 0
    displacement = number(match.group(5)) if match.group(5) else 0
    if match.group(4) == "-":
        displacement = -displacement
    if not -4096 <= displacement <= 4095:
        raise ValueError("indexed displacement must fit signed 13 bits")
    return base, index, scale, displacement


def parse(path: Path):
    instructions = []
    labels = {}
    pc_words = 0
    for line_no, raw in enumerate(path.read_text().splitlines(), 1):
        text = raw.split(";", 1)[0].split("#", 1)[0].strip()
        if not text:
            continue
        if ":" in text:
            label, text = text.split(":", 1)
            label = label.strip()
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", label):
                raise ValueError(f"{path}:{line_no}: invalid label {label!r}")
            if label in labels:
                raise ValueError(f"{path}:{line_no}: duplicate label {label}")
            labels[label] = pc_words * 4
            text = text.strip()
            if not text:
                continue
        parts = text.split(None, 1)
        mnemonic = parts[0].upper()
        operands = [item.strip() for item in parts[1].split(",")] if len(parts) > 1 else []
        words = 2 if mnemonic in TWO_WORD_OPS else 1
        instructions.append((line_no, pc_words * 4, mnemonic, operands))
        pc_words += words
    return instructions, labels


def assemble(path: Path) -> list[int]:
    instructions, labels = parse(path)
    output = []
    for line_no, pc, op, args in instructions:
        try:
            if op == "NOP":
                word = 0
            elif op == ".WORD":
                word = number(args[0])
                if not 0 <= word <= 0xFFFFFFFF:
                    raise ValueError(".word value must fit 32 bits")
            elif op == "HALT":
                word = 0x01000000
            elif op == "LDI":
                destination, immediate = reg(args[0]), number(args[1])
                if not -(1 << 20) <= immediate < (1 << 20):
                    raise ValueError("LDI immediate must fit signed 21 bits; use LDIL otherwise")
                word = (0x10 << 24) | (destination << 21) | (immediate & 0x1FFFFF)
            elif op == "LDIL":
                destination, immediate = reg(args[0]), number(args[1])
                if not -(1 << 31) <= immediate < (1 << 32):
                    raise ValueError("LDIL value must fit 32 bits")
                word = (0x11 << 24) | (destination << 21)
                output.extend((word, immediate & 0xFFFFFFFF))
                continue
            elif op == "MOV":
                word = (0x12 << 24) | (reg(args[0]) << 21) | (reg(args[1]) << 18)
            elif op in ALU_OPS:
                destination = reg(args[0])
                source = args[1].strip()
                opcode = ALU_OPS[op]
                if REG.fullmatch(source):
                    word = (opcode << 24) | (destination << 21) | (reg(source) << 15)
                elif source.startswith("["):
                    base, displacement = memory(source)
                    word = (opcode << 24) | (destination << 21) | (base << 18) | (2 << 13) | (displacement & 0x1FFF)
                else:
                    immediate = number(source)
                    if not -4096 <= immediate <= 4095:
                        raise ValueError("ALU immediate must fit signed 13 bits")
                    word = (opcode << 24) | (destination << 21) | (1 << 13) | (immediate & 0x1FFF)
            elif op in LOADS:
                destination = reg(args[0])
                base, displacement = memory(args[1])
                word = (LOADS[op] << 24) | (destination << 21) | (base << 18) | (displacement & 0x1FFF)
            elif op in STORES:
                source = reg(args[0])
                base, displacement = memory(args[1])
                word = (STORES[op] << 24) | (source << 21) | (base << 18) | (displacement & 0x1FFF)
            elif op == "ADDM":
                base, displacement = memory(args[0])
                source = reg(args[1])
                word = (0x3B << 24) | (source << 21) | (base << 18) | (displacement & 0x1FFF)
            elif op == "JMP" or op == "CALL":
                target = labels[args[0]]
                offset = (target - pc) // 4
                if target % 4 or not -(1 << 23) <= offset < (1 << 23):
                    raise ValueError("relative target out of range")
                word = ((0x40 if op == "JMP" else 0x48) << 24) | (offset & 0xFFFFFF)
            elif op == "JCC":
                condition = CONDITIONS[args[0].upper()]
                target = labels[args[1]]
                offset = (target - pc) // 4
                if target % 4 or not -(1 << 19) <= offset < (1 << 19):
                    raise ValueError("conditional target out of range")
                word = (0x41 << 24) | (condition << 20) | (offset & 0xFFFFF)
            elif op == "RET":
                word = 0x49000000
            elif op == "PUSH":
                word = (0x4A << 24) | (reg(args[0]) << 21)
            elif op == "POP":
                word = (0x4B << 24) | (reg(args[0]) << 21)
            elif op == "CMPBR":
                condition = CONDITIONS[args[0].upper()]
                destination = reg(args[1])
                source = reg(args[2])
                target = labels[args[3]]
                offset = (target - pc) // 4
                if target % 4 or not -(1 << 13) <= offset < (1 << 13):
                    raise ValueError("CMPBR target out of range")
                word = ((0x50 << 24) | (destination << 21) | (source << 18) |
                        (condition << 14) | (offset & 0x3FFF))
            elif op == "CMPBRL":
                condition = CONDITIONS[args[0].upper()]
                destination = reg(args[1])
                source = reg(args[2])
                target = labels[args[3]]
                offset = (target - pc) // 4
                if target % 4 or not -(1 << 31) <= offset < (1 << 31):
                    raise ValueError("CMPBRL target out of range")
                word = ((0x51 << 24) | (destination << 21) | (source << 18) |
                        (condition << 14))
                output.extend((word, offset & 0xFFFFFFFF))
                continue
            elif op == "LDWX":
                destination = reg(args[0])
                base, index, scale, displacement = indexed_memory(args[1])
                word = ((0x52 << 24) | (destination << 21) | (base << 18) |
                        (index << 15) | (scale << 13) | (displacement & 0x1FFF))
            elif op == "STWX":
                source = reg(args[0])
                base, index, scale, displacement = indexed_memory(args[1])
                word = ((0x53 << 24) | (source << 21) | (base << 18) |
                        (index << 15) | (scale << 13) | (displacement & 0x1FFF))
            elif op == "RMEM":
                selector = RMEM_OPS[args[0].upper()]
                base, displacement = memory(args[1])
                source = reg(args[2])
                word = ((0x54 << 24) | (selector << 20) | (base << 17) |
                        (source << 14) | (displacement & 0x1FFF))
            elif op == "LEA":
                destination = reg(args[0])
                base, displacement = memory(args[1])
                word = ((0x55 << 24) | (destination << 21) | (base << 18) |
                        (displacement & 0x1FFF))
            elif op == "CMOV":
                condition = CONDITIONS[args[0].upper()]
                destination = reg(args[1])
                source = args[2].strip()
                word = (0x56 << 24) | (destination << 21) | (condition << 14)
                if REG.fullmatch(source):
                    word |= reg(source) << 18
                else:
                    immediate = number(source)
                    if not -4096 <= immediate <= 4095:
                        raise ValueError("CMOV immediate must fit signed 13 bits")
                    word |= (1 << 13) | (immediate & 0x1FFF)
            else:
                raise ValueError(f"unsupported mnemonic {op}")
            output.append(word)
        except (IndexError, KeyError, ValueError) as error:
            raise ValueError(f"{path}:{line_no}: {error}") from error
    return output


def main() -> int:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Nul_Cpu/tb/programs/smoke.nul")
    destination = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("build/nul_smoke.hex")
    words = assemble(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(f"{word:08x}\n" for word in words))
    print(f"assembled {len(words)} words: {source} -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
