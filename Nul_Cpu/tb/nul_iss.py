#!/usr/bin/env python3
"""Reference interpreter and commit-trace comparator for the NUL CISC V0 test."""
from __future__ import annotations

import sys
from pathlib import Path

from nul_asm import assemble


OPS = {
    0x20: "ADD", 0x21: "SUB", 0x22: "AND", 0x23: "OR", 0x24: "XOR",
    0x25: "CMP", 0x26: "SHL", 0x27: "SHR", 0x28: "SAR",
}
LOADS = {0x30: (0, True), 0x31: (1, True), 0x32: (2, False), 0x33: (0, False), 0x34: (1, False)}
STORES = {0x38: 0, 0x39: 1, 0x3A: 2}
RMEM_OPS = ["ADD", "SUB", "AND", "OR", "XOR", "SHL", "SHR", "SAR"]
TWO_WORD_OPS = {0x11, 0x51}


def sign_extend(value: int, bits: int) -> int:
    mask = (1 << bits) - 1
    value &= mask
    return (value ^ (1 << (bits - 1))) - (1 << (bits - 1))


def mask_for(size: int, offset: int) -> int:
    return ((1 << (1 << size)) - 1) << offset if size < 2 else 0xF


def main() -> int:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Nul_Cpu/tb/programs/smoke.nul")
    rtl_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("build/nul_rtl_trace.csv")
    image = assemble(source)
    insn = {index * 4: word for index, word in enumerate(image)}
    regs = [0] * 8
    flags = 0  # {V,C,N,Z}
    memory = bytearray(16 * 1024)
    tohost = 0
    pc = 0
    expected = []

    def read_word(address: int) -> int:
        if address < 0 or address + 3 >= len(memory):
            return 0
        return int.from_bytes(memory[address:address + 4], "little")

    def write(address: int, value: int, size: int) -> None:
        nonlocal tohost
        byte_count = 1 << size
        if 0 <= address and address + byte_count <= len(memory):
            memory[address:address + byte_count] = (value & ((1 << (8 * byte_count)) - 1)).to_bytes(byte_count, "little")
        if address == 0x100 and size == 2:
            tohost = value & 0xFFFFFFFF

    def alu(op: str, a: int, b: int) -> tuple[int, int]:
        a &= 0xFFFFFFFF
        b &= 0xFFFFFFFF
        if op == "ADD":
            wide = a + b
            result = wide & 0xFFFFFFFF
            carry = int(wide > 0xFFFFFFFF)
            overflow = int((~(a ^ b) & (result ^ a) & 0x80000000) != 0)
        elif op in ("SUB", "CMP"):
            result = (a - b) & 0xFFFFFFFF
            carry = int(a >= b)
            overflow = int(((a ^ b) & (result ^ a) & 0x80000000) != 0)
        elif op == "AND":
            result, carry, overflow = a & b, 0, 0
        elif op == "OR":
            result, carry, overflow = a | b, 0, 0
        elif op == "XOR":
            result, carry, overflow = a ^ b, 0, 0
        elif op == "SHL":
            result, carry, overflow = (a << (b & 31)) & 0xFFFFFFFF, 0, 0
        elif op == "SHR":
            result, carry, overflow = a >> (b & 31), 0, 0
        else:
            signed_a = sign_extend(a, 32)
            result, carry, overflow = (signed_a >> (b & 31)) & 0xFFFFFFFF, 0, 0
        new_flags = (overflow << 3) | (carry << 2) | (((result >> 31) & 1) << 1) | int(result == 0)
        return result, new_flags

    def condition(code: int) -> bool:
        z = flags & 1
        n = (flags >> 1) & 1
        c = (flags >> 2) & 1
        v = (flags >> 3) & 1
        return (bool(z), not z, bool(n ^ v), not (n ^ v), not c, bool(c),
                bool((not z) and not (n ^ v)), bool(z or (n ^ v)))[code]

    for _ in range(100000):
        instr_pc = pc
        word = insn.get(pc, 0x01000000)
        opcode = (word >> 24) & 0xFF
        rd = (word >> 21) & 7
        ra = (word >> 18) & 7
        rb = (word >> 15) & 7
        mode = (word >> 13) & 3
        disp13 = sign_extend(word & 0x1FFF, 13)
        next_pc = (pc + 4) & 0xFFFFFFFF
        if opcode in TWO_WORD_OPS:
            next_pc = (pc + 8) & 0xFFFFFFFF
        rd_we = False
        trace_rd = 0
        rd_val = 0
        mem_valid = False
        mem_write = False
        mem_addr = 0
        mem_data = 0
        mem_mask = 0
        stop = False

        if opcode == 0x00:
            pass
        elif opcode == 0x01:
            stop = True
        elif opcode == 0x10:
            rd_val = sign_extend(word & 0x1FFFFF, 21) & 0xFFFFFFFF
            regs[rd] = rd_val
            rd_we = True
            trace_rd = rd
        elif opcode == 0x11:
            rd_val = insn.get(pc + 4, 0)
            regs[rd] = rd_val
            rd_we = True
            trace_rd = rd
            next_pc = (pc + 8) & 0xFFFFFFFF
        elif opcode == 0x12:
            rd_val = regs[ra]
            regs[rd] = rd_val
            rd_we = True
            trace_rd = rd
        elif opcode in OPS:
            op = OPS[opcode]
            if mode == 0:
                operand = regs[rb]
            elif mode == 1:
                operand = disp13 & 0xFFFFFFFF
            elif mode == 2:
                mem_addr = (regs[ra] + disp13) & 0xFFFFFFFF
                if mem_addr & 3:
                    raise RuntimeError(f"ISS illegal unaligned memory ALU at 0x{pc:08x}")
                operand = read_word(mem_addr)
                mem_valid = True
                mem_data = operand
                mem_mask = 0xF
            else:
                raise RuntimeError(f"ISS illegal ALU mode at 0x{pc:08x}")
            rd_val, flags = alu(op, regs[rd], operand)
            rd_we = op != "CMP"
            trace_rd = rd
            if rd_we:
                regs[rd] = rd_val
        elif opcode in LOADS or opcode in STORES or opcode == 0x3B:
            mem_addr = (regs[ra] + disp13) & 0xFFFFFFFF
            size, sign = LOADS.get(opcode, (STORES.get(opcode, 2), False))
            offset = mem_addr & 3
            if (size == 1 and (mem_addr & 1)) or (size == 2 and offset):
                raise RuntimeError(f"ISS illegal unaligned access at 0x{pc:08x}")
            mem_valid = True
            mem_mask = mask_for(size, offset)
            if opcode in LOADS:
                raw = (read_word(mem_addr & ~3) >> (offset * 8)) & ((1 << (8 << size)) - 1)
                rd_val = sign_extend(raw, 8 << size) & 0xFFFFFFFF if sign else raw
                regs[rd] = rd_val
                rd_we = True
                trace_rd = rd
                mem_data = rd_val
            elif opcode in STORES:
                mem_write = True
                mem_data = regs[rd]
                write(mem_addr, mem_data, size)
            else:
                if offset:
                    raise RuntimeError(f"ISS illegal RMW alignment at 0x{pc:08x}")
                old = read_word(mem_addr)
                rmw_result, flags = alu("ADD", old, regs[rd])
                mem_write = True
                mem_data = rmw_result
                write(mem_addr, rmw_result, 2)
                mem_mask = 0xF
        elif opcode == 0x40:
            next_pc = (pc + (sign_extend(word & 0xFFFFFF, 24) << 2)) & 0xFFFFFFFF
        elif opcode == 0x41:
            cond = (word >> 20) & 0xF
            if cond > 7:
                raise RuntimeError(f"ISS illegal branch condition at 0x{pc:08x}")
            if condition(cond):
                next_pc = (pc + (sign_extend(word & 0xFFFFF, 20) << 2)) & 0xFFFFFFFF
        elif opcode == 0x48:
            mem_addr = (regs[7] - 4) & 0xFFFFFFFF
            mem_data = next_pc
            write(mem_addr, mem_data, 2)
            mem_valid = mem_write = True
            mem_mask = 0xF
            regs[7] = mem_addr
            next_pc = (pc + (sign_extend(word & 0xFFFFFF, 24) << 2)) & 0xFFFFFFFF
        elif opcode == 0x49:
            mem_addr = regs[7]
            mem_data = read_word(mem_addr)
            mem_valid = True
            mem_mask = 0xF
            regs[7] = (regs[7] + 4) & 0xFFFFFFFF
            next_pc = mem_data
        elif opcode == 0x4A:
            mem_addr = (regs[7] - 4) & 0xFFFFFFFF
            mem_data = regs[rd]
            write(mem_addr, mem_data, 2)
            mem_valid = mem_write = True
            mem_mask = 0xF
            regs[7] = mem_addr
        elif opcode == 0x4B:
            if rd == 7:
                raise RuntimeError(f"ISS illegal POP R7 at 0x{pc:08x}")
            mem_addr = regs[7]
            rd_val = read_word(mem_addr)
            regs[rd] = rd_val
            regs[7] = (regs[7] + 4) & 0xFFFFFFFF
            rd_we = mem_valid = True
            trace_rd = rd
            mem_data = rd_val
            mem_mask = 0xF
        elif opcode == 0x50:  # CMPBR short fused compare/branch
            condition_code = (word >> 14) & 0xF
            if condition_code > 7:
                raise RuntimeError(f"ISS illegal CMPBR condition at 0x{pc:08x}")
            source = (word >> 18) & 7
            _, flags = alu("CMP", regs[rd], regs[source])
            rd_val = 0
            if condition(condition_code):
                offset = sign_extend(word & 0x3FFF, 14)
                next_pc = (pc + (offset << 2)) & 0xFFFFFFFF
        elif opcode == 0x51:  # CMPBRL far fused compare/branch
            condition_code = (word >> 14) & 0xF
            if condition_code > 7:
                raise RuntimeError(f"ISS illegal CMPBRL condition at 0x{pc:08x}")
            source = (word >> 18) & 7
            _, flags = alu("CMP", regs[rd], regs[source])
            rd_val = 0
            if condition(condition_code):
                offset = sign_extend(insn.get(pc + 4, 0), 32)
                next_pc = (pc + (offset << 2)) & 0xFFFFFFFF
        elif opcode == 0x52:  # LDWX indexed word load
            base = (word >> 18) & 7
            index = (word >> 15) & 7
            scale = (word >> 13) & 3
            mem_addr = (regs[base] + (regs[index] << scale) +
                        sign_extend(word & 0x1FFF, 13)) & 0xFFFFFFFF
            if mem_addr & 3:
                raise RuntimeError(f"ISS illegal LDWX alignment at 0x{pc:08x}")
            rd_val = read_word(mem_addr)
            regs[rd] = rd_val
            rd_we = mem_valid = True
            trace_rd = rd
            mem_data = rd_val
            mem_mask = 0xF
        elif opcode == 0x53:  # STWX indexed word store
            base = (word >> 18) & 7
            index = (word >> 15) & 7
            scale = (word >> 13) & 3
            mem_addr = (regs[base] + (regs[index] << scale) +
                        sign_extend(word & 0x1FFF, 13)) & 0xFFFFFFFF
            if mem_addr & 3:
                raise RuntimeError(f"ISS illegal STWX alignment at 0x{pc:08x}")
            mem_write = mem_valid = True
            mem_data = regs[rd]
            mem_mask = 0xF
            write(mem_addr, mem_data, 2)
        elif opcode == 0x54:  # RMEM general memory read-modify-write
            selector = (word >> 20) & 0xF
            base = (word >> 17) & 7
            source = (word >> 14) & 7
            if selector > 7:
                raise RuntimeError(f"ISS illegal RMEM selector at 0x{pc:08x}")
            mem_addr = (regs[base] + sign_extend(word & 0x1FFF, 13)) & 0xFFFFFFFF
            if mem_addr & 3:
                raise RuntimeError(f"ISS illegal RMEM alignment at 0x{pc:08x}")
            old_value = read_word(mem_addr)
            result, flags = alu(RMEM_OPS[selector], old_value, regs[source])
            mem_valid = mem_write = True
            mem_data = result
            mem_mask = 0xF
            write(mem_addr, result, 2)
            rd_val = 0
        elif opcode == 0x55:  # LEA load effective address
            base = (word >> 18) & 7
            rd_val = (regs[base] + sign_extend(word & 0x1FFF, 13)) & 0xFFFFFFFF
            regs[rd] = rd_val
            rd_we = True
            trace_rd = rd
        elif opcode == 0x56:  # CMOV conditional move
            condition_code = (word >> 14) & 0xF
            if condition_code > 7:
                raise RuntimeError(f"ISS illegal CMOV condition at 0x{pc:08x}")
            if word & (1 << 13):
                source_value = sign_extend(word & 0x1FFF, 13) & 0xFFFFFFFF
            else:
                source_value = regs[(word >> 18) & 7]
            rd_val = source_value
            trace_rd = rd
            if condition(condition_code):
                regs[rd] = source_value
                rd_we = True
        else:
            raise RuntimeError(f"ISS illegal opcode 0x{opcode:02x} at 0x{pc:08x}")

        expected.append(
            f"TRACE,{instr_pc:08x},{word:08x},{int(rd_we)},{trace_rd},{rd_val:08x},"
            f"{int(mem_valid)},{int(mem_write)},{mem_addr:08x},{mem_data:08x},{mem_mask:x}"
        )
        pc = next_pc
        if stop:
            break
    else:
        raise RuntimeError("ISS timed out")

    actual = [line.strip() for line in rtl_file.read_text().splitlines() if line.startswith("TRACE,")]
    count = max(len(expected), len(actual))
    for index in range(count):
        want = expected[index] if index < len(expected) else "<no commit>"
        got = actual[index] if index < len(actual) else "<no RTL commit>"
        if want != got:
            print(f"FAIL: commit {index} mismatch\n  ISS: {want}\n  RTL: {got}", file=sys.stderr)
            return 1
    if tohost != 1:
        print(f"FAIL: ISS halted with tohost=0x{tohost:08x}", file=sys.stderr)
        return 1
    print(f"ISS PASS: {len(expected)} instruction commits match RTL; tohost=1")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"ISS ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
