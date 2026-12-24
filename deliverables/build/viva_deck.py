"""
Builds the GridConv semester-project VIVA presentation.

Dark 16:9 deck. Same design language as the technical deck, plus:
  * group members with roll numbers on the cover,
  * the live website link in every footer + a scannable QR on the demo slide,
  * the AI search extension (hill climbing / genetic / exhaustive) with the
    real numbers produced by ai_optimizer.py,
  * choreographed entrance animations and slide transitions injected as
    OOXML timing (python-pptx has no animation API).

Fonts are Office-shipped (Segoe UI, Consolas) so the deck renders identically
on Windows and macOS.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn, nsdecls
from pptx.oxml import parse_xml

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT = ROOT / "GridConv-Viva-Presentation.pptx"

# ---------------------------------------------------------------- tokens
BG = RGBColor(0x0B, 0x0D, 0x12)
PANEL = RGBColor(0x14, 0x17, 0x22)
PANEL_2 = RGBColor(0x1B, 0x1F, 0x2C)
INK = RGBColor(0xEE, 0xF0, 0xF6)
SOFT = RGBColor(0xC8, 0xCC, 0xDA)
MUTED = RGBColor(0x8B, 0x91, 0xA6)
QUIET = RGBColor(0x5F, 0x65, 0x79)
LINE = RGBColor(0x26, 0x2B, 0x3B)
LIME = RGBColor(0xD6, 0xF3, 0x6A)
LIME_D = RGBColor(0x9E, 0xD1, 0x2F)
VIOLET = RGBColor(0xA9, 0x9C, 0xFF)
CYAN = RGBColor(0x6E, 0xE7, 0xE0)
AMBER = RGBColor(0xF0, 0xC4, 0x6A)
ROSE = RGBColor(0xFF, 0x8F, 0x7A)
GREEN = RGBColor(0x7E, 0xE0, 0xA3)

HEAD_FONT = "Segoe UI Semibold"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"

W, H = 13.333, 7.5
M = 0.72

SITE = "parallax-gridconv.vercel.app"
REPO = "github.com/raoqasim404/GridConv"
FOOT = f"{SITE}  ·  {REPO}"

TEAM = [
    ("Muhammad Ahmad Qasim", "250002"),
    ("Hammas Tabraiz", "2501064"),
    ("Rohim Khan", "2501062"),
    ("Sudais Ahmed Jameel", "2501008"),
]

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def tx(slide, x, y, w, h, text, size=14, color=INK, font=BODY_FONT,
       bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.15,
       italic=False, char_space=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        f = r.font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.name = font
        f.color.rgb = color
        if char_space:
            f._rPr.set("spc", str(int(char_space * 100)))
    return box


def rect(slide, x, y, w, h, fill=None, line=None, lw=1, radius=None):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(lw)
    # kill the default theme shadow
    spPr = shp._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        spPr.append(parse_xml(f"<a:effectLst {nsdecls('a')}/>"))
    shp.text_frame.word_wrap = True
    return shp


def rect_a(slide, x, y, w, h, color, alpha_pct):
    """Solid fill with transparency (alpha in percent, 100 = opaque)."""
    shp = rect(slide, x, y, w, h, fill=color)
    sf = shp._element.spPr.find(qn("a:solidFill"))
    srgb = sf.find(qn("a:srgbClr"))
    srgb.append(parse_xml(f'<a:alpha {nsdecls("a")} val="{int(alpha_pct * 1000)}"/>'))
    return shp


def bg(slide, color=BG):
    rect(slide, 0, 0, W, H, fill=color)


def new_slide(color=BG):
    s = prs.slides.add_slide(BLANK)
    bg(s, color)
    return s


def header(slide, kicker, title, sub=None, accent=LIME):
    rect(slide, 0, 0, W, 0.055, fill=accent)
    tx(slide, M, 0.52, 9.6, 0.24, kicker.upper(), size=9.5, color=QUIET,
       font=MONO_FONT, char_space=1.6)
    tx(slide, M, 0.84, 11.9, 0.7, title, size=30, color=INK, font=HEAD_FONT,
       bold=True, spacing=1.0)
    if sub:
        tx(slide, M, 1.62, 11.4, 0.5, sub, size=13, color=MUTED, spacing=1.3)
        return 2.16
    return 1.66


def footer(slide, page_no, note=FOOT):
    rect(slide, M, H - 0.62, W - 2 * M, 0.008, fill=LINE)
    tx(slide, M, H - 0.5, 9.5, 0.24, note, size=8.5, color=QUIET, font=MONO_FONT)
    tx(slide, W - M - 1.2, H - 0.5, 1.2, 0.24, f"{page_no:02d}", size=8.5,
       color=QUIET, font=MONO_FONT, align=PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def picture(slide, name, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(ASSETS / name), Inches(x), Inches(y), **kw)


def fit_picture(slide, name, x, y, max_w, max_h):
    from PIL import Image
    p = ASSETS / name
    iw, ih = Image.open(p).size
    ar = iw / ih
    w, h = max_w, max_w / ar
    if h > max_h:
        h, w = max_h, max_h * ar
    return slide.shapes.add_picture(str(p), Inches(x + (max_w - w) / 2),
                                    Inches(y + (max_h - h) / 2),
                                    width=Inches(w), height=Inches(h))


def code(slide, x, y, w, h, body, size=10.5, title=None):
    rect(slide, x, y, w, h, fill=RGBColor(0x07, 0x08, 0x0C), line=LINE,
         lw=0.75, radius=0.012)
    rect(slide, x, y, 0.035, h, fill=LIME_D)
    ty = y + 0.14
    if title:
        tx(slide, x + 0.24, ty, w - 0.4, 0.2, title.upper(), size=7.5,
           color=QUIET, font=MONO_FONT, char_space=1.2)
        ty += 0.24
    box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(ty),
                                   Inches(w - 0.42), Inches(h - (ty - y) - 0.1))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(body.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.3
        r = p.add_run()
        r.text = line if line else " "
        r.font.size = Pt(size)
        r.font.name = MONO_FONT
        st = line.strip()
        if st.startswith("#"):
            r.font.color.rgb = QUIET
        else:
            r.font.color.rgb = SOFT
    return box


def card(slide, x, y, w, h, label, value, sub=None, accent=VIOLET, vsize=22):
    rect(slide, x, y, w, h, fill=PANEL, line=LINE, lw=0.75, radius=0.026)
    rect(slide, x + 0.22, y + 0.24, 0.035, h - 0.48, fill=accent)
    tx(slide, x + 0.4, y + 0.26, w - 0.6, 0.22, label.upper(), size=8,
       color=QUIET, font=MONO_FONT, char_space=1.1)
    tx(slide, x + 0.4, y + 0.56, w - 0.6, 0.5, value, size=vsize, color=accent,
       font=HEAD_FONT, bold=True, spacing=1.0)
    if sub:
        tx(slide, x + 0.4, y + h - 0.52, w - 0.6, 0.34, sub, size=9,
           color=MUTED, spacing=1.25)


def statcard(slide, x, y, w, h, label, value, sub=None, accent=VIOLET,
             vsize=22):
    rect(slide, x, y, w, h, fill=PANEL, line=LINE, lw=0.75, radius=0.026)
    rect(slide, x + 0.2, y + 0.22, 0.035, h - 0.44, fill=accent)
    tx(slide, x + 0.42, y + 0.2, w - 0.62, 0.2, label.upper(), size=7.5,
       color=QUIET, font=MONO_FONT, char_space=1.2)
    tx(slide, x + 0.42, y + 0.42, w - 0.62, 0.44, value, size=vsize,
       color=accent, font=HEAD_FONT, bold=True, spacing=1.0)
    if sub:
        tx(slide, x + 0.42, y + h - 0.36, w - 0.62, 0.26, sub, size=8.5,
           color=MUTED, spacing=1.15)


def bullet(slide, x, y, w, items, size=13, gap=0.62, accent=LIME, lead=0.26):
    for i, (head, body) in enumerate(items):
        yy = y + i * gap
        rect(slide, x, yy + 0.09, 0.16, 0.16, fill=accent, radius=None)
        tx(slide, x + lead, yy, w - lead, 0.26, head, size=size, color=INK,
           font=HEAD_FONT, bold=True, spacing=1.1)
        if body:
            tx(slide, x + lead, yy + 0.27, w - lead, 0.5, body, size=11,
               color=MUTED, spacing=1.28)


PAGE = 0


def page():
    global PAGE
    PAGE += 1
    return PAGE


# ---------------------------------------------------------------- animation
NS_P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"

TRANSITIONS = {
    "fade": "<p:fade/>",
    "push_u": '<p:push dir="u"/>',
    "push_l": '<p:push dir="l"/>',
    "push_r": '<p:push dir="r"/>',
    "wipe_l": '<p:wipe dir="l"/>',
    "wipe_d": '<p:wipe dir="d"/>',
    "cover_d": '<p:cover dir="d"/>',
    "cover_l": '<p:cover dir="l"/>',
    "split": '<p:split orient="horz" dir="out"/>',
    "zoom_in": '<p:zoom dir="in"/>',
    "dissolve": "<p:dissolve/>",
    "blinds": '<p:blinds dir="horz"/>',
}

# presetID / presetSubtype pairs verified against PowerPoint's own output:
# direction bits up=1 right=2 down=4 left=8, paired with the same-named filter.
EFFECTS = {
    "fade":  dict(pid=10, sub=0, kind="filter", filt="fade", dur=500),
    "wipeL": dict(pid=22, sub=8, kind="filter", filt="wipe(left)", dur=550),
    "wipeR": dict(pid=22, sub=2, kind="filter", filt="wipe(right)", dur=550),
    "wipeT": dict(pid=22, sub=1, kind="filter", filt="wipe(up)", dur=550),
    "wipeB": dict(pid=22, sub=4, kind="filter", filt="wipe(down)", dur=550),
    "flyB":  dict(pid=2, sub=4, kind="fly", axis="y", frm="1+#ppt_h/2", dur=600),
    "flyT":  dict(pid=2, sub=1, kind="fly", axis="y", frm="0-#ppt_h/2", dur=600),
    "flyL":  dict(pid=2, sub=8, kind="fly", axis="x", frm="0-#ppt_w/2", dur=600),
    "flyR":  dict(pid=2, sub=2, kind="fly", axis="x", frm="1+#ppt_w/2", dur=600),
    "wheel": dict(pid=21, sub=0, kind="filter", filt="wheel(4)", dur=800),
}


class Anim:
    """Collects per-slide animation steps keyed by the shapes drawn since
    the previous step. Shapes never captured stay visible from slide start."""

    def __init__(self, slide, transition):
        self.s = slide
        self.transition = transition
        self.auto = []
        self.click = []
        self._n = len(slide.shapes)
        self._mode = "auto"

    def ignore(self):
        self._n = len(self.s.shapes)

    def step(self, effect, delay):
        shapes = list(self.s.shapes)[self._n:]
        self._n = len(self.s.shapes)
        if shapes and effect:
            bucket = self.auto if self._mode == "auto" else self.click
            bucket.append((effect, delay, [sh.shape_id for sh in shapes]))

    def on_click(self):
        self._mode = "click"

    def on_auto(self):
        self._mode = "auto"

    def plan(self):
        return {"transition": self.transition, "auto": self.auto,
                "click": self.click}


def _eff_xml(effect, spid, delay, nid):
    e = EFFECTS[effect]
    setx = (f'<p:set><p:cBhvr><p:cTn id="{nid + 1}" dur="1" fill="hold">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>style.visibility</p:attrName>'
            f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to>'
            f'</p:set>')
    if e["kind"] == "filter":
        beh = (f'<p:animEffect transition="in" filter="{e["filt"]}">'
               f'<p:cBhvr><p:cTn id="{nid + 2}" dur="{e["dur"]}"/>'
               f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
               f'</p:animEffect>')
    else:
        ax = e["axis"]
        beh = (f'<p:anim calcmode="lin" valueType="num">'
               f'<p:cBhvr additive="base"><p:cTn id="{nid + 2}" dur="{e["dur"]}"'
               f' fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
               f'<p:attrNameLst><p:attrName>ppt_{ax}</p:attrName></p:attrNameLst>'
               f'</p:cBhvr><p:tavLst>'
               f'<p:tav tm="0"><p:val><p:strVal val="{e["frm"]}"/></p:val></p:tav>'
               f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_{ax}"/></p:val>'
               f'</p:tav></p:tavLst></p:anim>')
    return (f'<p:par><p:cTn id="{nid}" presetID="{e["pid"]}" presetClass="entr"'
            f' presetSubtype="{e["sub"]}" fill="hold" grpId="0"'
            f' nodeType="withEffect"><p:stCondLst><p:cond delay="{delay}"/>'
            f'</p:stCondLst><p:childTnLst>{setx}{beh}</p:childTnLst></p:cTn>'
            f'</p:par>')


def _timing_xml(auto_steps, click_steps):
    counter = [2]

    def effects(steps):
        out = []
        for effect, delay, spids in steps:
            for spid in spids:
                nid = counter[0] + 1
                counter[0] += 3
                out.append(_eff_xml(effect, spid, delay, nid))
        return "".join(out)

    def group(steps, start):
        g1 = counter[0] + 1
        g2 = counter[0] + 2
        counter[0] += 2
        return (f'<p:par><p:cTn id="{g1}" fill="hold">{start}'
                f'<p:childTnLst><p:par><p:cTn id="{g2}" fill="hold">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst>{effects(steps)}</p:childTnLst></p:cTn>'
                f'</p:par></p:childTnLst></p:cTn></p:par>')

    groups = []
    if auto_steps:
        groups.append(group(
            auto_steps,
            '<p:stCondLst><p:cond evt="onBegin" delay="0">'
            '<p:tn val="2"/></p:cond></p:stCondLst>'))
    if click_steps:
        groups.append(group(
            click_steps,
            '<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'))

    return (f'<p:timing {nsdecls("p")}><p:tnLst><p:par>'
            f'<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
            f'<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
            f'<p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
            f'<p:childTnLst>{"".join(groups)}</p:childTnLst></p:cTn>'
            f'<p:prevCondLst><p:cond evt="onPrev" delay="0">'
            f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            f'<p:nextCondLst><p:cond evt="onNext" delay="0">'
            f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
            f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def inject_animations(plans):
    for slide, plan in zip(prs.slides, plans):
        sld = slide._element
        anchor = sld.find(qn("p:clrMapOvr"))
        if anchor is None:
            anchor = sld.find(qn("p:cSld"))
        tr = parse_xml(
            f'<p:transition {nsdecls("p")} xmlns:p14="{NS_P14}" spd="med"'
            f' p14:dur="700">{TRANSITIONS[plan["transition"]]}</p:transition>')
        tm = parse_xml(_timing_xml(plan["auto"], plan["click"]))
        anchor.addnext(tm)
        anchor.addnext(tr)


def make_qr():
    p = ASSETS / "qr-website.png"
    if not p.exists():
        import qrcode
        img = qrcode.make(f"https://{SITE}").convert("RGB")
        img.save(p)
    return p


def proxy(batch, workers):
    return 100.0 / batch + batch / 45.0 + abs(workers - 4) * 0.8 + workers * 0.12


PLANS = []

# ================================================================== 01 cover
s = new_slide()
picture(s, "00-cover.png", 0, 0, w=W)
rect_a(s, 0, 0, 7.95, H, BG, 86)
a = Anim(s, "fade")
a.ignore()

tx(s, M, 0.8, 7.0, 0.26,
   "ARTIFICIAL INTELLIGENCE  ·  SEMESTER PROJECT  ·  FALL 2026",
   size=9.5, color=LIME, font=MONO_FONT, char_space=1.7)
a.step("wipeL", 0)

tx(s, M, 1.24, 7.1, 2.7, "Distributed\ntraining,\nmade visible.",
   size=54, color=INK, font=HEAD_FONT, bold=True, spacing=0.98)
a.step("flyB", 350)

tx(s, M, 4.1, 6.9, 1.15,
   "A PyTorch DDP + AMP demonstration — and Parallax, the interactive 3D lab "
   "that makes its mechanics legible. Plus an AI search extension that picks "
   "the training configuration.", size=13, color=SOFT, spacing=1.4)
a.step("fade", 1050)

rect(s, M, 5.42, 1.35, 0.028, fill=LIME)
tx(s, M, 5.6, 6.9, 0.66,
   f"{SITE}\n{REPO}", size=11, color=LIME, font=MONO_FONT, spacing=1.55)
a.step("wipeL", 1450)

# team panel
px, py, pw, ph = 8.15, 1.24, 4.46, 5.0
rect(s, px, py, pw, ph, fill=PANEL, line=LINE, lw=0.75, radius=0.02)
rect(s, px, py, pw, 0.04, fill=LIME)
tx(s, px + 0.34, py + 0.3, pw - 0.6, 0.24, "GROUP MEMBERS", size=8.5,
   color=LIME, font=MONO_FONT, char_space=1.6)
a.step("wipeL", 700)

for i, (name, roll) in enumerate(TEAM):
    yy = py + 0.78 + i * 1.0
    tx(s, px + 0.34, yy, pw - 0.68, 0.3, name, size=13, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, px + 0.34, yy + 0.32, pw - 0.68, 0.26, f"Roll no.  {roll}",
       size=9.5, color=MUTED, font=MONO_FONT)
    if i < 3:
        rect(s, px + 0.34, yy + 0.7, pw - 0.68, 0.007, fill=LINE)
    a.step("flyR", 1500 + i * 160)

tx(s, px + 0.34, py + ph - 0.44, pw - 0.68, 0.26,
   "Instructor-led viva  ·  4 members", size=8.5, color=QUIET,
   font=MONO_FONT)
a.step("fade", 2200)

notes(s, "Opening frame. State the two anchors out loud: the measured runs "
         "(91.55% baseline vs 89.21% DDP+AMP) and the three search algorithms "
         "the extension adds. Introduce the group by name and roll number, then "
         "point at the live site — it is the demo we will open later.")
PLANS.append(a.plan())
page()

# ================================================================== 02 agenda
s = new_slide()
y = header(s, "Flow", "What we will cover",
           "From the problem, through the mechanics, to the search algorithms "
           "and the honest limits.")
a = Anim(s, "push_u")
a.step("wipeL", 0)

items = [
    ("01", "Problem & scope", LIME,
     "Two goals: make distributed training visible, and choose its "
     "configuration with search."),
    ("02", "The DDP + AMP core", VIOLET,
     "What crosses the wire, what mixed precision changes, and the only two "
     "measured runs."),
    ("03", "State space", CYAN,
     "Sixteen candidate (batch, workers) configurations and one transparent "
     "objective."),
    ("04", "Three algorithms", AMBER,
     "Hill climbing, genetic algorithm, exhaustive search — measured in "
     "evaluations."),
    ("05", "Demo, tests, results", ROSE,
     "Live site, terminal commands, unit tests that keep the search honest."),
    ("06", "Limits, scale-up, viva", GREEN,
     "What is synthetic, what would grow, and the questions we expect."),
]
cw, ch = 3.72, 1.92
for i, (num, title, accent, body) in enumerate(items):
    x = M + (i % 3) * (cw + 0.3)
    yy = y + 0.1 + (i // 3) * (ch + 0.28)
    rect(s, x, yy, cw, ch, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, yy, cw, 0.035, fill=accent)
    tx(s, x + 0.28, yy + 0.24, 1.0, 0.24, num, size=10, color=accent,
       font=MONO_FONT)
    tx(s, x + 0.28, yy + 0.52, cw - 0.5, 0.3, title, size=14.5, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.28, yy + 0.92, cw - 0.5, 0.85, body, size=10, color=MUTED,
       spacing=1.32)
    a.step("flyB", 600 + i * 150)

footer(s, page())
notes(s, "Roadmap in ten seconds. Tell the examiner the deck has two halves: "
         "the distributed-training core we already presented, and the AI search "
         "extension that answers the course rubric — state space, algorithms, "
         "evaluation, limits.")
PLANS.append(a.plan())

# ================================================================== 03 problem
s = new_slide()
y = header(s, "Problem & scope", "Two invisible problems, one project",
           "Training runs are opaque, and nobody can justify a configuration "
           "choice by intuition alone.")
a = Anim(s, "wipe_l")
a.step("wipeL", 0)

tx(s, M, y + 0.06, 6.3, 0.26, "WHAT IS HARD TODAY", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
a.step("fade", 550)

items = [
    ("You cannot see distributed training",
     "Data sharding, gradient all-reduce and mixed-precision scaling happen "
     "inside the framework — a student sees only the final accuracy line."),
    ("Configuration is guesswork",
     "Batch size and worker count change speed and stability, but testing "
     "every combination by hand is slow and unstructured."),
]
bullet(s, M, y + 0.42, 6.2, items, size=13, gap=1.24, accent=LIME)
a.step("wipeL", 800)
a.step("wipeL", 1000)

tx(s, M, y + 3.0, 6.3, 0.26, "PROJECT GOALS", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
goals = [
    ("GOAL 1", "Make the mechanics legible", "Parallax — the live 3D lab", LIME),
    ("GOAL 2", "Choose the configuration by search",
     "ai_optimizer.py — three algorithms", VIOLET),
]
for i, (tag, head, sub, accent) in enumerate(goals):
    x = M + i * 3.2
    rect(s, x, y + 3.34, 3.0, 1.5, fill=PANEL, line=LINE, lw=0.75, radius=0.02)
    rect(s, x, y + 3.34, 3.0, 0.035, fill=accent)
    tx(s, x + 0.24, y + 3.56, 2.5, 0.2, tag, size=8, color=accent,
       font=MONO_FONT)
    tx(s, x + 0.24, y + 3.8, 2.55, 0.6, head, size=12, color=INK,
       font=HEAD_FONT, bold=True, spacing=1.12)
    tx(s, x + 0.24, y + 4.44, 2.55, 0.3, sub, size=9, color=MUTED)
    a.step("flyB", 1350 + i * 180)

# right: contract panel
rx = M + 6.75
rect(s, rx, y + 0.06, 5.15, 4.78, fill=PANEL, line=LINE, lw=0.75, radius=0.016)
rect(s, rx, y + 0.06, 5.15, 0.035, fill=CYAN)
tx(s, rx + 0.32, y + 0.3, 4.5, 0.26, "THE CONTRACT", size=8.5, color=CYAN,
   font=MONO_FONT, char_space=1.4)
rows = [
    ("Users", "Learners and instructors inspecting the run"),
    ("Inputs", "MNIST 60k/10k · config (batch, workers)"),
    ("Outputs", "Checkpoint · accuracy · duration · best config + score"),
    ("Assumptions", "Single node, ≤ 2 GPUs, 3 epochs, SGD lr 1e-4"),
    ("Proxy note", "Objective is synthetic — real timings not claimed"),
    ("Out of scope", "Benchmarks, production training, clinical claims"),
]
for i, (k, v) in enumerate(rows):
    yy = y + 0.72 + i * 0.68
    tx(s, rx + 0.32, yy, 1.5, 0.24, k, size=9.5, color=INK, font=HEAD_FONT,
       bold=True)
    tx(s, rx + 1.9, yy, 3.1, 0.5, v, size=9.5, color=MUTED, spacing=1.25)
    if i < len(rows) - 1:
        rect(s, rx + 0.32, yy + 0.5, 4.5, 0.006, fill=LINE)
    a.step("wipeR", 700 + i * 140)

footer(s, page())
notes(s, "Frame the problem the way the rubric wants: users, inputs, outputs, "
         "assumptions, limitations. Stress that Goal 1 is a visualisation of "
         "real code and Goal 2 is a course-aligned optimisation — both are "
         "answered later in the deck with evidence.")
PLANS.append(a.plan())

# ================================================================== 04 built
s = new_slide()
y = header(s, "Scope", "One repository, three deliverables",
           "Everything shown today runs from the workspace you can clone.")
a = Anim(s, "cover_d")
a.step("wipeL", 0)

cols = [
    ("01", "Training suite", VIOLET,
     "Three entry points that make the progression legible: a single-GPU "
     "baseline, an mp.spawn DDP + AMP variant, and a torchrun launch "
     "variant — with a README that walks every change.",
     ["origin_main.py", "ddp_main.py", "ddp_main_torchrun.py", "README.md"]),
    ("02", "AI search extension", LIME,
     "Course-aligned configuration search over (batch, workers): hill "
     "climbing, a genetic algorithm and exhaustive search, plus unit tests "
     "that pin the behaviour down.",
     ["ai_optimizer.py", "test_ai_optimizer.py", "4 tests green", "CLI"]),
    ("03", "Parallax lab", CYAN,
     "A React + three.js interface that renders the two replicas, the "
     "all-reduce ring and the run configuration as something you can orbit "
     "— deployed live.",
     ["React 18 + Vite", "three.js / R3F", "4 views", "Vercel"]),
]
for i, (num, title, accent, body, chips) in enumerate(cols):
    x = M + i * 4.02
    rect(s, x, y + 0.08, 3.72, 4.05, fill=PANEL, line=LINE, lw=0.75,
         radius=0.018)
    rect(s, x, y + 0.08, 3.72, 0.04, fill=accent)
    tx(s, x + 0.3, y + 0.32, 1.0, 0.26, num, size=10, color=accent,
       font=MONO_FONT)
    tx(s, x + 0.3, y + 0.6, 3.1, 0.32, title, size=16, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.3, y + 1.04, 3.14, 1.7, body, size=10.5, color=MUTED,
       spacing=1.38)
    for j, c in enumerate(chips):
        cy = y + 2.86 + (j // 2) * 0.44
        cx = x + 0.3 + (j % 2) * 1.68
        rect(s, cx, cy, 1.56, 0.32, fill=PANEL_2, radius=0.16)
        tx(s, cx + 0.12, cy + 0.055, 1.36, 0.24, c, size=7.6, color=SOFT,
           font=MONO_FONT)
    a.step("flyB", 600 + i * 200)

tx(s, M, y + 4.4, 11.9, 0.36,
   "Measured once, shown everywhere:  91.55% / 22.72 s baseline   ·   "
   "89.21% / 30.82 s DDP + AMP   ·   search optimum (64, 4) at score 3.46",
   size=10, color=QUIET, font=MONO_FONT, spacing=1.35)
a.step("fade", 1400)

footer(s, page())
notes(s, "One-sentence version per deliverable. If the examiner asks which "
         "one took longest, answer honestly: the front end — and point out "
         "that the search extension is deliberately small and testable, not "
         "a framework.")
PLANS.append(a.plan())

# ================================================================== 05 align
s = new_slide()
y = header(s, "Course alignment", "Why these algorithms, and not others",
           "The rubric says techniques must fit the problem naturally — so "
           "we did not force graph search into an optimisation task.")
a = Anim(s, "split")
a.step("wipeL", 0)

left = [
    ("Python collections", "CONFIGS is a tuple of tuples; the state is a "
     "plain (batch, workers) pair."),
    ("Hill Climbing & GA", "Local search and population search are named "
     "course topics — they map directly onto configuration search."),
    ("Testing & evaluation", "Four unit tests: state space, valid results, "
     "exhaustive optimality, GA reproducibility."),
    ("Algorithm justification", "All three run on the same objective, so the "
     "comparison is honest: evaluations, complexity, guarantees."),
]
tx(s, M, y + 0.06, 6.2, 0.26, "HOW IT MAPS TO THE COURSE", size=8.5,
   color=QUIET, font=MONO_FONT, char_space=1.4)
a.step("fade", 550)
for i, (h_, b_) in enumerate(left):
    yy = y + 0.44 + i * 1.12
    rect(s, M, yy + 0.05, 0.16, 0.16, fill=LIME)
    tx(s, M + 0.3, yy, 5.9, 0.26, h_, size=12.5, color=INK, font=HEAD_FONT,
       bold=True)
    tx(s, M + 0.3, yy + 0.3, 5.85, 0.6, b_, size=10, color=MUTED,
       spacing=1.3)
    a.step("wipeL", 800 + i * 170)

rx = M + 6.75
rect(s, rx, y + 0.06, 5.15, 3.0, fill=PANEL, line=LINE, lw=0.75, radius=0.016)
rect(s, rx, y + 0.06, 5.15, 0.035, fill=ROSE)
tx(s, rx + 0.32, y + 0.3, 4.5, 0.26, "WHY NOT GRAPH SEARCH", size=8.5,
   color=ROSE, font=MONO_FONT, char_space=1.4)
nots = [
    ("BFS / DFS / A*", "They answer path questions on a graph. Our problem "
     "has no graph — it has an objective over 16 points."),
    ("CSP / Prolog", "Right when constraints decide feasibility; here we "
     "optimise a score, so search is the natural fit."),
]
for i, (h_, b_) in enumerate(nots):
    yy = y + 0.72 + i * 1.2
    tx(s, rx + 0.32, yy, 4.5, 0.26, h_, size=12, color=INK, font=HEAD_FONT,
       bold=True)
    tx(s, rx + 0.32, yy + 0.3, 4.5, 0.7, b_, size=10, color=MUTED,
       spacing=1.3)
    a.step("wipeR", 700 + i * 200)

rect(s, rx, y + 3.3, 5.15, 1.54, fill=RGBColor(0x16, 0x18, 0x12),
     line=LIME_D, lw=0.75, radius=0.02)
tx(s, rx + 0.32, y + 3.5, 4.5, 0.24, "THE RUBRIC'S OWN TEST", size=7.5,
   color=LIME_D, font=MONO_FONT, char_space=1.4)
a.on_click()
tx(s, rx + 0.32, y + 3.78, 4.55, 0.9,
   "“Judge it by whether students formulate the problem correctly, select "
   "a suitable AI technique, implement it accurately, test it honestly, and "
   "explain its limitations.”", size=10.5, color=SOFT, italic=True,
   spacing=1.35)
a.step("wipeB", 0)
a.on_auto()

footer(s, page())
notes(s, "This is the defensive slide for the viva: expect “why didn't you "
         "use BFS or A*?”. Answer: those solve pathfinding on graphs; ours "
         "is configuration optimisation. The rubric itself says techniques "
         "must fit the problem — forcing graph search would be the wrong "
         "answer.")
PLANS.append(a.plan())

# ================================================================== 06 ddp
s = new_slide()
y = header(s, "Mechanics  ·  DDP", "How DistributedDataParallel works",
           "Each rank owns a full replica and a disjoint shard; only gradients "
           "and BatchNorm statistics synchronise.")
a = Anim(s, "push_l")
a.step("wipeL", 0)

fit_picture(s, "03-topology-bare.png", M - 0.1, y - 0.05, 8.15, 4.3)
a.step("fade", 600)

items = [
    ("Init once", "init_process_group(backend=\"nccl\", init_method=\"env://\") "
     "— MASTER_ADDR / MASTER_PORT set before any model exists.", VIOLET),
    ("Shard the data", "DistributedSampler with shuffle=False; set_epoch(epoch) "
     "each epoch so the order actually changes.", CYAN),
    ("Wrap the model", "convert_sync_batchnorm first, then "
     "DistributedDataParallel(model, device_ids=[local_rank]).", LIME),
    ("Sync every step", "Autograd hooks all-reduce gradient buckets during "
     "backward — O(2(P−1)/P · S) bytes per rank per step.", AMBER),
]
for i, (h_, b_, c) in enumerate(items):
    yy = y + 0.12 + i * 1.12
    rect(s, M + 8.35, yy, 0.035, 0.92, fill=c)
    tx(s, M + 8.62, yy, 3.9, 0.26, h_, size=12, color=INK, font=HEAD_FONT,
       bold=True)
    tx(s, M + 8.62, yy + 0.28, 3.95, 0.7, b_, size=9.3, color=MUTED,
       spacing=1.28)
    a.step("wipeR", 1000 + i * 190)

footer(s, page())
notes(s, "Walk the four steps in order — they are the four structural "
         "changes from the baseline. The complexity line is deliberate: ring "
         "all-reduce costs about two gradient payloads per step regardless of "
         "how many ranks you add; that is why small models gain nothing.")
PLANS.append(a.plan())

# ================================================================== 07 amp
s = new_slide()
y = header(s, "Precision  ·  AMP", "Automatic mixed precision, two halves",
           "autocast() casts per operator; GradScaler keeps FP16 gradients "
           "from underflowing.")
a = Anim(s, "dissolve")
a.step("wipeL", 0)

fit_picture(s, "05-precision-bare.png", M - 0.1, y - 0.02, 7.55, 3.9)
a.step("fade", 600)

code(s, M + 7.72, y + 0.05, 4.72, 2.42,
     """# forward, inside the model
with torch.cuda.amp.autocast():
    out = self.layer1(x)
    out = self.layer2(out)
    out = self.fc(out.reshape(...))

# backward, in the train loop
scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()""",
     size=9, title="the two halves of amp")
a.step("wipeL", 950)

tx(s, M + 7.72, y + 2.62, 4.72, 1.3,
   "fp16 compute, fp32 master weights. The scaler state is checkpointed with "
   "the model — torch.save carries both \"model\" and \"scaler\" keys, so a "
   "resumed run keeps its dynamic scaling.", size=10, color=MUTED,
   spacing=1.35)
a.step("fade", 1300)

footer(s, page())
notes(s, "Key nuance to say out loud: autocast lives inside ConvNet.forward, "
         "which is why the DDP entrypoint never touches the forward pass. "
         "Forgetting scaler.update() means the scale never adapts — a silent "
         "bug, which is why the checkpoint carries the scaler.")
PLANS.append(a.plan())

# ================================================================== 08 results
s = new_slide()
y = header(s, "Results  ·  the only measured numbers",
           "89.21% in 30.82 s vs 91.55% in 22.72 s",
           "Both transcribed from README.md — same model, same 3 epochs, "
           "same SGD lr 1e-4.")
a = Anim(s, "wipe_d")
a.step("wipeL", 0)

fit_picture(s, "01-results-bare.png", M - 0.1, y - 0.02, 11.8, 2.85)
a.step("fade", 600)

for i, (lbl, val, sub, c) in enumerate((
        ("Accuracy delta", "-2.34 pp", "baseline 91.55 → DDP 89.21", ROSE),
        ("Duration delta", "+8.10 s", "22.72 s → 30.82 s", ROSE),
        ("Effective batch", "64", "32 per process × 2 processes", AMBER),
        ("Processes", "02", "single node, local ranks 0-1", LIME))):
    statcard(s, M + i * 2.96, y + 2.96, 2.8, 1.14, lbl, val, sub, c, vsize=16)
    a.step("flyB", 1100 + i * 160)

tx(s, M, y + 4.28, 11.9, 0.44,
   "Why slower: the batch doubled without retuning lr, and a 1.58 "
   "M-parameter model cannot hide a 164 ms all-reduce behind 236 ms of "
   "compute — illustrative timing sketch.", size=10, color=QUIET,
   spacing=1.3)
a.step("wipeL", 1900)

footer(s, page())
notes(s, "Say it plainly: on this workload DDP is slower and slightly less "
         "accurate — that is the honest result and the most credible thing "
         "in the repository. The last line pre-answers the obvious follow-up "
         "question; the full answer is in the viva slide.")
PLANS.append(a.plan())

# ================================================================== 09 space
s = new_slide()
y = header(s, "State space  ·  ai_optimizer.py",
           "Sixteen candidate configurations",
           "State = (batch_size, workers). Batch ∈ {16,32,64,128}, "
           "workers ∈ {0,2,4,8} — 4 × 4 = 16 points to search.")
a = Anim(s, "fade")
a.step("wipeL", 0)

BATCHES = (16, 32, 64, 128)
WORKERS = (0, 2, 4, 8)
gx, gy = M + 0.98, y + 0.62
cw, chh, gap = 1.3, 0.74, 0.1

tx(s, M, y + 0.08, 5.0, 0.24, "PROXY SCORE GRID  ·  LOWER IS BETTER",
   size=8.5, color=QUIET, font=MONO_FONT, char_space=1.3)
a.step("fade", 550)

for c, wkr in enumerate(WORKERS):
    tx(s, gx + c * (cw + gap), y + 0.3, cw, 0.24, f"w={wkr}", size=9,
       color=MUTED, font=MONO_FONT, align=PP_ALIGN.CENTER)
for r, bat in enumerate(BATCHES):
    yy = gy + r * (chh + gap)
    tx(s, M - 0.06, yy + 0.24, 0.92, 0.26, f"b={bat}", size=9, color=MUTED,
       font=MONO_FONT, align=PP_ALIGN.RIGHT)
    for c, wkr in enumerate(WORKERS):
        xx = gx + c * (cw + gap)
        best = (bat == 64 and wkr == 4)
        rect(s, xx, yy, cw, chh,
             fill=RGBColor(0x1A, 0x22, 0x10) if best else PANEL_2,
             line=LIME if best else LINE, lw=1 if best else 0.6,
             radius=0.1)
        tx(s, xx, yy + 0.22, cw, 0.3, f"{proxy(bat, wkr):.2f}", size=11.5,
           color=LIME if best else SOFT, font=MONO_FONT, bold=best,
           align=PP_ALIGN.CENTER)
    a.step("wipeB", 800 + (3 - r) * 200)

tx(s, M, gy + 4 * (chh + gap) + 0.08, 6.4, 0.3,
   "★ global optimum (64, 4) = 3.46    ·    16 states, one transparent "
   "objective", size=9.5, color=LIME, font=MONO_FONT)
a.step("fade", 1750)

rx = M + 7.0
code(s, rx, y + 0.08, 5.15, 2.9,
     """def proxy_score(config):
    batch, workers = config
    return (100.0 / batch          # too small = slow steps
          + batch / 45.0           # too big = waste
          + abs(workers - 4) * 0.8  # deviation penalty
          + workers * 0.12)         # worker overhead

# lower is better · synthetic proxy,
# NOT measured GPU time""",
     size=9.5, title="the objective")
a.step("wipeL", 700)

rect(s, rx, y + 3.16, 5.15, 1.62, fill=PANEL, line=LINE, lw=0.75,
     radius=0.02)
tx(s, rx + 0.3, y + 3.36, 4.6, 0.24, "WHY A PROXY", size=8, color=VIOLET,
   font=MONO_FONT, char_space=1.3)
tx(s, rx + 0.3, y + 3.64, 4.6, 1.0,
   "A smooth, deterministic objective lets us compare the three algorithms "
   "on equal footing. The code prints the caveat on every run: measure real "
   "epoch times before claiming speedups.", size=10, color=MUTED,
   spacing=1.32)
a.step("flyR", 1450)

footer(s, page())
notes(s, "Point at the grid:16 states, colour marks the optimum at (64,4). "
         "Read the formula aloud once — it is deliberately simple so every "
         "examiner can verify the optimum by inspection. Then repeat the "
         "disclaimer: synthetic proxy, not GPU time.")
PLANS.append(a.plan())

# ================================================================== 10 hill
s = new_slide()
y = header(s, "Algorithm 1  ·  local search", "Hill Climbing",
           "Steepest descent on the config grid — move to the best neighbour "
           "while it improves, stop at the first local optimum.")
a = Anim(s, "push_u")
a.step("wipeL", 0)

code(s, M, y + 0.06, 5.6, 3.1,
     """current = (32, 2)                  # start state
for _ in range(50):
    nxt = min(neighbors(current),   # grid neighbours
              key=proxy_score)      # (b±, w) or (b, w±)
    if proxy_score(nxt) >= proxy_score(current):
        break                       # local optimum
    current = nxt                   # move to it""",
     size=9.5, title="pseudocode")
a.step("wipeL", 650)

tx(s, M, y + 3.32, 5.6, 0.7,
   "Neighbours = one grid step in either axis (same batch, other workers; or "
   "same workers, other batch). Max 50 steps, 6 evaluations per step.",
   size=10, color=MUTED, spacing=1.32)
a.step("fade", 1000)

rx = M + 6.15
tx(s, rx, y + 0.08, 5.7, 0.24, "THE DESCENT", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
a.step("fade", 650)
path = [
    ("(32, 2)", "5.68", "start", MUTED),
    ("(32, 4)", "4.32", "best neighbour → move", VIOLET),
    ("(64, 4)", "3.46", "no improving neighbour → stop", LIME),
]
for i, (cfg, sc, note, c) in enumerate(path):
    yy = y + 0.44 + i * 0.94
    rect(s, rx, yy, 5.7, 0.78, fill=PANEL, line=LINE, lw=0.75, radius=0.03)
    rect(s, rx, yy, 0.035, 0.78, fill=c)
    tx(s, rx + 0.3, yy + 0.14, 1.5, 0.3, cfg, size=14, color=INK,
       font=MONO_FONT, bold=True)
    tx(s, rx + 1.95, yy + 0.14, 1.1, 0.3, sc, size=14, color=c,
       font=HEAD_FONT, bold=True)
    tx(s, rx + 3.1, yy + 0.19, 2.4, 0.4, note, size=9, color=MUTED,
       align=PP_ALIGN.RIGHT)
    if i < 2:
        tx(s, rx + 2.7, yy + 0.76, 0.4, 0.24, "↓", size=11, color=QUIET,
           align=PP_ALIGN.CENTER)
    a.step("flyL", 1050 + i * 320)

for i, (lbl, val, sub, c) in enumerate((
        ("Evaluations", "19", "6 neighbours × 3 moves + start", VIOLET),
        ("Best config", "(64, 4)", "batch 64 · workers 4", LIME),
        ("Final score", "3.46", "same as brute force", GREEN))):
    statcard(s, rx + i * 1.96, y + 3.4, 1.84, 1.2, lbl, val, sub, c, vsize=15)
    a.step("flyB", 2150 + i * 150)

footer(s, page())
notes(s, "Three moves, 19 evaluations — and it landed on the global optimum. "
         "But be precise: that is luck of a smooth landscape, not a "
         "guarantee. Hill climbing can stop on a local optimum; a plateau or "
         "a ridge would trap it. The complexity is O(S·q): steps × neighbours.")
PLANS.append(a.plan())

# ================================================================== 11 ga
s = new_slide()
y = header(s, "Algorithm 2  ·  population search", "Genetic Algorithm",
           "Selection, crossover and mutation over a population of "
           "configurations — seeded so the viva demo is reproducible.")
a = Anim(s, "cover_l")
a.step("wipeL", 0)

code(s, M, y + 0.06, 5.6, 3.1,
     """rng = random.Random(7)             # fixed seed
population = rng.sample(CONFIGS, 8)

for gen in range(12):
    population.sort(key=proxy_score)
    elite = population[:4]          # survival of fittest
    children = elite[:]             # elites pass on
    # uniform crossover + 20% mutation
    ...
population = children[:8]
best = min(population, key=proxy_score)""",
     size=9.5, title="genetic_search()")
a.step("wipeL", 650)

tx(s, M, y + 3.32, 5.6, 0.7,
   "Uniform crossover picks each gene (batch / workers) from either parent; "
   "mutation re-draws a whole config 20% of the time to keep diversity.",
   size=10, color=MUTED, spacing=1.32)
a.step("fade", 1000)

rx = M + 6.15
tx(s, rx, y + 0.08, 5.7, 0.24, "GENERATION LOOP", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
a.step("fade", 650)
steps_ = [
    ("01", "Population", "8 random configurations", CYAN),
    ("02", "Sort + select", "keep the elite half (4)", VIOLET),
    ("03", "Crossover + mutate", "new children, 20% mutation", AMBER),
    ("04", "Repeat ×12", "then return the best of the last population", LIME),
]
for i, (num, h_, b_, c) in enumerate(steps_):
    yy = y + 0.44 + i * 0.78
    rect(s, rx, yy, 5.7, 0.66, fill=PANEL, line=LINE, lw=0.75, radius=0.03)
    rect(s, rx, yy, 0.035, 0.66, fill=c)
    tx(s, rx + 0.3, yy + 0.19, 0.5, 0.26, num, size=9.5, color=c,
       font=MONO_FONT)
    tx(s, rx + 0.95, yy + 0.16, 2.1, 0.3, h_, size=12, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, rx + 3.0, yy + 0.19, 2.5, 0.34, b_, size=9.3, color=MUTED,
       align=PP_ALIGN.RIGHT)
    a.step("flyR", 1050 + i * 240)

for i, (lbl, val, sub, c) in enumerate((
        ("Evaluations", "104", "8 initial + 12 × 8 per generation", VIOLET),
        ("Best config", "(64, 4)", "same optimum, found again", LIME),
        ("Seed", "7", "unit test asserts identical reruns", CYAN))):
    statcard(s, rx + i * 1.96, y + 3.66, 1.84, 1.2, lbl, val, sub, c,
             vsize=15)
    a.step("flyB", 2150 + i * 150)

footer(s, page())
notes(s, "The GA is the most expensive of the three here —104 evaluations — "
         "because it maintains diversity on purpose. Why keep it? Because on "
         "a rugged, multimodal landscape it escapes traps that hill climbing "
         "cannot. The seed matters: the unit test proves two runs return the "
         "identical result, so the demo cannot fail live.")
PLANS.append(a.plan())

# ================================================================== 12 exh
s = new_slide()
y = header(s, "Algorithm 3  ·  brute force", "Exhaustive Search",
           "Evaluate every one of the 16 states once — the exact baseline "
           "the other two are judged against.")
a = Anim(s, "zoom_in")
a.step("wipeL", 0)

code(s, M, y + 0.06, 5.6, 3.1,
     """CONFIGS = tuple((b, w)
    for b in (16, 32, 64, 128)
    for w in (0, 2, 4, 8))        # 4 × 4 = 16 states

best = min(CONFIGS, key=proxy_score)

# every state is scored exactly once
# O(N) time · O(1) extra memory""",
     size=9.5, title="exhaustive_search()")
a.step("wipeL", 650)

tx(s, M, y + 3.32, 5.6, 0.7,
   "Guaranteed global optimum for this proxy — no assumptions about the "
   "landscape, no randomness, nothing to tune.", size=10, color=MUTED,
   spacing=1.32)
a.step("fade", 1000)

rx = M + 6.15
rect(s, rx, y + 0.06, 5.7, 2.4, fill=RGBColor(0x16, 0x18, 0x12),
     line=LIME_D, lw=0.75, radius=0.02)
tx(s, rx + 0.34, y + 0.28, 5.0, 0.24, "THE PUNCHLINE", size=7.5,
   color=LIME_D, font=MONO_FONT, char_space=1.4)
a.step("wipeR", 700)
tx(s, rx + 0.34, y + 0.6, 5.0, 1.7,
   "On a 16-state space, brute force is the CHEAPEST search: 16 evaluations "
   "— fewer than hill climbing (19) and far fewer than the GA (104). "
   "Search only pays when the space stops fitting in memory.",
   size=13, color=SOFT, spacing=1.42)
a.on_click()
a.step("wipeB", 0)
a.on_auto()

for i, (lbl, val, sub, c) in enumerate((
        ("Evaluations", "16", "one per state — O(N)", LIME),
        ("States covered", "16 / 16", "nothing skipped", CYAN),
        ("Final score", "3.46", "the guaranteed optimum", GREEN))):
    statcard(s, rx + i * 1.96, y + 2.72, 1.84, 1.2, lbl, val, sub, c,
             vsize=15)
    a.step("flyB", 1250 + i * 160)

rect(s, rx, y + 4.1, 5.7, 0.72, fill=PANEL, line=LINE, lw=0.75, radius=0.02)
tx(s, rx + 0.3, y + 4.24, 5.1, 0.46,
   "When N explodes — say lr × epochs × precision join the space — "
   "O(N) becomes impossible and the other two take over.", size=9.5,
   color=MUTED, spacing=1.3)
a.step("fade", 1850)

footer(s, page())
notes(s, "The examiner will like this slide: it shows we understand when "
         "brute force beats clever search. Complexity is O(N) with O(1) extra "
         "memory. Click once for the punchline, then make the scaling point "
         "yourself:16 states today, thousands tomorrow.")
PLANS.append(a.plan())

# ================================================================== 13 compare
s = new_slide()
y = header(s, "Comparison", "Same optimum, three very different costs",
           "All three algorithms reach (64, 4) at score 3.46 — the "
           "differences are evaluations, complexity and guarantees.")
a = Anim(s, "blinds")
a.step("wipeL", 0)

cols_x = [M, M + 3.6, M + 5.3, M + 7.6, M + 10.0]
cols_w = [3.5, 1.6, 2.2, 2.3, 1.9]
heads = ["ALGORITHM", "EVALS", "COMPLEXITY", "GUARANTEE", "BEST"]
rect(s, M, y + 0.06, 11.9, 0.42, fill=PANEL_2, line=LINE, lw=0.6,
     radius=0.02)
for i, hd in enumerate(heads):
    tx(s, cols_x[i] + 0.2, y + 0.16, cols_w[i], 0.26, hd, size=8.5,
       color=QUIET, font=MONO_FONT, char_space=1.2)
a.step("wipeL", 550)

rows = [
    ("Exhaustive search", "16", "O(N)", "global optimum", "3.46", LIME),
    ("Hill climbing", "19", "O(S · q)", "local optimum", "3.46", VIOLET),
    ("Genetic algorithm", "104", "O(G · P)", "probabilistic", "3.46", CYAN),
]
for r, (name, ev, cx, guar, best, c) in enumerate(rows):
    yy = y + 0.56 + r * 0.6
    rect(s, M, yy, 11.9, 0.54, fill=PANEL, line=LINE, lw=0.6, radius=0.02)
    rect(s, M, yy, 0.035, 0.54, fill=c)
    vals = [name, ev, cx, guar, best]
    for i, v in enumerate(vals):
        tx(s, cols_x[i] + 0.2, yy + 0.14, cols_w[i], 0.3, v, size=11 if i else 11.5,
           color=INK if i in (0, 1) else MUTED,
           font=HEAD_FONT if i == 0 else (MONO_FONT if i in (1, 2, 4) else BODY_FONT),
           bold=(i == 1))
    a.step("wipeL", 850 + r * 220)

tx(s, M, y + 2.5, 11.9, 0.26, "WHEN EACH ONE WINS", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
a.step("fade", 1600)

cards_ = [
    ("Small N  ·  exhaustive", LIME,
     "N ≤ a few thousand: score every state once. Exact, simple, no "
     "hyper-parameters — our 16-state grid lives here."),
    ("Large, smooth  ·  hill climbing", VIOLET,
     "Cheap memory, fast descent — but plateaus and ridges stop it. "
     "Complexity O(steps × neighbours)."),
    ("Large, rugged  ·  genetic", CYAN,
     "Population diversity survives traps the others fall into — paid for "
     "with O(generations × population) evaluations."),
]
for i, (h_, c, b) in enumerate(cards_):
    x = M + i * 4.02
    rect(s, x, y + 2.78, 3.72, 1.42, fill=PANEL, line=LINE, lw=0.75,
         radius=0.018)
    rect(s, x, y + 2.78, 3.72, 0.035, fill=c)
    tx(s, x + 0.28, y + 2.98, 3.2, 0.3, h_, size=11.5, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.28, y + 3.3, 3.2, 0.82, b, size=9.7, color=MUTED,
       spacing=1.3)
    a.step("flyB", 1900 + i * 170)

a.on_click()
tx(s, M, y + 4.34, 11.9, 0.34,
   "Pick the algorithm by the size of the space: 16 states → brute force "
   "wins; 10⁶ states → only search survives.",
   size=11.5, color=LIME, font=HEAD_FONT, bold=True, spacing=1.3)
a.step("wipeB", 0)
a.on_auto()

footer(s, page())
notes(s, "The comparison table is the analytical heart of the extension. "
         "Evaluations: 16 vs 19 vs 104 — measured, not guessed. Complexity: "
         "O(N), O(steps × neighbours), O(generations × population). "
         "Guarantees: exact, local, probabilistic. The click line is the "
         "takeaway the examiner should remember.")
PLANS.append(a.plan())

# ================================================================== 14 demo
s = new_slide()
y = header(s, "Demo", "See it running", "The live lab in the browser, the "
           "search in the terminal — both from the same repository.")
a = Anim(s, "push_r")
a.step("wipeL", 0)

fit_picture(s, "06-interface-bare.png", M - 0.3, y + 0.04, 7.5, 3.85)
a.step("fade", 600)
tx(s, M, y + 4.06, 7.4, 0.3,
   f"{SITE}  —  Overview · Experiments · Cluster · Guide",
   size=9.5, color=LIME, font=MONO_FONT)
a.step("wipeL", 1000)

rx = M + 7.6
make_qr()
rect(s, rx, y + 0.04, 4.3, 2.0, fill=PANEL, line=LINE, lw=0.75, radius=0.02)
picture(s, "qr-website.png", rx + 0.22, y + 0.26, h=1.56)
tx(s, rx + 2.0, y + 0.4, 2.2, 0.3, "SCAN TO OPEN", size=9, color=LIME,
   font=MONO_FONT, char_space=1.4)
tx(s, rx + 2.0, y + 0.74, 2.2, 1.0, SITE, size=10.5, color=INK,
   font=MONO_FONT, spacing=1.35)
a.step("wheel", 1200)

code(s, rx, y + 2.24, 4.3, 1.75,
     """$ python ai_optimizer.py --algorithm hill
$ python ai_optimizer.py --algorithm ga
$ python ai_optimizer.py --algorithm exhaustive
$ python -m unittest test_ai_optimizer -v""",
     size=8.6, title="terminal")
a.step("wipeL", 1650)

tx(s, rx, y + 4.14, 4.3, 0.55,
   "Three commands, three answers — all (64, 4) at 3.46. Then the "
   "unittest run: 4 tests, green.", size=9.5, color=MUTED, spacing=1.3)
a.step("fade", 2000)

footer(s, page())
notes(s, "Live demo order: open the site, orbit the two replicas, scrub the "
         "curves; then run the three search commands and the unit tests. Say "
         "the caveat out loud before anyone asks: the score is a synthetic "
         "proxy — we are demonstrating algorithms, not claiming GPU speedups.")
PLANS.append(a.plan())

# ================================================================== 15 tests
s = new_slide()
y = header(s, "Evaluation", "Tests that keep the search honest",
           "Four unit tests pin the behaviour so the viva demo cannot "
           "surprise us.")
a = Anim(s, "wipe_l")
a.step("wipeL", 0)

tests = [
    ("01", "State space & neighbours", CYAN,
     "CONFIGS has exactly 16 states; every neighbour of (32, 2) is itself a "
     "valid state."),
    ("02", "Algorithms return valid results", VIOLET,
     "Hill, GA and exhaustive each return a config inside CONFIGS with at "
     "least one evaluation."),
    ("03", "Exhaustive is optimal", LIME,
     "Its score is ≤ hill climbing's and ≤ the GA's — the brute-force "
     "baseline really is the ceiling."),
    ("04", "GA is reproducible", AMBER,
     "Two calls to genetic_search() return identical Result objects — "
     "seeded randomness, deterministic demo."),
]
for i, (num, h_, c, b) in enumerate(tests):
    x = M + (i % 2) * 6.1
    yy = y + 0.1 + (i // 2) * 1.78
    rect(s, x, yy, 5.7, 1.56, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, yy, 0.035, 1.56, fill=c)
    tx(s, x + 0.3, yy + 0.22, 0.6, 0.24, num, size=9.5, color=c,
       font=MONO_FONT)
    tx(s, x + 0.95, yy + 0.19, 4.5, 0.3, h_, size=13, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.3, yy + 0.6, 5.1, 0.85, b, size=10, color=MUTED,
       spacing=1.32)
    a.step("flyB", 650 + i * 190)

rect(s, M, y + 3.74, 11.9, 1.1, fill=RGBColor(0x16, 0x18, 0x12),
     line=LIME_D, lw=0.75, radius=0.02)
tx(s, M + 0.34, y + 3.92, 11.2, 0.26, "MEASURED IN THIS WORKSPACE", size=7.5,
   color=LIME_D, font=MONO_FONT, char_space=1.4)
tx(s, M + 0.34, y + 4.2, 11.2, 0.5,
   "Ran 4 tests in 0.001s — OK     ·     hill (64,4) 3.465 / 19 evals"
   "     ·     ga (64,4) 3.465 / 104 evals     ·     exhaustive (64,4) "
   "3.465 / 16 evals", size=11, color=SOFT, font=MONO_FONT, spacing=1.3)
a.step("wipeB", 1600)

footer(s, page())
notes(s, "Tests are the credibility layer: they prove the search space is "
         "what we claim, exhaustive really is optimal on this proxy, and the "
         "GA is deterministic. Read the green line: these numbers came out of "
         "this workspace this morning, not out of a slide.")
PLANS.append(a.plan())

# ================================================================== 16 limits
s = new_slide()
y = header(s, "Honesty", "Limitations — what this project does not do",
           "The examiner asked for limitations first; here they are, "
           "unprompted.")
a = Anim(s, "wipe_l")
a.step("wipeL", 0)

lims = [
    ("Synthetic objective", ROSE,
     "The score is a transparent toy formula — NOT measured GPU time. No "
     "speedup claim is made anywhere."),
    ("Tiny search space", AMBER,
     "16 states. Beating exhaustive here proves nothing about scalability; "
     "the win is the method, not the number."),
    ("No optimality guarantee", VIOLET,
     "Hill climbing can stop at local optima; the GA is probabilistic. Only "
     "exhaustive is exact — on this proxy."),
    ("DDP overhead bites small models", CYAN,
     "On 1.58 M parameters, 2 processes were 8.1 s SLOWER (30.82 vs 22.72) "
     "with accuracy down 2.34 pp."),
    ("UI is illustrative", MUTED,
     "Parallax renders transcribed README numbers — no live Python process "
     "is connected to the page."),
    ("Narrow training scope", GREEN,
     "MNIST, 3 epochs, single node, ≤ 2 GPUs, lr fixed at 1e-4. No "
     "multi-node runs, no other datasets."),
]
for i, (h_, c, b) in enumerate(lims):
    x = M + (i % 3) * 4.02
    yy = y + 0.1 + (i // 3) * 2.16
    rect(s, x, yy, 3.72, 1.92, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, yy, 3.72, 0.035, fill=c)
    tx(s, x + 0.28, yy + 0.26, 3.2, 0.56, h_, size=12.5, color=INK,
       font=HEAD_FONT, bold=True, spacing=1.1)
    tx(s, x + 0.28, yy + 0.9, 3.2, 0.95, b, size=9.7, color=MUTED,
       spacing=1.32)
    a.step("wipeL", 650 + i * 160)

footer(s, page())
notes(s, "Deliver these confidently — owning the limits is what separates a "
         "pass from a distinction. If the examiner pushes on any card, go one "
         "level deeper: proxy → what a real benchmark would need; DDP "
         "overhead → the communication/compute ratio; scope → what a "
         "multi-node run would change.")
PLANS.append(a.plan())

# ================================================================== 17 scale
s = new_slide()
y = header(s, "Scale-up", "How this grows — and reaches a market",
           "Two roads: make the search real, and make the training scale.")
a = Anim(s, "dissolve")
a.step("wipeL", 0)

cols_ = [
    ("SEARCH  ·  next iteration", LIME, [
        "Replace the proxy with measured epoch times — k repeats, median, "
        "hardware metadata recorded.",
        "Widen the space: join learning rate, epochs and precision → "
        "N = 16 becomes 10⁶, where search finally wins.",
        "Evaluate configurations in parallel — every config is "
        "independent, so the evaluations are embarrassingly parallel.",
        "Next algorithms: simulated annealing, Bayesian optimisation — "
        "same harness, swap the search function.",
    ]),
    ("TRAINING  ·  next iteration", VIOLET, [
        "More ranks and real multi-node torchrun — the ring all-reduce "
        "scales to clusters, not just 2 GPUs.",
        "Bigger models: per the README, DDP + AMP pays off as model size "
        "grows — transformers, not 1.58 M-parameter CNNs.",
        "Memory paths: FSDP / ZeRO shard the optimizer state when a replica "
        "stops fitting.",
        "Retune with batch (linear scaling rule) and profile with "
        "torch.profiler for real traces.",
    ]),
]
for i, (title, c, pts) in enumerate(cols_):
    x = M + i * 6.1
    rect(s, x, y + 0.08, 5.7, 4.1, fill=PANEL, line=LINE, lw=0.75,
         radius=0.018)
    rect(s, x, y + 0.08, 5.7, 0.04, fill=c)
    tx(s, x + 0.32, y + 0.3, 5.0, 0.26, title, size=9, color=c,
       font=MONO_FONT, char_space=1.4)
    a.step("wipeL", 600 + i * 240)
    for j, p in enumerate(pts):
        yy = y + 0.72 + j * 0.86
        rect(s, x + 0.32, yy + 0.07, 0.13, 0.13, fill=c)
        tx(s, x + 0.62, yy, 4.85, 0.75, p, size=10, color=SOFT,
           spacing=1.32)
        a.step("fade", 950 + i * 240 + j * 170)

tx(s, M, y + 4.36, 11.9, 0.36,
   "Product path before any performance claim: experiment runner → "
   "monitoring → failure recovery → only then a recommendation.",
   size=11, color=QUIET, spacing=1.3)
a.step("wipeL", 1950)

footer(s, page())
notes(s, "Two upgrade roads. The market answer: this becomes an "
         "experiment-tuning service — you give it hardware and a budget, it "
         "returns the best configuration with evidence. But only after the "
         "proxy is replaced by real measurements; say that sentence "
         "explicitly.")
PLANS.append(a.plan())

# ================================================================== 18 viva
s = new_slide()
y = header(s, "Viva prep", "Six questions we expect — and our answers",
           "Practised answers; the full set lives in the documentation.")
a = Anim(s, "push_u")
a.step("wipeL", 0)

qa = [
    ("Why not BFS or A*?",
     "Those solve pathfinding on graphs. This is configuration optimisation — "
     "no graph, an objective over 16 points — so local and population "
     "search fit naturally."),
    ("Why did brute force beat hill climbing?",
     "N = 16: exhaustive scores every state once (16). Hill evaluated 6 "
     "neighbours × 3 moves = 19. Search pays only when the space is large."),
    ("Is the score real GPU time?",
     "No — a transparent synthetic proxy. The program prints the caveat "
     "every run; real epoch times would come from a benchmark harness."),
    ("Why is the GA the most expensive?",
     "8 individuals × 12 generations = 104 evaluations — the price of "
     "keeping diversity so rugged landscapes do not trap it. Seed 7 keeps it "
     "reproducible."),
    ("Why was DDP slower than the baseline?",
     "Effective batch doubled to 64 with lr fixed at 1e-4, and a 1.58 "
     "M-parameter model cannot hide a 164 ms all-reduce behind 236 ms of "
     "compute."),
    ("Why is SyncBatchNorm required?",
     "Each rank sees a different data shard — unsynchronised running "
     "statistics would make the two replicas disagree at evaluation."),
]
for i, (q, ans) in enumerate(qa):
    yy = y + 0.08 + i * 0.76
    rect(s, M, yy, 11.9, 0.68, fill=PANEL, line=LINE, lw=0.6, radius=0.02)
    rect(s, M, yy, 0.035, 0.68, fill=[LIME, VIOLET, ROSE, CYAN, AMBER,
                                      GREEN][i])
    tx(s, M + 0.3, yy + 0.09, 3.9, 0.5, q, size=10.5, color=INK,
       font=HEAD_FONT, bold=True, spacing=1.12)
    tx(s, M + 4.4, yy + 0.09, 7.3, 0.55, ans, size=9.3, color=MUTED,
       spacing=1.26)
    a.step("wipeL", 600 + i * 170)

footer(s, page())
notes(s, "Do not read these out — know them. Q1 and Q2 are the algorithm "
         "questions most likely to come; Q5 is the credibility question about "
         "the results. If asked something not here, anchor on what you do "
         "know: the code, the tests, the measured numbers.")
PLANS.append(a.plan())

# ================================================================== 19 thanks
s = new_slide()
picture(s, "00-cover.png", 0, 0, w=W)
rect_a(s, 0, 0, W, H, BG, 88)
a = Anim(s, "fade")
a.ignore()

tx(s, W / 2 - 3.4, 1.62, 6.8, 0.3, "THANK YOU", size=11, color=LIME,
   font=MONO_FONT, align=PP_ALIGN.CENTER, char_space=3.0)
a.step("fade", 0)
tx(s, W / 2 - 5.0, 2.06, 10.0, 1.0, "Questions?", size=46, color=INK,
   font=HEAD_FONT, bold=True, align=PP_ALIGN.CENTER)
a.step("flyB", 300)
rect(s, W / 2 - 0.6, 3.28, 1.2, 0.028, fill=LIME)
a.step("wipeL", 800)

tx(s, W / 2 - 5.0, 3.56, 10.0, 0.34,
   " ·  ".join(n for n, _ in TEAM), size=12.5, color=SOFT,
   font=HEAD_FONT, align=PP_ALIGN.CENTER)
a.step("fade", 1050)
tx(s, W / 2 - 5.0, 3.94, 10.0, 0.3,
   " ·  ".join(r for _, r in TEAM), size=10, color=MUTED, font=MONO_FONT,
   align=PP_ALIGN.CENTER)
a.step("fade", 1250)

tx(s, W / 2 - 5.0, 4.66, 10.0, 0.9,
   f"Live lab  ·  {SITE}\nRepository  ·  {REPO}",
   size=12.5, color=LIME, font=MONO_FONT, align=PP_ALIGN.CENTER,
   spacing=1.7)
a.on_click()
a.step("wipeB", 0)
a.on_auto()

tx(s, W / 2 - 5.0, 5.9, 10.0, 0.3,
   "Artificial Intelligence  ·  Semester Project  ·  Fall 2026",
   size=9.5, color=QUIET, font=MONO_FONT, align=PP_ALIGN.CENTER,
   char_space=1.4)
a.step("fade", 1700)

notes(s, "Close on the two links and the team line, then open the floor. "
         "Keep the results slide one click away — that is where the "
         "conversation usually goes.")
footer(s, page(), FOOT)
PLANS.append(a.plan())

# ---------------------------------------------------------------- finish
inject_animations(PLANS)
prs.save(OUT)
print(f"wrote {OUT}  ({len(PLANS)} slides, "
      f"{sum(len(p['auto']) + len(p['click']) for p in PLANS)} animation steps)")
