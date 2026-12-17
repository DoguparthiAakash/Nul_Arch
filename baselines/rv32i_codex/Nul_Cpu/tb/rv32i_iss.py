#!/usr/bin/env python3
"""Small RV32I reference interpreter and RTL WB trace comparator."""

import argparse
import csv
import json
from pathlib import Path

MASK32 = 0xFFFF_FFFF
NOP = 0x0000_0013
EBREAK = 0x0010_0073
TOHOST_ADDR = 0x100
MEM_WORDS = 2048
TRACE_FIELDS = (
    "pc", "instr", "rd", "rd_val", "reg_write", "mem_valid",
    "mem_write", "mem_be", "mem_addr", "mem_data",
)


def u32(value):
    return value & MASK32


def sext(value, bits):
    sign = 1 << (bits - 1)
    return (value ^ sign) - sign


def read_hex_program(path):
    words = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].split(";", 1)[0]
        for token in line.split():
            value = int(token, 16)
            if not 0 <= value <= MASK32:
                raise ValueError(f"hex word exceeds 32 bits: {token}")
            words.append(value)
    if not words:
        raise ValueError(f"program contains no words: {path}")
    return words


def read_word(memory, address):
    index = (address & MASK32) >> 2
    return memory[index] if (address & 3) == 0 and index < len(memory) else NOP


def data_word(memory, address):
    index = (address & MASK32) >> 2
    return memory[index] if index < len(memory) else 0


def load_value(memory, address, funct3):
    word = data_word(memory, address)
    offset = address & 3
    if funct3 in (0b000, 0b100):
        value = (word >> (offset * 8)) & 0xFF
        return u32(sext(value, 8)) if funct3 == 0b000 else value
    if funct3 in (0b001, 0b101):
        value = (word >> ((address & 2) * 8)) & 0xFFFF
        return u32(sext(value, 16)) if funct3 == 0b001 else value
    return word


def data_byte_enable(funct3, address):
    if funct3 == 0b000:
        return 1 << (address & 3)
    if funct3 == 0b001:
        return 0b1100 if (address & 2) else 0b0011
    return 0b1111


def store_value(memory, address, funct3, source, tohost):
    offset = address & 3
    mask = data_byte_enable(funct3, address)
    bus_data = u32(source << (offset * 8))
    if address == TOHOST_ADDR:
        for lane in range(4):
            if mask & (1 << lane):
                byte_mask = 0xFF << (lane * 8)
                tohost = (tohost & ~byte_mask) | (bus_data & byte_mask)
        return bus_data, mask, tohost

    index = address >> 2
    if index < len(memory):
        word = memory[index]
        for lane in range(4):
            if mask & (1 << lane):
                byte_mask = 0xFF << (lane * 8)
                word = (word & ~byte_mask) | (bus_data & byte_mask)
        memory[index] = u32(word)
    return bus_data, mask, tohost


def b_imm(instr):
    raw = (((instr >> 31) & 1) << 12) | (((instr >> 7) & 1) << 11)
    raw |= ((instr >> 25) & 0x3F) << 5
    raw |= ((instr >> 8) & 0xF) << 1
    return sext(raw, 13)


def j_imm(instr):
    raw = (((instr >> 31) & 1) << 20) | (((instr >> 12) & 0xFF) << 12)
    raw |= (((instr >> 20) & 1) << 11) | (((instr >> 21) & 0x3FF) << 1)
    return sext(raw, 21)


def run_iss(program, max_steps):
    memory = [NOP] * MEM_WORDS
    memory[: min(len(program), MEM_WORDS)] = program[:MEM_WORDS]
    regs = [0] * 32
    pc = 0
    tohost = 0
    trace = []

    for step in range(1, max_steps + 1):
        instr = read_word(memory, pc)
        opcode = instr & 0x7F
        rd = (instr >> 7) & 0x1F
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1F
        rs2 = (instr >> 20) & 0x1F
        funct7 = (instr >> 25) & 0x7F
        a, b = regs[rs1], regs[rs2]
        next_pc = u32(pc + 4)
        rd_value = 0
        reg_write = False
        mem_valid = False
        mem_write = False
        mem_be = 0
        mem_addr = 0
        mem_data = 0
        stop_ebreak = instr == EBREAK

        if opcode == 0b0110011:  # OP
            legal = True
            if funct3 == 0b000 and funct7 in (0, 0x20):
                rd_value = u32(a - b) if funct7 == 0x20 else u32(a + b)
            elif funct3 == 0b001 and funct7 == 0:
                rd_value = u32(a << (b & 0x1F))
            elif funct3 == 0b010 and funct7 == 0:
                rd_value = int(sext(a, 32) < sext(b, 32))
            elif funct3 == 0b011 and funct7 == 0:
                rd_value = int(a < b)
            elif funct3 == 0b100 and funct7 == 0:
                rd_value = a ^ b
            elif funct3 == 0b101 and funct7 in (0, 0x20):
                shamt = b & 0x1F
                rd_value = u32(sext(a, 32) >> shamt) if funct7 == 0x20 else a >> shamt
            elif funct3 == 0b110 and funct7 == 0:
                rd_value = a | b
            elif funct3 == 0b111 and funct7 == 0:
                rd_value = a & b
            else:
                legal = False
            reg_write = legal

        elif opcode == 0b0010011:  # OP-IMM
            imm = sext(instr >> 20, 12)
            legal = True
            if funct3 == 0b000:
                rd_value = u32(a + imm)
            elif funct3 == 0b010:
                rd_value = int(sext(a, 32) < imm)
            elif funct3 == 0b011:
                rd_value = int(a < u32(imm))
            elif funct3 == 0b100:
                rd_value = a ^ u32(imm)
            elif funct3 == 0b110:
                rd_value = a | u32(imm)
            elif funct3 == 0b111:
                rd_value = a & u32(imm)
            elif funct3 == 0b001 and funct7 == 0:
                rd_value = u32(a << rs2)
            elif funct3 == 0b101 and funct7 in (0, 0x20):
                rd_value = u32(sext(a, 32) >> rs2) if funct7 == 0x20 else a >> rs2
            else:
                legal = False
            reg_write = legal

        elif opcode == 0b0000011:  # LOAD
            if funct3 in (0b000, 0b001, 0b010, 0b100, 0b101):
                mem_addr = u32(a + sext(instr >> 20, 12))
                rd_value = load_value(memory, mem_addr, funct3)
                mem_data = rd_value
                reg_write = True
                mem_valid = True
                mem_be = data_byte_enable(funct3, mem_addr)

        elif opcode == 0b0100011:  # STORE
            if funct3 in (0b000, 0b001, 0b010):
                imm = sext(((instr >> 25) << 5) | ((instr >> 7) & 0x1F), 12)
                mem_addr = u32(a + imm)
                mem_data, mem_be, tohost = store_value(memory, mem_addr, funct3, b, tohost)
                mem_valid = True
                mem_write = True

        elif opcode == 0b1100011:  # BRANCH
            imm = b_imm(instr)
            legal = True
            if funct3 == 0b000:
                taken = a == b
            elif funct3 == 0b001:
                taken = a != b
            elif funct3 == 0b100:
                taken = sext(a, 32) < sext(b, 32)
            elif funct3 == 0b101:
                taken = sext(a, 32) >= sext(b, 32)
            elif funct3 == 0b110:
                taken = a < b
            elif funct3 == 0b111:
                taken = a >= b
            else:
                legal = False
                taken = False
            if legal and taken:
                next_pc = u32(pc + imm)

        elif opcode == 0b1101111:  # JAL
            rd_value = u32(pc + 4)
            next_pc = u32(pc + j_imm(instr))
            reg_write = True

        elif opcode == 0b1100111:  # JALR
            if funct3 == 0:
                rd_value = u32(pc + 4)
                next_pc = u32(a + sext(instr >> 20, 12)) & 0xFFFF_FFFE
                reg_write = True

        elif opcode == 0b0110111:  # LUI
            rd_value = instr & 0xFFFF_F000
            reg_write = True

        elif opcode == 0b0010111:  # AUIPC
            rd_value = u32(pc + (instr & 0xFFFF_F000))
            reg_write = True

        elif opcode == 0b0001111:  # FENCE
            pass

        elif opcode == 0b1110011 and instr == EBREAK:
            pass

        # ECALL and all unsupported or malformed encodings are side-effect free.
        if reg_write and rd != 0:
            regs[rd] = u32(rd_value)
        regs[0] = 0

        trace.append({
            "cycle": step,
            "pc": pc,
            "instr": instr,
            "rd": rd if reg_write and rd != 0 else 0,
            "rd_val": u32(rd_value) if reg_write and rd != 0 else 0,
            "reg_write": int(reg_write and rd != 0),
            "mem_valid": int(mem_valid),
            "mem_write": int(mem_write),
            "mem_be": mem_be,
            "mem_addr": mem_addr,
            "mem_data": mem_data,
        })

        if stop_ebreak or (mem_valid and mem_write and mem_addr == TOHOST_ADDR and tohost != 0):
            return trace, tohost, pc
        pc = next_pc

    raise RuntimeError(f"ISS timed out after {max_steps} instructions at pc=0x{pc:08x}")


def write_trace(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=("cycle",) + TRACE_FIELDS)
        writer.writeheader()
        for row in rows:
            formatted = dict(row)
            for field in ("pc", "instr", "rd_val", "mem_addr", "mem_data"):
                formatted[field] = f"0x{row[field]:08x}"
            writer.writerow(formatted)


def read_trace(path):
    with Path(path).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def parse_value(value):
    return value if isinstance(value, int) else int(value, 0)


def compare(rtl_rows, iss_rows):
    count = max(len(rtl_rows), len(iss_rows))
    for index in range(count):
        rtl = rtl_rows[index] if index < len(rtl_rows) else None
        iss = iss_rows[index] if index < len(iss_rows) else None
        mismatch = rtl is None or iss is None
        if not mismatch:
            for field in TRACE_FIELDS:
                if parse_value(rtl[field]) != parse_value(iss[field]):
                    mismatch = True
                    break
        if mismatch:
            print(f"FAIL first commit-trace mismatch at instruction {index + 1}")
            print("RTL: " + (json.dumps(rtl, sort_keys=True) if rtl is not None else "<no commit>"))
            print("ISS: " + (json.dumps(iss, sort_keys=True) if iss is not None else "<no commit>"))
            return False
    print(f"PASS commit traces match: {len(rtl_rows)} instructions")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program", required=True, help="32-bit word hex program")
    parser.add_argument("--rtl-trace", help="RTL harness commit_trace.csv to compare")
    parser.add_argument("--iss-trace", default="build/iss_commit_trace.csv", help="reference trace output path")
    parser.add_argument("--max-steps", type=int, default=1_000_000)
    args = parser.parse_args()

    try:
        program = read_hex_program(args.program)
        rows, tohost, stop_pc = run_iss(program, args.max_steps)
        write_trace(args.iss_trace, rows)
        print(f"ISS program={args.program} instructions={len(rows)} stop_pc=0x{stop_pc:08x} tohost=0x{tohost:08x}")
        if args.rtl_trace and not compare(read_trace(args.rtl_trace), rows):
            return 1
    except (OSError, ValueError, RuntimeError, csv.Error) as error:
        print(f"ISS ERROR: {error}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
