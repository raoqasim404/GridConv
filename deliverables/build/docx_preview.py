"""
Preview renderer for the generated .docx.

Same rationale as preview.py: there is no LibreOffice here, so the only way to
see the report is to walk the document body and paint it with PIL. It handles
paragraphs (with real word wrap and heading styles), single/multi-cell tables
with shading and borders, inline images, and page breaks.

Text is measured with DejaVu, which is metrically wider than Calibri, so a page
that fits here will fit in Word.
"""

from pathlib import Path
import io

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Emu

ROOT = Path(__file__).resolve().parent.parent
import sys
DOCX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "GridConv-Technical-Report.docx"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "preview-docx"
OUT.mkdir(parents=True, exist_ok=True)

DPI = 110
PX_IN = DPI
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

_page_w = 8.27
_page_h = 11.69
_margin_l = 1.0
_margin_r = 1.0
_margin_t = 0.95
_margin_b = 0.9
_content_w = _page_w - _margin_l - _margin_r
_footer_prefix = "GridConv  ·  Distributed Training with DDP + AMP"

_fc = {}


def fnt(kind, size_pt, bold=False):
    key = (kind, round(size_pt, 1), bold)
    if key in _fc:
        return _fc[key]
    if kind == "mono":
        name = "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"
    else:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    px = max(6, int(round(size_pt * DPI / 72)))
    _fc[key] = ImageFont.truetype(str(FONT_DIR / name), px)
    return _fc[key]


def wrap(draw, text, font, max_px, preserve=False):
    if preserve:
        # code blocks are pre-formatted: never re-wrap, never drop indentation
        return [text]
    if not text.strip():
        return [""]
    out, cur = [], ""
    for w in text.split(" "):
        trial = (cur + " " + w) if cur else w
        if draw.textlength(trial, font=font) <= max_px:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = w
    out.append(cur)
    return out


def layout_runs(draw, runs, max_px, base_size):
    """runs: [(text, bold, mono, size, color)] -> [(words_on_line, ...)] wrapped."""
    tokens = []          # (word, space_before, bold, mono, size, color)
    for text, bold, mono, size, color in runs:
        parts = text.split(" ")
        for i, w in enumerate(parts):
            if w == "" and i != 0:
                continue
            tokens.append((w, i != 0, bold, mono, size, color))
    lines, cur, cur_w = [], [], 0.0
    for tok in tokens:
        w, space, bold, mono, size, color = tok
        f = fnt("mono" if mono else "body", size, bold)
        adv = draw.textlength((" " if space else "") + w, font=f)
        if cur and cur_w + adv > max_px:
            lines.append(cur)
            cur, cur_w = [], 0.0
            adv = draw.textlength(w, font=f)
            tok = (w, False, bold, mono, size, color)
        cur.append((tok, adv))
        cur_w += adv
    if cur:
        lines.append(cur)
    return lines or [[]]


class Page:
    def __init__(self, n):
        self.img = Image.new("RGB", (int(_page_w * PX_IN), int(_page_h * PX_IN)), "white")
        self.d = ImageDraw.Draw(self.img)
        self.y = _margin_t * PX_IN
        self.n = n

    def footer(self):
        f = fnt("body", 8)
        txt = f"{_footer_prefix}          {self.n}"
        w = self.d.textlength(txt, font=f)
        self.d.text(((self.img.width - w) / 2, self.img.height - 0.62 * PX_IN),
                    txt, font=f, fill="#8A8F9C")

    def save(self):
        self.footer()
        p = OUT / f"page-{self.n:02d}.png"
        self.img.save(p)
        return p


def rgbof(run_or_style, default="#333640"):
    try:
        c = run_or_style.font.color
        if c and c.rgb is not None:
            return "#" + str(c.rgb)
    except Exception:
        pass
    return default


def size_of(el, default=10.5):
    try:
        if el.font.size is not None:
            return el.font.size.pt
    except Exception:
        pass
    return default


def is_bold(el):
    try:
        return bool(el.font.bold)
    except Exception:
        return False


def main():
    global _margin_l, _margin_r, _margin_t, _margin_b, _content_w, _page_w, _page_h
    global _footer_prefix
    doc = Document(DOCX)
    try:
        _ft = doc.sections[0].footer.paragraphs[0].text.strip()
        if _ft:
            _footer_prefix = _ft
    except Exception:
        pass
    _sec = doc.sections[0]
    _page_w = _sec.page_width / 914400.0
    _page_h = _sec.page_height / 914400.0
    _margin_l = _sec.left_margin / 914400.0
    _margin_r = _sec.right_margin / 914400.0
    _margin_t = _sec.top_margin / 914400.0
    _margin_b = _sec.bottom_margin / 914400.0
    _content_w = _page_w - _margin_l - _margin_r
    body = doc.element.body

    pages = []
    pg = Page(1)
    pages.append(pg)
    overflow_notes = []

    def newpage():
        nonlocal pg
        pg.save()
        pg = Page(len(pages) + 1)
        pages.append(pg)

    def need(h_px):
        if pg.y + h_px > (_page_h - _margin_b) * PX_IN:
            newpage()

    # ---------------------------------------------------------------- walk
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in body.iterchildren():
        tag = child.tag.split("}")[-1]

        if tag == "p":
            p = Paragraph(child, doc)
            style = (p.style.name or "").lower()

            # explicit page break
            if child.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}br"):
                for br in child.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}br"):
                    if br.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}type") == "page":
                        newpage()
                        break

            # images
            drawings = child.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
            if drawings:
                for blip in drawings:
                    rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                    part = doc.part.related_parts.get(rid)
                    if part is None:
                        continue
                    from docx.image.image import Image as DocxImage
                    im = Image.open(io.BytesIO(part.blob)).convert("RGB")
                    # target width from the inline extent
                    extent = child.find(".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent")
                    if extent is not None:
                        target_in = int(extent.get("cx")) / 914400
                    else:
                        target_in = _content_w
                    wpx = int(target_in * PX_IN)
                    hpx = int(im.height * wpx / im.width)
                    # keep_with_next: the caption must travel with the image
                    need(hpx + 12 + (30 if p.paragraph_format.keep_with_next else 0))
                    im = im.resize((wpx, hpx), Image.LANCZOS)
                    pg.img.paste(im, (int(_margin_l * PX_IN), int(pg.y)))
                    pg.y += hpx + 6
                continue

            text = "".join(r.text for r in p.runs).rstrip()
            if not text:
                # honour empty paragraphs as spacing
                pg.y += 5
                continue

            # heading metrics
            if style.startswith("heading 1"):
                size, color, bold, space_before, space_after = 19, "#14161C", True, 20, 8
            elif style.startswith("heading 2"):
                size, color, bold, space_before, space_after = 13.5, "#14161C", True, 15, 5
            elif style.startswith("heading 3"):
                size, color, bold, space_before, space_after = 11.5, "#4B428A", True, 10, 3
            elif "list bullet" in style:
                size, color, bold, space_before, space_after = 10.5, "#333640", False, 0, 4
            else:
                # use the first run's own formatting
                r0 = p.runs[0]
                size = size_of(r0)
                color = rgbof(r0)
                bold = is_bold(r0)
                space_before = 0
                space_after = 7

            kind = "mono" if (p.runs and p.runs[0].font.name == "Consolas") else "body"
            align = p.alignment
            max_px = _content_w * PX_IN
            is_bullet = "list bullet" in style
            if is_bullet:
                max_px -= 20

            if kind == "mono":
                lines = [[((text, False, False, True, size, color), 0)]]
            else:
                run_segs = [(r.text, is_bold(r) if r.font.bold is not None else bold,
                             False, size_of(r, size), rgbof(r, color)) for r in p.runs]
                lines = layout_runs(pg.d, run_segs, max_px, size)

            lh = size * DPI / 72 * 1.34
            block_h = len(lines) * lh + space_before + space_after
            need(block_h)
            pg.y += space_before

            for li, line in enumerate(lines):
                x = _margin_l * PX_IN
                if is_bullet and li == 0:
                    pg.d.ellipse([x + 2, pg.y + lh * 0.36, x + 6, pg.y + lh * 0.36 + 4],
                                 fill="#4A551E")
                if is_bullet:
                    x += 20
                if line and align is not None and "CENTER" in str(align):
                    total = sum(a for _, a in line)
                    x = (_page_w * PX_IN - total) / 2
                for tok, adv in line:
                    w, space, b, mono_, sz, col = tok
                    f = fnt("mono" if mono_ else "body", sz, b)
                    if space:
                        x += pg.d.textlength(" ", font=f)
                    pg.d.text((x, pg.y), w, font=f, fill=col)
                    x += pg.d.textlength(w, font=f)
                pg.y += lh

            if style.startswith("heading 1"):
                y = pg.y + 3
                pg.d.line([(_margin_l * PX_IN, y), ((_page_w - _margin_r) * PX_IN, y)],
                          fill="#C9CFAF", width=2)
            pg.y += space_after

        elif tag == "tbl":
            t = Table(child, doc)
            widths_in = []
            for cell in t.rows[0].cells:
                widths_in.append((cell.width or Emu(int(_content_w * 914400 / len(t.rows[0].cells)))) / 914400)
            total = sum(widths_in)
            if total > _content_w + 0.01:
                overflow_notes.append(f"table too wide: {total:.2f}in vs {_content_w:.2f}in")

            # padding + font defaults
            pad = 0.07
            fs = 9.0 if len(t.rows) > 1 else 9.5

            row_heights = []
            row_lines = []
            for ri_, row in enumerate(t.rows):
                cells_paras = []
                hmax = 0
                for i, cell in enumerate(row.cells):
                    avail = (widths_in[i] - 2 * pad) * PX_IN
                    plines = []
                    cell_h = 0.0
                    for p_ in cell.paragraphs:
                        txt_p = p_.text.rstrip()
                        if not txt_p:
                            continue
                        r0 = p_.runs[0] if p_.runs else None
                        sz_p = size_of(r0, fs)
                        col_p = rgbof(r0, "#14161C" if ri_ == 0 else "#333640")
                        mono_p = bool(r0 is not None and r0.font.name == "Consolas")
                        bold_p = is_bold(r0) if r0 is not None else False
                        f_p = fnt("mono" if mono_p else "body", sz_p, bold_p)
                        # keep indentation of code lines, but always wrap prose
                        preserve_p = mono_p and len(t.columns) == 1 and txt_p[:1].isspace()
                        seg_lines = []
                        for seg in txt_p.split("\n"):
                            seg_lines.extend(wrap(pg.d, seg, f_p, avail, preserve=preserve_p))
                        lh_p = sz_p * DPI / 72 * 1.32
                        cell_h += len(seg_lines) * lh_p
                        plines.append((seg_lines, f_p, col_p, lh_p))
                    cell_h += 2 * pad * PX_IN
                    hmax = max(hmax, cell_h)
                    cells_paras.append(plines)
                row_lines.append(cells_paras)
                row_heights.append(hmax)

            total_h = sum(row_heights) + 6
            need(total_h)
            x0 = _margin_l * PX_IN
            y = pg.y
            for ri, row in enumerate(t.rows):
                h = row_heights[ri]
                x = x0
                for ci, cell in enumerate(row.cells):
                    wpx = widths_in[ci] * PX_IN
                    # shading
                    shd = cell._tc.find(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}shd")
                    fill = None
                    if shd is not None:
                        v = shd.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fill")
                        if v and v not in ("auto", "FFFFFF"):
                            fill = "#" + v
                    if fill:
                        pg.d.rectangle([x, y, x + wpx, y + h], fill=fill)
                    plines = row_lines[ri][ci]
                    ty = y + pad * PX_IN
                    for seg_lines, f_p, col_p, lh_p in plines:
                        for ln in seg_lines:
                            pg.d.text((x + pad * PX_IN, ty), ln, font=f_p, fill=col_p)
                            ty += lh_p
                    # bottom rule
                    pg.d.line([(x, y + h), (x + wpx, y + h)], fill="#D8DAE0", width=1)
                    x += wpx
                y += h
            pg.y = y + 14

    pg.save()
    print(f"rendered {len(pages)} pages -> {OUT}")
    for n in overflow_notes:
        print("  !", n)
    if not overflow_notes:
        print("no width problems")


if __name__ == "__main__":
    main()
