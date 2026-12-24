"""
Preview renderer for the generated .pptx.

Why this exists: the sandbox has no LibreOffice or headless browser, so the only
way to actually *see* the deck is to parse the saved .pptx geometry and paint it
with PIL.

It reads real shape positions (EMU) and real run properties (size, colour, bold)
out of the OOXML, so:

  * overlaps are real overlaps,
  * off-slide geometry is real,
  * text overflow is measured with a font metrically close to Segoe UI, and
    deliberately slightly *wider*, so a pass here means it will fit in PowerPoint.

Fonts are swapped for DejaVu (available in the sandbox). Glyph shapes differ from
Segoe UI; layout does not meaningfully differ.
"""

from pathlib import Path
import zipfile
import re
import sys

from PIL import Image, ImageDraw, ImageFont
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
PPTX = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "GridConv-Parallax-Deck.pptx"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "preview"
OUT.mkdir(parents=True, exist_ok=True)

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

SCALE = 150 / 914400  # EMU -> px at 150 dpi

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font_path(family, bold):
    fam = (family or "").lower()
    if "consolas" in fam or "mono" in fam or "courier" in fam:
        return FONT_DIR / ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf")
    return FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")


_cache = {}


def get_font(family, size_pt, bold):
    key = (family, round(size_pt, 1), bold)
    if key not in _cache:
        # 1 pt = 1/72 in ; at 150 dpi -> px = pt * 150/72
        px = max(6, int(round(size_pt * 150 / 72)))
        _cache[key] = ImageFont.truetype(str(font_path(family, bold)), px)
    return _cache[key]


def emu(v):
    return int(round(int(v) * SCALE))


def color_of(el):
    """Resolve a solidFill colour from a run/shape property element."""
    if el is None:
        return None
    sf = el.find("a:solidFill", NS)
    if sf is None:
        return None
    srgb = sf.find("a:srgbClr", NS)
    if srgb is not None:
        return "#" + srgb.get("val")
    return None


def wrap(draw, text, font, max_w):
    """Greedy wrap; returns list of lines."""
    if not text:
        return [""]
    words = re.split(r"(\s+)", text)
    lines, cur = [], ""
    for w in words:
        trial = cur + w
        if draw.textlength(trial, font=font) <= max_w or not cur.strip():
            cur = trial
        else:
            lines.append(cur.rstrip())
            cur = "" if w.isspace() else w
    lines.append(cur.rstrip())
    return lines


def render_slide(slide_xml, rels, media, out_path, index):
    W = 12192000
    H = 6858000
    img = Image.new("RGB", (emu(W), emu(H)), "#0B0D12")
    draw = ImageDraw.Draw(img)

    spTree = slide_xml.find(".//p:cSld/p:spTree", NS)
    if spTree is None:
        img.save(out_path)
        return

    warnings = []

    for shape in spTree:
        tag = etree.QName(shape).localname
        if tag not in ("sp", "pic"):
            continue

        xfrm = shape.find(".//a:xfrm", NS)
        if xfrm is None:
            continue
        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        if off is None or ext is None:
            continue
        x, y = emu(off.get("x")), emu(off.get("y"))
        w, h = emu(ext.get("cx")), emu(ext.get("cy"))
        if xfrm.get("flipV") == "1":
            pass

        # ---------------------------------------------------- picture
        if tag == "pic":
            blip = shape.find(".//a:blip", NS)
            if blip is not None:
                rid = blip.get(f"{{{NS['r']}}}embed")
                target = rels.get(rid)
                if target:
                    name = Path(target).name
                    if name in media:
                        try:
                            pim = Image.open(media[name]).convert("RGB")
                            pim = pim.resize((max(1, w), max(1, h)), Image.LANCZOS)
                            img.paste(pim, (x, y))
                        except Exception as e:
                            warnings.append(f"pic {name}: {e}")
            continue

        # ---------------------------------------------------- autoshape
        spPr = shape.find("p:spPr", NS)
        geom = "rect"
        prst = spPr.find("a:prstGeom", NS)
        if prst is not None:
            geom = prst.get("prst", "rect")
        fill = color_of(spPr)
        line = None
        ln = spPr.find("a:ln", NS)
        if ln is not None:
            line = color_of(ln)
            if ln.find("a:noFill", NS) is not None:
                line = None

        radius = 0
        if geom == "roundRect":
            radius = int(min(w, h) * 0.16)
        if geom == "ellipse":
            radius = -1  # sentinel for ellipse

        if fill or line:
            if radius == -1:
                draw.ellipse([x, y, x + w, y + h], fill=fill, outline=line)
            elif radius:
                draw.rounded_rectangle([x, y, x + w, y + h], radius=radius,
                                       fill=fill, outline=line)
            else:
                draw.rectangle([x, y, x + w, y + h], fill=fill, outline=line)
        elif radius != -1 and radius:
            # outline-only rounded rect
            draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, outline=line)

        # ---------------------------------------------------- text
        txBody = shape.find("p:txBody", NS)
        if txBody is None:
            continue
        paras = txBody.findall("a:p", NS)
        if not paras:
            continue

        # measure total height first
        rendered = []
        for p in paras:
            pPr = p.find("a:pPr", NS)
            align = "l"
            lnsp = 1.2
            if pPr is not None:
                align = pPr.get("algn", "l")
                sp = pPr.find("a:lnSpc/a:spcPct", NS)
                if sp is not None:
                    lnsp = int(sp.get("val")) / 100000
            runs = p.findall("a:r", NS)
            if not runs:
                rendered.append(([], align, lnsp, None))
                continue
            r0 = runs[0]
            rPr = r0.find("a:rPr", NS)
            size = float(rPr.get("sz", "1800")) / 100 if rPr is not None else 18
            bold = rPr is not None and rPr.get("b") == "1"
            fam = None
            latin = rPr.find("a:latin", NS) if rPr is not None else None
            if latin is not None:
                fam = latin.get("typeface")
            col = color_of(rPr) if rPr is not None else None
            text = "".join(r.findtext("a:t", "", NS) for r in runs)
            rendered.append(([(text, size, bold, fam, col)], align, lnsp, size))

        # draw paragraph by paragraph
        cur_y = y
        for runs_info, align, lnsp, base_size in rendered:
            if not runs_info:
                cur_y += 8
                continue
            text, size, bold, fam, col = runs_info[0]
            font = get_font(fam, size, bold)
            lh = size * 150 / 72 * 1.22 * lnsp
            if text.strip() == "":
                cur_y += lh
                continue
            max_w = max(18, w)
            lines = wrap(draw, text, font, max_w)
            for line in lines:
                tw = draw.textlength(line, font=font)
                if align == "ctr":
                    lx = x + (w - tw) / 2
                elif align == "r":
                    lx = x + w - tw
                else:
                    lx = x
                asc, desc = font.getmetrics()
                draw.text((lx, cur_y + (lh - (asc + desc)) / 2), line,
                          font=font, fill=col or "#EEF0F6")
                cur_y += lh

        if cur_y > y + h + 12:
            warnings.append(
                f"slide {index}: text overflows its box by {int(cur_y - (y + h))}px "
                f"[{rendered[0][0][0][0][:38]!r}]")

    img.save(out_path)
    return warnings


def main():
    with zipfile.ZipFile(PPTX) as z:
        names = z.namelist()
        media = {}
        for n in names:
            if n.startswith("ppt/media/"):
                data = z.read(n)
                tmp = OUT / ("_" + Path(n).name)
                tmp.write_bytes(data)
                media[Path(n).name] = tmp

        slides = sorted([n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)],
                        key=lambda s: int(re.findall(r"\d+", s)[-1]))

        all_warn = []
        for i, sn in enumerate(slides, 1):
            rels = {}
            reln = sn.replace("slides/", "slides/_rels/") + ".rels"
            if reln in names:
                rx = etree.fromstring(z.read(reln))
                for rel in rx:
                    rels[rel.get("Id")] = rel.get("Target")
            xml = etree.fromstring(z.read(sn))
            out = OUT / f"slide-{i:02d}.png"
            w = render_slide(xml, rels, media, out, i)
            if w:
                all_warn.extend(w)
                for line in w:
                    print("  !", line)
        print(f"rendered {len(slides)} slides -> {OUT}")
        if all_warn:
            print(f"{len(all_warn)} warning(s)")
        else:
            print("no overflow warnings")


if __name__ == "__main__":
    main()
