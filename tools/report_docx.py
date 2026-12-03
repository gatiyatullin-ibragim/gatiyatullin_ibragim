"""Word versions of the submission files, for the owner to edit: out/01_Report.docx, out/03_AI_Evidence.docx, out/04_Demo.docx.

Same sources and order as tools/report.py (the PDF builder). Like the PDFs, the files hold only text and images:
links become plain text, Mermaid diagrams are inserted as PNG, code and text drawings as screenshots.
Local tool, not part of the build or the checks: needs python-docx (`pip install python-docx`) and, for the
screenshots of code blocks, Chromium (same as report.py).
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401  (kept for editors who switch a section to landscape)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import DIAGRAMS, DOCS, EVIDENCE, OUT, REPORT, block_shot, cover_rows  # noqa: E402

ACCENT = RGBColor(0xE8, 0x46, 0x2A)
BODY_FONT, MONO_FONT = "Arial", "Courier New"
TEXT_WIDTH = Cm(18)          # A4 minus 1.5 cm margins

INLINE = re.compile(r"(!\[[^\]]*\]\([^)\s]+\)|`[^`]+`|\*\*.+?\*\*|(?<![\w*])\*(?!\s).+?(?<!\s)\*(?![\w*])|\[[^\]]+\]\([^)\s]+\))")


# ---------- document setup ----------
def new_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(1.5)
    sec.top_margin = sec.bottom_margin = Cm(1.6)
    st = doc.styles
    normal = st["Normal"]
    normal.font.name, normal.font.size = BODY_FONT, Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15
    for name, size in (("Title", 28), ("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12), ("Heading 4", 11)):
        s = st[name]
        s.font.name, s.font.size, s.font.bold = BODY_FONT, Pt(size), True
        s.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        rfonts = s.element.rPr.find(qn("w:rFonts"))
        if rfonts is not None:
            for k in list(rfonts.attrib):
                del rfonts.attrib[k]
        else:
            rfonts = OxmlElement("w:rFonts")
            s.element.rPr.append(rfonts)
        for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(k), BODY_FONT)
        pf = s.paragraph_format
        pf.space_before, pf.space_after, pf.keep_with_next = Pt(14 if name != "Title" else 0), Pt(6), True
    return doc


def bottom_border(paragraph, color="E8462A", size=12):
    ppr = paragraph._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", str(size)), ("w:space", "4"), ("w:color", color)):
        b.set(qn(k), v)
    bdr.append(b)
    ppr.append(bdr)


def borders(table, color="BBBBBB"):
    tblpr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        for k, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "0"), ("w:color", color)):
            e.set(qn(k), v)
        b.append(e)
    tblpr.append(b)


def shade(cell, fill="F1EDE6"):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    tcpr.append(sh)


def page_break_before_next(doc, start: int):
    """Start the part on a new page: set page_break_before on its first paragraph."""
    body = doc.element.body
    for el in list(body)[start:]:
        if el.tag == qn("w:p"):
            ppr = el.get_or_add_pPr()
            ppr.append(OxmlElement("w:pageBreakBefore"))
            return


# ---------- inline Markdown ----------
def image_path(src: str) -> Path:
    return (DOCS / src).resolve()


def fit(path: Path, max_w, max_h):
    """Width that keeps the picture inside max_w × max_h."""
    from PIL import Image  # Pillow: image size for fitting the page
    with Image.open(path) as im:
        w, h = im.size
    return int(min(max_w, max_h * w / h))


def add_inline(paragraph, text: str, size=None, max_img=TEXT_WIDTH, max_img_h=Cm(22)):
    for part in INLINE.split(text):
        if not part:
            continue
        run = None
        if part.startswith("!["):
            src = re.match(r"!\[[^\]]*\]\(([^)\s]+)\)", part).group(1)
            path = image_path(src)
            paragraph.add_run().add_picture(str(path), width=fit(path, max_img, max_img_h))
            continue
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            run = paragraph.add_run(part[1:-1])
            run.font.name = MONO_FONT
            run.font.color.rgb = RGBColor(0x5A, 0x24, 0x18)
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif re.fullmatch(r"\*(?!\s).+(?<!\s)\*", part):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif re.fullmatch(r"\[[^\]]+\]\([^)\s]+\)", part):
            m = re.match(r"\[([^\]]+)\]\(([^)\s]+)\)", part)
            label, url = m.groups()
            run = paragraph.add_run(label if label == url or not url.startswith("http") else f"{label} ({url})")
        else:
            run = paragraph.add_run(part)
        if size and run is not None:
            run.font.size = size


# ---------- blocks ----------
def add_table(doc, rows: list[str]):
    def cells(row):
        return [c.strip() for c in row.strip().strip("|").split("|")]
    head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
    n = len(head)
    has_img = any("![" in c for r in body for c in r)
    t = doc.add_table(rows=1 + len(body), cols=n)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    size = Pt(10) if has_img else Pt(8 if n >= 6 else 8.5)
    total = 18.0
    if has_img:
        widths = [total / n] * n
    else:   # share the width by the longest text in each column (capped), so short ID columns stay narrow
        def plain(c):
            return re.sub(r"[`*]", "", c)
        need = []
        for j in range(n):
            col = [plain(r[j]) if j < len(r) else "" for r in [head] + body]
            longest_word = max((len(w) for c in col for w in c.split()), default=1)
            need.append(max(min(max(len(c) for c in col), 45), longest_word, 3))
        widths = [total * x / sum(need) for x in need]
        # IDs and dates must fit on one line: at least ~0.24 cm per character of the longest word, then renormalise
        floor = [min(0.24 * max(len(w) for c in [plain(r[j]) if j < len(r) else "" for r in [head] + body] for w in (c.split() or [""])) + 0.4, 2.6)
                 for j in range(n)]
        if sum(floor) > total * 0.9:     # many columns: shrink the floors so the table still fits the page
            floor = [f * total * 0.9 / sum(floor) for f in floor]
        widths = [max(w, f) for w, f in zip(widths, floor)]
        extra = sum(widths) - total
        if extra > 0:
            free = [j for j in range(n) if widths[j] > floor[j]]
            room = sum(widths[j] - floor[j] for j in free)
            for j in free:
                widths[j] -= extra * (widths[j] - floor[j]) / room
    t.autofit = False
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):   # Word lays out by the grid
        gc.set(qn("w:w"), str(int(Cm(w).twips)))
    img_w = Cm(widths[0] - 0.3)
    for i, row in enumerate([head] + body):
        for j in range(n):
            cell = t.rows[i].cells[j]
            cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            add_inline(p, row[j] if j < len(row) else "", size=size, max_img=img_w, max_img_h=Cm(9))
            if i == 0:
                shade(cell)
                for r in p.runs:
                    r.bold = True
    # repeat the header row on every page
    trpr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader")
    h.set(qn("w:val"), "true")
    trpr.append(h)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_picture_block(doc, path: Path, caption: str | None = None, max_w=TEXT_WIDTH, max_h=Cm(22)):
    width = fit(path, max_w, max_h)
    p = doc.add_paragraph()
    p.alignment = 1
    p.add_run().add_picture(str(path), width=width)
    if caption:
        c = doc.add_paragraph()
        c.alignment = 1
        r = c.add_run(caption)
        r.font.size, r.italic = Pt(8), True
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)


def add_mono(doc, lines: list[str]):
    for line in lines or [""]:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after, pf.space_before, pf.line_spacing = Pt(0), Pt(0), 1.0
        pf.left_indent = Cm(0.3)
        r = p.add_run(line)
        r.font.name, r.font.size = MONO_FONT, Pt(8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_markdown(doc, md: str, diagrams):
    lines = md.split("\n")
    i, para = 0, []

    def flush():
        if para:
            add_inline(doc.add_paragraph(), " ".join(para))
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            lang, block = line[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid" and diagrams is not None:
                name = next(diagrams)
                add_picture_block(doc, DOCS / "diagrams" / f"{name}.png", f"Source: docs/diagrams/{name}.mmd (Mermaid)")
            elif lang != "text":
                chars = max(len(x) for x in block) if block else 40
                add_picture_block(doc, Path(block_shot(block).replace("file://", "")),
                                  max_w=min(TEXT_WIDTH, Cm(0.19 * chars)), max_h=Cm(16))
            else:
                add_mono(doc, block)
            continue
        if re.match(r"^\s*\|", line) and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            add_table(doc, rows)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush()
            h = doc.add_heading(level=len(m.group(1)))
            add_inline(h, m.group(2))
            if len(m.group(1)) == 1:
                bottom_border(h)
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
            for n, it in enumerate(items, 1):
                if ordered:   # plain numbers: Word's shared list numbering would continue across lists
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.75), Cm(-0.5)
                    p.add_run(f"{n}.\t")
                    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.75))
                else:
                    p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.space_after = Pt(2)
                add_inline(p, it)
            continue
        if line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i].lstrip("> "))
                i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            add_inline(p, " ".join(quote))
            for r in p.runs:
                r.italic = True
            continue
        if line.strip() == "---":
            flush()
            bottom_border(doc.add_paragraph(), color="CCCCCC", size=4)
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()


# ---------- documents ----------
def build(name: str, title: str, sub: str, parts, with_diagrams: bool) -> Path:
    doc = new_document()
    for _ in range(6):
        doc.add_paragraph()
    t = doc.add_paragraph()
    tr = t.add_run(title)
    tr.font.size, tr.bold = Pt(30), True
    s = doc.add_paragraph()
    r = s.add_run(sub)
    r.font.size, r.font.color.rgb = Pt(14), RGBColor(0x44, 0x44, 0x44)
    tbl = doc.add_table(rows=0, cols=2)
    tbl.autofit = False
    for k, v in cover_rows():
        c = tbl.add_row().cells
        c[0].width, c[1].width = Cm(4.5), Cm(13.5)
        c[0].paragraphs[0].add_run(k).bold = True
        add_inline(c[1].paragraphs[0], v)
    doc.add_heading("Contents", level=3)
    for n, (heading, _) in enumerate(parts, 1):
        doc.add_paragraph(f"{n}. {heading}").paragraph_format.space_after = Pt(2)
    diagrams = iter(DIAGRAMS) if with_diagrams else None
    for heading, path in parts:
        start = len(doc.element.body) - 1      # the last element is the section properties
        add_markdown(doc, path.read_text(encoding="utf-8"), diagrams)
        page_break_before_next(doc, start)
    OUT.mkdir(exist_ok=True)
    out = OUT / f"{name}.docx"
    doc.save(out)
    return out


def demo() -> Path:
    doc = new_document()
    # the .txt is wrapped by hand at ~110 characters: join wrapped lines back into one paragraph for Word
    paras: list[str] = []
    for line in (DOCS / "deliverables" / "04_Demo.txt").read_text(encoding="utf-8").split("\n"):
        standalone = line.startswith("- ") or re.match(r"^[A-Z][\w() -]*:(\s|$)", line.lstrip())
        if line.strip() and paras and paras[-1].strip() and not standalone and len(paras[-1]) > 60:
            paras[-1] = paras[-1].rstrip() + " " + line.strip()
        else:
            paras.append(line)
    for line in paras:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        indent = len(line) - len(line.lstrip(" "))
        p.paragraph_format.left_indent = Cm(0.25 * indent)
        r = p.add_run(line.strip())
        r.font.size = Pt(11)
    out = OUT / "04_Demo.docx"
    doc.save(out)
    return out


def main() -> None:
    for f in (build(*REPORT, with_diagrams=True), build(*EVIDENCE, with_diagrams=False), demo()):
        print("Word written:", f.relative_to(OUT.parent))


if __name__ == "__main__":
    main()
