"""Assembles and runs every ```nul code block in docs/reference/*.md and checks documented results.
Run: python3 tools/check_doc_code.py"""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isa"))
import nulasm, nulisa as N
EXPECT = {  # (first words of block) -> expectations on registers after the run, plus instruction counts mentioned in the text
 "sum of 1..10 with an ordinary": ({2: 55}, 33), "same sum, no counter": ({2: 55}, 25),
 "li   r1, 7": ({3: 156, 4: 97}, None), "li   r1, 30": ({3: 12, 4: 30}, None), "li   r1, 0x04030201": ({4: 10}, None), "li   sp, STACK_TOP": ({1: 10}, None),
 "li   r1, DATA_BASE": ({6: 100}, None)}
bad = 0; n = 0
for f in sorted((ROOT / "docs/reference").glob("*.md")):
    for m in re.finditer(r"```nul\n(.*?)```", f.read_text(), re.S):
        src = m.group(1); n += 1
        try:
            pr = nulasm.assemble(src, f.name); c = N.Core(pr.words, pr.data); c.run()
        except Exception as e:
            bad += 1; print("FAIL", f.name, e); continue
        key = next((k for k in EXPECT if k in src), None)
        if key is None: bad += 1; print("no expectation for block:", src.splitlines()[0]); continue
        regs, cnt = EXPECT[key]
        for r, v in regs.items():
            if c.r[r] != v: bad += 1; print("FAIL", f.name, key, f"r{r}={c.r[r]} want {v}")
        if cnt is not None and c.n != cnt: bad += 1; print("FAIL", f.name, key, f"{c.n} instructions, text says {cnt}")
print(f"{n} code blocks", "ALL OK" if not bad else f"{bad} FAILED"); sys.exit(1 if bad else 0)
