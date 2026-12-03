#!/usr/bin/env python3
"""Builds the submission PDFs from the Markdown documents in docs/.

  out/01_Report.pdf       requirements, content & privacy, design, testing, deployment, AI summary, reflection
  out/03_AI_Evidence.pdf  AI-use record, initial prompt, first output, full transcript, agentic review

Markdown is converted by a small built-in converter (headings, paragraphs, lists, tables, code, quotes,
bold/italic/code/links): only what these documents use. Mermaid blocks are replaced by the SVGs rendered
with tools/diagrams.sh. The PDF is printed with headless Chromium (CHROME env var, default: Playwright's shell).

Usage:  python3 tools/report.py [--html-only]
Only the Python standard library is used.
"""
from __future__ import annotations

import glob
import html
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "out"
DIAGRAMS = ["sitemap", "architecture", "sequence-language-switch", "component-modules"]


# ---------- Markdown → HTML (subset) ----------
def inline(text: str) -> str:
    codes: list[str] = []

    def keep_code(m):
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    # images: paths are relative to docs/ (launch screenshots)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)",
                  lambda m: f'<img class="shot" src="{(DOCS / m.group(2)).resolve().as_uri()}" alt="{m.group(1)}">', text)
    # no hyperlinks in the submission PDFs: a link becomes plain text ("text (url)" for web addresses)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                  lambda m: m.group(1) if m.group(1) == m.group(2) or not m.group(2).startswith("http")
                  else f"{m.group(1)} ({m.group(2)})", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def table(lines: list[str]) -> str:
    def cells(row: str) -> list[str]:
        return [c.strip() for c in row.strip().strip("|").split("|")]
    head = "".join(f"<th>{inline(c)}</th>" for c in cells(lines[0]))
    body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells(r)) + "</tr>" for r in lines[2:])
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def block_shot(block: list[str]) -> str:
    """Render a code/drawing block to a PNG screenshot with headless Chromium; returns its file URI."""
    import hashlib
    text = "\n".join(block)
    img_dir = OUT / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    png = img_dir / (hashlib.sha1(text.encode()).hexdigest()[:12] + ".png")
    if not png.exists():
        page = img_dir / (png.stem + ".html")
        page.write_text('<!DOCTYPE html><meta charset="utf-8"><style>html,body{margin:0;background:#f6f4f0}'
                        'pre{margin:0;padding:12px;font:13px/17px Menlo,monospace;color:#111}</style>'
                        f"<pre>{html.escape(text)}</pre>", encoding="utf-8")
        width = int(max(len(x) for x in block) * 7.9) + 30
        height = len(block) * 17 + 26
        subprocess.run([chrome(), "--headless", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={width},{height}", f"--screenshot={png}", page.as_uri()],
                       check=True, capture_output=True)
        page.unlink()
    return png.resolve().as_uri()


def md_to_html(md: str, diagram_iter=None) -> str:
    out: list[str] = []
    lines = md.split("\n")
    i = 0
    para: list[str] = []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            lang = line[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid" and diagram_iter is not None:
                name = next(diagram_iter)
                png = (DOCS / "diagrams" / f"{name}.png").resolve().as_uri()
                out.append(f'<figure class="diagram"><img src="{png}" alt="{name} diagram">'
                           f'<figcaption>Source: docs/diagrams/{name}.mmd (Mermaid)</figcaption></figure>')
            elif lang != "text":
                # code and text drawings (wireframes) go in as screenshots, not as text
                out.append(f'<figure class="diagram"><img src="{block_shot(block)}" alt="block"></figure>')
            else:
                out.append(f"<pre><code>{html.escape(chr(10).join(block))}</code></pre>")
            continue
        if re.match(r"^\s*\|", line) and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            flush()
            ordered = bool(re.match(r"^\s*\d+\.", line))
            items = []
            while i < len(lines) and (re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]) or (lines[i].startswith("   ") and lines[i].strip())):
                if re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                    items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i].lstrip("> "))
                i += 1
            out.append(f"<blockquote>{inline(' '.join(quote))}</blockquote>")
            continue
        if line.strip() == "---":
            flush()
            out.append("<hr>")
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 16mm 14mm 18mm; }
body { font: 10pt/1.45 Helvetica, Arial, sans-serif; color: #111; }
h1 { font-size: 20pt; margin: 0 0 8pt; padding-top: 4pt; border-bottom: 2px solid #e8462a; padding-bottom: 4pt; }
h2 { font-size: 14pt; margin: 16pt 0 6pt; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; break-after: avoid; }
h4 { font-size: 10.5pt; margin: 10pt 0 4pt; }
.doc { break-before: page; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 8.4pt; }
th, td { border: 1px solid #bbb; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #f1ede6; }
td:first-child { white-space: nowrap; }
tr { break-inside: avoid; }
pre { background: #f6f4f0; border: 1px solid #ddd; padding: 6pt; font: 7.6pt/1.35 Menlo, monospace; white-space: pre-wrap; word-break: break-word; }
code { font: 0.92em Menlo, monospace; background: #f3f0ea; padding: 0 2px; }
pre code { background: none; padding: 0; }
blockquote { margin: 6pt 0; padding: 4pt 8pt; border-left: 3px solid #e8462a; background: #fbf7f2; }
figure.diagram { margin: 8pt 0 12pt; text-align: center; break-inside: avoid; }
figure.diagram img { max-width: 100%; max-height: 225mm; height: auto; }
figcaption { font-size: 8pt; color: #666; margin-top: 3pt; }
a { color: #b3321b; text-decoration: none; }
hr { border: 0; border-top: 1px solid #ccc; margin: 10pt 0; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 30pt; border: 0; }
.cover .sub { font-size: 14pt; margin: 0 0 24pt; color: #444; }
.cover table { width: auto; font-size: 10pt; }
.cover td { border: 0; padding: 2pt 14pt 2pt 0; }
.toc li { margin: 2pt 0; }
img.shot { width: 100%; border: 1px solid #ccc; }
td img.shot { width: auto; max-width: 100%; max-height: 95mm; }
"""


def cover(title: str, sub: str, rows: list[tuple[str, str]], toc: list[str]) -> str:
    r = "".join(f"<tr><td><strong>{html.escape(k)}</strong></td><td>{inline(v)}</td></tr>" for k, v in rows)
    t = "".join(f"<li>{html.escape(x)}</li>" for x in toc)
    return (f'<section class="cover"><h1>{html.escape(title)}</h1><p class="sub">{html.escape(sub)}</p>'
            f"<table>{r}</table><h3>Contents</h3><ol class=\"toc\">{t}</ol></section>")


def demo_value(key: str) -> str:
    txt = (DOCS / "deliverables" / "04_Demo.txt").read_text(encoding="utf-8")
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", txt, re.M)
    return m.group(1).strip() if m else "—"


def git_head() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "—"


def cover_rows() -> list[tuple[str, str]]:
    return [("Course", "Software Engineering — TSIS #01: Vibe-Coded Personal Website"),
            ("Student", "Gatiyatullin Ibragim · KBTU · Software Engineering, 3rd year"),
            ("Public URL", demo_value("Public URL (HTTPS)")),
            ("Repository", demo_value("Source repository")),
            ("Commit", demo_value("Final commit") if "to be filled" not in demo_value("Final commit") else git_head() + " (working version)"),
            ("Vibe-coding platform", "Claude Code (Claude desktop app) · model Claude Opus 5.5"),
            ("Date", date.today().isoformat())]


def build_doc(name: str, title: str, sub: str, parts: list[tuple[str, Path]], with_diagrams: bool) -> Path:
    body = [cover(title, sub, cover_rows(), [p[0] for p in parts])]
    diagrams = iter(DIAGRAMS) if with_diagrams else None
    for heading, path in parts:
        md = path.read_text(encoding="utf-8")
        body.append(f'<section class="doc">{md_to_html(md, diagrams)}</section>')
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
           f"<style>{CSS}</style></head><body>{''.join(body)}</body></html>")
    OUT.mkdir(exist_ok=True)
    out = OUT / f"{name}.html"
    out.write_text(doc, encoding="utf-8")
    return out


def chrome() -> str:
    path = os.environ.get("CHROME") or (sorted(glob.glob(os.path.expanduser(
        "~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"))) or [""])[-1]
    if not path:
        sys.exit("No Chromium found: set CHROME to a Chrome/Chromium binary.")
    return path


def to_pdf(src: Path) -> Path:
    pdf = src.with_suffix(".pdf")
    subprocess.run([chrome(), "--headless", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                   check=True, capture_output=True)
    return pdf


REPORT = ("01_Report", "Vibe-Coded Personal Website", "Engineering report", [
    ("Requirements", DOCS / "01-requirements.md"),
    ("Content inventory, privacy and ethics", DOCS / "02-content-privacy.md"),
    ("Design and architecture", DOCS / "03-design.md"),
    ("Testing, traceability and security review", DOCS / "04-testing.md"),
    ("Deployment and launch", DOCS / "06-deploy.md"),
    ("AI-use record", DOCS / "ai-log" / "README.md"),
    ("Agentic code review", DOCS / "ai-log" / "05-agent-review.md"),
    ("Reflection", DOCS / "05-reflection.md"),
])
EVIDENCE = ("03_AI_Evidence", "AI Evidence", "Exact prompts, full responses and review", [
    ("AI-use record", DOCS / "ai-log" / "README.md"),
    ("Initial prompt", DOCS / "ai-log" / "01-initial-prompt.md"),
    ("First usable output", DOCS / "ai-log" / "02-first-output.md"),
    ("All exchanges: prompts and responses", DOCS / "ai-log" / "03-transcript.md"),
    ("Agentic code review", DOCS / "ai-log" / "05-agent-review.md"),
])


def main() -> None:
    report = build_doc(*REPORT, with_diagrams=True)
    evidence = build_doc(*EVIDENCE, with_diagrams=False)
    if "--html-only" in sys.argv:
        print(f"HTML written: {report.name}, {evidence.name}")
        return
    for f in (report, evidence):
        print("PDF written:", to_pdf(f).relative_to(ROOT))


if __name__ == "__main__":
    main()
