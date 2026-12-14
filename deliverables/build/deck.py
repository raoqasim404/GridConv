"""
Builds the Parallax / GridConv presentation deck.

Dark 16:9 deck. Uses only fonts that ship with Office (Segoe UI, Consolas) so it
renders identically on Windows and macOS without font substitution.
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT = ROOT / "GridConv-Parallax-Deck.pptx"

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
M = 0.72  # page margin

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def hexof(c):
    return str(c)


def tx(slide, x, y, w, h, text, size=14, color=INK, font=BODY_FONT,
       bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.15,
       italic=False, char_space=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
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


def rect(slide, x, y, w, h, fill=None, line=None, lw=1, radius=None,
         shadow=False):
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
    if not shadow:
        # kill the default theme shadow
        spPr = shp._element.spPr
        ef = spPr.find(qn('a:effectLst'))
        if ef is None:
            from pptx.oxml import parse_xml
            from pptx.oxml.ns import nsdecls
            spPr.append(parse_xml(f'<a:effectLst {nsdecls("a")}/>'))
    shp.text_frame.word_wrap = True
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
    return 2.16 if sub else 1.66


def footer(slide, page, note="GridConv  ·  PyTorch DDP + AMP"):
    rect(slide, M, H - 0.62, W - 2 * M, 0.008, fill=LINE)
    tx(slide, M, H - 0.5, 8.0, 0.24, note, size=8.5, color=QUIET, font=MONO_FONT)
    tx(slide, W - M - 1.2, H - 0.5, 1.2, 0.24, f"{page:02d}", size=8.5,
       color=QUIET, font=MONO_FONT, align=PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def picture(slide, name, x, y, w=None, h=None):
    p = ASSETS / name
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(p), Inches(x), Inches(y), **kw)


def fit_picture(slide, name, x, y, max_w, max_h):
    """Place an image scaled to fit inside a box, centred in it."""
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
    rect(slide, x, y, w, h, fill=RGBColor(0x07, 0x08, 0x0C), line=LINE, lw=0.75, radius=0.012)
    rect(slide, x, y, 0.035, h, fill=LIME_D)
    ty = y + 0.14
    if title:
        tx(slide, x + 0.24, ty, w - 0.4, 0.2, title.upper(), size=7.5, color=QUIET,
           font=MONO_FONT, char_space=1.2)
        ty += 0.24
    box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(ty), Inches(w - 0.42),
                                   Inches(h - (ty - y) - 0.1))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(body.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.32
        r = p.add_run()
        r.text = line if line else " "
        r.font.size = Pt(size)
        r.font.name = MONO_FONT
        stripped = line.strip()
        if stripped.startswith("#"):
            r.font.color.rgb = QUIET
        elif stripped.startswith("###"):
            r.font.color.rgb = LIME
        else:
            r.font.color.rgb = SOFT
    return box


def card(slide, x, y, w, h, label, value, sub=None, accent=VIOLET, vsize=22):
    rect(slide, x, y, w, h, fill=PANEL, line=LINE, lw=0.75, radius=0.026)
    rect(slide, x + 0.22, y + 0.24, 0.035, h - 0.48, fill=accent)
    tx(slide, x + 0.4, y + 0.26, w - 0.6, 0.22, label.upper(), size=8, color=QUIET,
       font=MONO_FONT, char_space=1.1)
    tx(slide, x + 0.4, y + 0.56, w - 0.6, 0.5, value, size=vsize, color=accent,
       font=HEAD_FONT, bold=True, spacing=1.0)
    if sub:
        tx(slide, x + 0.4, y + h - 0.52, w - 0.6, 0.34, sub, size=9, color=MUTED,
           spacing=1.25)


def statcard(slide, x, y, w, h, label, value, sub=None, accent=VIOLET, vsize=22):
    """Big number on the left, micro-label and caption stacked on the right."""
    rect(slide, x, y, w, h, fill=PANEL, line=LINE, lw=0.75, radius=0.026)
    rect(slide, x + 0.2, y + 0.22, 0.035, h - 0.44, fill=accent)
    tx(slide, x + 0.42, y + 0.2, w - 0.62, 0.2, label.upper(), size=7.5, color=QUIET,
       font=MONO_FONT, char_space=1.2)
    tx(slide, x + 0.42, y + 0.42, w - 0.62, 0.44, value, size=vsize, color=accent,
       font=HEAD_FONT, bold=True, spacing=1.0)
    if sub:
        tx(slide, x + 0.42, y + h - 0.36, w - 0.62, 0.26, sub, size=8.5, color=MUTED,
           spacing=1.15)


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


# ================================================================== 01 cover
s = new_slide()
picture(s, "00-cover.png", 0, 0, w=W)
# solid scrim keeps the type legible over the artwork
rect(s, 0, 0, 7.55, H, fill=BG)

tx(s, M, 0.92, 6.0, 0.26, "GRIDCONV  ·  CASE STUDY", size=10, color=LIME,
   font=MONO_FONT, char_space=2.0)
tx(s, M, 1.34, 7.2, 2.4,
   "Distributed\ntraining,\nmade visible.", size=54, color=INK, font=HEAD_FONT,
   bold=True, spacing=0.98)
tx(s, M, 4.06, 6.1, 1.3,
   "A PyTorch DDP + AMP demonstration — and Parallax, the interactive 3D lab "
   "built to make its mechanics legible.", size=13.5, color=SOFT, spacing=1.45)
rect(s, M, 5.62, 1.35, 0.028, fill=LIME)
tx(s, M, 5.78, 6.0, 1.0,
   "91.55%  baseline    ·    89.21%  DDP + AMP\nparallax-gridconv.vercel.app",
   size=10, color=MUTED, font=MONO_FONT, spacing=1.6)
notes(s, "Opening frame. Two measured runs anchor the whole story: the single-GPU "
         "baseline at 91.55% / 22.72 s, and the two-process DDP + AMP run at "
         "89.21% / 30.82 s. Everything else in this deck is illustrative and is "
         "labelled as such.")
page()

# ================================================================== 02 what & why
s = new_slide()
y = header(s, "Orientation", "Two artefacts, one idea",
           "The repository explains DDP. The front end lets you look at it.")
# remove the stray scrim rects from slide 1? (they are on slide 1 already)

cols = [
    ("01", "The repository", VIOLET,
     "Three Python entry points — a baseline, an mp.spawn DDP variant, and a "
     "torchrun variant — plus a long-form README that walks every change.",
     ["origin_main.py", "ddp_main.py", "ddp_main_torchrun.py", "README.md"]),
    ("02", "The interface", LIME,
     "Parallax: a React + three.js lab that renders the two replicas, the "
     "all-reduce ring and the run configuration as something you can orbit.",
     ["React 18 + Vite", "three.js / R3F", "Framer Motion", "Vercel"]),
]
for i, (num, title, accent, body, chips) in enumerate(cols):
    x = M + i * (5.95)
    rect(s, x, y + 0.1, 5.55, 3.86, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, y + 0.1, 5.55, 0.04, fill=accent)
    tx(s, x + 0.42, y + 0.42, 1.0, 0.3, num, size=11, color=accent, font=MONO_FONT)
    tx(s, x + 0.42, y + 0.74, 4.8, 0.4, title, size=19, color=INK, font=HEAD_FONT, bold=True)
    tx(s, x + 0.42, y + 1.32, 4.75, 1.3, body, size=11.5, color=MUTED, spacing=1.4)
    # chips: two per row, sized from the longest label so nothing escapes the card
    chip_w = 2.22
    for j, c in enumerate(chips):
        cy = y + 2.42 + (j // 2) * 0.44
        cx = x + 0.42 + (j % 2) * (chip_w + 0.16)
        rect(s, cx, cy, chip_w, 0.32, fill=PANEL_2, radius=0.16)
        tx(s, cx + 0.16, cy + 0.055, chip_w - 0.28, 0.24, c, size=8.5,
           color=SOFT, font=MONO_FONT)

tx(s, M, y + 4.3, 11.9, 0.62,
   "The deck follows the same arc as the README: baseline → DDP → AMP → torchrun "
   "→ results, then what the numbers mean.", size=11, color=QUIET, spacing=1.35)
footer(s, page())
notes(s, "Set expectations: this is a teaching repo plus a presentation layer, "
         "not a benchmark suite and not a production trainer.")

# ================================================================== 03 baseline
s = new_slide()
y = header(s, "Baseline  ·  origin_main.py", "Start with the boring version",
           "One GPU, one process, no process group. The reference point everything else is measured against.")
code(s, M, y + 0.05, 6.15, 4.02, """model = ConvNet().cuda()
criterion = nn.CrossEntropyLoss().cuda()
optimizer = torch.optim.SGD(model.parameters(), 1e-4)

train_dloader = DataLoader(
    dataset=train_dataset,
    batch_size=args.batch_size,
    shuffle=True,          # ordinary shuffling
    num_workers=4,
    pin_memory=True,
)

for epoch in range(args.epochs):
    train(model, train_dloader, criterion, optimizer)
test(model, test_dloader)
torch.save({"model": model.state_dict()},
           "origin_checkpoint.pt")""",
     size=9.5, title="training loop")

tx(s, M + 6.55, y + 0.1, 5.4, 0.3, "WHAT THIS BUYS", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
items = [
    ("Dead simple", "No RANK, no WORLD_SIZE, no environment variables to get wrong."),
    ("Shuffle just works", "DataLoader handles the permutation with shuffle=True."),
    ("Easy to debug", "One stack trace. One process. Real print statements."),
]
bullet(s, M + 6.55, y + 0.48, 5.3, items, size=12.5, gap=0.92)

rect(s, M + 6.55, y + 3.28, 5.3, 1.12, fill=PANEL, line=LINE, lw=0.75, radius=0.022)
tx(s, M + 6.78, y + 3.42, 4.9, 0.24, "MEASURED RESULT", size=7.5, color=QUIET, font=MONO_FONT)
tx(s, M + 6.78, y + 3.66, 4.9, 0.55, "91.55%   ·   22.72 s", size=19, color=VIOLET,
   font=HEAD_FONT, bold=True)
footer(s, page())
notes(s, "The baseline exists so the DDP diff is legible. Every line that changes "
         "later is visible here in its original form: shuffle=True, no sampler, "
         "no scaler, no process group.")

# ================================================================== 04 four changes
s = new_slide()
y = header(s, "DDP  ·  ddp_main.py", "Four changes, and nothing else",
           "The README is explicit: these additions are the entirety of the modification.")
changes = [
    ("01", "Init the group", "nccl", VIOLET,
     'dist.init_process_group(\n    backend="nccl",\n    init_method="env://")',
     "Runs once per process, before any model is built."),
    ("02", "Shard the dataset", "sampler", CYAN,
     'DistributedSampler(train_dataset)\n# shuffle=False,\nsampler=train_sampler',
     "shuffle and sampler are mutually exclusive — pick the sampler."),
    ("03", "Wrap the model", "ddp", LIME,
     'nn.SyncBatchNorm\n .convert_sync_batchnorm(model)\nnn.parallel\n .DistributedDataParallel(\n  model,\n  device_ids=[local_rank])',
     "SyncBN first, then DDP. Order matters."),
    ("04", "Reshuffle each epoch", "set_epoch", AMBER,
     'train_dloader.sampler\n    .set_epoch(epoch)',
     "Without this the sampler replays the same order every epoch."),
]
cw = 2.97
for i, (num, title, tag, accent, snippet, body) in enumerate(changes):
    x = M + i * (cw + 0.16)
    rect(s, x, y + 0.06, cw, 3.5, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, y + 0.06, cw, 0.035, fill=accent)
    tx(s, x + 0.24, y + 0.24, 0.6, 0.24, num, size=9, color=accent, font=MONO_FONT)
    tx(s, x + 0.24, y + 0.5, cw - 0.45, 0.3, title, size=13, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.24, y + 0.82, cw - 0.45, 0.2, tag, size=7.5, color=QUIET,
       font=MONO_FONT)
    code(s, x + 0.24, y + 1.06, cw - 0.48, 1.44, snippet, size=7.2)
    tx(s, x + 0.24, y + 2.62, cw - 0.45, 0.8, body, size=9.2, color=MUTED, spacing=1.3)

tx(s, M, y + 3.76, 11.9, 0.7,
   "On top of that, AMP adds two more: wrap the forward pass in autocast, and route "
   "backward through scaler.scale() → step() → update().", size=11, color=QUIET,
   spacing=1.4)
footer(s, page())
notes(s, "Four structural changes for DDP, two more for AMP. Emphasise the "
         "set_epoch detail — it is the most commonly forgotten line and the code "
         "comments call it out.")

# ================================================================== 05 topology
s = new_slide()
y = header(s, "Topology  ·  two replicas, one group",
           "What actually crosses the wire",
           "Each rank owns a full model replica and a disjoint shard. Only gradients and BatchNorm statistics synchronise.")
fit_picture(s, "03-topology-bare.png", M - 0.1, y - 0.05, 8.15, 4.35)
items = [
    ("Gradients", "All-reduced by DDP's autograd hooks, bucketed and overlapped with the backward pass.", LIME),
    ("BN statistics", "SyncBatchNorm all-reduces running mean and variance so the two replicas share normalisation.", VIOLET),
    ("Test counts", "dist.reduce on size and correct, then rank 0 prints the accuracy.", CYAN),
]
for i, (h_, b_, c) in enumerate(items):
    yy = y + 0.18 + i * 1.42
    rect(s, M + 8.35, yy, 0.035, 1.1, fill=c)
    tx(s, M + 8.62, yy + 0.02, 3.9, 0.26, h_, size=12, color=INK, font=HEAD_FONT, bold=True)
    tx(s, M + 8.62, yy + 0.3, 3.95, 0.9, b_, size=9.5, color=MUTED, spacing=1.3)
footer(s, page())
notes(s, "The all-reduce is not a separate pass you write — DDP registers hooks per "
         "parameter and reduces buckets as they become ready. That overlap is why "
         "DDP is usually cheaper than a manual reduce step.")

# ================================================================== 06 amp
s = new_slide()
y = header(s, "Automatic mixed precision", "Fast where it can be, exact where it must be",
           "autocast() casts per operator. GradScaler keeps small gradients from underflowing in FP16.")
fit_picture(s, "05-precision-bare.png", M - 0.1, y - 0.02, 7.55, 3.9)
code(s, M + 7.72, y + 0.05, 4.72, 2.42, """# forward, inside the model
with torch.cuda.amp.autocast():
    out = self.layer1(x)
    out = self.layer2(out)
    out = self.fc(out.reshape(...))

# backward, in the train loop
scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()""", size=9, title="the two halves of amp")
tx(s, M + 7.72, y + 2.62, 4.72, 1.3,
   "The scaler state is checkpointed with the model — torch.save carries both "
   "\"model\" and \"scaler\" keys, so a resumed run keeps its dynamic scaling.",
   size=10, color=MUTED, spacing=1.35)
footer(s, page())
notes(s, "Key nuance: autocast is inside ConvNet.forward, which is why the DDP "
         "entrypoint builds the model without touching the forward pass. If you "
         "forget scaler.update(), the scale never adapts.")

# ================================================================== 07 step pipeline
s = new_slide()
y = header(s, "One optimizer step", "Where the time actually goes",
           "Init happens once. Everything after it repeats for every batch.")
fit_picture(s, "04-pipeline-bare.png", M - 0.1, y + 0.02, 11.8, 3.55)
tx(s, M, y + 3.72, 11.9, 0.75,
   "The backward pass and the all-reduce dominate. On a network this small there is "
   "simply not enough forward compute per rank to hide the communication behind it.",
   size=11, color=QUIET, spacing=1.4)
footer(s, page())
notes(s, "Be explicit that the millisecond values are illustrative — the repo ships "
         "no profiler trace. The shapes and their ordering come straight from the "
         "code path.")

# ================================================================== 08 results
s = new_slide()
y = header(s, "Results  ·  the only measured numbers",
           "89.21% in 30.82 s vs 91.55% in 22.72 s",
           "Both transcribed from README.md. Same model, same 3 epochs, same SGD lr 1e-4.")
fit_picture(s, "01-results-bare.png", M - 0.1, y - 0.02, 11.8, 3.4)
for i, (lbl, val, sub, c) in enumerate((
        ("Accuracy delta", "−2.34 pp", "baseline 91.55 → DDP 89.21", ROSE),
        ("Duration delta", "+8.10 s", "22.72 s → 30.82 s", ROSE),
        ("Effective batch", "64", "32 per process × 2 processes", AMBER),
        ("Processes", "02", "single node, local ranks 0–1", LIME))):
    statcard(s, M + i * 2.96, y + 3.42, 2.8, 1.26, lbl, val, sub, c, vsize=16)
footer(s, page())
notes(s, "Say it plainly: on this workload DDP is slower and slightly less "
         "accurate. That is the honest result and it is the most interesting thing "
         "in the repository.")

# ================================================================== 09 why
s = new_slide()
y = header(s, "Interpretation", "Why parallel was slower here",
           "Three effects compound. None of them means DDP is broken.")
reasons = [
    ("The batch doubled", AMBER,
     "Two processes × batch 32 is an effective batch of 64. The learning rate was "
     "never retuned, so the optimizer takes fewer, larger steps per epoch.",
     "lr stayed at 1e-4"),
    ("Communication is not free", ROSE,
     "Every parameter gradient is all-reduced across NCCL. A ConvNet with 1.58 M "
     "parameters spends real time in that ring.",
     "1 578 826 params"),
    ("The model is tiny", CYAN,
     "Autocast helps large matmuls. Here the forward pass is 236 ms per step — not "
     "enough work to hide a 164 ms reduce.",
     "no compute to hide behind"),
]
for i, (title, accent, body, tag) in enumerate(reasons):
    x = M + i * 4.02
    rect(s, x, y + 0.1, 3.72, 2.75, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, x, y + 0.1, 3.72, 0.035, fill=accent)
    tx(s, x + 0.3, y + 0.36, 3.1, 0.3, title, size=13.5, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, x + 0.3, y + 0.78, 3.15, 1.4, body, size=10.2, color=MUTED, spacing=1.38)
    tx(s, x + 0.3, y + 2.42, 3.15, 0.24, tag, size=8, color=accent, font=MONO_FONT)

rect(s, M, y + 3.06, 11.9, 1.28, fill=RGBColor(0x16, 0x18, 0x12), line=LIME_D, lw=0.75, radius=0.022)
tx(s, M + 0.34, y + 3.24, 11.2, 0.28, "THE README SAYS IT TOO", size=7.5, color=LIME_D,
   font=MONO_FONT, char_space=1.4)
tx(s, M + 0.34, y + 3.52, 11.2, 0.7,
   "“For smaller models, the difference in training speed is relatively marginal. "
   "However, as the model size increases, DDP and AMP result in a significant "
   "acceleration and reduced GPU memory.”", size=11, color=SOFT, italic=True, spacing=1.35)
footer(s, page())
notes(s, "This is the slide that makes the project credible. Resisting the urge to "
         "claim a speedup is the point.")

# ================================================================== 10 launch
s = new_slide()
y = header(s, "Launching", "torchrun does the boring part",
           "mp.spawn works, but torchrun is what the PyTorch docs recommend — and it removes most of the setup.")
code(s, M, y + 0.05, 6.75, 2.5, """# mp.spawn  ·  ddp_main.py
os.environ["MASTER_ADDR"] = "localhost"
os.environ["MASTER_PORT"] = "19198"
os.environ["CUDA_VISIBLE_DEVICES"] = args.gpu
os.environ["WORLD_SIZE"] = str(device_count())

mp.spawn(main, args=(args,), nprocs=torch.cuda.device_count())""",
     size=9, title="mp.spawn — manual environment")
code(s, M, y + 2.72, 6.75, 1.55, """# torchrun  ·  ddp_main_torchrun.py
$ torchrun --standalone --nproc_per_node=2 \\
    ddp_main_torchrun.py --gpu 0,1""", size=9.5, title="torchrun — env injected for you")

rows = [
    ("MASTER_ADDR", "manual", "injected"),
    ("WORLD_SIZE", "manual", "injected"),
    ("RANK / LOCAL_RANK", "manual", "injected"),
    ("main() signature", "main(local_rank, args)", "main(args)"),
    ("rank lookup", "function arg", "int(os.environ[\"LOCAL_RANK\"])"),
]
tx(s, M + 7.1, y + 0.08, 4.8, 0.24, "WHAT CHANGES", size=8.5, color=QUIET,
   font=MONO_FONT, char_space=1.4)
for i, (a, b, c) in enumerate(rows):
    yy = y + 0.42 + i * 0.72
    rect(s, M + 7.1, yy, 4.8, 0.62, fill=PANEL, line=LINE, lw=0.6, radius=0.022)
    tx(s, M + 7.28, yy + 0.08, 2.0, 0.22, a, size=8.5, color=INK, font=MONO_FONT)
    tx(s, M + 7.28, yy + 0.32, 1.9, 0.22, b, size=7.8, color=ROSE, font=MONO_FONT)
    tx(s, M + 9.3, yy + 0.32, 2.5, 0.22, c, size=7.8, color=GREEN, font=MONO_FONT)
footer(s, page())
notes(s, "nproc_per_node must match the number of GPUs you actually want to use. "
         "With torchrun you no longer pass local_rank into main — you read "
         "LOCAL_RANK from the environment instead.")

# ================================================================== 11 front end
s = new_slide()
y = header(s, "The front end", "Parallax — making the mechanics legible",
           "A React + three.js lab that renders the two replicas and the all-reduce ring in real WebGL.")
fit_picture(s, "06-interface-bare.png", M - 0.35, y + 0.02, 7.55, 3.9)
feats = [
    ("Two WebGL scenes", "A GPU-pair hero with 64 gradient packets on Catmull-Rom arcs, and a two-slot chassis with animated fans."),
    ("Charts that answer questions", "A custom SVG curve engine with crosshair tooltips comparing both runs."),
    ("A working configurator", "Sliders and toggles compose a real torchrun command with live estimates."),
]
for i, (h_, b_) in enumerate(feats):
    yy = y + 0.16 + i * 1.52
    rect(s, M + 7.55, yy, 0.035, 1.16, fill=LIME)
    tx(s, M + 7.85, yy, 4.55, 0.26, h_, size=11.5, color=INK, font=HEAD_FONT, bold=True)
    tx(s, M + 7.85, yy + 0.28, 4.5, 0.88, b_, size=9.2, color=MUTED, spacing=1.3)
tx(s, M + 7.55, y + 4.5, 4.8, 0.3, "parallax-gridconv.vercel.app", size=9,
   color=LIME, font=MONO_FONT)
footer(s, page())
notes(s, "The front end is deliberately honest: it labels reference data as "
         "reference data, and every illustrative curve says so on the canvas.")

# ================================================================== 12 stack
s = new_slide()
y = header(s, "Engineering", "What the interface is built from",
           "No UI kit, no CSS framework. Roughly 5 400 lines of hand-written React and CSS.")
groups = [
    ("Rendering", VIOLET, [
        "three.js · @react-three/fiber",
        "@react-three/drei helpers",
        "Rounded-box replicas, tube arcs",
        "Additive-blended point packets",
    ]),
    ("Interface", LIME, [
        "React 18 + Vite",
        "Framer Motion transitions",
        "Custom SVG chart engine",
        "Icon set from lucide-react",
    ]),
    ("Delivery", CYAN, [
        "Vercel, git-connected",
        "Lazy-loaded views",
        "Manual vendor chunk split",
        "Immutable asset caching",
    ]),
]
for i, (title, accent, items_) in enumerate(groups):
    x = M + i * 4.02
    rect(s, x, y + 0.08, 3.72, 2.62, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    tx(s, x + 0.3, y + 0.3, 3.1, 0.24, title.upper(), size=8, color=accent,
       font=MONO_FONT, char_space=1.4)
    for j, it in enumerate(items_):
        yy = y + 0.68 + j * 0.44
        rect(s, x + 0.3, yy + 0.09, 0.09, 0.09, fill=accent)
        tx(s, x + 0.52, yy, 3.0, 0.3, it, size=9.8, color=SOFT, spacing=1.2)

stats = [
    ("three.js chunk", "275 kB", "gzipped, lazy-loaded"),
    ("Views", "4", "Overview · Experiments · Cluster · Guide"),
    ("Production build", "7 s", "2,528 modules through Vite"),
    ("Motion", "a11y", "prefers-reduced-motion honoured"),
]
for i, (lbl, val, sub) in enumerate(stats):
    statcard(s, M + i * 2.96, y + 2.9, 2.8, 1.3, lbl, val, sub,
             [VIOLET, LIME, CYAN, AMBER][i], vsize=18)
footer(s, page())
notes(s, "If asked why three.js: the brief was genuine 3D, not CSS transforms "
         "faking depth. The replicas, arcs and packets are real geometry.")

# ================================================================== 13 decision
s = new_slide()
y = header(s, "Guidance", "When should you actually reach for DDP?",
           "A one-slide decision aid distilled from the README's own caveats.")
fit_picture(s, "07-decision-bare.png", M - 0.1, y - 0.05, 11.85, 3.35)
tx(s, M, y + 3.5, 11.9, 0.9,
   "The rule the repository implies: measure first. DDP pays when the compute per "
   "step is large relative to the gradient payload — large models, large batches, "
   "tens of millions of parameters.",
   size=11.5, color=QUIET, spacing=1.45)
footer(s, page())
notes(s, "Practical framing for a reader deciding whether to adopt this pattern.")

# ================================================================== 14 takeaways
s = new_slide()
y = header(s, "Takeaways", "Three things worth remembering")
items = [
    ("01", "The diff is small", LIME,
     "DDP is four structural changes: init the group, shard the data, wrap the model, "
     "reshuffle per epoch. AMP is two more. The hard part is the checklist."),
    ("02", "Parallel is not automatically faster", ROSE,
     "On a 1.58 M-parameter ConvNet, two processes were 8.1 s slower. Communication and a "
     "doubled effective batch both bite. Retune batch size and learning rate before judging."),
    ("03", "Presentation is part of the work", CYAN,
     "The same mechanics land differently when you can orbit the replicas and watch the "
     "packets flow. That is what Parallax adds."),
]
for i, (num, title, accent, body) in enumerate(items):
    yy = y + 0.1 + i * 1.42
    rect(s, M, yy, 11.9, 1.24, fill=PANEL, line=LINE, lw=0.75, radius=0.018)
    rect(s, M, yy, 0.04, 1.24, fill=accent)
    tx(s, M + 0.36, yy + 0.3, 0.7, 0.3, num, size=13, color=accent, font=MONO_FONT)
    tx(s, M + 1.16, yy + 0.28, 4.2, 0.3, title, size=14, color=INK,
       font=HEAD_FONT, bold=True)
    tx(s, M + 5.5, yy + 0.24, 6.1, 0.85, body, size=10.2, color=MUTED, spacing=1.35)

tx(s, M, y + 4.44, 11.9, 0.4, "github.com/raoqasim404/GridConv    ·    "
                              "parallax-gridconv.vercel.app", size=10, color=LIME,
   font=MONO_FONT)
footer(s, page())
notes(s, "Close on the honest note: the value is understanding, plus a front end "
         "that makes the understanding shareable.")

# ================================================================== 15 thanks
s = new_slide()
picture(s, "00-cover.png", 0, 0, w=W)
rect(s, 0, 0, W, H, fill=BG)
tx(s, W / 2 - 3.4, 2.42, 6.8, 0.3, "THANK YOU", size=11, color=LIME, font=MONO_FONT,
   align=PP_ALIGN.CENTER, char_space=3.0)
tx(s, W / 2 - 5.0, 2.86, 10.0, 1.0, "Questions?", size=44, color=INK,
   font=HEAD_FONT, bold=True, align=PP_ALIGN.CENTER)
rect(s, W / 2 - 0.6, 4.06, 1.2, 0.028, fill=LIME)
tx(s, W / 2 - 4.2, 4.34, 8.4, 1.0,
   "Repository  ·  github.com/raoqasim404/GridConv\n"
   "Live lab  ·  parallax-gridconv.vercel.app",
   size=12, color=MUTED, font=MONO_FONT, align=PP_ALIGN.CENTER, spacing=1.7)
footer(s, page(), "GridConv  ·  DDP + AMP  ·  Parallax")
notes(s, "Final frame with the two links so the deck is self-contained when shared.")

prs.save(OUT)
print("wrote", OUT, f"({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
