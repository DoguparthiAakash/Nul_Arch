#!/usr/bin/env python3
"""NULASM: the NUL assembler. A friendly front end over the NUL-ISA v0.1 encoder (nulisa.py).

  python3 isa/nulasm.py prog.nul [-O] [--list] [--map] [--energy] [--run] [--hex out.hex] [--bin out.bin]
  python3 isa/nulasm.py --disasm out.bin
  python3 isa/nulasm.py prog.nul --crc --max-words 512 --rom-verilog rom:512:rom.v     (firmware: image checksum, ROM budget, Verilog ROM)

Source language (superset of the plain syntax used in isa/programs):
  ; comment      // comment
  .equ NAME, expr          constants (expressions: + - * / << >> & | ^ ~ ( ), hi(x), lo(x), other symbols)
  .text / .data            sections; .data is placed at 0x80010000
  .word .half .byte expr,...   .space n   .align n   .ascii "s"   .asciz "s"
  .macro name a, b ... .endm   body uses \\a, \\b and \\@ (unique number); call: name x, y
  Registers: r0..r31, lr, sp, zero; a0..a3 (r1..r4), t0..t10 (r5..r15), s0..s7 (r16..r23), s8 (r29)
  Shortcuts: li la mov clr neg not inc dec push pop call ret beqz bnez bgt ble bgtu bleu min max
             lsl/lsr/asr/ror rd, rs, #n   add/sub/and/or/xor/slt/sltu/mul rd, rs, #imm   ld/st = lw/sw
  Loops: loop0/loop1 rs, end   (zero-overhead hardware loops, see docs/architecture/NUL_ASSEMBLER.md)
-O applies safe peephole rules and reports each one; a loop-to-hardware-loop rule is applied only when the counter is dead.
"""
import argparse, ast, difflib, operator, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nulisa as N

DATA_BASE = N.DATA_BASE
ABI = {"zero": 0, "lr": 30, "sp": 31}
ABI.update({f"a{i}": 1 + i for i in range(4)}); ABI.update({f"t{i}": 5 + i for i in range(11)})
ABI.update({f"s{i}": 16 + i for i in range(8)}); ABI["s8"] = 29
SHIFTS = {"lsl", "lsr", "asr", "ror"}
BRANCHY = {m for m, (f, _, _) in N.ISA.items() if f in ("B", "CB", "J", "BI")}


class AsmError(Exception):
    def __init__(self, msg, file="<input>", line=0, src=""):
        self.msg, self.file, self.line, self.src = msg, file, line, src
        super().__init__(f"{file}:{line}: error: {msg}" + (f"\n    {src.strip()}" if src else ""))


# ----------------------------------------------------------------------------- expressions
BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.FloorDiv: operator.floordiv, ast.Div: operator.floordiv,
       ast.LShift: operator.lshift, ast.RShift: operator.rshift, ast.BitAnd: operator.and_, ast.BitOr: operator.or_, ast.BitXor: operator.xor,
       ast.Mod: operator.mod}


CMP = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}


def evaluate(expr, syms):
    expr = expr.strip().lstrip("#")
    expr = re.sub(r"!(?!=)", " not ", expr.replace("&&", " and ").replace("||", " or "))      # C-style logic operators
    try: tree = ast.parse(expr, mode="eval")
    except SyntaxError: raise ValueError(f"cannot parse expression {expr!r}")

    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, int): return n.value
        if isinstance(n, ast.Name):
            if n.id in syms: return syms[n.id]
            near = difflib.get_close_matches(n.id, list(syms), 1)
            raise ValueError(f"unknown symbol {n.id!r}" + (f" (did you mean {near[0]!r}?)" if near else ""))
        if isinstance(n, ast.BinOp) and type(n.op) in BIN: return BIN[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in CMP: return int(CMP[type(n.ops[0])](ev(n.left), ev(n.comparators[0])))
        if isinstance(n, ast.BoolOp): 
            vs = [ev(x) for x in n.values]; return int(all(vs) if isinstance(n.op, ast.And) else any(vs))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): return int(not ev(n.operand))
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            if isinstance(n.op, ast.USub): return -v
            if isinstance(n.op, ast.UAdd): return v
            if isinstance(n.op, ast.Invert): return ~v
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("hi", "lo") and len(n.args) == 1:
            v = ev(n.args[0]) & 0xFFFFFFFF
            return v >> 16 if n.func.id == "hi" else v & 0xFFFF
        raise ValueError(f"unsupported expression {expr!r}")
    return ev(tree)


def is_reg(t):
    t = t.strip().lower()
    return t in ABI or bool(re.fullmatch(r"r([0-9]|[12][0-9]|3[01])", t))


def reg_name(t):
    t = t.strip().lower()
    if t in ABI: return f"r{ABI[t]}"
    if re.fullmatch(r"r([0-9]|[12][0-9]|3[01])", t): return t
    raise ValueError(f"bad register {t!r}")


def split_ops(rest):
    return [o.strip() for o in re.split(r",\s*(?![^\[]*\])", rest)] if rest.strip() else []


def strip_comment(line):
    out, q = "", False
    for i, ch in enumerate(line):
        if ch == '"': q = not q
        if not q and (ch == ";" or line[i:i + 2] == "//"): break
        out += ch
    return out.strip()


# ----------------------------------------------------------------------------- assembler
_OBJ = None        # set while assembling a relocatable object (see assemble_object): dict(names=set of label/extern names)
_SYMEXPR = re.compile(r"^#?\s*([A-Za-z_.][\w.]*)\s*(?:([+-])\s*(\w+))?\s*$")


def relsym(expr):
    """In object mode: (name, addend) if expr is `label` or `label+const` for a label or extern symbol, else None."""
    if _OBJ is None: return None
    m = _SYMEXPR.match(expr)
    if not m or m[1] not in _OBJ["names"]: return None
    add = int(m[3], 0) if m[3] else 0
    return m[1], (-add if m[2] == "-" else add)


class Program:
    """Result of assembly."""
    def __init__(self):
        self.words, self.items, self.labels, self.data, self.syms, self.src_of = [], [], {}, b"", {}, []
        self.notes = []          # optimizer report lines


def preprocess(text, filename):
    """Expand macros; return list of (file, line, text)."""
    lines = [(filename, i + 1, strip_comment(l), l) for i, l in enumerate(text.splitlines())]
    lines = flow(lines, dict(DEFINES), filename)               # .include, .if/.ifdef/.else/.endif, .rept (macro bodies are left alone)
    macros, out, uid, i = {}, [], [0], 0

    def expand(ls, depth=0):
        nonlocal macros
        res, k = [], 0
        while k < len(ls):
            f, n, t, raw = ls[k]
            if re.match(r"\.macro\b", t, re.I):
                parts = re.split(r"[,\s]+", t[6:].strip()); name, params = parts[0].lower(), [p for p in parts[1:] if p]
                body = []; k += 1
                while k < len(ls) and not re.match(r"\.endm\b", ls[k][2], re.I):
                    body.append(ls[k]); k += 1
                if k >= len(ls): raise AsmError(f"macro {name!r} has no .endm", f, n, raw)
                macros[name] = (params, body)
            else:
                mm = re.match(r"(?:[A-Za-z_.][\w.]*:\s*)*([A-Za-z_][\w.]*)\s*(.*)$", t)
                lab = re.match(r"((?:[A-Za-z_.][\w.]*:\s*)*)", t).group(1)
                if mm and mm.group(1).lower() in macros and t:
                    if depth > 20: raise AsmError("macros nested too deeply (recursive?)", f, n, raw)
                    name = mm.group(1).lower(); params, body = macros[name]; args = split_ops(mm.group(2))
                    if len(args) != len(params): raise AsmError(f"macro {name!r} takes {len(params)} argument(s), got {len(args)}", f, n, raw)
                    uid[0] += 1; sub = []
                    for bf, bn, bt, braw in body:
                        for p, a in zip(params, args): bt = re.sub(r"\\" + re.escape(p) + r"\b", lambda _m, a=a: a, bt)
                        sub.append((bf, bn, bt.replace("\\@", str(uid[0])), braw))
                    if lab.strip(): res.append((f, n, lab.strip(), raw))
                    res += expand(sub, depth + 1)
                else: res.append((f, n, t, raw))
            k += 1
        return res
    return local_labels(flow(expand(lines), dict(DEFINES), filename))


DEFINES = {}          # -D NAME=VALUE from the command line (or set by a caller before assembling)


def flow(ls, defs, filename, depth=0):
    """Assembly-time control: .include "file", .if expr / .ifdef / .ifndef / .else / .endif, .rept n / .endr, .error "msg".
    .macro ... .endm blocks are copied through untouched (they are expanded later, then flow runs again on the result)."""
    out, k, stack = [], 0, []                                  # stack of [parent_active, this_branch_taken, active]
    active = lambda: all(x[2] for x in stack)
    while k < len(ls):
        f, n, t, raw = ls[k]
        lm = re.match(r"((?:[A-Za-z_][\w.]*:\s*)+)(\.(?:if|ifdef|ifndef|else|endif|rept|endr|include|error)\b.*)$", t, re.I)
        if lm:                                                  # a label in front of a control directive: keep the label as its own line
            if active(): out.append((f, n, lm[1].strip(), raw))
            t = lm[2]
        m = re.match(r"\.(\w+)\s*(.*)$", t)
        d = m[1].lower() if m else ""
        if d == "macro":
            j = k
            while j < len(ls) and not re.match(r"\.endm\b", ls[j][2], re.I): j += 1
            if active(): out += ls[k:j + 1]
            k = j + 1; continue
        if d in ("if", "ifdef", "ifndef"):
            if active():
                try:
                    c = (m[2].strip() in defs) if d == "ifdef" else (m[2].strip() not in defs) if d == "ifndef" else bool(evaluate(m[2], defs))
                except ValueError as ex: raise AsmError(f".if: {ex}", f, n, raw)
            else: c = False
            stack.append([active(), c, c]); k += 1; continue
        if d == "else":
            if not stack: raise AsmError(".else without .if", f, n, raw)
            st = stack[-1]; st[2] = st[0] and not st[1]; k += 1; continue
        if d == "endif":
            if not stack: raise AsmError(".endif without .if", f, n, raw)
            stack.pop(); k += 1; continue
        if not active(): k += 1; continue
        if d == "include":
            mm = re.fullmatch(r'"(.+)"', m[2].strip())
            if not mm: raise AsmError('expected .include "file"', f, n, raw)
            if depth > 10: raise AsmError("includes nested too deeply", f, n, raw)
            path = os.path.join(os.path.dirname(f) if f != "<input>" else ".", mm[1])
            try: txt = open(path).read()
            except OSError: raise AsmError(f"cannot open include file {mm[1]!r}", f, n, raw)
            out += flow([(path, i + 1, strip_comment(l), l) for i, l in enumerate(txt.splitlines())], defs, path, depth + 1)
        elif d == "rept":
            cnt = evaluate(m[2], defs); j, lvl = k + 1, 1
            while j < len(ls):
                dj = re.match(r"\.(\w+)", ls[j][2]); dj = dj[1].lower() if dj else ""
                lvl += dj == "rept"; lvl -= dj == "endr"
                if lvl == 0: break
                j += 1
            if j >= len(ls): raise AsmError(".rept has no .endr", f, n, raw)
            out += flow(ls[k + 1:j] * cnt, defs, filename, depth + 1); k = j
        elif d == "error": raise AsmError(".error: " + m[2].strip().strip('"'), f, n, raw)
        else:
            mm = re.match(r"\.(equ|set)\s+(\w+)\s*,\s*(.+)$", t, re.I)
            if mm:
                try: defs[mm[2]] = evaluate(mm[3], defs)
                except ValueError: pass
            out.append((f, n, t, raw))
        k += 1
    if stack: raise AsmError(".if without .endif", filename, 0, "")
    return out


def local_labels(ls):
    """Numeric local labels: `1:` defines one, `1b` is the nearest one behind, `1f` the nearest one ahead. Each gets a unique name."""
    defs, names = {}, {}
    for idx, (f, n, t, raw) in enumerate(ls):
        m = re.match(r"(\d+):", t)
        if m: defs.setdefault(m[1], []).append(idx); names[(m[1], idx)] = f".Lnum{m[1]}_{len(defs[m[1]])}"
    if not defs: return ls
    out = []
    for idx, (f, n, t, raw) in enumerate(ls):
        m = re.match(r"(\d+):\s*(.*)$", t)
        head = ""
        if m: head, t = names[(m[1], idx)] + ":", m[2]
        def ref(mm):
            num, way = mm[1], mm[2]
            if num not in defs: return mm[0]
            cand = [i for i in defs[num] if (i <= idx if way == "b" else i > idx)]
            if not cand: raise AsmError(f"no local label {num}{way} reachable", f, n, raw)
            return names[(num, cand[-1] if way == "b" else cand[0])]
        t = re.sub(r"(?<![\w.#])(\d+)([bf])\b", ref, t)
        out.append((f, n, (head + " " + t).strip() if head else t, raw))
    return out


def assemble_source(text, filename="<input>", optimize=False, base=None, data_base=None):
    """base: address the code will be loaded at (only matters for `lal`); data_base: where .data will be (default: the standard window)."""
    base = N.BASE if base is None else base; DATA_BASE = N.DATA_BASE if data_base is None else data_base
    pre = preprocess(text, filename)
    if _OBJ is not None:
        data_base = 0                                                                     # data labels are offsets inside the object's .data
        sec, tl = "text", set()
        for f, n, t, raw in pre:                                                          # names that need relocations: every label plus .extern names
            while True:
                m = re.match(r"([A-Za-z_.][\w.]*):\s*(.*)$", t)
                if not m: break
                _OBJ["names"].add(m[1]); (tl.add(m[1]) if sec == "text" else None); t = m[2]
            d = re.match(r"\.(\w+)\s*(.*)$", t)
            if d and d[1].lower() in ("text", "data", "rodata", "bss"): sec = d[1].lower()
            if d and d[1].lower() in ("global", "globl"): _OBJ["globals"] |= set(split_ops(d[2]))
            if d and d[1].lower() == "extern": _OBJ["externs"] |= set(split_ops(d[2])); _OBJ["names"] |= set(split_ops(d[2]))
        _OBJ["textlabels"] = tl
    plain_tl, plain_fix = set(), []                       # plain mode: code labels usable in .word (patched once addresses are known)
    if _OBJ is None:
        sec0 = "text"
        for f, n, t, raw in pre:
            while True:
                m = re.match(r"([A-Za-z_.][\w.]*):\s*(.*)$", t)
                if not m: break
                if sec0 == "text": plain_tl.add(m[1])
                t = m[2]
            d = re.match(r"\.(\w+)\s*(.*)$", t)
            if d and d[1].lower() in ("text", "data", "rodata", "bss"): sec0 = "text" if d[1].lower() == "text" else "data"
    syms, section, data, dlabels = {"DATA_BASE": DATA_BASE, "STACK_TOP": 0x80030000, **{"csr_" + k: v for k, v in N.CSR.items()}, **N.CSR}, "text", bytearray(), {}
    bufs = {"data": data, "rodata": bytearray(), "bss": bytearray()}      # object mode keeps one buffer per data-like section
    DSEC = ("data", "rodata", "bss") if _OBJ is not None else ("data",)
    if _OBJ is not None: _OBJ["datasec"] = {}
    out_lines, line_info = [], []           # core assembler text lines and (file, line, src) for each
    dsyms = {}

    def err(msg, f, n, raw): raise AsmError(msg, f, n, raw)

    def val(e, f, n, raw, extra=None):
        try: return evaluate(e, {**syms, **dsyms, **(extra or {})})
        except ValueError as ex: err(str(ex), f, n, raw)

    def emit(f, n, raw, mn, *ops):
        out_lines.append(f"{mn} {', '.join(ops)}".strip()); line_info.append((f, n, raw))

    def emit_label(l, f, n, raw):
        out_lines.append(f"{l}:"); line_info.append((f, n, raw))

    # first pass over .equ so later expressions can use them regardless of order
    for f, n, t, raw in pre:
        m = re.match(r"\.(equ|set)\s+(\w+)\s*,\s*(.+)$", t, re.I)
        if m:
            try: syms[m[2]] = evaluate(m[3], syms)
            except ValueError as ex: err(str(ex), f, n, raw)
    # data layout in pass two, code emission in pass three (data symbols needed by code)
    section = "text"
    for f, n, t, raw in pre:
        while True:
            m = re.match(r"([A-Za-z_.][\w.]*):\s*(.*)$", t)
            if not m: break
            if section in DSEC:
                dsyms[m[1]] = DATA_BASE + len(data)
                if _OBJ is not None: _OBJ["datasec"][m[1]] = section
            t = m[2]
        if not t: continue
        d = re.match(r"\.(\w+)\s*(.*)$", t)
        if not d: continue
        dn, rest = d[1].lower(), d[2]
        if dn == "text": section = "text"
        elif dn in ("rodata", "bss") and _OBJ is None: section = "data"        # plain assembly keeps one flat data area
        elif dn in ("data", "rodata", "bss"): section = dn; data = bufs[dn]
        elif dn in ("equ", "set", "global", "globl", "extern", "error"): continue
        elif section in DSEC:
            if section == "bss" and dn not in ("space", "align"): err(f".{dn} cannot hold initialized data in .bss (use .space)", f, n, raw)
            if dn in ("word", "half", "byte"):
                sz = {"word": 4, "half": 2, "byte": 1}[dn]
                for e in split_ops(rest):
                    if dn == "word" and _OBJ is None and _SYMEXPR.match(e) and _SYMEXPR.match(e)[1] in plain_tl:
                        m2 = _SYMEXPR.match(e); plain_fix.append((len(data), m2[1], (-1 if m2[2] == "-" else 1) * int(m2[3], 0) if m2[3] else 0)); data += bytes(4); continue
                    if dn == "word" and relsym(e):
                        nm, add = relsym(e); _OBJ["relocs"].append((section, len(data), "ABS32", nm, add)); data += bytes(4); continue
                    v = val(e, f, n, raw, dsyms)
                    data += (v & ((1 << 8 * sz) - 1)).to_bytes(sz, "little")
            elif dn == "space": data += bytes(val(rest, f, n, raw))
            elif dn == "align":
                a = 1 << val(rest, f, n, raw)
                while len(data) % a: data.append(0)
            elif dn == "fill":
                a_ = split_ops(rest); cnt = val(a_[0], f, n, raw); sz = val(a_[1], f, n, raw) if len(a_) > 1 else 1; v_ = val(a_[2], f, n, raw) if len(a_) > 2 else 0
                if sz not in (1, 2, 4): err(".fill size must be 1, 2 or 4", f, n, raw)
                data += (v_ & ((1 << 8 * sz) - 1)).to_bytes(sz, "little") * cnt
            elif dn in ("ascii", "asciz", "string"):
                m = re.fullmatch(r'"(.*)"', rest.strip())
                if not m: err("expected a quoted string", f, n, raw)
                data += bytes(m[1].encode().decode("unicode_escape"), "latin1") + (b"\0" if dn in ("asciz", "string") else b"")
            else: err(f"unknown directive .{dn}", f, n, raw)
        else:
            if dn in ("word", "half", "byte", "space", "ascii", "asciz", "string", "fill", "align"): err(f".{dn} is only allowed in a .data section", f, n, raw)
            err(f"unknown directive .{dn}", f, n, raw)
    # code pass
    section = "text"; data = bufs["data"]
    for f, n, t, raw in pre:
        while True:
            m = re.match(r"([A-Za-z_.][\w.]*):\s*(.*)$", t)
            if not m: break
            if section == "text": emit_label(m[1], f, n, raw)
            t = m[2]
        if not t: continue
        if t.startswith("."):
            dn = t[1:].split()[0].lower()
            if dn in ("text", "data"): section = dn
            elif dn in ("rodata", "bss"): section = dn if _OBJ is not None else "data"
            continue
        if section != "text": err(f"instructions are not allowed in a .{section} section", f, n, raw)
        mn, _, rest = t.partition(" "); mn = mn.lower(); ops = split_ops(rest)
        try: lower(mn, ops, emit, f, n, raw, lambda e: val(e, f, n, raw))
        except AsmError: raise
        except (ValueError, AssertionError, IndexError, KeyError) as ex:
            msg = str(ex) or type(ex).__name__
            if isinstance(ex, IndexError): msg = f"wrong number of operands for {mn!r}"
            if mn not in N.ISA and mn not in PSEUDO:
                near = difflib.get_close_matches(mn, list(N.ISA) + list(PSEUDO), 1)
                msg = f"unknown instruction {mn!r}" + (f" (did you mean {near[0]!r}?)" if near else "")
            err(msg, f, n, raw)
    core_text = "\n".join(out_lines)
    try:
        items, labels = N.parse(core_text)
    except ValueError as ex:
        m = re.match(r"line (\d+): (.*)", str(ex))
        if m:
            f, n, raw = line_info[int(m[1]) - 1]; msg = m[2].split(": ", 1)[-1]
            if "list index out of range" in msg: msg = "wrong number of operands"
            err(msg, f, n, raw)
        raise
    # map each item back to its source line (items were produced in order of core lines)
    src_of, k = [], 0
    for it in items: src_of.append(line_info[it["ln"] - 1])
    for off, nm_, add_ in plain_fix:
        data[off:off + 4] = ((base + 4 * labels[nm_] + add_) & 0xFFFFFFFF).to_bytes(4, "little")
    pr = Program(); pr.items, pr.labels, pr.data, pr.src_of = items, labels, bytes(data), src_of
    pr.syms = {**syms, **dsyms}; pr.obj = _OBJ
    if _OBJ is not None: _OBJ["rodata"] = bytes(bufs["rodata"]); _OBJ["bss"] = len(bufs["bss"])
    if _OBJ is not None:
        own = set(pr.labels)
        for i, it in enumerate(pr.items):
            if "target" in it and it["target"] in _OBJ["externs"] and it["target"] not in own:
                if N.ISA[it["mn"]][0] != "J": raise AsmError(f"only b and bl (call) may target the external symbol {it['target']!r}", *pr.src_of[i])
                _OBJ["relocs"].append(("text", i, "CALL26", it["target"], 0)); pr.labels = {**pr.labels, it["target"]: i}      # offset 0 until linked
    for i, it in enumerate(pr.items):
        if "target" in it and it["target"] not in pr.labels:
            raise AsmError(f"undefined label {it['target']!r}", *pr.src_of[i])
    check_loops(pr)
    if optimize: optimize_program(pr)
    check_loops(pr)
    for it in pr.items:
        if "lab" in it and it["lab"].startswith(("rhi:", "rlo:")):
            kind, _, ref = it["lab"].partition(":"); m = re.match(r"(.+?)([+-]\d+)$", ref)
            _OBJ["relocs"].append(("text", pr.items.index(it), "HI16" if kind == "rhi" else "LO16", m[1], int(m[2]))); it["imm"] = 0; continue
        if "lab" in it:
            kind, _, name = it["lab"].partition(":")
            if name not in pr.labels: raise AsmError(f"undefined label {name!r}", *pr.src_of[pr.items.index(it)])
            a = base + 4 * pr.labels[name]; it["imm"] = (a >> 16) if kind == "hi" else (a & 0xFFFF)
    try: pr.words = [N.encode(it, 4 * i, pr.labels) for i, it in enumerate(pr.items)]
    except (AssertionError, KeyError) as ex:
        i = next((i for i, it in enumerate(pr.items) if not _try_encode(it, 4 * i, pr.labels)), 0)
        f, n, raw = pr.src_of[i] if i < len(pr.src_of) else ("<input>", 0, "")
        err(str(ex) or "cannot encode (undefined label or value out of range)", f, n, raw)
    return pr


def _try_encode(it, pc, labels):
    try: N.encode(it, pc, labels); return True
    except Exception: return False


def check_loops(pr):
    """Static rules for hardware loops (see docs): body non-empty, forward end label, nothing else branches to the end label,
    no jumps, calls or halts inside the body, and branches inside the body stay inside it."""
    src = lambda k: pr.src_of[k] if k < len(pr.src_of) else ("<input>", 0, "")
    for i, it in enumerate(pr.items):
        if it["mn"] not in ("loop0", "loop1"): continue
        f, n, raw = src(i)
        if it["target"] not in pr.labels: raise AsmError(f"undefined label {it['target']!r}", f, n, raw)
        e = pr.labels[it["target"]]
        if e <= i + 1: raise AsmError("loop body is empty or the end label is not after the loop instruction", f, n, raw)
        for j, o in enumerate(pr.items):
            if "target" in o and o["mn"] not in ("loop0", "loop1") and pr.labels.get(o["target"]) == e:
                raise AsmError(f"a branch targets the loop end label {o['target']!r}; leave a hardware loop only by falling through", *src(j))
        for j in range(i + 1, e):
            o = pr.items[j]
            if o["mn"] in ("jr", "blr", "bl", "hlt"): raise AsmError("calls, returns and halts are not allowed inside a hardware loop body", *src(j))
            if "target" in o and o["mn"] not in ("loop0", "loop1") and not (i < pr.labels.get(o["target"], -1) < e):
                raise AsmError("a branch that leaves a hardware loop body is not allowed", *src(j))


# ----------------------------------------------------------------------------- pseudo instructions
PSEUDO = {"ret", "nop", "mov", "li", "la", "clr", "neg", "not", "inc", "dec", "push", "pop", "call", "beqz", "bnez", "bgt", "ble", "bgtu", "bleu", "min", "max", "ld", "st", "pushm", "popm"} | SHIFTS


def lower(mn, ops, emit, f, n, raw, ev):
    """Translate one source instruction into core assembler lines via emit()."""
    R = reg_name
    E = lambda *a: emit(f, n, raw, *a)

    def imm(e): return ev(e)
    if mn in ("li", "la", "lal") and relsym(ops[1]):      # object mode: always two words, patched by the linker (HI16/LO16)
        nm, add = relsym(ops[1]); E("movhi", R(ops[0]), f"@rhi:{nm}{add:+d}"); return E("ori", R(ops[0]), R(ops[0]), f"@rlo:{nm}{add:+d}")
    if mn in ("li", "la"):
        v = imm(ops[1]) & 0xFFFFFFFF; sv = v - (1 << 32) if v >> 31 else v
        if -32768 <= sv < 32768: E("addi", R(ops[0]), "r0", str(sv))
        else:
            E("movhi", R(ops[0]), str(v >> 16))
            if v & 0xFFFF: E("ori", R(ops[0]), R(ops[0]), str(v & 0xFFFF))
        return
    if mn == "lal":                     # load the address of a code label (two words, patched after layout)
        E("movhi", R(ops[0]), "@hi:" + ops[1]); E("ori", R(ops[0]), R(ops[0]), "@lo:" + ops[1]); return
    if mn == "ret": return E("jr", "r30")
    if mn == "nop": return E("add", "r0", "r0", "r0")
    if mn == "mov": return E("or", R(ops[0]), "r0", R(ops[1]))
    if mn == "clr": return E("add", R(ops[0]), "r0", "r0")
    if mn == "neg": return E("sub", R(ops[0]), "r0", R(ops[1]))
    if mn == "not": return E("orn", R(ops[0]), "r0", R(ops[1]))
    if mn in ("inc", "dec"):
        k = imm(ops[1]) if len(ops) > 1 else 1
        return E("addi", R(ops[0]), R(ops[0]), str(k if mn == "inc" else -k))
    if mn == "push":
        regs = [R(o) for o in ops]; E("addi", "r31", "r31", str(-4 * len(regs)))
        for k, r in enumerate(regs): E("sw", r, f"[r31, {4 * k}]")
        return
    if mn == "pop":
        regs = [R(o) for o in ops]
        for k, r in enumerate(regs): E("lw", r, f"[r31, {4 * k}]")
        return E("addi", "r31", "r31", str(4 * len(regs)))
    if mn in ("pushm", "popm"):          # one instruction, writes sp back: stm sp!, first, last / ldm sp!, first, last
        return E("stm" if mn == "pushm" else "ldm", "r31!", R(ops[0]), R(ops[1]))
    if mn in ("stm", "ldm"):
        wb = ops[0].strip().endswith("!"); return E(mn, R(ops[0].strip().rstrip("!")) + ("!" if wb else ""), R(ops[1]), R(ops[2]))
    if mn == "call": return E("bl", ops[0])
    if mn == "beqz": return E("cbz", R(ops[0]), ops[1])
    if mn == "bnez": return E("cbnz", R(ops[0]), ops[1])
    if mn in ("bgt", "ble", "bgtu", "bleu"):
        real = {"bgt": "blt", "ble": "bge", "bgtu": "bltu", "bleu": "bgeu"}[mn]
        return E(real, R(ops[1]), R(ops[0]), ops[2])
    if mn in ("min", "max"):
        d, a, b = R(ops[0]), R(ops[1]), R(ops[2])
        if d in (a, b): raise ValueError(f"{mn}: destination must differ from both sources")
        E("slt", d, b, a) if mn == "min" else E("slt", d, a, b)
        return E("csel", d, b, a, d)
    if mn in ("ld", "st"):
        return lower({"ld": "lw", "st": "sw"}[mn], ops, emit, f, n, raw, ev)
    if mn in SHIFTS:
        if is_reg(ops[2]):
            return E({"lsl": "lslv", "lsr": "lsrv", "asr": "asrv", "ror": "rorv"}[mn], R(ops[0]), R(ops[1]), R(ops[2]))
        k = imm(ops[2]); assert 0 <= k < 32, "shift amount must be 0..31"
        return E("add", R(ops[0]), "r0", R(ops[1]), f"{mn} {k}") if k else E("or", R(ops[0]), "r0", R(ops[1]))
    ALUI = {"add": "addi", "and": "andi", "or": "ori", "xor": "xori", "slt": "slti", "sltu": "sltiu"}
    if mn in ALUI or mn in ("sub", "mul"):
        if len(ops) == 3 and not is_reg(ops[2]):
            k = imm(ops[2])
            if mn == "sub": return E("addi", R(ops[0]), R(ops[1]), str(-k))
            if mn == "mul":
                assert k > 0 and k & (k - 1) == 0, "multiply by an immediate needs a power of two; load the constant into a register"
                sh = k.bit_length() - 1
                return E("add", R(ops[0]), "r0", R(ops[1]), f"lsl {sh}") if sh else E("or", R(ops[0]), "r0", R(ops[1]))
            return E(ALUI[mn], R(ops[0]), R(ops[1]), str(k))
    # general case: normalise operands
    spec = N.ISA.get(mn)
    if spec is None: raise ValueError(f"unknown instruction {mn!r}")
    fmt = spec[0]
    out = []
    for idx, o in enumerate(ops):
        o = o.strip()
        if fmt in ("B", "CB", "J", "BI") and idx == len(ops) - 1: out.append(o); continue          # label
        if o.startswith("["):
            inner = [p.strip() for p in o[1:-1].split(",")]
            parts = []
            for p in inner:
                if is_reg(p): parts.append(R(p))
                elif p.lower().startswith("lsl"): parts.append("lsl " + str(imm(p[3:].strip())))
                else: parts.append(str(imm(p)))
            out.append("[" + ", ".join(parts) + "]")
        elif is_reg(o): out.append(R(o))
        elif idx == 3 and fmt == "R" and o.split()[0].lower() in SHIFTS:
            t, _, k = o.partition(" "); out.append(f"{t.lower()} {imm(k)}")
        else: out.append(str(imm(o)))
    return E(mn, *out)


# ----------------------------------------------------------------------------- optimizer
def reads_writes(it):
    mn = it["mn"]; f = N.ISA[mn][0]; r, w = set(), set()
    g = lambda k: it.get(k)
    if f == "R": r |= {g("rs1"), g("rs2")}; w.add(g("rd"))
    elif f == "RV": r |= {g("rs1"), g("rs2")}; w.add(g("rd"))
    elif f == "R4": r |= {g("rs1"), g("rs2"), g("rc")}; w.add(g("rd"))
    elif f in ("U", "BF"): r.add(g("rs1")); w.add(g("rd"))
    elif f == "I": r.add(g("rs1")); w.add(g("rd"))
    elif f == "MOVHI": w.add(g("rd"))
    elif f == "LD": r.add(g("rs1")); w.add(g("rd"))
    elif f == "ST": r |= {g("rs1"), g("rd")}
    elif f == "LDX": r |= {g("rs1"), g("rs2")}; w.add(g("rd"))
    elif f == "STX": r |= {g("rs1"), g("rs2"), g("rd")}
    elif f == "LDP": r.add(g("rs1")); w |= {g("rd"), g("rs1")}
    elif f == "STP": r |= {g("rs1"), g("rd")}; w.add(g("rs1"))
    elif f == "MM":
        rng = set(range(g("rd"), g("rs2") + 1)); r.add(g("rs1"))
        if mn == "stm": r |= rng
        else: w |= rng
        if g("wb"): w.add(g("rs1"))
    elif f == "B": r |= {g("rs1"), g("rs2")}
    elif f in ("CB", "BI"): r.add(g("rs1"))
    elif f == "JR": r.add(g("rs1"))
    elif f == "CSRR": w.add(g("rd"))
    elif f == "CSRW": r.add(g("rs1"))
    if mn in ("bl", "blr"): w.add(30)
    r.discard(0); w.discard(0)
    return r, w


def remove_items(pr, drop):
    """Delete items at indices in `drop` and fix label indices."""
    new_idx, k = {}, 0
    for i in range(len(pr.items) + 1):
        new_idx[i] = k
        if i < len(pr.items) and i not in drop: k += 1
    pr.labels = {l: new_idx[i] for l, i in pr.labels.items()}
    pr.src_of = [s for i, s in enumerate(pr.src_of) if i not in drop]
    pr.items = [it for i, it in enumerate(pr.items) if i not in drop]


def optimize_program(pr):
    note = pr.notes.append
    changed = True
    while changed:
        changed = False
        at = {}
        for l, i in pr.labels.items(): at.setdefault(i, []).append(l)
        refs = {it["target"] for it in pr.items if "target" in it}
        it = pr.items
        # R1: shift into the add that overwrites the temporary ("lsl t, x, n ; add t, a, t" -> "add t, a, x, lsl n")
        for i in range(len(it) - 1):
            a, b = it[i], it[i + 1]
            if (a["mn"] == "add" and a["rs1"] == 0 and (a["st"] or a["sh"]) and a["rd"] != 0 and b["mn"] == "add" and not b["st"] and not b["sh"]
                    and not (i + 1 in at and any(l in refs for l in at[i + 1]))):
                t = a["rd"]
                for ra, rb in ((b["rs1"], b["rs2"]), (b["rs2"], b["rs1"])):
                    if rb == t and ra != t and b["rd"] == t:
                        it[i] = dict(a, rs1=ra, rd=t, rs2=a["rs2"]); it[i]["mn"] = "add"
                        src = pr.src_of[i]; note(f"line {src[1]}: fused shift and add into one shifted-operand add")
                        remove_items(pr, {i + 1}); changed = True; break
                if changed: break
        if changed: continue
        # R2: useless moves and no-ops
        for i, a in enumerate(it):
            useless = (a["mn"] == "addi" and a["imm"] == 0 and a["rd"] == a["rs1"]) or (a["mn"] in ("or", "add") and a["rd"] == a["rs2"] and a["rs1"] == 0 and not a["st"] and not a["sh"]) \
                or (a["mn"] == "add" and a["rd"] == 0)
            if useless:
                note(f"line {pr.src_of[i][1]}: removed a no-op ({a['mn']})"); remove_items(pr, {i}); changed = True; break
        if changed: continue
        # R3: load/store followed by pointer bump -> post-increment form
        for i in range(len(it) - 1):
            a, b = it[i], it[i + 1]
            if a["mn"] in ("lw", "sw") and a["imm"] == 0 and b["mn"] == "addi" and b["rd"] == b["rs1"] == a["rs1"] and a["rd"] != a["rs1"] \
                    and not (i + 1 in at and any(l in refs for l in at[i + 1])):
                it[i] = dict(a, mn="lwp" if a["mn"] == "lw" else "swp", imm=b["imm"])
                note(f"line {pr.src_of[i][1]}: fused {a['mn']} and pointer add into {it[i]['mn']}")
                remove_items(pr, {i + 1}); changed = True; break
        if changed: continue
        # R4: counting loop -> hardware loop when safe
        for j in range(1, len(it)):
            b, a = it[j], it[j - 1]
            if not (b["mn"] == "cbnz" and a["mn"] == "addi" and a["imm"] == -1 and a["rd"] == a["rs1"] == b["rs1"]): continue
            L = b["target"]; s = pr.labels.get(L)
            if s is None or s >= j - 1: continue
            rc = a["rd"]; body = list(range(s, j - 1))
            if not body: continue
            # label L only referenced by this branch; no other labels inside the body referenced from outside it
            if sum(1 for o in it if o.get("target") == L) != 1: continue
            inner_labels = [l for l, k in pr.labels.items() if s < k <= j and l not in (L,)]
            if any(l in refs for l in inner_labels): continue
            slots = {o["mn"] for o in (it[k] for k in body) if o["mn"] in ("loop0", "loop1")}
            if any("target" in it[k] and it[k]["mn"] not in ("loop0", "loop1") for k in body) or any(it[k]["mn"] in ("jr", "blr", "hlt") for k in body): continue
            if "loop0" in slots or (slots and "loop1" not in slots): continue
            slot = "loop0" if "loop1" in slots else "loop1"
            if any(rc in reads_writes(it[k])[1] for k in body): continue
            # counter dead after the loop? scan forward in straight-line code
            dead, k = False, j + 1
            while k < len(it):
                if any(l in refs for l in at.get(k, [])) and k > j + 1: break
                r_, w_ = reads_writes(it[k])
                if it[k]["mn"] == "hlt": dead = True; break
                if rc in r_: break
                if rc in w_: dead = True; break
                if "target" in it[k] or it[k]["mn"] in ("jr", "blr"): break
                k += 1
            if not dead:
                note(f"line {pr.src_of[j][1]}: loop could use a hardware loop, but register r{rc} is read after the loop; kept as is"); continue
            end_label = f"__end{j}_{L}"
            src = pr.src_of[s]
            loopins = dict(mn=slot, ln=0, rs1=rc, target=end_label)
            # build new list: [..s) + loopins + body + [j+1..)
            new_items = it[:s] + [loopins] + [it[k] for k in body] + it[j + 1:]
            new_src = pr.src_of[:s] + [src] + [pr.src_of[k] for k in body] + pr.src_of[j + 1:]
            def im(m): return m if m <= s else (m + 1 if m <= j - 1 else (j if m == j else m - 1))
            labels2 = {l: im(k) for l, k in pr.labels.items() if l != L}
            labels2[end_label] = j                                     # first item after the body in the new list
            pr.items, pr.src_of, pr.labels = new_items, new_src, labels2
            note(f"line {src[1]}: counting loop on r{rc} became {slot} (removed 2 instructions per iteration)")
            changed = True; break
        if changed: continue
    return pr


# ----------------------------------------------------------------------------- disassembler, listing, energy
def disasm(w, pc=0):
    d = N.decode(w); mn = d["mn"]; f = N.ISA[mn][0]; rn = lambda r: {30: "lr", 31: "sp"}.get(r, f"r{r}")
    if f == "R":
        sh = f", {['lsl', 'lsr', 'asr', 'ror'][d['st']]} {d['sh']}" if d["st"] or d["sh"] else ""
        return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}, {rn(d['rs2'])}{sh}"
    if f == "RV": return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}, {rn(d['rs2'])}"
    if f == "R4": return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}, {rn(d['rs2'])}, {rn(d['rc'])}"
    if f == "U": return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}"
    if f == "BF": return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}, {d['lsb']}, {d['w_']}"
    if f == "I":
        v = N.sx(d["imm"], 16) if mn in N.SIGNED_IMM else d["imm"]; return f"{mn} {rn(d['rd'])}, {rn(d['rs1'])}, {v}"
    if f == "MOVHI": return f"movhi {rn(d['rd'])}, {d['imm']:#x}"
    if f in ("LD", "ST"): return f"{mn} {rn(d['rd'])}, [{rn(d['rs1'])}, {N.sx(d['imm'], 16)}]"
    if f in ("LDX", "STX"): return f"{mn} {rn(d['rd'])}, [{rn(d['rs1'])}, {rn(d['rs2'])}, lsl {d['sh']}]"
    if f in ("LDP", "STP"): return f"{mn} {rn(d['rd'])}, [{rn(d['rs1'])}], {N.sx(d['imm'], 16)}"
    if f == "MM": return f"{mn} {rn(d['rs1'])}{'!' if d['wb'] else ''}, {rn(d['rd'])}, {rn(d['rs2'])}"
    if f == "B": return f"{mn} {rn(d['rb1'])}, {rn(d['rs1'])}, {pc + 4 * d['off16']:#x}"
    if f == "CB": return f"{mn} {rn(d['rb1'])}, {pc + 4 * d['off16']:#x}"
    if f == "BI": return f"{mn} {rn(d['rb1'])}, {d['bi_imm'] - 256 if d['bi_imm'] >= 128 and mn not in ('bltui', 'bgeui') else d['bi_imm']}, {pc + 4 * d['bi_off']:#x}"
    if f == "CSRR": return f"csrr {rn(d['rd'])}, {d['imm']}"
    if f == "CSRW": return f"csrw {d['imm']}, {rn(d['rs1'])}"
    if f == "J": return f"{mn} {pc + 4 * d['off26']:#x}"
    if f == "JR": return f"{mn} {rn(d['rs1'])}"
    return mn


# Relative energy weights: ASSUMED, not measured. Units are arbitrary ("e"). They exist to compare code variants on one machine model;
# replace with gate-level activity numbers when available (docs/architecture/NUL_ASSEMBLER.md).
E_FETCH = 1.0            # fetch + decode + issue of one instruction
E_CLASS = {"alu": 0.6, "alush": 0.8, "div": 6.0, "mul": 2.0, "sdot4": 3.0, "bit": 0.8, "csel": 0.8, "mem": 2.0, "memx": 2.2, "memp": 2.4,
           "memm": 0.0, "br": 0.5, "jump": 0.8, "loop": 0.6, "hlt": 0.0}
E_TAKEN, E_LOOPBACK = 0.5, 0.05
E_MM_WORD = 2.0          # one word moved by ldm/stm costs the same as a lw/sw access; the instruction itself pays one fetch only


def klass(mn):
    f = N.ISA[mn][0]
    if mn in ("mul", "madd"): return "mul"
    if mn in ("udiv", "sdiv", "urem", "srem"): return "div"
    if mn == "sdot4": return "sdot4"
    if mn == "csel": return "csel"
    if mn in ("cas", "amoadd", "amoswap"): return "mem"
    if f in ("U", "BF"): return "bit"
    if f in ("R", "RV", "I", "MOVHI"): return "alu"
    if f in ("LD", "ST"): return "mem"
    if f in ("LDX", "STX"): return "memx"
    if f in ("LDP", "STP"): return "memp"
    if f == "MM": return "memm"
    if f in ("B", "CB", "BI"): return "loop" if mn.startswith("loop") else "br"
    if f in ("J", "JR"): return "jump"
    if f in ("CSRR", "CSRW"): return "alu"
    if mn in ("syscall", "eret"): return "jump"
    return "hlt"


def energy(core):
    """Relative energy of a finished run on the ISS (see the assumed weights above)."""
    tot = 0.0
    for mn, c in core.hist.items():
        tot += c * (E_FETCH + E_CLASS[klass(mn)])
    tot += core.mm_words * E_MM_WORD
    tot += core.taken * E_TAKEN
    tot -= core.loop_jumps * 0.0
    tot += core.loop_jumps * E_LOOPBACK
    return tot


def listing(pr):
    at = {}
    for l, i in pr.labels.items(): at.setdefault(i, []).append(l)
    out = []
    for i, (w, it) in enumerate(zip(pr.words, pr.items)):
        for l in at.get(i, []): out.append(f"{l}:")
        out.append(f"  {N.BASE + 4 * i:08x}  {w:08x}  {disasm(w, N.BASE + 4 * i)}")
    for l in at.get(len(pr.items), []): out.append(f"{l}:")
    return "\n".join(out)


def assemble(text, filename="<input>", optimize=False, base=None, data_base=None):
    """-> Program"""
    return assemble_source(text, filename, optimize, base, data_base)


def assemble_object(text, filename="<input>"):
    """Assemble one file into a relocatable object (no optimizer). References to labels and .extern names in li/la/lal, bl/b (extern only)
    and .word are left as relocations; all other expressions must be constants. See docs/architecture/NUL_OBJECT.md."""
    global _OBJ
    _OBJ = dict(names=set(), globals=set(), externs=set(), relocs=[])
    try:
        pr = assemble_source(text, filename, False, 0, 0)
        undefined = _OBJ["externs"] & set(pr.labels) - {r[3] for r in _OBJ["relocs"]}
        pr.obj = _OBJ; pr.obj["textlabels"] = {k: 4 * v for k, v in pr.labels.items() if k in _OBJ["textlabels"]}
        pr.obj["datalabels"] = {k: (v, _OBJ["datasec"].get(k, "data")) for k, v in pr.syms.items() if k in _OBJ["names"] and k not in pr.obj["textlabels"] and k not in _OBJ["externs"]}
        return pr
    finally: _OBJ = None


def lint(pr, text):
    """Warnings for likely mistakes: labels nobody uses, writes to r0 (discarded), code that can never run. Returns (file, line, message) tuples."""
    out, nop = [], assemble("nop").words[0]
    used = lambda name: len(re.findall(r"(?<![\w.])" + re.escape(name) + r"(?![\w.])", text)) > 1
    at = lambda i: pr.src_of[i] if i < len(pr.src_of) else ("<input>", 0, "")
    labelled = set(pr.labels.values())
    for name, i in sorted(pr.labels.items(), key=lambda kv: kv[1]):
        if name.startswith((".L", "_")) or name in ("main", "start") or used(name): continue
        out.append((*at(i)[:2], f"label {name!r} is never used"))
    for i, it in enumerate(pr.items):
        if pr.words[i] != nop and it.get("rd") == 0 and N.ISA[it["mn"]][0] in ("R", "RV", "R4", "U", "BF", "I", "MOVHI", "LD", "LDX"):
            out.append((*at(i)[:2], f"{it['mn']} writes r0, the result is discarded"))
        if i and i not in labelled and pr.items[i - 1]["mn"] in ("b", "jr", "hlt", "eret"):
            out.append((*at(i)[:2], "unreachable code (follows an unconditional jump, return or halt and has no label)"))
    return out


def crc32_words(words):
    """CRC-32 (IEEE, as zlib and the nul_crc32 engine) of the code image, little-endian bytes."""
    import zlib
    return zlib.crc32(b"".join(w.to_bytes(4, "little") for w in words)) & 0xFFFFFFFF


def rom_verilog(words, depth, name="rom"):
    """A combinational ROM module (case statement) holding the code image; unused words read 0. Used for on-chip boot ROMs."""
    if len(words) > depth: raise AsmError(f"image has {len(words)} words, ROM holds {depth}")
    aw = max(1, (depth - 1).bit_length())
    L = [f"module {name} (input [{aw - 1}:0] a, output reg [31:0] d);", "    always @* case (a)"]
    L += [f"        {aw}'d{i}: d = 32'h{w:08x};" for i, w in enumerate(words)]
    L += ["        default: d = 32'h0;", "    endcase", "endmodule", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="NUL assembler")
    ap.add_argument("src", nargs="?"); ap.add_argument("-O", action="store_true", help="optimize and report")
    ap.add_argument("--list", action="store_true"); ap.add_argument("--map", action="store_true"); ap.add_argument("--run", action="store_true")
    ap.add_argument("--energy", action="store_true", help="run on the simulator and print relative energy (assumed weights)")
    ap.add_argument("--hex"); ap.add_argument("--bin"); ap.add_argument("--disasm", metavar="BIN")
    ap.add_argument("-D", action="append", default=[], metavar="NAME[=VALUE]", help="define a symbol for .if/.ifdef (value defaults to 1)")
    ap.add_argument("--lint", action="store_true", help="warn about unused labels, writes to r0 and unreachable code")
    ap.add_argument("--stats", action="store_true", help="instruction mix and code size")
    ap.add_argument("--crc", action="store_true", help="print the CRC-32 of the code image (what the on-chip CRC engine computes)")
    ap.add_argument("--max-words", type=int, metavar="N", help="fail if the code image is larger than N words (ROM budget)")
    ap.add_argument("--rom-verilog", metavar="NAME:DEPTH:FILE", help="write the code image as a Verilog ROM module")
    a = ap.parse_args(argv)
    if a.disasm:
        b = open(a.disasm, "rb").read()
        for i in range(0, len(b) - 3, 4): print(f"{N.BASE + i:08x}  {int.from_bytes(b[i:i + 4], 'little'):08x}  {disasm(int.from_bytes(b[i:i + 4], 'little'), N.BASE + i)}")
        return 0
    if not a.src: ap.error("source file required")
    for d in a.D:
        k, _, v = d.partition("="); DEFINES[k] = int(v, 0) if v else 1
    src_text = open(a.src).read()
    try: pr = assemble(src_text, a.src, a.O)
    except AsmError as e: print(e, file=sys.stderr); return 1
    print(f"{a.src}: {len(pr.words)} instructions ({4 * len(pr.words)} bytes), {len(pr.data)} bytes of data")
    for n in pr.notes: print("  opt:", n)
    if a.lint:
        w = lint(pr, src_text)
        for f_, n_, m_ in w: print(f"{a.src}:{n_}: warning: {m_}")
        print(f"lint: {len(w)} warning(s)")
    if a.stats:
        mix = {}
        for it in pr.items: mix[klass(it["mn"])] = mix.get(klass(it["mn"]), 0) + 1
        print("  code:", ", ".join(f"{k} {v}" for k, v in sorted(mix.items(), key=lambda kv: -kv[1])))
    if a.list: print(listing(pr))
    if a.map:
        for l, i in sorted(pr.labels.items(), key=lambda kv: kv[1]): print(f"  {N.BASE + 4 * i:08x}  {l}")
        for l, v in sorted(pr.syms.items(), key=lambda kv: kv[1]): print(f"  {v & 0xFFFFFFFF:08x}  {l}  (constant or data)")
    if a.max_words is not None and len(pr.words) > a.max_words: print(f"error: image is {len(pr.words)} words, budget is {a.max_words}", file=sys.stderr); return 1
    if a.crc: print(f"crc32 of {len(pr.words)} words: {crc32_words(pr.words):#010x}")
    if a.rom_verilog:
        nm, dp, fn = a.rom_verilog.split(":", 2); open(fn, "w").write(rom_verilog(pr.words, int(dp), nm)); print(f"wrote {fn}: module {nm}, {len(pr.words)} of {dp} words")
    if a.hex: open(a.hex, "w").write("".join(f"{w:08x}\n" for w in pr.words))
    if a.bin: open(a.bin, "wb").write(b"".join(w.to_bytes(4, "little") for w in pr.words))
    if a.run or a.energy:
        c = N.Core(pr.words, pr.data); n = c.run()
        print(f"ran {n} instructions, {c.taken} taken branches, {c.loop_jumps} hardware loop-backs")
        if a.run: print("  registers:", " ".join(f"r{i}={c.r[i]:#x}" for i in range(32) if c.r[i]))
        if a.energy: print(f"relative energy: {energy(c):.1f} e  (assumed weights, for comparing code variants only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
