"""Builds the NUL Reference Manual: web pages under /reference/ and matching PDFs under /reference/pdf/.
The web page and the PDF of each document are produced from the same Markdown source, so they show the same content.
Called from site/build.py. Run `python3 site/build.py --no-pdf` to skip PDF generation (PDFs are cached by content hash)."""
import hashlib, json, pathlib, re, shutil, sys, html as H
import markdown

SITE = "https://nularch.vercel.app"
EDITION = "2026-12-20"
CATS = ["Core Architecture", "Profiles", "Platforms", "System Architecture", "Debug, Trace and RAS", "Platform Software", "Application Enablement"]
CAT_BLURB = {
    "Core Architecture": "The instruction set: unprivileged and privileged volumes, instruction-by-instruction reference, extensions and the specification process.",
    "Profiles": "Named sets of required features, so software knows what a core provides.",
    "Platforms": "What a particular chip provides around its cores: NXD-0 (the prototype) and NXS-1 (the planned system).",
    "System Architecture": "Hardware shared by cores: power and health, resilience, memory, fabric and accelerators, security.",
    "Debug, Trace and RAS": "Seeing inside a running chip, and detecting, containing and reporting errors.",
    "Platform Software": "Conventions between tools and programs: ABI, assembler, boot and firmware, conformance tests.",
    "Application Enablement": "Guides for using the architecture and building your own chip design.",
}
# slug, id, title, category, status, version, source (relative to repo), summary
DOCS = [
 ("NUL-ISA-Unprivileged-Manual", "NUL-ISA-V1", "NUL-ISA Volume 1: Unprivileged Architecture", 0, "Ratified", "0.1", "docs/reference/isa_unprivileged.md", "State, formats, opcode map, execution model and rules for user-level programs."),
 ("NUL-ISA-Instruction-Reference", "NUL-ISA-REF", "NUL-ISA Instruction Reference", 0, "Ratified", "0.1", "docs/reference/isa_instruction_reference.md", "One entry per instruction, generated from the ISA table and checked against the assembler."),
 ("NUL-ISA-Privileged-Architecture", "NUL-ISA-V2", "NUL-ISA Volume 2: Privileged Architecture", 0, "Unratified", "0.0.1", "docs/reference/isa_privileged.md", "Draft: privilege levels, control registers, traps, interrupts, protection."),
 ("NUL-Extension-Zdiv-Zbi", "NUL-EXT-ZDIVZBI", "Extensions Zdiv and Zbi: Divide and Compare-Immediate Branches", 0, "Unratified", "0.1", "docs/reference/ext_zdiv_zbi.md", "Divide, remainder and compare-with-immediate branches, found by compiling C."),
 ("NUL-Extension-Zlp-Hardware-Loops", "NUL-EXT-ZLP", "Extension Zlp: Hardware Loops", 0, "Unratified", "0.1", "docs/reference/ext_zlp_loops.md", "Zero-overhead loops. In the simulator and assembler, not in hardware."),
 ("NUL-Extension-NUL-V-Vector", "NUL-EXT-V", "Extension NUL-V: Vector Operations", 0, "Unratified", "0.0.1", "docs/reference/ext_vector_nulv.md", "Concept: vector-length-agnostic vectors with lane gating."),
 ("NUL-Extension-NUL-T-Tensor", "NUL-EXT-T", "Extension NUL-T: Tensor and Neural Operations", 0, "Unratified", "0.0.1", "docs/reference/ext_tensor_nult.md", "Concept: int8 tiles, scratchpads and re-runnable jobs."),
 ("NUL-Specification-Process", "NUL-PROC", "Specification Process and Conventions", 0, "Ratified", "0.1", "docs/reference/spec_process.md", "How specifications are written, numbered, versioned and ratified; what is taken from RISC-V, ARM and x86 methods."),
 ("NUL-Profiles", "NUL-PROFILES", "NUL Profiles", 1, "Ratified", "0.1", "docs/reference/profiles.md", "NUL-B1 (ratified) and draft profiles for control, application, vector and tensor cores."),
 ("NUL-Platform-NXD-0", "NUL-PLAT-NXD0", "Platform Specification: NXD-0", 2, "Ratified", "0.1", "docs/reference/platform_nxd0.md", "The prototype chip: blocks, memory map, evidence."),
 ("NUL-Platform-NXS-1", "NUL-PLAT-NXS1", "Platform Specification: NXS-1", 2, "Unratified", "0.0.1", "docs/reference/platform_nxs1.md", "The planned full system: blocks, memory map, power domains."),
 ("NUL-Power-and-Health-Management", "NUL-SYS-PHM", "System Architecture: Power and Health Management", 3, "Ratified", "0.1", "docs/reference/sys_power.md", "Ports, per-core state machine and rules of the power manager, with test results."),
 ("NUL-Resilience-and-Fault-Model", "NUL-SYS-RES", "System Architecture: Resilience and Fault Model", 3, "Unratified", "0.1", "docs/reference/sys_resilience.md", "What is detected, what is done, what is covered and what is not."),
 ("NUL-Memory-System-and-Caches", "NUL-SYS-MEM", "System Architecture: Memory System and Caches", 3, "Unratified", "0.0.1", "docs/reference/sys_memory.md", "Hierarchy, ECC, way-gated cache, coherence rules."),
 ("NUL-NoC-and-Accelerators", "NUL-SYS-NOC", "System Architecture: Network on Chip, DMA and Accelerators", 3, "Unratified", "0.0.1", "docs/reference/sys_noc_accel.md", "Fabric, DMA and the contract every accelerator follows."),
 ("NUL-Security-Architecture", "NUL-SYS-SEC", "System Architecture: Security", 3, "Unratified", "0.0.1", "docs/reference/sys_security.md", "Root of trust, secure boot, protection, speculation limits."),
 ("NUL-Debug-and-Trace", "NUL-DBG", "Debug and Trace", 4, "Unratified", "0.0.1", "docs/reference/debug_trace.md", "Run control, trace and performance counters."),
 ("NUL-RAS", "NUL-RAS", "Reliability, Availability and Serviceability", 4, "Unratified", "0.0.1", "docs/reference/ras.md", "Error classes, logging, retirement and fault maps."),
 ("NUL-ABI-and-Memory-Map", "NUL-ABI", "ABI and Memory Map", 5, "Ratified", "0.1", "docs/reference/abi.md", "Register roles, stack and simulator memory map."),
 ("NUL-Assembler-Manual", "NUL-ASM", "NULASM Assembler Manual", 5, "Ratified", "0.1", "docs/architecture/NUL_ASSEMBLER.md", "Language, shortcuts, hardware loops, optimizer and energy report."),
 ("NUL-Boot-and-Firmware-Interface", "NUL-BOOT", "Boot and Firmware Interface", 5, "Unratified", "0.0.1", "docs/reference/boot_firmware.md", "Boot flow, firmware services and image format."),
 ("NUL-Conformance-and-Test-Suite", "NUL-CONF", "Conformance and Test Suite", 5, "Ratified", "0.1", "docs/reference/conformance.md", "What a claim of conformance means and how it is checked."),
 ("NUL-Getting-Started", "NUL-G-START", "Guide: Getting Started", 6, "Informative", "1.0", "docs/GETTING_STARTED.md", "Run the checks, write a program, get the layout."),
 ("NUL-Programming-Guide", "NUL-G-PROG", "Programming Guide: Writing Fast, Low-Energy NUL Programs", 6, "Informative", "1.0", "docs/reference/guide_programming.md", "Idioms with tested examples."),
 ("NUL-Build-Your-Own-Chip", "NUL-G-CHIP", "Build Your Own Chip with NUL", 6, "Informative", "1.0", "docs/reference/guide_build_your_own_chip.md", "From empty folder to laid-out chip design, with the evidence label earned at each step."),
 ("NUL-Simulator-and-Tools-Guide", "NUL-G-TOOLS", "Guide: The Browser Simulator and Command-Line Tools", 6, "Informative", "1.0", "docs/reference/guide_simulator_tools.md", "Controls, panels, what is exact and what is illustrative."),
]
DOCS = [dict(slug=a, id=b, title=c, cat=CATS[d], status=e, ver=f, src=g, about=h) for a, b, c, d, e, f, g, h in DOCS]
BY_SLUG = {d["slug"]: d for d in DOCS}
DIAGRAMS = [("nxs1_soc", "NXS-1 system-on-chip block diagram"), ("cluster_phm", "Cluster with the power and health manager"), ("pipeline_p1", "NUL-P1 five-stage pipeline"),
            ("formats", "NUL-ISA instruction formats"), ("phm_states", "Per-core power state machine"), ("design_flow", "RTL to GDSII design flow"),
            ("hardware_loop", "Hardware loop operation"), ("memory_hierarchy", "NXS-1 memory hierarchy"), ("spec_lifecycle", "Specification lifecycle"), ("nxd0_blocks", "NXD-0 prototype chip")]

PRINT_CSS = """
@page { size: A4; margin: 16mm 0; }
html { font: 10.5pt/1.5 'Liberation Sans','DejaVu Sans',Arial,sans-serif; color: #14213d; }
body { margin: 0; }
h1 { font-size: 21pt; line-height: 1.15; margin: 0 0 6pt; color: #003AAB; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; border-bottom: 1px solid #c9d3e6; padding-bottom: 2pt; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
p, li { orphans: 3; widows: 3; } p { margin: 0 0 7pt; } li { margin-bottom: 2pt; }
code { font: 9pt 'DejaVu Sans Mono', monospace; background: #eef2fb; padding: 0 2pt; border-radius: 2pt; }
pre { font: 8.6pt/1.35 'DejaVu Sans Mono', monospace; background: #f3f6fc; border: 1px solid #d5ddee; border-radius: 3pt; padding: 6pt 8pt; white-space: pre-wrap; word-break: break-word; break-inside: avoid; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9pt; break-inside: auto; }
tr { break-inside: avoid; } th { background: #e6edfb; text-align: left; } th, td { border: 1px solid #c9d3e6; padding: 3pt 5pt; vertical-align: top; }
figure { margin: 8pt 0; text-align: center; break-inside: avoid; } figure svg { max-width: 100%; height: auto; }
a { color: #003AAB; text-decoration: none; }
.meta { display: flex; flex-wrap: wrap; gap: 4pt 14pt; font-size: 9pt; color: #5b6578; margin: 0 0 14pt; }
.badge { font-weight: 700; padding: 0 6pt; border-radius: 8pt; border: 1px solid; }
.Ratified { color: #0a6b3a; border-color: #0a6b3a; background: #e4f3e9; } .Unratified { color: #8a5a00; border-color: #8a5a00; background: #fdf0d5; } .Informative { color: #44506a; border-color: #44506a; background: #eceff4; }
.doc { padding: 0 18mm; } .newpage { break-before: page; }
.cover { height: 262mm; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center; padding: 20mm 22mm; }
.cover h1 { font-size: 34pt; } .toc li { margin: 3pt 0; } .toc ul { list-style: none; padding-left: 0; } .toc h3 { margin-top: 12pt; }
"""

def md_to_html(text, src_dir):
    h = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"permalink": False}})
    h = h.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    def link(m):
        u = m.group(1)
        if re.match(r"(https?:|mailto:|#|/)", u): return m.group(0)
        path, _, frag = u.partition("#")
        if path.endswith(".html") and posix_base(path) in BY_SLUG: return m.group(0)      # another manual page, relative to /reference/
        if path.endswith(".md"):
            tgt = pathlib.PurePosixPath(src_dir, path); parts = []
            for p in tgt.parts:
                if p == "..": parts.pop()
                elif p != ".": parts.append(p)
            t = "/".join(parts)
            for d in DOCS:                                                                # link to a manual page by its source file
                if d["src"] == t: return f'href="{d["slug"]}.html"'
            return f'href="/{t[:-3]}.html"'.replace("/docs/", "/docs/", 1)
        return m.group(0)
    return re.sub(r'href="([^"]+)"', link, h)
def posix_base(p): return pathlib.PurePosixPath(p).stem
def source_text(d, repo):
    t = (repo / d["src"]).read_text(encoding="utf-8")
    if d["src"].startswith("docs/reference/"): return t
    return t                                                                               # included documents keep their own text
def strip_title(t):
    return re.sub(r"^#\s+.+\n", "", t, count=1)

def badge(s): return f'<span class="badge {s}">{s}</span>'

def build(shell, write, pub, repo, REPO, make_pdf=True):
    out = pub / "reference"; (out / "diagrams").mkdir(parents=True, exist_ok=True); (out / "pdf").mkdir(parents=True, exist_ok=True)
    for f in (repo / "docs/reference/diagrams").glob("*.svg"): shutil.copy(f, out / "diagrams" / f.name)
    texts = {d["slug"]: source_text(d, repo) for d in DOCS}
    bodies = {}
    for d in DOCS:
        src_dir = str(pathlib.PurePosixPath(d["src"]).parent)
        bodies[d["slug"]] = md_to_html(strip_title(texts[d["slug"]]), src_dir)
    # ---- web pages
    for d in DOCS:
        sl = d["slug"]; body = bodies[sl]
        body = re.sub(r'<img alt="([^"]*)" src="diagrams/([^"]+)" />', r'<figure><img alt="\1" src="diagrams/\2"><figcaption>\1</figcaption></figure>', body)
        toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
        tochtml = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
        order = [x for x in DOCS if x["cat"] == d["cat"]]
        page = f'''<style>.ref .meta{{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--mut);font-size:14px;margin:6px 0 18px}}
.badge{{font-weight:600;font-size:13px;padding:1px 10px;border-radius:12px;border:1px solid}}.Ratified{{color:#0a6b3a;border-color:#0a6b3a;background:#e4f3e9}}.Unratified{{color:#8a5a00;border-color:#8a5a00;background:#fdf0d5}}.Informative{{color:#44506a;border-color:#44506a;background:#eceff4}}
.ref figure{{margin:18px 0}}.ref figure img{{max-width:100%;height:auto;border:1px solid var(--line,#c9d3e6);border-radius:6px;background:#fff}}.ref figcaption{{font-size:13px;color:var(--mut);margin-top:4px}}
.ref .dl{{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 16px}}.ref .side{{font-size:14px;border-left:3px solid var(--blue,#003AAB);padding-left:14px;margin:0 0 20px}}</style>
<section class="ref"><div class="wrap" style="max-width:900px"><p style="font-size:14px"><a href="../reference.html">Reference manual</a> &rsaquo; {d["cat"]}</p>
<h1 style="font-size:clamp(28px,4vw,40px);max-width:none">{H.escape(d["title"])}</h1>
<div class="meta"><span>{badge(d["status"])}</span><span>ID {d["id"]}</span><span>Version {d["ver"]}</span><span>Edition {EDITION}</span></div>
<div class="dl"><a class="btn" href="pdf/{sl}.pdf" download>Download PDF</a><a class="btn alt" href="{REPO}/blob/main/{d["src"]}">Source on GitHub</a></div>
<p class="side">The PDF has the same content as this page.{' This page is generated from the instruction table in the code.' if sl == 'NUL-ISA-Instruction-Reference' else ''}</p>
{('<details style="margin:0 0 18px"><summary><b>Contents</b></summary><ol>' + tochtml + '</ol></details>') if len(toc) > 3 else ''}
{body}
<hr><p style="font-size:14px">Other documents in this category: {" &middot; ".join(f'<a href="{o["slug"]}.html">{H.escape(o["title"])}</a>' for o in order if o["slug"] != sl) or "none"}</p></div></section>'''
        write("reference/" + sl, shell(d["title"] + ": NUL reference", "reference/" + sl, page))
    # ---- hub
    pdfsize = lambda p: (f"{p.stat().st_size/1024:.0f} KB" if p.exists() else "")
    cnt = {s: sum(1 for d in DOCS if d["status"] == s) for s in ("Ratified", "Unratified", "Informative")}
    cats = ""
    for c in CATS:
        rows = "".join(f'<tr><td><a href="reference/{d["slug"]}.html">{H.escape(d["title"])}</a><br><span style="color:var(--mut);font-size:14px">{H.escape(d["about"])}</span></td><td>{badge(d["status"])}</td><td>{d["ver"]}</td><td class="num"><a href="reference/pdf/{d["slug"]}.pdf" download>PDF</a></td></tr>' for d in DOCS if d["cat"] == c)
        cats += f'<details class="cat" open><summary>{c}</summary><p style="margin:6px 0 10px;color:var(--mut)">{CAT_BLURB[c]}</p><div class="tw"><table><thead><tr><th>Document</th><th>Status</th><th>Version</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></details>'
    gal = "".join(f'<figure><a href="reference/diagrams/{n}.svg"><img src="reference/diagrams/{n}.svg" alt="{t}" loading="lazy"></a><figcaption>{t} &middot; <a href="reference/diagrams/{n}.svg" download>SVG</a></figcaption></figure>' for n, t in DIAGRAMS)
    hub = f'''<style>.badge{{font-weight:600;font-size:13px;padding:1px 10px;border-radius:12px;border:1px solid;white-space:nowrap}}.Ratified{{color:#0a6b3a;border-color:#0a6b3a;background:#e4f3e9}}.Unratified{{color:#8a5a00;border-color:#8a5a00;background:#fdf0d5}}.Informative{{color:#44506a;border-color:#44506a;background:#eceff4}}
details.cat{{border-top:1px solid var(--line,#c9d3e6);padding:10px 0}}details.cat>summary{{font:700 24px "Archivo",system-ui,sans-serif;cursor:pointer;padding:6px 0}}
.gal{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}}.gal figure{{margin:0}}.gal img{{width:100%;border:1px solid var(--line,#c9d3e6);border-radius:6px;background:#fff}}.gal figcaption{{font-size:13px;color:var(--mut);margin-top:4px}}</style>
<div class="hero"><div class="wrap"><h1 style="max-width:22ch">NUL reference manual</h1>
<p class="lede">The instruction set, system architecture, platforms, software conventions and guides for building your own chip, each as a web page and a PDF with the same content. {len(DOCS)} documents: {cnt["Ratified"]} ratified, {cnt["Unratified"]} unratified, {cnt["Informative"]} guides.</p>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:22px"><a class="btn" href="reference/pdf/NUL-Reference-Manual.pdf" download>Complete manual (PDF{", " + pdfsize(out/"pdf"/"NUL-Reference-Manual.pdf") if pdfsize(out/"pdf"/"NUL-Reference-Manual.pdf") else ""})</a><a class="btn alt" href="reference/pdf/NUL-Ratified-Specifications.pdf" download>Ratified only (PDF{", " + pdfsize(out/"pdf"/"NUL-Ratified-Specifications.pdf") if pdfsize(out/"pdf"/"NUL-Ratified-Specifications.pdf") else ""})</a><a class="btn alt" href="{REPO}/tree/main/docs/reference">Sources on GitHub</a></div></div></div>
<section><div class="wrap"><div class="callout"><b>What ratified means.</b> Approved by the NUL project owner with a reference model, a passing conformance suite and an independent check. It is not approval by any outside standards body. Unratified documents are drafts or concepts and may change. Everything here is labeled by what exists: nothing has been fabricated or measured. The method follows the layered volumes of the RISC-V documentation, the numbered rules and instruction pages of the ARM manuals and the three-volume structure of the x86 manuals; see the <a href="reference/NUL-Specification-Process.html">specification process</a>.</div></div></section>
<section><div class="wrap">{cats}</div></section>
<section><div class="wrap"><h2>Architecture diagrams</h2><p>All diagrams are generated by <code>tools/gen_ref_diagrams.py</code> and appear in the documents above.</p><div class="gal">{gal}</div></div></section>'''
    write("reference", shell("Reference manual: NUL", "reference", hub))
    if make_pdf: pdfs(out, DOCS, bodies, repo)
    return len(DOCS)

# ------------------------------------------------------------------ PDF
def inline_svgs(h, out):
    def sub(m):
        svg = (out / "diagrams" / m.group(2)).read_text()
        return f'<figure>{svg}<figcaption style="font-size:8.5pt;color:#5b6578">{m.group(1)}</figcaption></figure>'
    return re.sub(r'<img alt="([^"]*)" src="diagrams/([^"]+)" />', sub, h)
def strip_ids(h): return re.sub(r'(<h[1-6]) id="[^"]*"', r"\1", h)
def abs_links(h, combined):
    def sub(m):
        u = m.group(1)
        if u.startswith("/"): return f'href="{SITE}{u}"'
        if re.match(r"(https?:|mailto:|#)", u): return m.group(0)
        b = posix_base(u.partition("#")[0])
        if u.partition("#")[0].endswith(".html") and b in BY_SLUG: return f'href="#doc-{b}"' if combined else f'href="{SITE}/reference/{b}.html"'
        return m.group(0)
    return re.sub(r'href="([^"]+)"', sub, h)
def doc_block(d, body, out, combined):
    b = abs_links(strip_ids(inline_svgs(body, out)), combined)
    return f'<section class="doc {"newpage" if combined else ""}" id="doc-{d["slug"]}"><h1>{H.escape(d["title"])}</h1><div class="meta"><span class="badge {d["status"]}">{d["status"]}</span><span>ID {d["id"]}</span><span>Version {d["ver"]}</span><span>Edition {EDITION}</span><span>{d["cat"]}</span></div>{b}</section>'
def wrap_html(inner): return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NUL Reference Manual</title><style>{PRINT_CSS}</style></head><body>{inner}</body></html>'
def pdfs(out, docs, bodies, repo):
    from playwright.sync_api import sync_playwright
    cache_p = pathlib.Path(__file__).resolve().parent / ".refcache.json"
    cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    css_h = hashlib.sha256((PRINT_CSS + EDITION).encode()).hexdigest()
    svg_h = hashlib.sha256(b"".join(p.read_bytes() for p in sorted((out / "diagrams").glob("*.svg")))).hexdigest()
    jobs = []
    for d in docs:
        key = hashlib.sha256((bodies[d["slug"]] + json.dumps(d) + css_h + svg_h).encode()).hexdigest()
        jobs.append((out / "pdf" / (d["slug"] + ".pdf"), key, wrap_html(doc_block(d, bodies[d["slug"]], out, False)), d))
    def combined(sel, title, sub):
        toc = ""
        for c in CATS:
            ds = [d for d in sel if d["cat"] == c]
            if ds: toc += f'<h3>{c}</h3><ul>' + "".join(f'<li><a href="#doc-{d["slug"]}">{H.escape(d["title"])}</a> &nbsp;<span class="badge {d["status"]}">{d["status"]}</span> v{d["ver"]}</li>' for d in ds) + "</ul>"
        cover = f'<section class="cover"><div style="color:#003AAB;font-weight:700;font-size:16pt;margin-bottom:10pt">NUL</div><h1>{title}</h1><p style="font-size:13pt;color:#5b6578">{sub}</p><p style="margin-top:30pt;font-size:10pt">Edition {EDITION}<br>Open source: github.com/DoguparthiAakash/Nul_Arch<br>Web version: {SITE}/reference.html</p></section>'
        legend = '<section class="doc newpage"><h1>About this manual</h1><p><b>Ratified</b> means approved by the NUL project owner with a reference model, a passing conformance suite and an independent check. It is not approval by any outside standards body. <b>Unratified</b> documents are drafts or concepts. <b>Informative</b> documents are guides.</p><p>Nothing described here has been fabricated or measured in silicon. Every claim carries an evidence label: Specified, Modeled, Implemented, Verified, Synthesized, Fabricated, Measured.</p><div class="toc"><h2>Contents</h2>' + toc + '</div></section>'
        inner = cover + legend + "".join(doc_block(d, bodies[d["slug"]], out, True) for d in sel)
        return wrap_html(inner)
    ch = combined(docs, "NUL Reference Manual", "Architecture, instruction set, platforms, software and guides")
    rt = combined([d for d in docs if d["status"] == "Ratified"], "NUL Ratified Specifications", "The ratified subset of the NUL Reference Manual")
    jobs.append((out / "pdf" / "NUL-Reference-Manual.pdf", hashlib.sha256((ch + css_h).encode()).hexdigest(), ch, None))
    jobs.append((out / "pdf" / "NUL-Ratified-Specifications.pdf", hashlib.sha256((rt + css_h).encode()).hexdigest(), rt, None))
    todo = [j for j in jobs if not (j[0].exists() and cache.get(j[0].name) == j[1])]
    if not todo: print("reference PDFs: up to date"); return
    tmp = pathlib.Path(__file__).resolve().parent / ".refbuild"; tmp.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        for path, key, html_, d in todo:
            f = tmp / (path.stem + ".html"); f.write_text(html_, encoding="utf-8"); pg.goto(f.as_uri())
            label = d["title"] if d else path.stem.replace("-", " ")
            foot = f'{d["id"]}  ·  version {d["ver"]}  ·  {d["status"]}' if d else f"Edition {EDITION}"
            pg.pdf(path=str(path), format="A4", print_background=True, display_header_footer=True, prefer_css_page_size=True,
                   header_template='<div style="font:8px sans-serif;color:#5b6578;width:100%;padding:0 18mm;display:flex;justify-content:space-between"><span>NUL Reference Manual</span><span>nularch.vercel.app</span></div>',
                   footer_template=f'<div style="font:8px sans-serif;color:#5b6578;width:100%;padding:0 18mm;display:flex;justify-content:space-between"><span>{foot}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
            cache[path.name] = key; print("pdf:", path.name)
        b.close()
    shutil.rmtree(tmp, ignore_errors=True)
    cache_p.write_text(json.dumps(cache, indent=1, sort_keys=True))
