#!/usr/bin/env python3
"""Build static docs site from docs/*.md into site/_out. Usage: python3 site/build.py"""
import pathlib, re, shutil, markdown
root = pathlib.Path(__file__).resolve().parent.parent
docs, out = root/"docs", root/"site"/"_out"
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
nav = [("Home","index.md"),("Programmer's guide","PROGRAMMERS_GUIDE.md"),("ISA","architecture/NUL_ISA.md"),
 ("Resilience & power","architecture/NUL_RESILIENCE_POWER.md"),("Power architecture","architecture/POWER_ARCHITECTURE.md"),
 ("Chip map","architecture/CHIP_MAP.md"),("Flow","FLOW.md"),("GDS ledger","GDS_LEDGER.md"),
 ("Verification","VERIFICATION.md"),("Industry gap","INDUSTRY_GAP.md"),("GHz roadmap","architecture/GHZ_ROADMAP.md"),
 ("Updates","UPDATES.md"),("References policy","REFERENCES_AND_TRADEMARKS.md")]
def href(p): return "/".join([".."]*(p.count("/")))+("/" if p.count("/") else "")+p[:-3]+".html"
def page(rel, body, title):
    depth = rel.count("/")
    pre = "../"*depth
    links = "".join(f'<a href="{pre}{p[:-3]}.html">{n}</a>' for n,p in nav)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - NUL</title><style>
:root{{--bg:#fff;--fg:#1a1d21;--mut:#5b6470;--ac:#0b6bcb;--bd:#d8dde3;--cd:#f4f6f8}}
@media(prefers-color-scheme:dark){{:root{{--bg:#14171a;--fg:#e6e9ec;--mut:#9aa4af;--ac:#6cb2ff;--bd:#2c333a;--cd:#1d2227}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,sans-serif;display:flex;flex-wrap:wrap}}
nav{{flex:0 0 220px;padding:16px;border-right:1px solid var(--bd);box-sizing:border-box}}
nav b{{display:block;margin-bottom:8px}}nav a{{display:block;padding:3px 0;color:var(--ac);text-decoration:none;font-size:14px}}
main{{flex:1 1 560px;max-width:860px;padding:16px 24px;min-width:0}}
table{{border-collapse:collapse;display:block;overflow-x:auto}}td,th{{border:1px solid var(--bd);padding:4px 8px;text-align:left}}
code,pre{{background:var(--cd);border-radius:4px}}code{{padding:1px 4px}}pre{{padding:10px;overflow-x:auto}}pre code{{padding:0}}
a{{color:var(--ac)}}img{{max-width:100%}}@media(max-width:700px){{nav{{flex-basis:100%;border-right:0;border-bottom:1px solid var(--bd)}}}}
</style><nav><b>NUL architecture</b>{links}<p style="font-size:12px;color:var(--mut)">Evidence labels apply; see Verification.</p></nav><main>{body}</main></html>"""
srcs = sorted(docs.rglob("*.md"))
for s in srcs:
    rel = str(s.relative_to(docs))
    txt = s.read_text(encoding="utf-8", errors="replace")
    html = markdown.markdown(txt, extensions=["tables","fenced_code","toc"])
    html = re.sub(r'href="([^":#]+?)\.md(#[^"]*)?"', lambda m:f'href="{m.group(1)}.html{m.group(2) or ""}"', html)
    t = re.search(r"^#\s+(.+)$", txt, re.M); t = t.group(1) if t else rel
    dst = out/(rel[:-3]+".html"); dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(page(rel, html, t), encoding="utf-8")
for img in docs.rglob("*"):
    if img.suffix.lower() in (".png",".svg",".jpg"):
        d = out/img.relative_to(docs); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(img, d)
(out/".nojekyll").write_text("")
print(len(srcs), "pages ->", out)
