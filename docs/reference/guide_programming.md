# Programming Guide: Writing Fast, Low-Energy NUL Programs

**Status:** Informative. Every `nul` code block in this guide is assembled and run by `tools/check_doc_code.py`, so the examples cannot rot.

The rule behind every tip: **fetching and decoding an instruction costs energy, so fewer instructions mean less energy.** NUL-ISA gives you instructions that do the work of two or three.

## 1. Your first program

```nul
; sum of 1..10 with an ordinary counting loop
    li   r1, 10          ; counter
    li   r2, 0           ; running total
again:
    add  r2, r2, r1
    dec  r1
    bnez r1, again
    hlt
```

`li` loads a constant, `dec` subtracts one, `bnez` branches back while r1 is not zero. When it halts, r2 holds 55. Run it in the [simulator](/simulator.html) and press Step.

## 2. Hardware loops

```nul
; same sum, no counter or branch inside the loop
    li   r1, 10          ; repeat count
    li   r3, 1           ; next number
    li   r2, 0           ; total
    loop0 r1, done
    add  r2, r2, r3
    inc  r3
done:
    hlt
```

`loop0 r1, done` repeats everything between it and `done` ten times. The first program runs 33 instructions; this one runs 25 and the loop body has no overhead at all. Rules: [Zlp](NUL-Extension-Zlp-Hardware-Loops.html). Use `loop1` for the inner loop of a nested pair; a branch loop may sit outside both.

## 3. Arrays without address arithmetic

Post-increment loads and stores move the pointer as they access memory:

```nul
    li   r1, DATA_BASE   ; write 10, 20, 30, 40
    li   r4, 4
    li   r3, 10
    mov  r5, r1
    loop0 r4, stored
    swp  r3, [r5], 4     ; store, then add 4 to r5
    addi r3, r3, 10
stored:
    li   r6, 0
    li   r4, 4
    mov  r5, r1
    loop0 r4, summed
    lwp  r7, [r5], 4     ; load, then add 4 to r5
    add  r6, r6, r7
summed:
    hlt
```

For indexed access use `lwx rd, [base, index, lsl 2]`, which adds the scaled index in the same instruction.

## 4. Shift and add in one instruction

The second operand of `add`, `sub`, `and`, `or`, `xor` and friends can be shifted:

```nul
    li   r1, 7
    li   r2, 100
    add  r3, r2, r1, lsl 3     ; r3 = 100 + (7 << 3) = 156
    sub  r4, r2, r1, lsr 1     ; r4 = 100 - (7 >> 1) = 97
    hlt
```

## 5. No branch for a choice

`csel rd, a, b, c` picks `a` if `c` is not zero, else `b`. The assembler's `min` and `max` use it.

```nul
    li   r1, 30
    li   r2, 12
    min  r3, r1, r2            ; r3 = 12
    max  r4, r1, r2            ; r4 = 30
    hlt
```

## 6. Four multiplies at once

`sdot4 rd, a, b, acc` multiplies four pairs of signed 8-bit values packed in `a` and `b` and adds them to `acc`:

```nul
    li   r1, 0x04030201        ; bytes 1, 2, 3, 4
    li   r2, 0x01010101        ; bytes 1, 1, 1, 1
    li   r3, 0
    sdot4 r4, r1, r2, r3       ; r4 = 1+2+3+4 = 10
    hlt
```

## 7. Functions

```nul
    li   sp, STACK_TOP
    li   a0, 5
    call double
    hlt
double:                      ; a0 = a0 * 2
    add  a0, a0, a0
    ret
```

Argument and register rules are in the [ABI](NUL-ABI-and-Memory-Map.html). Do not call from inside a hardware loop.

## 8. Let the assembler help

`-O` finds shift-and-add pairs, post-increment opportunities and counting loops that can become hardware loops, and says what it did. `--energy` compares versions: on the reference simulator a dot product drops from 190 to 128 instructions with hardware loops. Energy figures use [assumed weights](NUL-Assembler-Manual.html).

## 9. Checklist

- [ ] Counting loop? Try `loop0`.
- [ ] Two instructions to shift then add? Use the shifted operand.
- [ ] Pointer bumped after each access? Use `lwp` and `swp`.
- [ ] Tiny `if` around one assignment? Use `csel`, `min` or `max`.
- [ ] int8 data? Use `sdot4`.
- [ ] Run `nulasm -O --energy` and read what it reports.
