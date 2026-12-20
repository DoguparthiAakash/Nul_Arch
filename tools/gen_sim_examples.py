"""Builds site/public/assets/examples.json from isa/programs and a few short beginner programs."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
rd = lambda n: (R / "isa/programs" / (n + ".nul")).read_text()
beg = {
"sum": ("Sum 1 to 10", "Easy", "Adds the numbers 1 to 10 with an ordinary loop. The answer, 55, ends up in r2.",
"""; sum of 1..10 with an ordinary counting loop
    li   r1, 10          ; counter
    li   r2, 0           ; running total
again:
    add  r2, r2, r1
    dec  r1
    bnez r1, again
    hlt
"""),
"sum_hw": ("Sum 1 to 10, hardware loop", "Easy", "The same sum, but the loop instruction repeats the body with no counting or branch instructions. Compare the instruction counts.",
"""; sum of 1..10 using a hardware loop
    li   r1, 10          ; repeat count
    li   r3, 1           ; next number to add
    li   r2, 0           ; running total
    loop0 r1, done       ; repeat the body below r1 times
    add  r2, r2, r3
    inc  r3
done:
    hlt
"""),
"memsum": ("Store and load", "Easy", "Writes four words to RAM with post-increment stores, reads them back and adds them. The total, 100, is stored in RAM.",
"""; write 10, 20, 30, 40 to RAM, then add them up by reading back
    li   r1, DATA_BASE
    li   r4, 4
    li   r3, 10
    mov  r5, r1
    loop0 r4, stored
    swp  r3, [r5], 4
    addi r3, r3, 10
stored:
    li   r6, 0
    li   r4, 4
    mov  r5, r1
    loop0 r4, summed
    lwp  r7, [r5], 4
    add  r6, r6, r7
summed:
    sw   r6, [r1, 64]
    hlt
"""),
}
out = []
for k, (t, lvl, d, s) in beg.items(): out.append(dict(id=k, title=t, level=lvl, about=d, source=s))
for k, t, lvl, d in [
 ("fib", "Fibonacci numbers", "Easy", "First 20 Fibonacci numbers written to RAM with post-increment stores."),
 ("bits", "Bit tricks", "Medium", "Count leading zeros, trailing zeros, set bits, byte swap and bit-field extraction over 8 constants."),
 ("loops_nested", "Nested hardware loops", "Medium", "A zero count skips the body, and two loops end at the same place (3 by 4 iterations)."),
 ("calls", "Recursive factorial", "Medium", "Function calls with bl and ret, a stack in RAM, and post-index push."),
 ("dot", "Dot product with sdot4", "Advanced", "int8 dot product of 64 pairs; one instruction does four multiply-adds."),
 ("dot_hw", "Dot product, hardware loops", "Advanced", "The same dot product with loops that remove the counter and branch from every pass."),
 ("bsort", "Bubble sort", "Advanced", "Sorts 16 bytes with scaled-index loads and a branchless compare-exchange (csel)."),
 ("matmul_hw", "4 by 4 matrix multiply", "Advanced", "Inner loop on loop1, middle loop on loop0, outer loop an ordinary branch loop.")]:
    out.append(dict(id=k, title=t, level=lvl, about=d, source=rd(k)))
(R / "site/public/assets/examples.json").write_text(json.dumps(out, indent=1))
print(len(out), "examples")
