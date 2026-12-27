/* NULCC: a small C compiler for NUL-ISA, written to show every stage: tokens -> syntax tree -> intermediate code (IR) -> assembly -> machine code.
   Language: int, unsigned, short, char (and unsigned forms), void, pointers, arrays (including arrays of arrays), functions (up to 4 arguments),
   if / while / do / for / switch / break / continue / return, all C operators on integers and pointers, string literals, global and local
   initializers, #define NAME value, sizeof, casts.  Not supported: structs, floats, goto, function pointers, varargs, more than 4 arguments.
   Output of the compiler is assembly for the NUL assembler (nulcore.js), which turns it into machine code.
   Intrinsics: print(x) (console), __clz __ctz __popcnt __bswap (bit instructions), __sdot4(a,b,acc), __madd(a,b,acc), __csel(cond,a,b), __min __max.
   Zp packed int8: __padd8 __psub8 __paddsat8 __pmax8 (two words), __phsum8 (one word). Za atomics: __cas(ptr, expected, new) returns the old word, __amoadd(ptr, v) and __amoswap(ptr, v) return the old word.
   Works in browsers (window.NULCC) and Node (module.exports). */
(function (root) {
  "use strict";
  var DATA_BASE = 0x80010000, STACK_TOP = 0x80030000, OUT_BASE = 0x80038000;
  function CErr(msg, line, col) { var e = new Error(msg); e.cline = line || 0; e.ccol = col || 0; e.isC = true; return e; }

  /* ================================================================ 1. lexer */
  var KW = "int unsigned signed short char void if else while do for return break continue switch case default sizeof const static extern volatile register struct typedef enum".split(" ");
  var OPS = ["<<=", ">>=", "...", "++", "--", "<<", ">>", "<=", ">=", "==", "!=", "&&", "||", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "->",
    "+", "-", "*", "/", "%", "&", "|", "^", "~", "!", "<", ">", "=", "?", ":", ";", ",", "(", ")", "{", "}", "[", "]", ".", "#"];
  function lex(src) {
    var toks = [], i = 0, line = 1, col = 1, defs = {}, n = src.length;
    function adv(k) { for (var j = 0; j < k; j++) { if (src[i] === "\n") { line++; col = 1; } else col++; i++; } }
    function esc(c) { return { n: 10, t: 9, r: 13, "0": 0, "\\": 92, "'": 39, '"': 34, a: 7, b: 8, f: 12, v: 11 }[c]; }
    while (i < n) {
      var c = src[i], l0 = line, c0 = col;
      if (c === "\n" || c === " " || c === "\t" || c === "\r") { adv(1); continue; }
      if (c === "/" && src[i + 1] === "/") { while (i < n && src[i] !== "\n") adv(1); continue; }
      if (c === "/" && src[i + 1] === "*") { adv(2); while (i < n && !(src[i] === "*" && src[i + 1] === "/")) adv(1); if (i >= n) throw CErr("unterminated comment", l0, c0); adv(2); continue; }
      if (c === "#") {                                   // preprocessor line
        var e = i; while (e < n && src[e] !== "\n") e++;
        var ln = src.slice(i, e), m = /^#\s*define\s+([A-Za-z_]\w*)\s+(.*)$/.exec(ln);
        if (m) defs[m[1]] = m[2].trim(); else if (/^#\s*include/.test(ln)) { /* ignored: there is no libc; print() and __intrinsics are built in */ }
        else throw CErr("unsupported preprocessor line: " + ln, l0, c0);
        adv(e - i); continue;
      }
      if (/[A-Za-z_]/.test(c)) {
        var s = i; while (i < n && /\w/.test(src[i])) adv(1);
        var id = src.slice(s, i);
        if (id in defs) {                                // object-like macro: lex the replacement text (no recursion)
          var sub = lex(defs[id]).tokens; sub.pop(); sub.forEach(function (t) { t.line = l0; t.col = c0; t.macro = id; toks.push(t); }); continue;
        }
        toks.push({ t: KW.indexOf(id) >= 0 ? "kw" : "id", v: id, line: l0, col: c0 }); continue;
      }
      if (/[0-9]/.test(c) || (c === "." && /[0-9]/.test(src[i + 1] || ""))) {
        var s2 = i, m2 = /^(0[xX][0-9a-fA-F]+|0[bB][01]+|[0-9]+)([uUlL]*)/.exec(src.slice(i));
        if (!m2) throw CErr("bad number", l0, c0);
        adv(m2[0].length); var txt = m2[1], v = /^0[bB]/.test(txt) ? parseInt(txt.slice(2), 2) : /^0[xX]/.test(txt) ? parseInt(txt, 16) : /^0[0-7]+$/.test(txt) ? parseInt(txt, 8) : parseInt(txt, 10);
        if (/[.eE]/.test(src[i] || "") && !/^0[xX]/.test(txt)) throw CErr("floating-point numbers are not supported", l0, c0);
        if (v > 0xFFFFFFFF) throw CErr("number does not fit in 32 bits", l0, c0);
        toks.push({ t: "num", v: v, uns: /[uU]/.test(m2[2]) || v > 0x7FFFFFFF, line: l0, col: c0, text: m2[0] }); continue;
      }
      if (c === "'") {
        adv(1); var ch = src[i]; if (ch === "\\") { adv(1); ch = esc(src[i]); if (ch === undefined) throw CErr("bad escape", line, col); } else ch = ch.charCodeAt(0);
        adv(1); if (src[i] !== "'") throw CErr("character constant must hold one character", l0, c0); adv(1);
        toks.push({ t: "num", v: ch, uns: false, line: l0, col: c0, text: "'" + String.fromCharCode(ch) + "'" }); continue;
      }
      if (c === '"') {
        adv(1); var bytes = [];
        while (i < n && src[i] !== '"') { if (src[i] === "\n") throw CErr("unterminated string", l0, c0); if (src[i] === "\\") { adv(1); var q = esc(src[i]); if (q === undefined) throw CErr("bad escape", line, col); bytes.push(q); } else bytes.push(src.charCodeAt(i) & 255); adv(1); }
        if (i >= n) throw CErr("unterminated string", l0, c0); adv(1);
        toks.push({ t: "str", v: bytes, line: l0, col: c0 }); continue;
      }
      var op = null; for (var k = 0; k < OPS.length; k++) if (src.startsWith(OPS[k], i)) { op = OPS[k]; break; }
      if (!op) throw CErr("unexpected character '" + c + "'", l0, c0);
      adv(op.length); toks.push({ t: "op", v: op, line: l0, col: c0 });
    }
    toks.push({ t: "eof", v: "<end>", line: line, col: col });
    return { tokens: toks, defs: defs };
  }

  /* ================================================================ 2. types and parser */
  var T = {
    int: { k: "int", sz: 4, sg: true }, uint: { k: "int", sz: 4, sg: false }, short: { k: "int", sz: 2, sg: true }, ushort: { k: "int", sz: 2, sg: false },
    char: { k: "int", sz: 1, sg: true }, uchar: { k: "int", sz: 1, sg: false }, void: { k: "void", sz: 0, sg: false }
  };
  var ptrTo = function (t) { return { k: "ptr", to: t, sz: 4, sg: false }; };
  var arrOf = function (t, n) { return { k: "arr", to: t, n: n, sz: t.sz * n, sg: false }; };
  var isInt = function (t) { return t.k === "int"; }, isPtr = function (t) { return t.k === "ptr" || t.k === "arr"; };
  var tname = function (t) { return t.k === "int" ? (t.sg ? "" : "unsigned ") + (t.sz === 4 ? "int" : t.sz === 2 ? "short" : "char") : t.k === "void" ? "void" : t.k === "struct" ? "struct " + (t.tag || "") : t.k === "func" ? "function" : t.k === "ptr" ? tname(t.to) + "*" : tname(t.to) + "[" + t.n + "]"; };

  function parse(toks) {
    var p = 0, structTags = {}, typedefs = {}, enumConsts = {};
    var peek = function (o) { return toks[p + (o || 0)]; };
    var isOp = function (v, o) { var t = peek(o); return t.t === "op" && t.v === v; };
    var isKw = function (v) { var t = peek(); return t.t === "kw" && t.v === v; };
    function err(msg, t) { t = t || peek(); throw CErr(msg, t.line, t.col); }
    function eat(v) { var t = peek(); if ((t.t === "op" || t.t === "kw") && t.v === v) { p++; return t; } err("expected '" + v + "' but found '" + t.v + "'"); }
    function accept(v) { if (isOp(v) || isKw(v)) { p++; return true; } return false; }
    function ident() { var t = peek(); if (t.t !== "id") err("expected a name but found '" + t.v + "'"); p++; return t; }
    var TYPEKW = ["int", "unsigned", "signed", "short", "char", "void", "const", "static", "extern", "volatile", "register", "struct", "typedef", "enum"];
    var isTypeTok = function (t) { return (t.t === "kw" && TYPEKW.indexOf(t.v) >= 0) || (t.t === "id" && Object.prototype.hasOwnProperty.call(typedefs, t.v)); };
    var isTypeStart = function () { return isTypeTok(peek()); };
    var sc = { ext: false, stat: false, cst: false, td: false };                 // storage class seen by the last baseType() (used for object files)
    function baseType() {
      var uns = false, sgn = false, base = null, seen = false, stype = null;
      for (;;) {
        var t = peek();
        if (t.t === "id" && !seen && Object.prototype.hasOwnProperty.call(typedefs, t.v)) { p++; stype = typedefs[t.v]; seen = true; continue; }
        if (t.t !== "kw") break;
        if (t.v === "enum") { if (seen) err("two types in a declaration"); p++; enumSpec(); stype = T.int; seen = true; continue; }
        if (t.v === "struct") { if (seen) err("two types in a declaration"); p++; stype = structSpec(); seen = true; continue; }
        if (t.v === "unsigned") { uns = true; seen = true; } else if (t.v === "signed") { sgn = true; seen = true; }
        else if (["const", "static", "extern", "volatile", "register", "typedef"].indexOf(t.v) >= 0) { if (t.v === "extern") sc.ext = true; if (t.v === "static") sc.stat = true; if (t.v === "const") sc.cst = true; if (t.v === "typedef") sc.td = true; }
        else if (t.v === "int" || t.v === "short" || t.v === "char" || t.v === "void") { if (base && !(base === "short" && t.v === "int")) err("two types in a declaration"); if (!base || t.v !== "int") base = t.v; seen = true; }
        else break;
        p++;
      }
      if (!seen) err("expected a type");
      if (stype) return stype;
      base = base || "int";
      if (base === "void") return T.void;
      return { int: uns ? T.uint : T.int, short: uns ? T.ushort : T.short, char: uns ? T.uchar : T.char }[base];
    }
    function pconst(e) {                                // constant expression while parsing (enum values)
      switch (e.n) {
        case "num": return e.v | 0;
        case "un": { var a = pconst(e.a); return e.o === "-" ? -a : e.o === "~" ? ~a : e.o === "!" ? (a ? 0 : 1) : a; }
        case "bin": { var x = pconst(e.a), y = pconst(e.b); switch (e.o) { case "+": return (x + y) | 0; case "-": return (x - y) | 0; case "*": return Math.imul(x, y); case "/": if (!y) err("division by zero in an enum value", e); return (x / y) | 0; case "%": if (!y) err("division by zero in an enum value", e); return x % y; case "<<": return x << y; case ">>": return x >> y; case "|": return x | y; case "&": return x & y; case "^": return x ^ y; case "<": return +(x < y); case ">": return +(x > y); case "<=": return +(x <= y); case ">=": return +(x >= y); case "==": return +(x === y); case "!=": return +(x !== y); case "&&": return +(x && y); case "||": return +(x || y); } break; }
        case "cond": return pconst(e.c) ? pconst(e.a) : pconst(e.b);
      }
      err("an enum value must be a constant expression", e);
    }
    function enumSpec() {                               // after the keyword: [tag] [{ NAME [= value], ... }]
      var t0 = peek(); if (peek().t === "id") p++;
      if (isOp("{")) {
        p++; var next = 0;
        while (!isOp("}")) {
          var nm = ident(); if (accept("=")) next = pconst(assign());
          if (Object.prototype.hasOwnProperty.call(enumConsts, nm.v)) err("enumerator '" + nm.v + "' declared twice", nm);
          enumConsts[nm.v] = next++;
          if (!accept(",")) break;
        }
        eat("}");
      } else if (t0.t !== "id") err("expected an enum tag or '{'", t0);
    }
    function structSpec() {                             // after the keyword: [tag] [{ fields }]
      var tag = null, t0 = peek(); if (peek().t === "id") tag = ident().v;
      var st = tag && structTags[tag];
      if (!st) { st = { k: "struct", tag: tag, fields: null, sz: 0, sg: false, al: 1 }; if (tag) structTags[tag] = st; }
      if (isOp("{")) {
        if (st.fields) err("struct " + tag + " defined twice", t0);
        p++; var fields = [];
        while (!isOp("}")) {
          if (peek().t === "eof") err("missing '}' in struct", t0);
          var fbt = baseType();
          do { var fd = declarator(fbt); fields.push({ name: fd.name, type: fd.type, tok: fd.tok }); } while (accept(","));
          eat(";");
        }
        p++; st.fields = fields;
      } else if (!tag) err("expected a struct tag or '{'", t0);
      return st;
    }
    function paramList() {                              // after '(': parameters up to and including ')'
      var params = [];
      if (isKw("void") && isOp(")", 1)) p++;
      else if (!isOp(")")) do { var pt = baseType(); var pd, ks = 0; while (isOp("*", ks) || (toks[p + ks] && toks[p + ks].t === "kw" && toks[p + ks].v === "const")) ks++; if (isOp(",", ks) || isOp(")", ks)) { while (ks-- > 0) { if (accept("*")) pt = ptrTo(pt); else p++; } pd = { name: "_", type: pt }; } else pd = declarator(pt); if (pd.type.k === "arr") pd.type = ptrTo(pd.type.to); params.push(pd); } while (accept(","));
      eat(")"); return params;
    }
    function declarator(bt) {                           // returns {name, type, params?}
      var t = bt; while (accept("*")) { while (isKw("const")) p++; t = ptrTo(t); }
      if (isOp("(") && isOp("*", 1)) {                  // function pointer: ret (*name[dims])(params)
        p++; var ks = 0; while (accept("*")) ks++;
        var fnm = ident(), fdims = [];
        while (accept("[")) { fdims.push(expr(true)); eat("]"); }
        eat(")"); eat("("); var fparams = paramList();
        var ft = { k: "func", ret: t, params: fparams, sz: 0, sg: false };
        for (var q = 0; q < ks; q++) ft = ptrTo(ft);
        for (var k2 = fdims.length - 1; k2 >= 0; k2--) ft = { k: "arr", to: ft, nExpr: fdims[k2], n: null, sz: 0, sg: false, line: fnm.line };
        return { name: fnm.v, type: ft, tok: fnm };
      }
      var nm = ident();
      var dims = [];
      while (accept("[")) { if (isOp("]")) { dims.push(null); } else dims.push(expr(true)); eat("]"); }
      for (var k = dims.length - 1; k >= 0; k--) t = { k: "arr", to: t, nExpr: dims[k], n: null, sz: 0, sg: false, line: nm.line };
      return { name: nm.v, type: t, tok: nm };
    }
    function typeName() { var bt = baseType(), t = bt; while (accept("*")) t = ptrTo(t); return t; }

    function primary() {
      var t = peek();
      if (t.t === "num") { p++; return { n: "num", v: t.v, uns: t.uns, line: t.line, col: t.col }; }
      if (t.t === "str") { p++; var bytes = t.v.slice(); while (peek().t === "str") bytes = bytes.concat(toks[p++].v); return { n: "str", v: bytes, line: t.line, col: t.col }; }
      if (t.t === "id") { p++; if (Object.prototype.hasOwnProperty.call(enumConsts, t.v)) return { n: "num", v: enumConsts[t.v], line: t.line, col: t.col }; return { n: "id", name: t.v, line: t.line, col: t.col }; }
      if (isOp("(")) { p++; var e = expr(); eat(")"); return e; }
      err("expected an expression but found '" + t.v + "'");
    }
    function postfix() {
      var e = primary();
      for (;;) {
        var t = peek();
        if (isOp("[")) { p++; var i = expr(); eat("]"); e = { n: "index", a: e, i: i, line: t.line, col: t.col }; }
        else if (isOp("(")) {
          p++; var args = []; if (!isOp(")")) { do args.push(assign()); while (accept(",")); } eat(")");
          e = e.n === "id" ? { n: "call", name: e.name, args: args, line: e.line, col: e.col } : { n: "call", name: null, callee: e, args: args, line: e.line, col: e.col };
        }
        else if (isOp("++") || isOp("--")) { p++; e = { n: "post", o: t.v, a: e, line: t.line, col: t.col }; }
        else if (isOp(".") || isOp("->")) { p++; var mn = ident(); e = { n: "member", a: e, name: mn.v, arrow: t.v === "->", line: t.line, col: t.col }; }
        else return e;
      }
    }
    function unary() {
      var t = peek();
      if (isOp("++") || isOp("--")) { p++; return { n: "pre", o: t.v, a: unary(), line: t.line, col: t.col }; }
      if (isOp("-") || isOp("+") || isOp("!") || isOp("~") || isOp("*") || isOp("&")) { p++; return { n: "un", o: t.v, a: unary(), line: t.line, col: t.col }; }
      if (isKw("sizeof")) {
        p++;
        if (isOp("(") && isTypeTok(toks[p + 1])) { p++; var ty = typeName(); eat(")"); return { n: "sizeoft", type: ty, line: t.line, col: t.col }; }
        return { n: "sizeofe", a: unary(), line: t.line, col: t.col };
      }
      if (isOp("(") && isTypeTok(toks[p + 1])) { p++; var ty2 = typeName(); eat(")"); return { n: "cast", type: ty2, a: unary(), line: t.line, col: t.col }; }
      return postfix();
    }
    var PREC = [["||"], ["&&"], ["|"], ["^"], ["&"], ["==", "!="], ["<", ">", "<=", ">="], ["<<", ">>"], ["+", "-"], ["*", "/", "%"]];
    function binary(lv) {
      if (lv >= PREC.length) return unary();
      var l = binary(lv + 1);
      for (;;) {
        var t = peek(); if (t.t !== "op" || PREC[lv].indexOf(t.v) < 0) return l;
        p++; var r = binary(lv + 1); l = { n: "bin", o: t.v, a: l, b: r, line: t.line, col: t.col };
      }
    }
    function ternary() {
      var c = binary(0);
      if (isOp("?")) { var t = peek(); p++; var a = expr(); eat(":"); var b = ternary(); return { n: "cond", c: c, a: a, b: b, line: t.line, col: t.col }; }
      return c;
    }
    function assign() {
      var l = ternary(), t = peek();
      if (t.t === "op" && ["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="].indexOf(t.v) >= 0) { p++; var r = assign(); return { n: "assign", o: t.v, a: l, b: r, line: t.line, col: t.col }; }
      return l;
    }
    function expr(noComma) { var e = assign(); while (!noComma && isOp(",")) { var t = peek(); p++; e = { n: "comma", a: e, b: assign(), line: t.line, col: t.col }; } return e; }

    function initializer() {
      if (isOp("{")) { var t = peek(); p++; var items = []; if (!isOp("}")) { do { if (isOp("}")) break; items.push(initializer()); } while (accept(",")); } eat("}"); return { n: "list", items: items, line: t.line, col: t.col }; }
      return assign();
    }
    function localDecl() {
      sc.td = false; var bt = baseType(), decls = [];
      if (sc.td) { do { var td1 = declarator(bt); typedefs[td1.name] = td1.type; } while (accept(",")); var tk = peek(); eat(";"); return { n: "empty", line: tk.line, col: tk.col }; }
      if (isOp(";")) { var tk2 = peek(); p++; return { n: "empty", line: tk2.line, col: tk2.col }; }
      do { var d = declarator(bt); if (accept("=")) d.init = initializer(); decls.push(d); } while (accept(","));
      eat(";"); return { n: "decl", decls: decls, line: decls[0].tok.line, col: decls[0].tok.col };
    }
    function block() {
      var t = eat("{"), body = [];
      while (!isOp("}")) { if (peek().t === "eof") err("missing '}'", t); body.push(statement()); }
      p++; return { n: "block", body: body, line: t.line, col: t.col };
    }
    function statement() {
      var t = peek();
      if (isOp("{")) return block();
      if (isTypeStart()) return localDecl();
      if (isOp(";")) { p++; return { n: "empty", line: t.line, col: t.col }; }
      if (isKw("if")) { p++; eat("("); var c = expr(); eat(")"); var a = statement(), b = null; if (accept("else")) b = statement(); return { n: "if", c: c, a: a, b: b, line: t.line, col: t.col }; }
      if (isKw("while")) { p++; eat("("); var wc = expr(); eat(")"); return { n: "while", c: wc, body: statement(), line: t.line, col: t.col }; }
      if (isKw("do")) { p++; var db = statement(); eat("while"); eat("("); var dc = expr(); eat(")"); eat(";"); return { n: "dowhile", c: dc, body: db, line: t.line, col: t.col }; }
      if (isKw("for")) {
        p++; eat("("); var init = null;
        if (isTypeStart()) init = localDecl(); else if (!isOp(";")) { init = { n: "exprstmt", e: expr(), line: t.line, col: t.col }; eat(";"); } else p++;
        var fc = isOp(";") ? null : expr(); eat(";"); var fs = isOp(")") ? null : expr(); eat(")");
        return { n: "for", init: init, c: fc, step: fs, body: statement(), line: t.line, col: t.col };
      }
      if (isKw("return")) { p++; var re = isOp(";") ? null : expr(); eat(";"); return { n: "return", e: re, line: t.line, col: t.col }; }
      if (isKw("break")) { p++; eat(";"); return { n: "break", line: t.line, col: t.col }; }
      if (isKw("continue")) { p++; eat(";"); return { n: "continue", line: t.line, col: t.col }; }
      if (isKw("switch")) {
        p++; eat("("); var se = expr(); eat(")"); var sb = eat("{"), items = [];
        while (!isOp("}")) {
          var ct = peek();
          if (accept("case")) { var cv = ternary(); eat(":"); items.push({ n: "case", v: cv, line: ct.line, col: ct.col }); }
          else if (accept("default")) { eat(":"); items.push({ n: "default", line: ct.line, col: ct.col }); }
          else { if (peek().t === "eof") err("missing '}'", sb); items.push(statement()); }
        }
        p++; return { n: "switch", e: se, items: items, line: t.line, col: t.col };
      }
      if (peek().t === "id" && isOp(":", 1)) err("goto and labels are not supported");
      var e = expr(); eat(";"); return { n: "exprstmt", e: e, line: t.line, col: t.col };
    }
    function program() {
      var items = [];
      while (peek().t !== "eof") {
        sc.ext = false; sc.stat = false; sc.cst = false; sc.td = false; var bt = baseType(), ext = sc.ext, stat = sc.stat, cst = sc.cst, td = sc.td;
        if (td) { do { var td0 = declarator(bt); typedefs[td0.name] = td0.type; } while (accept(",")); eat(";"); continue; }
        if (isOp(";")) { p++; continue; }                 // a struct definition on its own
        var d = declarator(bt);
        if (isOp("(")) {                                  // function
          p++; var params = paramList();
          var f = { n: "func", name: d.name, ret: d.type, params: params, body: null, stat: stat, line: d.tok.line, col: d.tok.col };
          if (isOp("{")) f.body = block(); else eat(";");
          items.push(f);
        } else {
          var decls = [d]; d.ext = ext; d.stat = stat; d.cst = cst;
          if (accept("=")) d.init = initializer();
          while (accept(",")) { var d2 = declarator(bt); d2.ext = ext; d2.stat = stat; d2.cst = cst; if (accept("=")) d2.init = initializer(); decls.push(d2); }
          eat(";"); items.push({ n: "gdecl", decls: decls, line: d.tok.line, col: d.tok.col });
        }
      }
      return { n: "program", items: items };
    }
    return program();
  }

  /* ================================================================ AST pretty printer */
  function astText(ast) {
    var out = [];
    function ty(t) { return tname(t.nExpr ? { k: "arr", to: t.to, n: "?" } : t); }
    function w(ind, s) { out.push("  ".repeat(ind) + s); }
    function ex(e, ind) {
      switch (e.n) {
        case "num": w(ind, "Number " + e.v); break;
        case "str": w(ind, "String \"" + String.fromCharCode.apply(null, e.v).replace(/\n/g, "\\n") + "\""); break;
        case "id": w(ind, "Name " + e.name); break;
        case "bin": w(ind, "Binary " + e.o); ex(e.a, ind + 1); ex(e.b, ind + 1); break;
        case "un": w(ind, "Unary " + e.o); ex(e.a, ind + 1); break;
        case "pre": case "post": w(ind, (e.n === "pre" ? "Prefix " : "Postfix ") + e.o); ex(e.a, ind + 1); break;
        case "assign": w(ind, "Assign " + e.o); ex(e.a, ind + 1); ex(e.b, ind + 1); break;
        case "cond": w(ind, "Conditional ?:"); ex(e.c, ind + 1); ex(e.a, ind + 1); ex(e.b, ind + 1); break;
        case "call": w(ind, "Call " + e.name); e.args.forEach(function (a) { ex(a, ind + 1); }); break;
        case "index": w(ind, "Index []"); ex(e.a, ind + 1); ex(e.i, ind + 1); break;
        case "member": w(ind, "Member " + (e.arrow ? "->" : ".") + e.name); ex(e.a, ind + 1); break;
        case "cast": w(ind, "Cast to " + tname(e.type)); ex(e.a, ind + 1); break;
        case "sizeoft": w(ind, "Sizeof " + tname(e.type)); break;
        case "sizeofe": w(ind, "Sizeof expression"); ex(e.a, ind + 1); break;
        case "comma": w(ind, "Comma"); ex(e.a, ind + 1); ex(e.b, ind + 1); break;
        case "list": w(ind, "Initializer list"); e.items.forEach(function (a) { ex(a, ind + 1); }); break;
        default: w(ind, e.n);
      }
    }
    function st(s, ind) {
      if (!s) return;
      switch (s.n) {
        case "block": w(ind, "Block"); s.body.forEach(function (x) { st(x, ind + 1); }); break;
        case "decl": s.decls.forEach(function (d) { w(ind, "Declare " + d.name + " : " + ty(d.type)); if (d.init) ex(d.init, ind + 1); }); break;
        case "if": w(ind, "If"); ex(s.c, ind + 1); w(ind, "Then"); st(s.a, ind + 1); if (s.b) { w(ind, "Else"); st(s.b, ind + 1); } break;
        case "while": w(ind, "While"); ex(s.c, ind + 1); st(s.body, ind + 1); break;
        case "dowhile": w(ind, "Do-while"); st(s.body, ind + 1); ex(s.c, ind + 1); break;
        case "for": w(ind, "For"); if (s.init) st(s.init, ind + 1); if (s.c) { w(ind + 1, "condition"); ex(s.c, ind + 2); } if (s.step) { w(ind + 1, "step"); ex(s.step, ind + 2); } st(s.body, ind + 1); break;
        case "return": w(ind, "Return"); if (s.e) ex(s.e, ind + 1); break;
        case "exprstmt": w(ind, "Expression"); ex(s.e, ind + 1); break;
        case "switch": w(ind, "Switch"); ex(s.e, ind + 1); s.items.forEach(function (x) { if (x.n === "case") { w(ind + 1, "case"); ex(x.v, ind + 2); } else if (x.n === "default") w(ind + 1, "default"); else st(x, ind + 1); }); break;
        default: w(ind, s.n[0].toUpperCase() + s.n.slice(1));
      }
    }
    ast.items.forEach(function (it) {
      if (it.n === "func") { w(0, "Function " + it.name + "(" + it.params.map(function (q) { return ty(q.type) + " " + q.name; }).join(", ") + ") returns " + tname(it.ret) + (it.body ? "" : "  [declaration only]")); if (it.body) st(it.body, 1); }
      else it.decls.forEach(function (d) { w(0, "Global " + d.name + " : " + ty(d.type)); if (d.init) ex(d.init, 1); });
    });
    return out.join("\n");
  }

  /* ================================================================ 3. IR generation */
  var CMP = { "==": "eq", "!=": "ne", "<": "lt", "<=": "le", ">": "gt", ">=": "ge" };
  var INTR1 = { __clz: "clz", __ctz: "ctz", __popcnt: "popcnt", __bswap: "bswap", __phsum8: "phsum8" };
  var INTR2 = { __padd8: "padd8", __psub8: "psub8", __paddsat8: "paddsat8", __pmax8: "pmax8", __amoadd: "amoadd", __amoswap: "amoswap" };   // Zp packed int8, Za atomics
  var fits16 = function (v) { return v >= -32768 && v <= 32767; };
  function s32(v) { return v | 0; }

  function generate(ast, opt) {
    var globals = {}, funcs = {}, strings = [], dataItems = [], errors = [];
    var fn = null;                                        // current function state

    function constEval(e) {                               // returns {v, t} or null
      switch (e.n) {
        case "num": return { v: e.v | 0, t: e.uns ? T.uint : T.int };
        case "sizeoft": return { v: finalType(e.type).sz, t: T.uint };
        case "un": { var a = constEval(e.a); if (!a) return null; if (e.o === "-") return { v: s32(-a.v), t: a.t }; if (e.o === "+") return a; if (e.o === "~") return { v: ~a.v, t: a.t }; if (e.o === "!") return { v: a.v ? 0 : 1, t: T.int }; return null; }
        case "cast": { var c = constEval(e.a); if (!c || !isInt(e.type)) return null; return { v: wrapTo(c.v, e.type), t: e.type }; }
        case "cond": { var cc = constEval(e.c); if (!cc) return null; return cc.v ? constEval(e.a) : constEval(e.b); }
        case "bin": {
          var x = constEval(e.a), y = constEval(e.b); if (!x || !y) return null;
          var uns = !x.t.sg || !y.t.sg ? true : false, t = uns ? T.uint : T.int, o = e.o, a2 = x.v | 0, b2 = y.v | 0, r;
          switch (o) {
            case "+": r = a2 + b2; break; case "-": r = a2 - b2; break; case "*": r = Math.imul(a2, b2); break;
            case "/": if (b2 === 0) return null; r = uns ? ((a2 >>> 0) / (b2 >>> 0)) | 0 : (a2 / b2) | 0; break;
            case "%": if (b2 === 0) return null; r = uns ? ((a2 >>> 0) % (b2 >>> 0)) | 0 : a2 % b2; break;
            case "&": r = a2 & b2; break; case "|": r = a2 | b2; break; case "^": r = a2 ^ b2; break;
            case "<<": r = a2 << (b2 & 31); t = x.t.sg ? T.int : T.uint; break; case ">>": r = x.t.sg ? a2 >> (b2 & 31) : (a2 >>> (b2 & 31)) | 0; t = x.t.sg ? T.int : T.uint; break;
            case "==": r = +(a2 === b2); t = T.int; break; case "!=": r = +(a2 !== b2); t = T.int; break;
            case "<": r = +(uns ? (a2 >>> 0) < (b2 >>> 0) : a2 < b2); t = T.int; break; case ">": r = +(uns ? (a2 >>> 0) > (b2 >>> 0) : a2 > b2); t = T.int; break;
            case "<=": r = +(uns ? (a2 >>> 0) <= (b2 >>> 0) : a2 <= b2); t = T.int; break; case ">=": r = +(uns ? (a2 >>> 0) >= (b2 >>> 0) : a2 >= b2); t = T.int; break;
            case "&&": r = +(!!a2 && !!b2); t = T.int; break; case "||": r = +(!!a2 || !!b2); t = T.int; break; default: return null;
          }
          return { v: r | 0, t: t };
        }
      }
      return null;
    }
    function wrapTo(v, t) { if (t.sz === 4) return v | 0; var m = (1 << (8 * t.sz)) - 1, x = v & m; return t.sg && (x >> (8 * t.sz - 1)) ? x - (m + 1) : x; }
    function alignOf(t) { return t.k === "arr" ? alignOf(t.to) : t.k === "struct" ? t.al : (t.sz || 1); }
    function layoutStruct(t) {                            // field offsets: natural alignment, size rounded up to the largest alignment
      if (t.done || t.busy) return t;
      if (!t.fields) return t;                            // incomplete: usable only through pointers
      t.busy = true; var off = 0, al = 1, seen = {};
      t.fields.forEach(function (f) {
        if (seen[f.name]) throw CErr("duplicate member '" + f.name + "'", f.tok && f.tok.line, f.tok && f.tok.col); seen[f.name] = true;
        var ft = finalType(f.type);
        if (ft.k === "struct" && !ft.fields) throw CErr("member '" + f.name + "' has an incomplete struct type", f.tok && f.tok.line, f.tok && f.tok.col);
        if (ft.k === "void" || (ft.k === "arr" && ft.n === null)) throw CErr("member '" + f.name + "' needs a complete type", f.tok && f.tok.line, f.tok && f.tok.col);
        var a = alignOf(ft); off = (off + a - 1) & ~(a - 1); f.type = ft; f.off = off; off += ft.sz; if (a > al) al = a;
      });
      t.al = al; t.sz = (off + al - 1) & ~(al - 1); t.busy = false; t.done = true; return t;
    }
    function finalType(t) {                               // resolve array dimension expressions
      if (t.k === "struct") return layoutStruct(t);
      if (t.k === "arr") {
        var el = finalType(t.to); var n = t.n;
        if (n === null) { if (t.nExpr) { var c = constEval(t.nExpr); if (!c || c.v < 0) throw CErr("array size must be a constant", t.line); n = c.v; } else n = null; }
        return { k: "arr", to: el, n: n, sz: n === null ? 0 : n * el.sz, sg: false };
      }
      if (t.k === "ptr") return ptrTo(finalType(t.to));
      if (t.k === "func") return { k: "func", ret: finalType(t.ret), params: t.params, sz: 0, sg: false };
      return t;
    }
    var fail = function (msg, e) { throw CErr(msg, e && e.line, e && e.col); };

    /* ---- globals ---- */
    ast.items.forEach(function (it) {
      if (it.n === "func") {
        var prev = funcs[it.name];
        if (prev && prev.body && it.body) fail("function '" + it.name + "' defined twice", it);
        if (!prev || it.body) funcs[it.name] = it;
        if (it.params.length > 4) fail("functions take at most 4 arguments in this compiler (a0 to a3)", it);
      } else it.decls.forEach(function (d) {
        if (globals[d.name]) { if (d.ext || (globals[d.name].ext && !d.ext)) { if (!d.ext) { globals[d.name].ext = false; globals[d.name].init = d.init; globals[d.name].stat = d.stat; } return; } fail("'" + d.name + "' declared twice", d.tok); }
        var ty = finalType(d.type);
        if (ty.k === "arr" && ty.n === null && d.init) { ty.n = d.init.n === "list" ? d.init.items.length : d.init.n === "str" ? d.init.v.length + 1 : 0; ty.sz = ty.n * ty.to.sz; }
        if (ty.k === "void") fail("variable of type void", d.tok);
        globals[d.name] = { name: d.name, type: ty, init: d.init, tok: d.tok, ext: !!d.ext && !d.init, stat: !!d.stat, cst: !!d.cst };
      });
    });

    /* ---- per function ---- */
    var labelN = 0;
    function genFunction(f) {
      var ir = [], nv = 0, vnames = [], scopes = [{}], slots = [], loopStack = [], hwDepth = 0, hasCall = false, usesPrint = false;
      var addrTaken = {};
      (function scan(n) {                                  // names whose address is taken must live in memory
        if (!n || typeof n !== "object") return;
        if (Array.isArray(n)) { n.forEach(scan); return; }
        if (n.n === "un" && n.o === "&") { var q = n.a; while (q && (q.n === "index" || q.n === "member" && !q.arrow || q.n === "un" && q.o === "*")) q = q.a; if (q && q.n === "id") addrTaken[q.name] = true; }
        Object.keys(n).forEach(function (k) { if (k !== "type" && k !== "tok") scan(n[k]); });
      })(f.body);
      var st = { ir: ir, name: f.name };
      fn = st;
      var newv = function (name) { vnames[nv] = name || null; return nv++; };
      var emit = function (o) { o.line = curLine; ir.push(o); return o; };
      var curLine = f.line;
      var newLabel = function (h) { return ".L" + f.name + "_" + (h || "L") + (++labelN); };
      function lookup(name) { for (var i = scopes.length - 1; i >= 0; i--) if (name in scopes[i]) return scopes[i][name]; return globals[name] ? { g: globals[name] } : null; }
      function newSlot(size, name) { var s = { id: slots.length, size: Math.max(4, (size + 3) & ~3), name: name }; slots.push(s); return s.id; }
      function declare(name, type, tok) {
        var cur = scopes[scopes.length - 1];
        if (name in cur) fail("'" + name + "' declared twice in this scope", tok);
        var sym;
        if (type.k === "struct" && !type.fields) fail("variable of incomplete struct type", tok);
        if (type.k === "arr" || type.k === "struct" || addrTaken[name]) sym = { name: name, type: type, slot: newSlot(type.sz, name) };
        else sym = { name: name, type: type, v: newv(name) };
        cur[name] = sym; return sym;
      }

      /* conversions */
      function ext(v, t) {                                 // truncate a 32-bit value to a small type
        if (!isInt(t) || t.sz === 4) return v;
        var d = newv(); emit({ op: "un", o: t.sg ? (t.sz === 1 ? "sextb" : "sexth") : (t.sz === 1 ? "zextb" : "zexth"), d: d, a: v }); return d;
      }
      function li(k) { var d = newv(); emit({ op: "li", d: d, v: k | 0 }); return d; }
      function decay(r) { return r; }
      function usual(a, b) { return (isPtr(a) || isPtr(b)) ? T.uint : (a.sz === 4 && !a.sg) || (b.sz === 4 && !b.sg) ? T.uint : T.int; }
      var promote = function (t) { return isInt(t) && t.sz < 4 ? T.int : t; };

      /* rvalue: returns {v: vreg, t: type} */
      function rv(e) {
        curLine = e.line || curLine;
        var c = constEval(e);
        if (c && e.n !== "id") return { v: li(c.v), t: c.t, c: c.v };
        switch (e.n) {
          case "id": {
            var s = lookup(e.name); if (!s && funcs[e.name]) return funcAddr(e.name);
            if (!s) fail("unknown name '" + e.name + "'", e);
            if (s.g) { var gt = s.g.type, a = newv(); emit({ op: "lea_glob", d: a, sym: s.g.name }); if (gt.k === "arr") return { v: a, t: ptrTo(gt.to) }; var d = newv(); emit({ op: "ld", d: d, base: a, off: 0, sz: gt.sz, sg: gt.sg }); return { v: d, t: gt }; }
            if (s.type.k === "struct") fail("a struct cannot be used as a value; use its members or its address", e);
            if (s.type.k === "arr") { var a2 = newv(); emit({ op: "lea_local", d: a2, slot: s.slot }); return { v: a2, t: ptrTo(s.type.to) }; }
            if (s.slot !== undefined) { var a3 = newv(), d3 = newv(); emit({ op: "lea_local", d: a3, slot: s.slot }); emit({ op: "ld", d: d3, base: a3, off: 0, sz: s.type.sz, sg: s.type.sg }); return { v: d3, t: s.type }; }
            return { v: s.v, t: s.type, isVar: true };
          }
          case "str": { var lab = internString(e.v), a4 = newv(); emit({ op: "lea_glob", d: a4, sym: lab }); return { v: a4, t: ptrTo(T.char) }; }
          case "sizeofe": return { v: li(typeOf(e.a).sz), t: T.uint };
          case "cast": { var x = rv(e.a); var tt = finalType(e.type); if (tt.k === "void") return { v: x.v, t: tt }; return { v: ext(x.v, tt), t: tt }; }
          case "comma": rv(e.a); return rv(e.b);
          case "un": return unaryRv(e);
          case "bin": return binaryRv(e);
          case "assign": return assignRv(e);
          case "pre": case "post": return incdec(e);
          case "cond": {
            var Lf = newLabel("else"), Le = newLabel("end"), res = newv(), ta;
            branchFalse(e.c, Lf);
            var A = rv(e.a); ta = A.t; emit({ op: "mov", d: res, a: A.v }); emit({ op: "jmp", l: Le });
            emit({ op: "label", l: Lf }); var B = rv(e.b); emit({ op: "mov", d: res, a: B.v }); emit({ op: "label", l: Le });
            return { v: res, t: isPtr(ta) ? ta : isPtr(B.t) ? B.t : usual(promote(ta), promote(B.t)) };
          }
          case "call": return callRv(e);
          case "index": case "member": { var lv = lval(e); return loadLv(lv); }
          case "num": return { v: li(e.v), t: e.uns ? T.uint : T.int };
        }
        fail("cannot compile this expression", e);
      }
      function typeOf(e) {                                 // type of an expression without emitting code
        var save = ir.length, sv = nv, r;
        try { r = e.n === "id" ? (lookup(e.name) ? (lookup(e.name).g ? lookup(e.name).g.type : lookup(e.name).type) : funcs[e.name] ? ptrTo(funcType(e.name)) : fail("unknown name '" + e.name + "'", e)) : (function () { var q = rvOrLv(e); return q.t; })(); }
        finally { ir.length = save; nv = sv; }
        return r;
      }
      function rvOrLv(e) { if (e.n === "index" || e.n === "member" || (e.n === "un" && e.o === "*")) { var lv = lval(e); return { t: lv.type }; } return rv(e); }
      function internString(bytes) {
        var key = bytes.join(","); for (var i = 0; i < strings.length; i++) if (strings[i].key === key) return strings[i].label;
        var l = "_str" + strings.length; strings.push({ key: key, label: l, bytes: bytes }); return l;
      }

      /* lvalues: {kind:'reg', v, type, sym} or {kind:'mem', base, off, type, idx?} */
      function lval(e) {
        curLine = e.line || curLine;
        if (e.n === "id") {
          var s = lookup(e.name); if (!s) fail("unknown name '" + e.name + "'", e);
          if (s.g) { var a = newv(); emit({ op: "lea_glob", d: a, sym: s.g.name }); return { kind: "mem", base: a, off: 0, type: s.g.type }; }
          if (s.slot !== undefined) { var a2 = newv(); emit({ op: "lea_local", d: a2, slot: s.slot }); return { kind: "mem", base: a2, off: 0, type: s.type }; }
          return { kind: "reg", v: s.v, type: s.type };
        }
        if (e.n === "un" && e.o === "*") { var p = rv(e.a); if (!isPtr(p.t)) fail("cannot dereference a non-pointer", e); return { kind: "mem", base: p.v, off: 0, type: p.t.to }; }
        if (e.n === "index") {
          var bs = rv(e.a); if (!isPtr(bs.t)) fail("indexing needs a pointer or an array", e);
          var el = bs.t.to, ci = constEval(e.i);
          if (ci && fits16(ci.v * el.sz)) return { kind: "mem", base: bs.v, off: ci.v * el.sz, type: el };
          var ix = rv(e.i); if (!isInt(ix.t)) fail("array index must be an integer", e);
          if (opt.indexed && el.sz === 4 && el.k !== "arr") return { kind: "mem", base: bs.v, idx: ix.v, shift: 2, off: 0, type: el };
          var sc = scale(ix.v, el.sz), ad = newv(); emit({ op: "bin", o: "add", d: ad, a: bs.v, b: sc }); return { kind: "mem", base: ad, off: 0, type: el };
        }
        if (e.n === "member") {
          var bl, st;
          if (e.arrow) { var pv = rv(e.a); if (pv.t.k !== "ptr" || pv.t.to.k !== "struct") fail("'->' needs a pointer to a struct", e); st = finalType(pv.t.to); bl = { kind: "mem", base: pv.v, off: 0, type: st }; }
          else { bl = lval(e.a); if (bl.kind !== "mem" || bl.type.k !== "struct") fail("'.' needs a struct", e); st = finalType(bl.type); }
          if (!st.fields) fail("struct " + (st.tag || "") + " is not defined", e);
          var fld = null; st.fields.forEach(function (f) { if (f.name === e.name) fld = f; });
          if (!fld) fail("struct " + (st.tag || "") + " has no member '" + e.name + "'", e);
          if (bl.idx !== undefined) bl = { kind: "mem", base: addrOf(bl), off: 0, type: st };
          var mo = bl.off + fld.off;
          if (!fits16(mo)) { var ba = addrOf({ kind: "mem", base: bl.base, off: 0, type: st }), ab = newv(); emit({ op: "bin", o: "add", d: ab, a: ba, b: li(mo) }); return { kind: "mem", base: ab, off: 0, type: fld.type }; }
          return { kind: "mem", base: bl.base, off: mo, type: fld.type };
        }
        fail("this expression cannot be assigned to or addressed", e);
      }
      function scale(v, size) {
        if (size === 1) return v;
        if ((size & (size - 1)) === 0) { var d = newv(); emit({ op: "bini", o: "shl", d: d, a: v, k: Math.log2(size) }); return d; }
        var k = li(size), d2 = newv(); emit({ op: "bin", o: "mul", d: d2, a: v, b: k }); return d2;
      }
      function loadLv(lv) {
        if (lv.kind === "reg") return { v: lv.v, t: lv.type, isVar: true };
        if (lv.type.k === "struct") fail("struct values cannot be copied or passed; use a pointer and its members");
        if (lv.type.k === "arr") { if (lv.off || lv.idx !== undefined) { var a = addrOf(lv); return { v: a, t: ptrTo(lv.type.to) }; } return { v: lv.base, t: ptrTo(lv.type.to) }; }
        var d = newv(); emit(lv.idx !== undefined ? { op: "ldx", d: d, base: lv.base, idx: lv.idx, shift: lv.shift } : { op: "ld", d: d, base: lv.base, off: lv.off, sz: lv.type.sz, sg: lv.type.sg });
        return { v: d, t: lv.type };
      }
      function storeLv(lv, v) {
        if (lv.kind === "reg") { emit({ op: "mov", d: lv.v, a: ext(v, lv.type) }); return; }
        emit(lv.idx !== undefined ? { op: "stx", v: v, base: lv.base, idx: lv.idx, shift: lv.shift } : { op: "st", v: v, base: lv.base, off: lv.off, sz: lv.type.sz });
      }
      function addrOf(lv) {
        if (lv.kind === "reg") fail("internal: address of a register variable");
        if (lv.idx !== undefined) { var sc = newv(), d = newv(); emit({ op: "bini", o: "shl", d: sc, a: lv.idx, k: lv.shift }); emit({ op: "bin", o: "add", d: d, a: lv.base, b: sc }); return d; }
        if (!lv.off) return lv.base; var d2 = newv(); emit({ op: "bini", o: "add", d: d2, a: lv.base, k: lv.off }); return d2;
      }

      function funcType(name) { var f = funcs[name]; return { k: "func", ret: finalType(f.ret), params: f.params, sz: 0, sg: false }; }
      function funcAddr(name) { var d = newv(); emit({ op: "lea_func", d: d, sym: name }); return { v: d, t: ptrTo(funcType(name)) }; }
      function unaryRv(e) {
        if (e.o === "&" && e.a.n === "id" && !lookup(e.a.name) && funcs[e.a.name]) return funcAddr(e.a.name);
        if (e.o === "*") { var ta = typeOf(e.a); if (ta.k === "ptr" && ta.to.k === "func") return rv(e.a); }       // *fp is the function itself, which decays back to the pointer
        if (e.o === "&") {
          var q = e.a; if (q.n === "id") { var s = lookup(q.name); if (s && s.type && s.v !== undefined) fail("internal: '&" + q.name + "' on a register variable", e); }
          var lv = lval(q); return { v: addrOf(lv), t: ptrTo(lv.type) };
        }
        if (e.o === "*") { var lv2 = lval(e); return loadLv(lv2); }
        var x = rv(e.a);
        if (e.o === "!") { var d = newv(); emit({ op: "cmp", o: "eq", d: d, a: x.v, b: li(0), u: false }); return { v: d, t: T.int }; }
        if (e.o === "+") return { v: x.v, t: promote(x.t) };
        var d2 = newv(); emit({ op: "un", o: e.o === "-" ? "neg" : "not", d: d2, a: x.v }); return { v: d2, t: promote(x.t) };
      }
      function arith(o, A, B, e) {                         // A, B: {v,t}; returns {v,t}
        var isCmp = o in CMP;
        if (o === "+" || o === "-") {
          if (isPtr(A.t) && isInt(B.t)) { var sc = scale(B.v, A.t.to.sz), d = newv(); emit({ op: "bin", o: o === "+" ? "add" : "sub", d: d, a: A.v, b: sc }); return { v: d, t: ptrTo(A.t.to) }; }
          if (o === "+" && isInt(A.t) && isPtr(B.t)) return arith(o, B, A, e);
          if (o === "-" && isPtr(A.t) && isPtr(B.t)) {
            var df = newv(); emit({ op: "bin", o: "sub", d: df, a: A.v, b: B.v }); var sz = A.t.to.sz;
            if (sz === 1) return { v: df, t: T.int };
            if ((sz & (sz - 1)) === 0) { var sh = newv(); emit({ op: "bini", o: "sar", d: sh, a: df, k: Math.log2(sz) }); return { v: sh, t: T.int }; }
            var dv = newv(); emit({ op: "bin", o: "sdiv", d: dv, a: df, b: li(sz) }); return { v: dv, t: T.int };
          }
        }
        if (isCmp) {
          var u = isPtr(A.t) || isPtr(B.t) || usual(promote(A.t), promote(B.t)).sg === false, d3 = newv();
          emit({ op: "cmp", o: CMP[o], d: d3, a: A.v, b: B.v, u: u }); return { v: d3, t: T.int };
        }
        if (isPtr(A.t) || isPtr(B.t)) fail("operator " + o + " cannot be used on pointers", e);
        var rt = (o === "<<" || o === ">>") ? promote(A.t) : usual(promote(A.t), promote(B.t)), uns = !rt.sg;
        var opn = { "+": "add", "-": "sub", "*": "mul", "/": uns ? "udiv" : "sdiv", "%": uns ? "urem" : "srem", "&": "and", "|": "or", "^": "xor", "<<": "shl", ">>": uns ? "lshr" : "ashr" }[o];
        var d4 = newv();
        var kb = e && e.b ? constEval(e.b) : null;
        if (kb && o !== "-" && immOk(opn, kb.v) ) { emit({ op: "bini", o: opn, d: d4, a: A.v, k: kb.v }); return { v: d4, t: rt }; }
        if (kb && o === "-" && fits16(-kb.v)) { emit({ op: "bini", o: "add", d: d4, a: A.v, k: -kb.v }); return { v: d4, t: rt }; }
        if (opt.strength && kb && kb.v > 0 && (kb.v & (kb.v - 1)) === 0) {
          var lg = Math.log2(kb.v);
          if (o === "*") { emit({ op: "bini", o: "shl", d: d4, a: A.v, k: lg }); return { v: d4, t: rt }; }
          if (o === "/" && uns) { emit({ op: "bini", o: "lshr", d: d4, a: A.v, k: lg }); return { v: d4, t: rt }; }
          if (o === "%" && uns && kb.v <= 32768) { emit({ op: "bini", o: "and", d: d4, a: A.v, k: kb.v - 1 }); return { v: d4, t: rt }; }
        }
        emit({ op: "bin", o: opn, d: d4, a: A.v, b: B.v }); return { v: d4, t: rt };
      }
      function immOk(opn, k) {
        if (opn === "add") return fits16(k);
        if (opn === "and" || opn === "or" || opn === "xor") return k >= 0 && k <= 65535;
        if (opn === "shl" || opn === "lshr" || opn === "ashr") return k >= 0 && k < 32;
        return false;
      }
      function binaryRv(e) {
        if (e.o === "&&" || e.o === "||") {
          var res = newv(), Lend = newLabel("end"), Lsh = newLabel("sc");
          if (e.o === "&&") { branchFalse(e.a, Lsh); branchFalse(e.b, Lsh); emit({ op: "li", d: res, v: 1 }); emit({ op: "jmp", l: Lend }); emit({ op: "label", l: Lsh }); emit({ op: "li", d: res, v: 0 }); }
          else { branchTrue(e.a, Lsh); branchTrue(e.b, Lsh); emit({ op: "li", d: res, v: 0 }); emit({ op: "jmp", l: Lend }); emit({ op: "label", l: Lsh }); emit({ op: "li", d: res, v: 1 }); }
          emit({ op: "label", l: Lend }); return { v: res, t: T.int };
        }
        var A = rv(e.a), B = rv(e.b);                       // a constant right operand gets folded into an immediate by arith(); its li is removed by dead-code elimination
        return arith(e.o, A, B, e);
      }
      function copyStruct(dst, src, node) {                // word (or smaller, by alignment) moves; a loop beyond 128 bytes
        var st = finalType(dst.type); if (src.type !== dst.type && finalType(src.type) !== st) fail("structs of different types cannot be copied", node);
        var unit = Math.min(4, st.al), n = st.sz / unit, da = addrOf(dst), sa = addrOf(src);
        if (n <= 32) { for (var i = 0; i < n; i++) { var tv = newv(); emit({ op: "ld", d: tv, base: sa, off: i * unit, sz: unit, sg: false }); emit({ op: "st", v: tv, base: da, off: i * unit, sz: unit }); } return; }
        var pa = newv(), pb = newv(), end = newv(), L = newLabel("copy"), tv2 = newv();
        emit({ op: "mov", d: pa, a: sa }); emit({ op: "mov", d: pb, a: da }); emit({ op: "bin", o: "add", d: end, a: sa, b: li(st.sz) });
        emit({ op: "label", l: L }); emit({ op: "ld", d: tv2, base: pa, off: 0, sz: unit, sg: false }); emit({ op: "st", v: tv2, base: pb, off: 0, sz: unit });
        emit({ op: "bini", o: "add", d: pa, a: pa, k: unit }); emit({ op: "bini", o: "add", d: pb, a: pb, k: unit });
        emit({ op: "br", o: "ne", a: pa, b: end, u: true, l: L });
      }
      function assignRv(e) {
        var lv = lval(e.a), type = lv.type;
        if (type.k === "struct") {
          if (e.o !== "=") fail("only plain '=' works on structs", e);
          if (e.b.n === "call" || e.b.n === "cond") fail("a struct cannot be returned or chosen by '?:'; copy from a variable or member", e);
          copyStruct(lv, lval(e.b), e); return { v: li(0), t: T.void };
        }
        if (type.k === "arr") fail("cannot assign to an array", e);
        var val;
        if (e.o === "=") { val = rv(e.b); }
        else {
          var cur = loadLv(lv), o = e.o.slice(0, -1);
          var B = rv(e.b); val = arith(o, cur, B, { n: "bin", o: o, a: e.a, b: e.b, line: e.line, col: e.col });
        }
        var v = val.v; if (isInt(type) && type.sz < 4) v = ext(v, type);
        storeLv(lv, v); return { v: lv.kind === "reg" ? lv.v : v, t: type };
      }
      function incdec(e) {
        var lv = lval(e.a), type = lv.type, cur = loadLv(lv), step = isPtr(type) ? type.to.sz : 1;
        var old = null; if (e.n === "post") { old = newv(); emit({ op: "mov", d: old, a: cur.v }); }
        var nv2 = newv(); emit({ op: "bini", o: "add", d: nv2, a: cur.v, k: e.o === "++" ? step : -step });
        storeLv(lv, ext(nv2, type));
        return e.n === "post" ? { v: old, t: type } : { v: lv.kind === "reg" ? lv.v : nv2, t: type };
      }
      function callRv(e) {
        var name = e.name, args = e.args;
        if (e.callee || (name && lookup(name))) {                         // call through a function pointer
          var ce = e.callee || { n: "id", name: name, line: e.line, col: e.col };
          if (ce.n === "un" && ce.o === "*") ce = ce.a;
          var ct = typeOf(ce);
          if (!(ct.k === "ptr" && ct.to.k === "func")) fail("the called object is not a function or a function pointer", e);
          var ft = ct.to;
          if (args.length !== ft.params.length) fail("the function pointer takes " + ft.params.length + " argument(s) but " + args.length + " given", e);
          if (args.length > 4) fail("a function takes at most four arguments", e);
          var fv = rv(ce).v, iav = args.map(function (q) { return rv(q).v; }), idd = newv(); hasCall = true;
          emit({ op: "call", fn: fv, args: iav, d: idd });
          return { v: idd, t: ft.ret };
        }
        if (name === "print") { if (args.length !== 1) fail("print takes one argument", e); var a = rv(args[0]); emit({ op: "print", a: a.v }); usesPrint = true; return { v: li(0), t: T.void }; }
        if (INTR1[name]) { if (args.length !== 1) fail(name + " takes one argument", e); var x = rv(args[0]), d = newv(); emit({ op: "intr", name: INTR1[name], d: d, args: [x.v] }); return { v: d, t: T.uint }; }
        if (INTR2[name]) { if (args.length !== 2) fail(name + " takes two arguments", e); var v2 = args.map(function (q) { return rv(q).v; }), d3 = newv(); emit({ op: "intr", name: INTR2[name], d: d3, args: v2 }); return { v: d3, t: T.int }; }
        if (name === "__cas") {                                               // __cas(pointer, expected, new): compare-and-swap (Za); returns the old word, equal to expected if the swap happened
          if (args.length !== 3) fail("__cas takes three arguments", e);
          var v3 = args.map(function (q) { return rv(q).v; }), d4 = newv(); emit({ op: "intr", name: "cas", d: d4, args: v3 }); return { v: d4, t: T.int };
        }
        if (name === "__sdot4" || name === "__madd" || name === "__csel") {
          if (args.length !== 3) fail(name + " takes three arguments", e);
          var vs = args.map(function (q) { return rv(q).v; }), d2 = newv();
          emit({ op: "intr", name: name.slice(2), d: d2, args: vs }); return { v: d2, t: name === "__csel" ? T.int : T.int };
        }
        if (name === "__csrr" || name === "__csrw") {                       // control registers (NUL-PRIV); the register number must be a constant
          var nargs = name === "__csrr" ? 1 : 2; if (args.length !== nargs) fail(name + " takes " + nargs + " argument(s)", e);
          var kc = constEval(args[0]); if (!kc || kc.v < 0 || kc.v > 8) fail(name + ": the first argument must be a constant from 0 to 8", e);
          var cd = newv(); if (name === "__csrr") { emit({ op: "intr", name: "csrr", d: cd, args: [], k: kc.v }); return { v: cd, t: T.uint }; }
          emit({ op: "intr", name: "csrw", d: cd, args: [rv(args[1]).v], k: kc.v }); return { v: li(0), t: T.void };
        }
        if (name === "__halt") { if (args.length) fail("__halt takes no arguments", e); emit({ op: "intr", name: "hlt", d: newv(), args: [] }); return { v: li(0), t: T.void }; }
        if (name === "__syscall") {                                           // __syscall(number, argument): number in r1, argument in r2, result in r1
          if (args.length !== 2) fail("__syscall takes two arguments", e);
          var sv = args.map(function (q) { return rv(q).v; }), sd = newv(); emit({ op: "intr", name: "syscall", d: sd, args: sv }); return { v: sd, t: T.int };
        }
        if (name === "__call") {                                              // __call(address, a, b, c): call code at an address, up to three arguments
          if (args.length < 1 || args.length > 4) fail("__call takes an address and up to three arguments", e);
          var iv = args.map(function (q) { return rv(q).v; }), id = newv(); hasCall = true; emit({ op: "intr", name: "icall", d: id, args: iv }); return { v: id, t: T.int };
        }
        if (name === "__min" || name === "__max") {
          if (args.length !== 2) fail(name + " takes two arguments", e);
          var m1 = rv(args[0]).v, m2 = rv(args[1]).v, c = newv(), r = newv();
          emit({ op: "cmp", o: name === "__min" ? "lt" : "gt", d: c, a: m1, b: m2, u: false }); emit({ op: "intr", name: "csel", d: r, args: [m1, m2, c] }); return { v: r, t: T.int };
        }
        var f2 = funcs[name]; if (!f2) fail("call to undeclared function '" + name + "'", e);
        if (args.length !== f2.params.length) fail("'" + name + "' takes " + f2.params.length + " argument(s) but " + args.length + " given", e);
        var av = args.map(function (q) { return rv(q).v; }), dd = newv(); hasCall = true;
        emit({ op: "call", f: name, args: av, d: dd });
        return { v: dd, t: f2.ret };
      }

      /* conditions */
      function branchFalse(e, L) { cond(e, L, false); }
      function branchTrue(e, L) { cond(e, L, true); }
      function cond(e, L, whenTrue) {                      // jump to L when (e is true) == whenTrue
        curLine = e.line || curLine;
        var c = constEval(e);
        if (c) { if (!!c.v === whenTrue) emit({ op: "jmp", l: L }); return; }
        if (e.n === "un" && e.o === "!") return cond(e.a, L, !whenTrue);
        if (e.n === "bin" && e.o === "&&") {
          if (!whenTrue) { cond(e.a, L, false); cond(e.b, L, false); }
          else { var Lskip = newLabel("sk"); cond(e.a, Lskip, false); cond(e.b, L, true); emit({ op: "label", l: Lskip }); }
          return;
        }
        if (e.n === "bin" && e.o === "||") {
          if (whenTrue) { cond(e.a, L, true); cond(e.b, L, true); }
          else { var Lskip2 = newLabel("sk"); cond(e.a, Lskip2, true); cond(e.b, L, false); emit({ op: "label", l: Lskip2 }); }
          return;
        }
        if (e.n === "bin" && (e.o === "==" || e.o === "!=")) {              // compare with zero: one-register branch
          var z = constEval(e.b); if (z && z.v === 0) { var x0 = rv(e.a); emit({ op: (e.o === "==") === whenTrue ? "brz" : "brnz", a: x0.v, l: L }); return; }
        }
        if (opt.bimm && e.n === "bin" && e.o in CMP) {                      // Zbi: compare with an 8-bit immediate and branch
          var kc = constEval(e.b), ta = kc ? typeOf(e.a) : null;
          if (kc) {
            var uns = isPtr(ta) || usual(promote(ta), kc.t).sg === false, rel0 = CMP[e.o]; if (!whenTrue) rel0 = { eq: "ne", ne: "eq", lt: "ge", ge: "lt", gt: "le", le: "gt" }[rel0];
            var k = kc.v | 0; if (rel0 === "gt") { rel0 = "ge"; k = k + 1; } else if (rel0 === "le") { rel0 = "lt"; k = k + 1; }     // a > k is a >= k+1
            var okr = (rel0 === "eq" || rel0 === "ne") ? (k >= -128 && k <= 127) : uns ? (k >= 0 && k <= 255 && !(kc.v === 0xFFFFFFFF)) : (k >= -128 && k <= 127);
            if (kc.v !== (kc.v | 0) || (uns && kc.v < 0)) okr = false;
            if (okr && !(uns && (rel0 === "eq" || rel0 === "ne") && k < 0)) { var xa = rv(e.a); emit({ op: "bri", o: rel0, a: xa.v, k: k, u: uns, l: L }); return; }
          }
        }
        if (e.n === "bin" && e.o in CMP) {
          var A = rv(e.a), B = rv(e.b), u = isPtr(A.t) || isPtr(B.t) || usual(promote(A.t), promote(B.t)).sg === false;
          var rel = CMP[e.o]; if (!whenTrue) rel = { eq: "ne", ne: "eq", lt: "ge", ge: "lt", gt: "le", le: "gt" }[rel];
          emit({ op: "br", o: rel, a: A.v, b: B.v, u: u, l: L }); return;
        }
        var x = rv(e); emit({ op: whenTrue ? "brnz" : "brz", a: x.v, l: L });
      }

      /* ---- statements ---- */
      var hasStructT = function (ty) { return ty.k === "struct" || (ty.k === "arr" && hasStructT(ty.to)); };
      function initAgg(base, off, ty, ini, tok) {            // brace initializer of structs, arrays of structs and arrays inside them; missing items are zero
        if ((ty.k === "struct" || ty.k === "arr") && ini && ini.n !== "list" && !(ty.k === "arr" && ini.n === "str")) {
          var zc = typeof ini === "number" ? { v: ini } : constEval(ini);                     // {0} zeroes an aggregate; other brace elision is not supported
          if (!zc || zc.v !== 0) fail("write nested braces: '{ ... }' is needed for a struct or array member", tok);
          ini = undefined;
        }
        if (ty.k === "struct") {
          if (ini && ini.n !== "list") fail("a struct is initialized with { ... }", tok);
          if (ini && ini.items.length > ty.fields.length) fail("too many initializers for struct " + (ty.tag || ""), tok);
          ty.fields.forEach(function (f, i) { initAgg(base, off + f.off, f.type, ini ? ini.items[i] : undefined, tok); });
        } else if (ty.k === "arr") {
          var items = ini && ini.n === "str" ? ini.v.concat([0]) : ini && ini.n === "list" ? ini.items : ini ? fail("an array is initialized with { ... }", tok) : [];
          if (items.length > ty.n) fail("too many initializers", tok);
          for (var i = 0; i < ty.n; i++) initAgg(base, off + i * ty.to.sz, ty.to, items[i], tok);
        } else {
          if (ini === undefined || ini === null) { emit({ op: "st", v: -1, base: base, off: off, sz: ty.sz, zero: true }); return; }
          if (typeof ini === "number") { if (ini === 0) emit({ op: "st", v: -1, base: base, off: off, sz: ty.sz, zero: true }); else emit({ op: "st", v: li(ini), base: base, off: off, sz: ty.sz }); return; }
          if (ini.n === "list") fail("too many braces for a scalar", tok);
          var c = constEval(ini);
          if (c && c.v === 0) emit({ op: "st", v: -1, base: base, off: off, sz: ty.sz, zero: true });
          else { var r = rv(ini); emit({ op: "st", v: ext(r.v, ty), base: base, off: off, sz: ty.sz }); }
        }
      }
      function initLocal(sym, d) {
        var t = sym.type, init = d.init;
        if (hasStructT(t)) {
          if (t.k === "struct" && init.n !== "list") { copyStruct({ kind: "mem", base: (function () { var a = newv(); emit({ op: "lea_local", d: a, slot: sym.slot }); return a; })(), off: 0, type: t }, lval(init), d.tok); return; }
          var bs = newv(); emit({ op: "lea_local", d: bs, slot: sym.slot }); initAgg(bs, 0, t, init, d.tok); return;
        }
        if (t.k === "arr") {
          var el = t.to;
          if (el.k === "arr") fail("initializers for multi-dimensional arrays are not supported", d.tok);
          var items;
          if (init.n === "str" && el.sz === 1) { items = init.v.concat([0]); if (t.n === null) fail("internal array size", d.tok); }
          else if (init.n === "list") items = init.items; else fail("array needs a { } initializer", d.tok);
          if (items.length > t.n) fail("too many initializers (" + items.length + " for " + t.n + ")", d.tok);
          var base = newv(); emit({ op: "lea_local", d: base, slot: sym.slot });
          for (var i = 0; i < t.n; i++) {
            var it = items[i], val;
            if (it === undefined) val = 0; else if (typeof it === "number") val = it; else { var c = constEval(it); if (!c) { var rr = rv(it); emit({ op: "st", v: rr.v, base: base, off: i * el.sz, sz: el.sz }); continue; } val = c.v; }
            if (val === 0) emit({ op: "st", v: -1, base: base, off: i * el.sz, sz: el.sz, zero: true });
            else emit({ op: "st", v: li(val), base: base, off: i * el.sz, sz: el.sz });
          }
          return;
        }
        if (init.n === "list") fail("scalar initialized with a { } list", d.tok);
        var v = rv(init); var lv = sym.v !== undefined ? { kind: "reg", v: sym.v, type: t } : (function () { var a = newv(); emit({ op: "lea_local", d: a, slot: sym.slot }); return { kind: "mem", base: a, off: 0, type: t }; })();
        storeLv(lv, v.v);
      }
      function stmt(s) {
        curLine = s.line || curLine;
        switch (s.n) {
          case "block": scopes.push({}); s.body.forEach(stmt); scopes.pop(); break;
          case "decl": s.decls.forEach(function (d) {
            var ty = finalType(d.type);
            if (ty.k === "arr" && ty.n === null && d.init) { ty.n = d.init.n === "list" ? d.init.items.length : d.init.n === "str" ? d.init.v.length + 1 : 0; ty.sz = ty.n * ty.to.sz; }
            if (ty.k === "void") fail("variable of type void", d.tok);
            var sym = declare(d.name, ty, d.tok); if (d.init) initLocal(sym, d);
          }); break;
          case "exprstmt": rvDiscard(s.e); break;
          case "empty": break;
          case "if": {
            var Lelse = newLabel("else"), Lend = newLabel("endif");
            branchFalse(s.c, s.b ? Lelse : Lend); stmt(s.a);
            if (s.b) { emit({ op: "jmp", l: Lend }); emit({ op: "label", l: Lelse }); stmt(s.b); }
            emit({ op: "label", l: Lend }); break;
          }
          case "while": {
            var Lt = newLabel("while"), Le = newLabel("wend");
            if (opt.invert) {                                      // loop inversion: test at the bottom, one branch per iteration instead of two
              var Lc2 = newLabel("wcond"); loopStack.push({ brk: Le, cont: Lc2 });
              emit({ op: "jmp", l: Lc2 }); emit({ op: "label", l: Lt }); stmt(s.body); emit({ op: "label", l: Lc2 }); branchTrue(s.c, Lt); emit({ op: "label", l: Le }); loopStack.pop(); break;
            }
            loopStack.push({ brk: Le, cont: Lt });
            emit({ op: "label", l: Lt }); branchFalse(s.c, Le); stmt(s.body); emit({ op: "jmp", l: Lt }); emit({ op: "label", l: Le }); loopStack.pop(); break;
          }
          case "dowhile": {
            var Ld = newLabel("do"), Lc = newLabel("dcond"), Lx = newLabel("dend"); loopStack.push({ brk: Lx, cont: Lc });
            emit({ op: "label", l: Ld }); stmt(s.body); emit({ op: "label", l: Lc }); branchTrue(s.c, Ld); emit({ op: "label", l: Lx }); loopStack.pop(); break;
          }
          case "for": forStmt(s); break;
          case "return": {
            if (s.e) { if (f.ret.k === "void") fail("void function returns a value", s); var r = rv(s.e); emit({ op: "ret", a: r.v }); } else emit({ op: "ret", a: -1 }); break;
          }
          case "break": if (!loopStack.length) fail("'break' outside a loop or switch", s); emit({ op: "jmp", l: loopStack[loopStack.length - 1].brk }); break;
          case "continue": { var lp = null; for (var i = loopStack.length - 1; i >= 0; i--) if (loopStack[i].cont) { lp = loopStack[i]; break; } if (!lp) fail("'continue' outside a loop", s); emit({ op: "jmp", l: lp.cont }); break; }
          case "switch": switchStmt(s); break;
          default: fail("unsupported statement " + s.n, s);
        }
      }
      function rvDiscard(e) {
        if (e.n === "post" || e.n === "pre") { incdec({ n: "pre", o: e.o, a: e.a, line: e.line, col: e.col }); return; }
        rv(e);
      }
      function switchStmt(s) {
        var x = rv(s.e), Lend = newLabel("swend"), labels = [], defL = null;
        s.items.forEach(function (it) { if (it.n === "case") { var c = constEval(it.v); if (!c) fail("case value must be a constant", it); it.L = newLabel("case"); labels.push({ v: c.v, L: it.L }); } else if (it.n === "default") { it.L = newLabel("default"); defL = it.L; } });
        labels.forEach(function (c) { emit({ op: "br", o: "eq", a: x.v, b: li(c.v), u: false, l: c.L }); });
        emit({ op: "jmp", l: defL || Lend });
        loopStack.push({ brk: Lend, cont: null }); scopes.push({});
        s.items.forEach(function (it) { if (it.n === "case" || it.n === "default") emit({ op: "label", l: it.L }); else stmt(it); });
        scopes.pop(); loopStack.pop(); emit({ op: "label", l: Lend });
      }

      /* ---- for loops, with optional hardware loop ---- */
      function assignedIn(n, name) {                       // is variable `name` written (or address-taken) anywhere in tree n?
        if (!n || typeof n !== "object") return false;
        if (Array.isArray(n)) return n.some(function (q) { return assignedIn(q, name); });
        if ((n.n === "assign" || n.n === "pre" || n.n === "post") && n.a && n.a.n === "id" && n.a.name === name) return true;
        if (n.n === "un" && n.o === "&" && n.a && n.a.n === "id" && n.a.name === name) return true;
        return Object.keys(n).some(function (k) { return k !== "type" && k !== "tok" && assignedIn(n[k], name); });
      }
      function usesName(n, name) {
        if (!n || typeof n !== "object") return false;
        if (Array.isArray(n)) return n.some(function (q) { return usesName(q, name); });
        if (n.n === "id" && n.name === name) return true;
        return Object.keys(n).some(function (k) { return k !== "type" && k !== "tok" && usesName(n[k], name); });
      }
      function hasEscape(n, inner) {                       // break/continue/return/calls/switch that would leave or break a hardware loop body
        if (!n || typeof n !== "object") return false;
        if (Array.isArray(n)) return n.some(function (q) { return hasEscape(q, inner); });
        if (n.n === "return" || n.n === "break" || n.n === "continue" || n.n === "switch") return true;
        if (n.n === "call" && !(n.name === "print" || INTR1[n.name] || INTR2[n.name] || /^__(sdot4|madd|csel|min|max|cas)$/.test(n.name))) return true;
        return Object.keys(n).some(function (k) { return k !== "type" && k !== "tok" && hasEscape(n[k], inner); });
      }
      function hwPattern(s) {
        if (!opt.hwloops || hwDepth >= 2 || !s.c || !s.step || !s.init) return null;
        var iv, a0;
        if (s.init.n === "decl" && s.init.decls.length === 1 && s.init.decls[0].init && isInt(finalType(s.init.decls[0].type)) && finalType(s.init.decls[0].type).sz === 4) { iv = s.init.decls[0].name; a0 = s.init.decls[0].init; }
        else if (s.init.n === "exprstmt" && s.init.e.n === "assign" && s.init.e.o === "=" && s.init.e.a.n === "id") { iv = s.init.e.a.name; a0 = s.init.e.b; }
        else return null;
        var c = s.c; if (!(c.n === "bin" && (c.o === "<" || c.o === "<=") && c.a.n === "id" && c.a.name === iv)) return null;
        var k = 1, st = s.step;
        if (st.n === "post" || st.n === "pre") { if (st.o !== "++" || st.a.n !== "id" || st.a.name !== iv) return null; }
        else if (st.n === "assign" && st.o === "+=" && st.a.n === "id" && st.a.name === iv) { var kc = constEval(st.b); if (!kc || kc.v < 1) return null; k = kc.v; }
        else return null;
        var scope = lookup(iv); var declaredHere = s.init.n === "decl";
        if (!declaredHere && (!scope || scope.v === undefined || scope.type.sz !== 4)) return null;
        if (!declaredHere && scope.type.sg === false) return null;
        if (declaredHere && addrTaken[iv]) return null;
        if (assignedIn(s.body, iv) || hasEscape(s.body)) return null;
        if (s.body.n === "empty") return null;
        var A = constEval(a0), N = constEval(c.b);
        if (!(A || (a0.n === "num"))) { if (!A) return null; }
        if (!N) {                                             // loop-invariant register variable as the bound, and only for step 1
          if (c.b.n !== "id" || k !== 1) return null; var ns = lookup(c.b.name); if (!ns || ns.v === undefined || !isInt(ns.type) || !ns.type.sg) return null;
          if (assignedIn(s.body, c.b.name) || assignedIn(s.step, c.b.name)) return null;
        }
        return { iv: iv, A: A, a0: a0, N: N, bound: c.b, k: k, le: c.o === "<=", declaredHere: declaredHere };
      }
      function forStmt(s) {
        scopes.push({});
        var hw = hwPattern(s);
        if (hw) return hwFor(s, hw);
        if (s.init) stmt(s.init);
        var Lt = newLabel("for"), Lc = newLabel("fstep"), Le = newLabel("fend"); loopStack.push({ brk: Le, cont: Lc });
        if (opt.invert && s.c) {
          var Lq = newLabel("fcond"); emit({ op: "jmp", l: Lq }); emit({ op: "label", l: Lt }); stmt(s.body);
          emit({ op: "label", l: Lc }); if (s.step) rvDiscard(s.step); emit({ op: "label", l: Lq }); branchTrue(s.c, Lt); emit({ op: "label", l: Le });
          loopStack.pop(); scopes.pop(); return;
        }
        emit({ op: "label", l: Lt }); if (s.c) branchFalse(s.c, Le); stmt(s.body);
        emit({ op: "label", l: Lc }); if (s.step) rvDiscard(s.step); emit({ op: "jmp", l: Lt }); emit({ op: "label", l: Le });
        loopStack.pop(); scopes.pop();
      }
      function hwFor(s, hw) {
        stmt(s.init);                                        // i = A
        var cnt = newv("count"), iv = lookup(hw.iv);
        if (hw.N) {
          var n = hw.A.v, N = hw.N.v | 0, count = hw.le ? Math.floor((N - n) / hw.k) + 1 : Math.ceil((N - n) / hw.k); if (count < 0 || N < n) count = 0;
          emit({ op: "li", d: cnt, v: count });
        } else {                                              // count = max(bound - A (+1), 0), step 1
          var b = rv(hw.bound), d = newv(); emit({ op: "bini", o: "add", d: d, a: b.v, k: (hw.le ? 1 : 0) - hw.A.v });
          var pos = newv(), zero = li(0); emit({ op: "cmp", o: "gt", d: pos, a: d, b: zero, u: false }); emit({ op: "intr", name: "csel", d: cnt, args: [d, zero, pos] });
        }
        var Lend = newLabel("hwend"), slot = hwDepth; hwDepth++;
        loopStack.push({ brk: null, cont: null });
        emit({ op: "loop", slot: slot, cnt: cnt, l: Lend });
        var startIdx = ir.length;
        stmt(s.body);
        if (hw.declaredHere ? usesName(s.body, hw.iv) : true) emit({ op: "bini", o: "add", d: iv.v, a: iv.v, k: hw.k });
        else if (!hw.declaredHere) emit({ op: "bini", o: "add", d: iv.v, a: iv.v, k: hw.k });
        if (ir.length === startIdx) emit({ op: "nop" });
        else if (ir[ir.length - 1].op === "label") emit({ op: "nop" });         // a branch must not target the loop's end address from inside the body
        emit({ op: "label", l: Lend, hwend: true });
        loopStack.pop(); hwDepth--; scopes.pop();
      }

      /* ---- function body ---- */
      f.params.forEach(function (pd, i) {
        var ty = finalType(pd.type), sym = declare(pd.name, ty, f);
        if (sym.slot !== undefined) { var pv = newv(); emit({ op: "param", d: pv, i: i }); var a = newv(); emit({ op: "lea_local", d: a, slot: sym.slot }); emit({ op: "st", v: pv, base: a, off: 0, sz: 4 }); }
        else emit({ op: "param", d: sym.v, i: i });
      });
      f.body.body.forEach(stmt);
      curLine = f.body.line;
      if (!ir.length || ir[ir.length - 1].op !== "ret") emit({ op: "ret", a: -1, implicit: true });
      fuse(ir, vnames); dce(ir);
      return { name: f.name, ir: ir, nv: nv, vnames: vnames, slots: slots, hasCall: hasCall, params: f.params.length, line: f.line, usesPrint: usesPrint };
    }

    function usesOf(o) {
      switch (o.op) {
        case "mov": case "un": return [o.a]; case "bin": case "cmp": return [o.a, o.b]; case "bini": return [o.a];
        case "ld": return [o.base]; case "ldx": return [o.base, o.idx]; case "st": return o.zero ? [o.base] : [o.v, o.base]; case "stx": return [o.v, o.base, o.idx];
        case "br": return [o.a, o.b]; case "brz": case "brnz": case "bri": return [o.a]; case "call": return o.fn !== undefined ? [o.fn].concat(o.args) : o.args; case "ret": return o.a >= 0 ? [o.a] : [];
        case "intr": return o.args; case "print": return [o.a]; case "loop": return [o.cnt]; default: return [];
      }
    }
    function fuse(ir, vnames) {                           // "t = op ...; x = t" becomes "x = op ..." when t is a temporary used only there
      var cnt = {}; ir.forEach(function (o) { usesOf(o).forEach(function (v) { cnt[v] = (cnt[v] || 0) + 1; }); });
      for (var i = ir.length - 1; i >= 1; i--) {
        var m = ir[i], d = ir[i - 1];
        if (m.op === "mov" && d.d === m.a && cnt[m.a] === 1 && !vnames[m.a] && d.op !== "param" && d.op !== "label" && d.d !== undefined) { d.d = m.d; ir.splice(i, 1); }
      }
    }
    function dce(ir) {                                    // remove pure operations whose result is never read
      var PURE = { li: 1, mov: 1, bin: 1, bini: 1, cmp: 1, un: 1, lea_local: 1, lea_glob: 1, lea_func: 1, ld: 1, ldx: 1 };
      for (;;) {
        var used = {}, removed = false;
        ir.forEach(function (o) {
          var u = [];
          switch (o.op) {
            case "mov": case "un": u = [o.a]; break; case "bin": case "cmp": u = [o.a, o.b]; break; case "bini": u = [o.a]; break;
            case "ld": u = [o.base]; break; case "ldx": u = [o.base, o.idx]; break; case "st": u = o.zero ? [o.base] : [o.v, o.base]; break; case "stx": u = [o.v, o.base, o.idx]; break;
            case "br": u = [o.a, o.b]; break; case "brz": case "brnz": case "bri": u = [o.a]; break; case "call": u = o.fn !== undefined ? [o.fn].concat(o.args) : o.args; break; case "ret": u = o.a >= 0 ? [o.a] : []; break;
            case "intr": u = o.args; break; case "print": u = [o.a]; break; case "loop": u = [o.cnt]; break;
          }
          u.forEach(function (v) { used[v] = true; });
        });
        for (var i = ir.length - 1; i >= 0; i--) if (PURE[ir[i].op] && !used[ir[i].d]) { ir.splice(i, 1); removed = true; }
        if (!removed) return;
      }
    }
    var fns = [];
    ast.items.forEach(function (it) { if (it.n === "func" && it.body) fns.push(genFunction(it)); });
    if (!opt.obj && (!funcs.main || !funcs.main.body)) throw CErr("the program has no main() function", 1, 1);
    return { fns: fns, globals: globals, strings: strings, funcs: funcs };
  }

  /* ================================================================ IR text */
  function irText(mod) {
    var out = [];
    mod.fns.forEach(function (f) {
      var v = function (x) { return x < 0 ? "-" : (f.vnames[x] ? f.vnames[x] + "." : "t") + x; };
      out.push("function " + f.name + "(" + f.params + " args)" + (f.slots.length ? "   frame objects: " + f.slots.map(function (s) { return s.name + "[" + s.size + " bytes]"; }).join(", ") : ""));
      f.ir.forEach(function (o) {
        var s;
        switch (o.op) {
          case "label": s = o.l + ":"; break;
          case "li": s = v(o.d) + " = " + o.v; break;
          case "mov": s = v(o.d) + " = " + v(o.a); break;
          case "param": s = v(o.d) + " = argument " + o.i; break;
          case "bin": s = v(o.d) + " = " + v(o.a) + " " + o.o + " " + v(o.b); break;
          case "bini": s = v(o.d) + " = " + v(o.a) + " " + o.o + " " + o.k; break;
          case "cmp": s = v(o.d) + " = " + v(o.a) + " " + o.o + (o.u ? "u " : " ") + v(o.b); break;
          case "un": s = v(o.d) + " = " + o.o + " " + v(o.a); break;
          case "ld": s = v(o.d) + " = load" + o.sz * 8 + (o.sg ? "s" : "u") + " [" + v(o.base) + (o.off ? " + " + o.off : "") + "]"; break;
          case "ldx": s = v(o.d) + " = load32 [" + v(o.base) + " + (" + v(o.idx) + " << " + o.shift + ")]"; break;
          case "st": s = "store" + o.sz * 8 + " [" + v(o.base) + (o.off ? " + " + o.off : "") + "] = " + (o.zero ? "0" : v(o.v)); break;
          case "stx": s = "store32 [" + v(o.base) + " + (" + v(o.idx) + " << " + o.shift + ")] = " + v(o.v); break;
          case "lea_local": s = v(o.d) + " = address of " + f.slots[o.slot].name; break;
          case "lea_glob": s = v(o.d) + " = address of " + o.sym; break;
          case "jmp": s = "jump " + o.l; break;
          case "br": s = "if " + v(o.a) + " " + o.o + (o.u ? "u " : " ") + v(o.b) + " goto " + o.l; break;
          case "bri": s = "if " + v(o.a) + " " + o.o + (o.u ? "u " : " ") + o.k + " goto " + o.l; break;
          case "brz": s = "if " + v(o.a) + " == 0 goto " + o.l; break;
          case "brnz": s = "if " + v(o.a) + " != 0 goto " + o.l; break;
          case "call": s = v(o.d) + " = call " + (o.fn !== undefined ? "*" + v(o.fn) : o.f) + "(" + o.args.map(v).join(", ") + ")"; break;
          case "lea_func": s = v(o.d) + " = address of function " + o.sym; break;
          case "ret": s = o.a < 0 ? "return" : "return " + v(o.a); break;
          case "intr": s = v(o.d) + " = " + o.name + "(" + o.args.map(v).join(", ") + ")"; break;
          case "print": s = "print " + v(o.a); break;
          case "loop": s = "hardware loop slot " + o.slot + ": repeat " + v(o.cnt) + " times until " + o.l; break;
          case "nop": s = "nop"; break;
          default: s = o.op;
        }
        out.push((o.op === "label" ? "" : "    ") + s);
      });
      out.push("");
    });
    return out.join("\n");
  }

  /* ================================================================ 4. register allocation and assembly emission */
  var TEMPS = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], SAVED = [16, 17, 18, 19, 20, 21, 22, 23, 29];
  function allocate(f) {
    var ir = f.ir, n = f.nv, start = [], end = [], i, j;
    for (i = 0; i < n; i++) { start[i] = Infinity; end[i] = -1; }
    var uses = function (o) {
      switch (o.op) {
        case "mov": case "un": return [o.a]; case "bin": case "cmp": return [o.a, o.b]; case "bini": return [o.a];
        case "ld": return [o.base]; case "ldx": return [o.base, o.idx]; case "st": return o.zero ? [o.base] : [o.v, o.base]; case "stx": return [o.v, o.base, o.idx];
        case "br": return [o.a, o.b]; case "brz": case "brnz": case "bri": return [o.a]; case "call": return o.fn !== undefined ? [o.fn].concat(o.args) : o.args; case "ret": return o.a >= 0 ? [o.a] : [];
        case "intr": return o.args; case "print": return [o.a]; case "loop": return [o.cnt]; default: return [];
      }
    };
    var defs = function (o) { return o.d !== undefined && ["li", "mov", "param", "bin", "bini", "cmp", "un", "ld", "ldx", "lea_local", "lea_glob", "lea_func", "call", "intr"].indexOf(o.op) >= 0 ? [o.d] : []; };
    var touch = function (v, p) { if (v < 0) return; if (p < start[v]) start[v] = p; if (p > end[v]) end[v] = p; };
    ir.forEach(function (o, p) { uses(o).forEach(function (v) { touch(v, p); }); defs(o).forEach(function (v) { touch(v, p); }); });
    var labelPos = {}; ir.forEach(function (o, p) { if (o.op === "label") labelPos[o.l] = p; });
    var edges = [];                                       // backward edges (from, to)
    ir.forEach(function (o, p) {
      if (o.l !== undefined && o.op !== "label" && o.op !== "loop" && labelPos[o.l] !== undefined && labelPos[o.l] < p) edges.push([p, labelPos[o.l], false]);
      if (o.op === "loop") edges.push([labelPos[o.l], p, true]);
    });
    var changed = true;
    while (changed) {
      changed = false;
      edges.forEach(function (e) { for (var v = 0; v < n; v++) if (end[v] >= 0 && start[v] < e[1] + (e[2] ? 1 : 0) && end[v] >= e[1] + (e[2] ? 1 : 0) && end[v] < e[0]) { end[v] = e[0]; changed = true; } });
    }
    var calls = []; ir.forEach(function (o, p) { if (o.op === "call" || (o.op === "intr" && o.name === "icall")) calls.push(p); });
    var ivs = []; for (i = 0; i < n; i++) if (end[i] >= 0) ivs.push({ v: i, s: start[i], e: end[i], cross: calls.some(function (c) { return start[i] < c && end[i] > c; }) });
    ivs.sort(function (a, b) { return a.s - b.s || a.e - b.e; });
    var loc = {}, active = [], freeT = TEMPS.slice(), freeS = SAVED.slice(), spills = 0, usedS = {};
    var movSrc = {}; ir.forEach(function (o, p) { if (o.op === "mov") movSrc[o.d + "@" + p] = o.a; });
    ivs.forEach(function (iv) {
      active = active.filter(function (a) { if (a.e <= iv.s) { (SAVED.indexOf(a.r) >= 0 ? freeS : freeT).push(a.r); return false; } return true; });
      var r = null;
      if (iv.cross) r = freeS.length ? freeS.shift() : null;
      else r = freeT.length ? freeT.shift() : freeS.length ? freeS.shift() : null;
      if (r === null) {                                   // spill the interval that ends last
        var cand = active.filter(function (a) { return iv.cross ? SAVED.indexOf(a.r) >= 0 : true; }).sort(function (a, b) { return b.e - a.e; })[0];
        if (cand && cand.e > iv.e) { r = cand.r; loc[cand.v] = { spill: spills++ }; active = active.filter(function (a) { return a !== cand; }); }
        else { loc[iv.v] = { spill: spills++ }; return; }
      }
      if (SAVED.indexOf(r) >= 0) usedS[r] = true;
      loc[iv.v] = { reg: r }; active.push({ v: iv.v, e: iv.e, r: r });
    });
    return { loc: loc, spills: spills, usedS: Object.keys(usedS).map(Number).sort(function (a, b) { return a - b; }), intervals: ivs };
  }

  function emitAsm(mod, opt) {
    var lines = [];                                       // {t: text, c: C line or 0, k: kind}
    var P = function (t, c, k) { lines.push({ t: t, c: c || 0, k: k || "ins" }); };
    P("; generated by NULCC", 0, "comment");
    P(".text", 0, "dir");
    if (opt.obj) {                                                  // relocatable object: no start-up code (crt0 provides _start); say what is exported and imported
      var ex = [], gl = [];
      Object.keys(mod.funcs).forEach(function (n) { var f = mod.funcs[n]; if (!f.body) ex.push(n); else if (!f.stat) gl.push(n); });
      Object.keys(mod.globals).forEach(function (n) { var g = mod.globals[n]; if (g.ext) ex.push(n); else if (!g.stat) gl.push(n); });
      if (gl.length) P(".global " + gl.join(", "), 0, "dir");
      if (ex.length) P(".extern " + ex.join(", "), 0, "dir");
    } else P("_start:", 0, "label");
    if (opt.obj) { /* nothing */ }
    else if (opt.pkg) { P("    addi sp, sp, -8", 0, "ins"); P("    sw   lr, [sp, 0]", 0, "ins"); P("    bl   main", 0, "ins"); P("    lw   lr, [sp, 0]", 0, "ins"); P("    addi sp, sp, 8", 0, "ins"); P("    ret", 0, "ins"); }     // a package returns to its caller (the shell)
    else { P("    li   sp, 0x80030000", 0, "ins"); P("    li   r28, 0x80038000   ; console pointer: print() stores here", 0, "ins"); P("    bl   main", 0, "ins"); P("    hlt", 0, "ins"); }
    var stats = { spills: 0, fns: {} };
    mod.fns.forEach(function (f) {
      var A = allocate(f), loc = A.loc; stats.spills += A.spills; stats.fns[f.name] = { spills: A.spills, saved: A.usedS.length, vregs: f.nv };
      var saveRegs = A.usedS.slice(), zmm = !!opt.zmm;           // Zmm: saved registers sit at the bottom of the frame so one stm / ldm at sp covers a run
      var off = zmm ? 4 * saveRegs.length : 0, slotOff = f.slots.map(function (s) { var o = off; off += s.size; return o; });
      var spillBase = off; off += 4 * A.spills;
      var saveBase = zmm ? 0 : off; if (!zmm) off += 4 * saveRegs.length;
      var zrun = 0; if (zmm) while (zrun < saveRegs.length && saveRegs[zrun] === saveRegs[0] + zrun) zrun++;     // length of the first run of consecutive registers
      if (zrun < 2) zrun = 0;                                      // one stm replaces n stores; below 3 registers keep plain stores
      var lrOff = -1; if (f.hasCall) { lrOff = off; off += 4; }
      var frame = (off + 7) & ~7;
      P("", 0, "blank"); P("; function " + f.name + (frame ? "   frame " + frame + " bytes" : "   no frame (leaf function)"), f.line, "comment");
      P(f.name + ":", f.line, "label");
      if (frame) P("    addi sp, sp, " + (-frame), f.line, "ins");
      if (lrOff >= 0) P("    sw   lr, [sp, " + lrOff + "]", f.line, "ins");
      if (zrun) P("    stm  sp, r" + saveRegs[0] + ", r" + saveRegs[zrun - 1], f.line, "ins");
      saveRegs.forEach(function (r, k) { if (k >= zrun) P("    sw   r" + r + ", [sp, " + (saveBase + 4 * k) + "]", f.line, "ins"); });
      var epi = ".L" + f.name + "_epilogue";
      var R = function (v) { return "r" + loc[v].reg; };
      var q = null;
      var SRC = ["r24", "r25", "r26"];
      var srcReg = function (v, k, c) {                  // register holding vreg v, loading from the spill slot if needed
        if (v < 0) return "r0"; var l = loc[v]; if (!l) return "r0";
        if (l.reg !== undefined) return "r" + l.reg;
        P("    lw   " + SRC[k] + ", [sp, " + (spillBase + 4 * l.spill) + "]", c, "ins"); return SRC[k];
      };
      var dstReg = function (v) { var l = loc[v]; if (!l) return "r27"; return l.reg !== undefined ? "r" + l.reg : "r27"; };
      var dstDone = function (v, c) { var l = loc[v]; if (l && l.spill !== undefined) P("    sw   r27, [sp, " + (spillBase + 4 * l.spill) + "]", c, "ins"); };
      var ii = 0;
      f.ir.forEach(function (o, idx) {
        var c = o.line, a, b, d, k;
        switch (o.op) {
          case "label": P(o.l + ":", c, "label"); break;
          case "nop": P("    nop", c); break;
          case "li": d = dstReg(o.d); P("    li   " + d + ", " + o.v, c); dstDone(o.d, c); break;
          case "mov": a = srcReg(o.a, 0, c); d = dstReg(o.d); if (a !== d) P("    mov  " + d + ", " + a, c); dstDone(o.d, c); break;
          case "param": d = dstReg(o.d); if (loc[o.d]) { P("    mov  " + d + ", r" + (1 + o.i), c); dstDone(o.d, c); } break;
          case "lea_glob": d = dstReg(o.d); P("    la   " + d + ", " + o.sym, c); dstDone(o.d, c); break;
          case "lea_func": d = dstReg(o.d); P("    lal  " + d + ", " + o.sym, c); dstDone(o.d, c); break;
          case "lea_local": d = dstReg(o.d); P("    addi " + d + ", sp, " + slotOff[o.slot], c); dstDone(o.d, c); break;
          case "un": {
            a = srcReg(o.a, 0, c); d = dstReg(o.d);
            var m = { neg: "    sub  " + d + ", r0, " + a, not: "    orn  " + d + ", r0, " + a, sextb: "    sextb " + d + ", " + a, sexth: "    sexth " + d + ", " + a, zextb: "    andi " + d + ", " + a + ", 255", zexth: "    andi " + d + ", " + a + ", 65535" };
            P(m[o.o], c); dstDone(o.d, c); break;
          }
          case "bin": {
            a = srcReg(o.a, 0, c); b = srcReg(o.b, 1, c); d = dstReg(o.d);
            var mn = { add: "add", sub: "sub", mul: "mul", sdiv: "sdiv", udiv: "udiv", srem: "srem", urem: "urem", and: "and", or: "or", xor: "xor", shl: "lslv", lshr: "lsrv", ashr: "asrv" }[o.op === "bin" ? o.o : o.o];
            P("    " + mn.padEnd(4) + " " + d + ", " + a + ", " + b, c); dstDone(o.d, c); break;
          }
          case "bini": {
            a = srcReg(o.a, 0, c); d = dstReg(o.d);
            if (o.o === "add") P("    addi " + d + ", " + a + ", " + o.k, c);
            else if (o.o === "and") P("    andi " + d + ", " + a + ", " + o.k, c); else if (o.o === "or") P("    ori  " + d + ", " + a + ", " + o.k, c); else if (o.o === "xor") P("    xori " + d + ", " + a + ", " + o.k, c);
            else P("    " + { shl: "lsl", lshr: "lsr", ashr: "asr" }[o.o] + "  " + d + ", " + a + ", " + o.k, c);
            dstDone(o.d, c); break;
          }
          case "cmp": {
            a = srcReg(o.a, 0, c); b = srcReg(o.b, 1, c); d = dstReg(o.d); var sl = o.u ? "sltu" : "slt";
            switch (o.o) {
              case "lt": P("    " + sl + " " + d + ", " + a + ", " + b, c); break;
              case "gt": P("    " + sl + " " + d + ", " + b + ", " + a, c); break;
              case "le": P("    " + sl + " " + d + ", " + b + ", " + a, c); P("    xori " + d + ", " + d + ", 1", c); break;
              case "ge": P("    " + sl + " " + d + ", " + a + ", " + b, c); P("    xori " + d + ", " + d + ", 1", c); break;
              case "eq": P("    xor  " + d + ", " + a + ", " + b, c); P("    sltiu " + d + ", " + d + ", 1", c); break;
              case "ne": P("    xor  " + d + ", " + a + ", " + b, c); P("    sltu " + d + ", r0, " + d, c); break;
            }
            dstDone(o.d, c); break;
          }
          case "ld": {
            a = srcReg(o.base, 0, c); d = dstReg(o.d); var lm = o.sz === 4 ? "lw " : o.sz === 2 ? (o.sg ? "lh " : "lhu") : (o.sg ? "lb " : "lbu");
            P("    " + lm + "  " + d + ", [" + a + ", " + o.off + "]", c); dstDone(o.d, c); break;
          }
          case "ldx": a = srcReg(o.base, 0, c); b = srcReg(o.idx, 1, c); d = dstReg(o.d); P("    lwx  " + d + ", [" + a + ", " + b + ", lsl " + o.shift + "]", c); dstDone(o.d, c); break;
          case "st": {
            var vr = o.zero ? "r0" : srcReg(o.v, 0, c); a = srcReg(o.base, 1, c); var sm = o.sz === 4 ? "sw" : o.sz === 2 ? "sh" : "sb";
            P("    " + sm + "   " + vr + ", [" + a + ", " + o.off + "]", c); break;
          }
          case "stx": { var vs = srcReg(o.v, 0, c); a = srcReg(o.base, 1, c); b = srcReg(o.idx, 2, c); P("    swx  " + vs + ", [" + a + ", " + b + ", lsl " + o.shift + "]", c); break; }
          case "jmp": P("    b    " + o.l, c); break;
          case "br": {
            a = srcReg(o.a, 0, c); b = srcReg(o.b, 1, c);
            var bm = { eq: "beq", ne: "bne", lt: o.u ? "bltu" : "blt", ge: o.u ? "bgeu" : "bge", gt: o.u ? "bltu" : "blt", le: o.u ? "bgeu" : "bge" }[o.o];
            if (o.o === "gt" || o.o === "le") P("    " + bm.padEnd(4) + " " + b + ", " + a + ", " + o.l, c); else P("    " + bm.padEnd(4) + " " + a + ", " + b + ", " + o.l, c);
            break;
          }
          case "bri": a = srcReg(o.a, 0, c); P("    " + ({ eq: "beqi", ne: "bnei", lt: o.u ? "bltui" : "blti", ge: o.u ? "bgeui" : "bgei" }[o.o]).padEnd(5) + " " + a + ", " + o.k + ", " + o.l, c); break;
          case "brz": a = srcReg(o.a, 0, c); P("    cbz  " + a + ", " + o.l, c); break;
          case "brnz": a = srcReg(o.a, 0, c); P("    cbnz " + a + ", " + o.l, c); break;
          case "call": {
            o.args.forEach(function (v, i2) { var l = loc[v]; if (l && l.reg !== undefined) P("    mov  r" + (1 + i2) + ", r" + l.reg, c); else if (l) P("    lw   r" + (1 + i2) + ", [sp, " + (spillBase + 4 * l.spill) + "]", c); });
            if (o.fn !== undefined) P("    blr  " + srcReg(o.fn, 0, c), c); else P("    bl   " + o.f, c); d = dstReg(o.d); if (loc[o.d]) { P("    mov  " + d + ", r1", c); dstDone(o.d, c); } break;
          }
          case "ret": {
            if (o.a >= 0) { a = srcReg(o.a, 0, c); if (a !== "r1") P("    mov  r1, " + a, c); }
            var last = idx === f.ir.length - 1; if (!last) P("    b    " + epi, c); break;
          }
          case "intr": {
            var ar = o.args.map(function (v, i2) { return srcReg(v, i2, c); }); d = dstReg(o.d);
            if (o.name === "hlt") P("    hlt", c);
            else if (o.name === "csrr") P("    csrr " + d + ", " + o.k, c);
            else if (o.name === "csrw") P("    csrw " + o.k + ", " + ar[0], c);
            else if (o.name === "syscall") { P("    mov  r1, " + ar[0], c); P("    mov  r2, " + ar[1], c); P("    syscall", c); P("    mov  " + d + ", r1", c); }
            else if (o.name === "icall") { for (var q = 1; q < ar.length; q++) P("    mov  r" + q + ", " + ar[q], c); P("    blr  " + ar[0], c); P("    mov  " + d + ", r1", c); }
            else if (o.name === "sdot4" || o.name === "madd") P("    " + o.name.padEnd(5) + " " + d + ", " + ar[0] + ", " + ar[1] + ", " + ar[2], c);
            else if (o.name === "cas") { P("    mov  r27, " + ar[1], c); P("    cas  r27, " + ar[0] + ", " + ar[2], c); if (d !== "r27") P("    mov  " + d + ", r27", c); }
            else if (o.name === "padd8" || o.name === "psub8" || o.name === "paddsat8" || o.name === "pmax8" || o.name === "amoadd" || o.name === "amoswap") P("    " + o.name.padEnd(5) + " " + d + ", " + ar[0] + ", " + ar[1], c);
            else if (o.name === "csel") P("    csel " + d + ", " + ar[0] + ", " + ar[1] + ", " + ar[2], c);
            else P("    " + o.name.padEnd(5) + " " + d + ", " + ar[0], c);
            dstDone(o.d, c); break;
          }
          case "print": a = srcReg(o.a, 0, c); P("    swp  " + a + ", [r28], 4", c); break;
          case "loop": a = srcReg(o.cnt, 0, c); P("    loop" + o.slot + " " + a + ", " + o.l, c); break;
          default: throw new Error("emit: unknown IR op " + o.op);
        }
      });
      P(epi + ":", f.line, "label");
      if (zrun) P("    ldm  sp, r" + saveRegs[0] + ", r" + saveRegs[zrun - 1], f.line);
      saveRegs.forEach(function (r, k) { if (k >= zrun) P("    lw   r" + r + ", [sp, " + (saveBase + 4 * k) + "]", f.line); });
      if (lrOff >= 0) P("    lw   lr, [sp, " + lrOff + "]", f.line);
      if (frame) P("    addi sp, sp, " + frame, f.line);
      P("    ret", f.line);
    });
    // data
    var dataLines0 = [], roLines = [], bssLines = [];       // objects: strings and const data go to .rodata, uninitialized variables to .bss
    Object.keys(mod.globals).forEach(function (nm) {
      var g = mod.globals[nm], t = g.type, init = g.init;
      if (g.ext) return;                                  // defined in another file
      var dataLines = !opt.obj ? dataLines0 : !init ? bssLines : (g.cst && t.k !== "ptr") ? roLines : dataLines0;
      var dir = function (sz) { return sz === 4 ? ".word" : sz === 2 ? ".half" : ".byte"; };
      var cv = function (e) { if (e.n === "id" && mod.funcs[e.name]) return e.name; if (e.n === "un" && e.o === "&" && e.a.n === "id" && mod.funcs[e.a.name]) return e.a.name; var c = constEval0(e); if (c === null) throw CErr("initializer of '" + nm + "' must be a constant", e.line, e.col); return c; };
      dataLines.push({ t: "    .align 2", c: 0 });
      dataLines.push({ t: nm + ":", c: g.tok.line });
      var hasStruct = function (ty) { return ty.k === "struct" || (ty.k === "arr" && hasStruct(ty.to)); };
      if ((opt.obj || hasStruct(t)) && !init) { dataLines.push({ t: "    .space " + (t.sz || 4), c: g.tok.line }); return; }
      if (hasStruct(t)) {                                   // initializer for a struct or an array of structs: flatten to bytes with explicit padding
        var out = [], nb = 0, put = function (sz, v) { out.push([sz, v]); nb += sz; };
        var fill = function (ty, ini) {
          if ((ty.k === "struct" || ty.k === "arr") && ini && ini.n !== "list" && !(ty.k === "arr" && ini.n === "str")) {
            var zc = typeof ini === "number" ? ini : constEval0(ini);
            if (zc !== 0) throw CErr("write nested braces: '{ ... }' is needed for a struct or array member of '" + nm + "'", g.tok.line, g.tok.col);
            ini = undefined;
          }
          if (ty.k === "struct") {
            var base0 = nb;
            if (ini && ini.n !== "list") throw CErr("a struct is initialized with { ... }", g.tok.line, g.tok.col);
            if (ini && ini.items.length > ty.fields.length) throw CErr("too many initializers for struct " + (ty.tag || ""), g.tok.line, g.tok.col);
            ty.fields.forEach(function (f, i) { while (nb - base0 < f.off) put(1, 0); fill(f.type, ini && ini.items[i]); });
            while (nb - base0 < ty.sz) put(1, 0);
          } else if (ty.k === "arr") {
            var its = ini && ini.n === "str" ? ini.v.concat([0]).map(function (b) { return b; }) : ini && ini.n === "list" ? ini.items : [];
            if (its.length > ty.n) throw CErr("too many initializers for an array in '" + nm + "'", g.tok.line, g.tok.col);
            for (var i = 0; i < ty.n; i++) { var it = its[i]; if (ini && ini.n === "str") put(ty.to.sz, it === undefined ? 0 : it); else fill(ty.to, it); }
          } else { var v = ini === undefined || ini === null ? 0 : (typeof ini === "number" ? ini : cv(ini)); put(ty.sz, v); }
        };
        fill(t, init);
        // out holds one entry per byte-run: [size, value]; padding entries are single bytes
        var runs = [], cur = [];
        out.forEach(function (e) { cur.push(e); if (cur.length === 8) { runs.push(cur); cur = []; } }); if (cur.length) runs.push(cur);
        runs.forEach(function (r) { r.forEach(function (e) { dataLines.push({ t: "    " + dir(e[0]) + " " + e[1], c: g.tok.line }); }); });
        return;
      }
      if (t.k === "arr") {
        var el = t.to; var base = el; var n = t.n, items = [];
        if (init && init.n === "str") items = init.v.concat([0]); else if (init && init.n === "list") items = init.items.map(function (e) { return e.n ? cv(e) : e; });
        if (el.k === "arr") { if (init) throw CErr("initializers for multi-dimensional arrays are not supported", g.tok.line, g.tok.col); dataLines.push({ t: "    .space " + t.sz, c: g.tok.line }); }
        else {
          if (items.length > n) throw CErr("too many initializers for '" + nm + "'", g.tok.line, g.tok.col);
          var vals = []; for (var i = 0; i < n; i++) vals.push(i < items.length ? items[i] : 0);
          for (var s = 0; s < vals.length; s += 8) dataLines.push({ t: "    " + dir(el.sz) + " " + vals.slice(s, s + 8).join(", "), c: g.tok.line });
        }
      } else dataLines.push({ t: "    " + dir(t.sz) + " " + (init ? cv(init) : 0), c: g.tok.line });
    });
    var dataLines = dataLines0;
    mod.strings.forEach(function (s) { var dataLines = opt.obj ? roLines : dataLines0; dataLines.push({ t: "    .align 2", c: 0 }); dataLines.push({ t: s.label + ":", c: 0 }); for (var i = 0; i < s.bytes.length; i += 16) dataLines.push({ t: "    .byte " + s.bytes.slice(i, i + 16).join(", ") + (i + 16 >= s.bytes.length ? ", 0" : ""), c: 0 }); if (!s.bytes.length) dataLines.push({ t: "    .byte 0", c: 0 }); });
    [[".data", dataLines0], [".rodata", roLines], [".bss", bssLines]].forEach(function (sec) {
      if (!sec[1].length) return;
      P("", 0, "blank"); P(sec[0], 0, "dir"); sec[1].forEach(function (d) { P(d.t, d.c, d.t.trim().endsWith(":") ? "label" : "data"); });
    });
    return { lines: lines, stats: stats };
  }
  function constEval0(e) {                               // constants for global initializers
    if (e.n === "num") return e.v | 0;
    if (e.n === "un" && e.o === "-") { var a = constEval0(e.a); return a === null ? null : -a | 0; }
    if (e.n === "un" && e.o === "~") { var b = constEval0(e.a); return b === null ? null : ~b; }
    if (e.n === "bin") { var x = constEval0(e.a), y = constEval0(e.b); if (x === null || y === null) return null; return { "+": x + y, "-": x - y, "*": Math.imul(x, y), "<<": x << y, ">>": x >> y, "&": x & y, "|": x | y, "^": x ^ y }[e.o] | 0; }
    return null;
  }

  /* ================================================================ driver */
  function compile(src, options) {
    var opt = Object.assign({ hwloops: false, strength: false, indexed: false, bimm: false, invert: false }, options || {});
    var res = { ok: false, opt: opt };
    try {
      var lx = lex(src); res.tokens = lx.tokens; res.defs = lx.defs;
      res.ast = parse(lx.tokens); res.astText = astText(res.ast);
      var mod = generate(res.ast, opt); res.irText = irText(mod); res.mod = mod;
      var em = emitAsm(mod, opt); res.asmLines = em.lines; res.regstats = em.stats;
      res.asm = em.lines.map(function (l) { return l.t; }).join("\n") + "\n";
      res.ok = true;
    } catch (e) {
      if (!e.isC) throw e;
      res.error = { message: e.message, line: e.cline, col: e.ccol };
    }
    return res;
  }
  var api = { compile: compile, lex: lex, DATA_BASE: DATA_BASE, STACK_TOP: STACK_TOP, OUT_BASE: OUT_BASE };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.NULCC = api;
})(typeof window !== "undefined" ? window : globalThis);
