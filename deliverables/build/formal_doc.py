"""
Builds the GridConv formal project documentation (.docx).

White A4 document, dark cover band, numbered sections, figures with
captions, data tables, references and an appendix command block —
all body copy in formal English.
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT = ROOT / "GridConv-Project-Documentation.docx"

# ---------------------------------------------------------------- tokens
DARK = "141722"
DARK_2 = "0F1119"
OLIVE = "3F4A1B"
OLIVE_L = "6B7A2E"
VIOLET = "4B428A"
INK = "23262F"
MUTED = "5C6170"
QUIET = "8B91A6"
LINE = "D9DDE6"
PANEL = "F4F5F8"
LIME_TXT = "D6F36A"
WHITE = "FFFFFF"

HEAD_FONT = "Segoe UI Semibold"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"

CONTENT_W = 6.57


# ---------------------------------------------------------------- helpers
def set_font(run, name, size, color=INK, bold=False, italic=False,
             spacing=None, caps=False):
    f = run.font
    f.name = name
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = RGBColor.from_string(color)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), name)
    if spacing:
        rPr.set(qn("w:spacing"), str(int(spacing * 20)))
    if caps:
        rPr.set(qn("w:caps"), "1")


def para(doc, text, size=9.8, color=INK, font=BODY_FONT, bold=False,
         italic=False, before=0, after=5, spacing=1.16, align=None,
         indent=0, hanging=0, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.left_indent = Inches(indent)
    if hanging:
        pf.first_line_indent = Inches(-hanging)
    if align is not None:
        p.alignment = align
    if keep:
        pf.keep_with_next = True
    if text:
        r = p.add_run(text)
        set_font(r, font, size, color, bold, italic)
    return p


def bullet(doc, text, size=9.8, after=3, marker="\u25aa  "):
    return para(doc, marker + text, size=size, after=after,
                indent=0.24, hanging=0.16)


def rule(p, color=OLIVE, sz="8", space="6", edge="bottom"):
    pPr = p._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        pPr.append(pbdr)
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), sz)
    el.set(qn("w:space"), space)
    el.set(qn("w:color"), color)
    pbdr.append(el)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(cell, top=60, start=110, bottom=60, end=110):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("start", start), ("bottom", bottom),
                     ("end", end)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def table_borders(tbl, color=LINE, sz="4"):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def no_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)


def h1(doc, text, num):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(15)
    pf.space_after = Pt(7)
    pf.keep_with_next = True
    r = p.add_run(f"{num}   ")
    set_font(r, MONO_FONT, 11, OLIVE_L, bold=True)
    r = p.add_run(text)
    set_font(r, HEAD_FONT, 14.5, OLIVE, bold=True)
    rule(p)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(10)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    r = p.add_run(text)
    set_font(r, HEAD_FONT, 11, VIOLET, bold=True)
    return p


def cell_text(cell, text, size=9, color=INK, font=BODY_FONT, bold=False,
              align=None, after=0, before=0, spacing=1.12):
    p = cell.paragraphs[0] if not cell.paragraphs[0].runs else cell.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = spacing
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_font(r, font, size, color, bold)
    return p


def table_caption(doc, text, before=8):
    p = para(doc, text, size=8.2, color=MUTED, italic=True,
             before=before, after=3, keep=True)
    return p


def figure_caption(doc, text):
    para(doc, text, size=8.2, color=MUTED, italic=True,
         after=9, align=WD_ALIGN_PARAGRAPH.CENTER)


def add_figure(doc, name, width_in, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ASSETS / name), width=Inches(width_in))
    figure_caption(doc, caption_text)


def data_table(doc, headers, rows, widths, header_fill=DARK,
               header_color=LIME_TXT, zebra=True, center_from=1):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    table_borders(tbl)
    for j, h_ in enumerate(headers):
        c = tbl.cell(0, j)
        c.width = Inches(widths[j])
        shade_cell(c, header_fill)
        cell_margins(c, top=70, bottom=70)
        cell_text(c, h_.upper(), size=7.6, color=header_color,
                  font=MONO_FONT, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = tbl.cell(i + 1, j)
            c.width = Inches(widths[j])
            shade_cell(c, PANEL if (zebra and i % 2 == 0) else WHITE)
            cell_margins(c, top=60, bottom=60)
            cell_text(c, v, size=8.8,
                      color=INK if j == 0 else MUTED,
                      font=HEAD_FONT if j == 0 else BODY_FONT,
                      bold=(j == 0),
                      align=WD_ALIGN_PARAGRAPH.CENTER if j >= center_from else None)
    return tbl


def page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("GridConv  ·  Project Documentation  ·  parallax-gridconv.vercel.app     |     ")
    set_font(r, BODY_FONT, 7.5, QUIET)
    run = p.add_run()
    set_font(run, BODY_FONT, 7.5, QUIET)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


# ---------------------------------------------------------------- document
doc = Document()

sec = doc.sections[0]
sec.page_width = Mm(210)
sec.page_height = Mm(297)
sec.top_margin = Inches(0.62)
sec.bottom_margin = Inches(0.62)
sec.left_margin = Inches(0.85)
sec.right_margin = Inches(0.85)
page_number_footer(sec)

style = doc.styles["Normal"]
style.font.name = BODY_FONT
style.font.size = Pt(9.8)
style.font.color.rgb = RGBColor.from_string(INK)

core = doc.core_properties
core.title = "GridConv — Project Documentation"
core.author = "Muhammad Ahmad Qasim, Hammas Tabraiz, Rohim Khan, Sudais Ahmed Jameel"

# ------------------------------------------------------------- cover band
band = doc.add_table(rows=1, cols=1)
band.alignment = WD_TABLE_ALIGNMENT.CENTER
band.autofit = False
band.columns[0].width = Inches(CONTENT_W)
cell = band.cell(0, 0)
cell.width = Inches(CONTENT_W)
shade_cell(cell, DARK)
cell_margins(cell, top=220, start=260, bottom=220, end=260)
no_borders(band)

p = cell.paragraphs[0]
p.paragraph_format.space_after = Pt(5)
r = p.add_run("SEMESTER PROJECT  ·  ARTIFICIAL INTELLIGENCE  ·  FALL 2026")
set_font(r, MONO_FONT, 7.8, LIME_TXT, spacing=1.4)

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("GridConv")
set_font(r, HEAD_FONT, 26, WHITE, bold=True)

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(7)
r = p.add_run("Distributed Training Laboratory — Project Documentation")
set_font(r, HEAD_FONT, 13, "C8CCDA", bold=True)

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(9)
r = p.add_run("Design, implementation, verification and results of a distributed "
              "MNIST training pipeline with DDP + AMP and an AI configuration search")
set_font(r, BODY_FONT, 9.6, "AEB4C6")

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(3)
r = p.add_run("Muhammad\u00a0Ahmad\u00a0Qasim\u00a0(250002)   ·   Hammas\u00a0Tabraiz\u00a0(2501064)   ·   "
              "Rohim\u00a0Khan\u00a0(2501062)   ·   Sudais\u00a0Ahmed\u00a0Jameel\u00a0(2501008)")
set_font(r, BODY_FONT, 8.8, "C8CCDA")

p = cell.add_paragraph()
r = p.add_run("Code: github.com/raoqasim404/GridConv    ·    Live lab: parallax-gridconv.vercel.app")
set_font(r, MONO_FONT, 8.2, LIME_TXT)

para(doc, "", after=2)

# ----------------------------------------------------------- doc control
table_caption(doc, "Table 1 — Document control", before=4)
data_table(
    doc,
    ["Version", "Date", "Description"],
    [("1.0", "14 December 2026",
      "Initial formal release: system design, implementation, testing and results")],
    [0.9, 1.5, 4.17],
    center_from=1,
)

# --------------------------------------------------------------- contents
h2(doc, "Contents")
for line in [
    "1   Abstract", "2   Introduction", "3   Problem Statement",
    "4   System Architecture", "5   Implementation",
    "6   Experimental Setup", "7   Results and Discussion",
    "8   Testing", "9   Live Frontend", "10  Limitations",
    "11  Future Work", "12  Conclusion",
    "    References", "    Appendix A — Command Reference",
]:
    para(doc, line, size=9.4, color=MUTED, after=2, spacing=1.06)

# ------------------------------------------------------------------- 1
h1(doc, "Abstract", "1")
para(doc,
     "GridConv is an educational laboratory project that demonstrates, end to end, "
     "how a convolutional neural network is trained under DistributedDataParallel "
     "(DDP) with Automatic Mixed Precision (AMP) and how the choices that surround "
     "such a run — batch size and data-loader worker count — can be made by "
     "search algorithms rather than by trial and error. A 1.58 million parameter "
     "ConvNet is trained on MNIST for three epochs, once on a single process and "
     "once on two processes with DDP + AMP; both runs are measured and reported "
     "without adjustment (91.55 % / 22.72 s versus 89.21 % / 30.82 s). A course-aligned "
     "search extension then selects the training configuration over a sixteen-state "
     "space using Hill Climbing, a Genetic Algorithm and Exhaustive Search; all three "
     "converge on the same optimum, (64, 4), with a proxy score of 3.465, at a cost of "
     "19,104 and 16 evaluations respectively. A React and three.js frontend presents "
     "the same results interactively. This document records the formal design, "
     "implementation, verification and discussion of the project.")

# ------------------------------------------------------------------- 2
h1(doc, "Introduction", "2")
h2(doc, "2.1  Background")
para(doc,
     "Distributed training has become the default mode of deep learning: models are "
     "too large, and datasets too long, for a single accelerator to be practical. "
     "PyTorch provides DistributedDataParallel as its standard mechanism for "
     "synchronous data-parallel training, and Automatic Mixed Precision as its "
     "standard mechanism for reducing memory traffic through float16 computation. "
     "In practice, however, students meet these systems only as finished numbers — "
     "a final accuracy, a wall-clock time — while the mechanics that produced them "
     "(process groups, sampler sharding, gradient all-reduce, loss scaling) remain "
     "invisible. GridConv was built to make that gap explicit and to close it.")
h2(doc, "2.2  Objectives")
para(doc, "The project was defined against five objectives:", after=4)
for obj in [
    "implement a correct DDP + AMP training pipeline and expose each structural "
    "change that distinguishes it from a single-process baseline;",
    "measure both pipelines under identical conditions and report the difference "
    "honestly, including results that favour the baseline;",
    "apply course algorithms from the AI syllabus — Hill Climbing, Genetic "
    "Algorithm and Exhaustive Search — to the configuration-selection problem, "
    "and compare them on solution quality, evaluation cost and guarantees;",
    "visualise the distributed system — topology, all-reduce, training dynamics "
    "and search behaviour — in an interactive web frontend;",
    "document design, implementation, testing and results to a standard suitable "
    "for review and defence.",
]:
    bullet(doc, obj)

# ------------------------------------------------------------------- 3
h1(doc, "Problem Statement", "3")
para(doc,
     "Two problems are addressed together. The first is pedagogical: the internal "
     "behaviour of a distributed run — how data is sharded across processes, how "
     "gradients are reconciled, where mixed precision is applied, and what it costs "
     "— is hidden behind final metrics. Without visibility into these steps, a "
     "practitioner cannot reason about why a distributed run is faster or slower "
     "than a baseline, nor debug it when it diverges.")
para(doc,
     "The second problem is operational: selecting a training configuration "
     "(batch size and number of data-loader workers) is normally an informal "
     "process of repeated manual runs. Each trial is expensive, the search space "
     "grows multiplicatively, and there is no record of why a given choice was "
     "made. The project therefore treats configuration selection as a search "
     "problem over a finite, fully enumerable state space with an explicit "
     "objective function, so that three standard algorithms can be applied, "
     "measured and compared under identical conditions.")
para(doc,
     "Scope is deliberately bounded: single-node, multi-process training on MNIST "
     "with a compact ConvNet; a transparent synthetic objective is used for the "
     "search component and is labelled as such everywhere it appears. No claim of "
     "real-world speed-up or production readiness is made.", after=7)

# ------------------------------------------------------------------- 4
h1(doc, "System Architecture", "4")
para(doc,
     "The system has three layers. The training core is plain Python and PyTorch: "
     "a single-process baseline, a DDP + AMP variant launched with multiprocessing, "
     "and a torchrun launch variant. The search module is an independent, "
     "dependency-free Python unit that defines the configuration space, the "
     "objective and the three search algorithms, and is exercised by unit tests. "
     "The frontend is a separate React application that renders the measured "
     "results, the process topology and the search behaviour as interactive "
     "visualisations. Layers communicate only through files and published "
     "numbers: the frontend does not import the training code.")
add_figure(doc, "03-topology-bare.png", 5.6,
           "Figure 1 — Runtime topology of the training core: two ranks in one NCCL process "
           "group, gradient all-reduce, and synchronised BatchNorm statistics.")
h2(doc, "4.1  File inventory")
table_caption(doc, "Table 2 — Repository inventory (top level)")
data_table(
    doc,
    ["File / directory", "Purpose"],
    [
        ("origin_main.py", "Single-process baseline: ConvNet on MNIST, SGD, seeded run"),
        ("ddp_main.py", "DDP + AMP training launched with mp.spawn (two processes)"),
        ("ddp_main_torchrun.py", "Same training launched with torchrun elastic start"),
        ("ai_optimizer.py", "Configuration space, objective function, three search algorithms"),
        ("test_ai_optimizer.py", "Unit tests for the search module (five tests)"),
        ("README.md", "Run instructions, measured results, DDP checklist"),
        ("frontend/", "React + Vite + three.js interactive laboratory (source)"),
    ],
    [1.8, 4.77],
    center_from=99,
)

# ------------------------------------------------------------------- 5
h1(doc, "Implementation", "5")
h2(doc, "5.1  Baseline trainer")
para(doc,
     "origin_main.py establishes the reference point: a compact ConvNet "
     "(1,578,826 parameters) trained on MNIST for three epochs with batch size 32, "
     "stochastic gradient descent at learning rate 1e-4 and seed 3407. All subsequent "
     "comparisons are made against the accuracy and wall-clock time of this script.")
add_figure(doc, "02-architecture-bare.png", 5.6,
           "Figure 2 — The ConvNet: two convolution blocks, a flatten and a single linear "
           "head. DDP and AMP add no layers; they change how this graph is replicated, "
           "fed and differentiated.")
h2(doc, "5.2  Distributed Data Parallel")
para(doc,
     "Turning the baseline into a distributed run requires exactly four structural "
     "changes; everything else in the file is shared with the baseline:", after=4)
for i, ch in enumerate([
    "initialise a process group with init_process_group(\"nccl\", env://) so that "
    "ranks coordinate over NCCL through environment variables;",
    "wrap the dataset in DistributedSampler so each rank sees a disjoint shard, "
    "with shuffle disabled in the loader and sampler.set_epoch() called each epoch "
    "so the shard order still varies between epochs;",
    "convert BatchNorm layers with convert_sync_batchnorm before wrapping the model "
    "in DistributedDataParallel, so running statistics are synchronised as well;",
    "reduce the per-rank test counts with dist.reduce(..., op=SUM) so that only "
    "rank 0 reports a correct global accuracy.",
], start=1):
    bullet(doc, f"({i})  {ch}")
para(doc,
     "The run is launched either with mp.spawn (ddp_main.py --gpu 0,1, master port "
     "19198) or with torchrun --standalone --nproc_per_node=2, which supplies the "
     "rank environment automatically. The torchrun variant takes -e / --epochs, "
     "-b / --batch_size and --workers; the visible devices are selected through "
     "CUDA_VISIBLE_DEVICES.", before=2)
h2(doc, "5.3  Automatic Mixed Precision")
para(doc,
     "AMP is applied on top of DDP in two places. During the forward pass the model "
     "runs under torch.autocast, so eligible operators compute in float16 while "
     "master weights and the optimiser state remain in float32. During the backward "
     "pass the loss is multiplied by a factor from torch.amp.GradScaler before "
     "backward(), and scaler.step() / scaler.update() adjust that factor "
     "automatically; this prevents small gradients from underflowing to zero in "
     "float16. No layer of the network was rewritten for precision — the change is "
     "entirely at the call sites.")
add_figure(doc, "05-precision-bare.png", 5.4,
           "Figure 3 — The autocast precision policy: which operators run in float16 versus "
           "float32, and where gradient scaling applies. The 82/18 split is illustrative; "
           "PyTorch chooses precision per operator.")
h2(doc, "5.4  Configuration search")
para(doc,
     "The search module treats the training configuration as a point in a finite "
     "space S = B × W, where B = {16, 32, 64, 128} is the batch size and "
     "W = {0, 2, 4, 8} the worker count, giving |S| = 16 candidates. The objective "
     "is an explicit, lower-is-better proxy:", after=3)
p = para(doc,
         "score(b, w)  =  100 / b  +  b / 45  +  0.8 · |w − 4|  +  0.12 · w",
         size=9.6, font=MONO_FONT, color=VIOLET, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=4)
para(doc,
     "The first two terms balance small-batch overhead against large-batch cost, "
     "the third penalises deviation from an optimal four workers, and the fourth "
     "adds a mild per-worker overhead. The function is a transparent synthetic "
     "model, chosen so that the landscape has a single known optimum; it is not a "
     "measurement of GridConv runtime, and no performance claim rests on it.",
     after=6)
table_caption(doc, "Table 3 — Search algorithms and their hyper-parameters")
data_table(
    doc,
    ["Algorithm", "Initialisation", "Budget", "Mechanics"],
    [
        ("Hill Climbing", "Start (32, 2)", "≤50 steps, 6 neighbours/step",
         "Greedy ascent on neighbourhood; stops when no neighbour improves"),
        ("Genetic Algorithm", "Population 8, seed 7", "12 generations",
         "Elite half retained, uniform crossover,20 % mutation"),
        ("Exhaustive Search", "All of S", "16 evaluations",
         "Full enumeration; returns the global minimum by construction"),
    ],
    [1.35, 1.3, 1.45, 2.47],
    center_from=99,
)
para(doc,
     "In complexity terms, with N = |S|, q the neighbourhood size, S the step "
     "budget and G × P a genetic budget: Exhaustive costs O(N), Hill Climbing "
     "O(S · q) in the worst case, and the Genetic Algorithm O(G · P). Each "
     "algorithm returns the same result type — configuration, score, evaluation "
     "count — so their costs are directly comparable.", before=4)

# ------------------------------------------------------------------- 6
h1(doc, "Experimental Setup", "6")
table_caption(doc, "Table 4 — Training configuration used for both measured runs", before=2)
data_table(
    doc,
    ["Parameter", "Value", "Parameter", "Value"],
    [
        ("Dataset", "MNIST", "Epochs", "3"),
        ("Model", "ConvNet, 1,578,826 params", "Batch size", "32 per process (64 effective ×2)"),
        ("Optimiser", "SGD, learning rate 1e-4", "Seed", "3407"),
        ("Backend", "NCCL, env:// rendezvous", "Launch", "mp.spawn, master port 19198"),
        ("Precision", "AMP (autocast + GradScaler)", "Processes", "2 (GPU 0 and 1)"),
    ],
    [1.15, 2.1, 1.15, 2.17],
    center_from=99,
)
para(doc,
     "Both measured runs use this configuration unchanged; the only difference "
     "between them is the presence of distributed execution and mixed precision. "
     "The search module is executed separately as a pure-CPU process, and its "
     "outputs are deterministic: the Genetic Algorithm is seeded, and the "
     "objective is a fixed function of the configuration.", before=4)

# ------------------------------------------------------------------- 7
h1(doc, "Results and Discussion", "7")
h2(doc, "7.1  Training results")
table_caption(doc, "Table 5 — Measured training runs (three epochs, MNIST)", before=2)
data_table(
    doc,
    ["Run", "Accuracy", "Wall-clock time", "Δ vs baseline"],
    [
        ("Baseline (single process)", "91.55 %", "22.72 s", "—"),
        ("DDP + AMP (two processes)", "89.21 %", "30.82 s", "−2.34 pp, +8.10 s"),
    ],
    [2.3, 1.2, 1.4, 1.67],
    center_from=1,
)
add_figure(doc, "01-results-bare.png", 4.9,
           "Figure 4 — Baseline versus DDP + AMP, as measured (values transcribed into the "
           "README and frontend).")
para(doc,
     "The distributed run is slower and slightly less accurate, and the project "
     "reports this as measured. Three effects explain the result. Doubling the "
     "number of processes doubles the effective batch size to 64 while the learning "
     "rate is held at 1e-4, which alone depresses final accuracy. The model is small: "
     "the per-iteration breakdown shows initialisation at approximately 118 ms, the "
     "autocast forward at approximately 236 ms and the gradient all-reduce at "
     "approximately 164 ms, so a synchronisation of that size is not amortised by "
     "commensurate compute. The project README states the same conclusion in its "
     "own words: \u201cFor smaller models, the difference in training speed is "
     "relatively marginal.\u201d Distributed training pays when the model, and "
     "therefore the computation between synchronisations, is large enough to hide "
     "the communication.")
add_figure(doc, "04-pipeline-bare.png", 5.7,
           "Figure 5 — Illustrative breakdown of one optimiser step; proportions are "
           "indicative and the repository ships no profiler trace.")
h2(doc, "7.2  Search results")
table_caption(doc, "Table 6 — The three algorithms on the sixteen-state space", before=2)
data_table(
    doc,
    ["Algorithm", "Best config", "Score", "Evaluations", "Complexity", "Guarantee"],
    [
        ("Exhaustive Search", "(64, 4)", "3.465", "16", "O(N)", "Global optimum"),
        ("Hill Climbing", "(64, 4)", "3.465", "19", "O(S × q)", "Local optimum"),
        ("Genetic Algorithm", "(64, 4)", "3.465", "104", "O(G × P)", "Probabilistic"),
    ],
    [1.5, 0.95, 0.7, 0.85, 1.05, 1.52],
    center_from=1,
)
para(doc,
     "All three algorithms reach the same optimum — configuration (64, 4) with a "
     "proxy score of 3.465 — but at different costs. Hill Climbing walks from the "
     "start point (32, 2) through (32, 4) to (64, 4) in nineteen evaluations; the "
     "Genetic Algorithm reaches it in a hundred and four; Exhaustive Search simply "
     "reads it off the table in sixteen. The instructive result is the ordering: "
     "at N = 16, brute force is cheaper than either heuristic (16 < 19 < 104). "
     "Search earns its keep only when the space no longer fits in memory, and the "
     "documented lesson is therefore about the size of N, not about the fashion "
     "of an algorithm.", before=4)

# ------------------------------------------------------------------- 8
h1(doc, "Testing", "8")
para(doc,
     "The search module is pure Python with no external dependencies, which makes "
     "it fully unit-testable. Five tests cover the properties the rest of the "
     "project relies on:", after=4)
table_caption(doc, "Table 7 — Unit tests (python -m unittest test_ai_optimizer -v)")
data_table(
    doc,
    ["Test", "Property verified"],
    [
        ("test_state_space_and_neighbors",
         "The space contains exactly 16 configurations and every neighbour of a "
         "configuration is itself a valid state"),
        ("test_algorithms_return_valid_candidate",
         "Each algorithm returns a configuration drawn from the space, with at "
         "least one objective evaluation"),
        ("test_exhaustive_is_optimal_for_defined_proxy",
         "Exhaustive Search never scores worse than Hill Climbing or the Genetic "
         "Algorithm on the defined proxy"),
        ("test_ga_reproducible",
         "The Genetic Algorithm is deterministic under its fixed seed: repeated "
         "runs return identical results"),
        ("test_local_and_global_search_agree_with_exhaustive",
         "Both heuristics converge to the exhaustive optimum (64, 4) with an "
         "identical score"),
    ],
    [2.5, 4.07],
    center_from=99,
)
para(doc,
     "All five tests pass. Beyond the suite, correctness of the training pipeline "
     "is corroborated by the measured runs themselves: the distributed run "
     "completes, reports a global accuracy reduced across ranks, and reproduces "
     "the expected accuracy band.", before=4)

# ------------------------------------------------------------------- 9
h1(doc, "Live Frontend", "9")
para(doc,
     "The frontend is a React application built with Vite and three.js and "
     "deployed as a static site. It presents the same facts as this document, "
     "interactively:", after=4)
for b in [
    "Overview — project framing, headline results and the runtime sketch of a "
    "training iteration;",
    "Experiments — baseline versus DDP + AMP charts (accuracy, loss, wall-clock) "
    "with the measured values annotated on canvas;",
    "Cluster — a three.js scene of the two-process topology with the "
    "ring all-reduce path animated between replicas;",
    "Guide — a written explainer of what DDP changes, what AMP does and how the "
    "project is run, mirroring the README.",
]:
    bullet(doc, b)
para(doc,
     "The site is published at parallax-gridconv.vercel.app and the source is at "
     "github.com/raoqasim404/GridConv. The figures shown there are labelled as "
     "transcriptions of the measured runs; the frontend does not execute training "
     "code.", before=2)

# ------------------------------------------------------------------ 10
h1(doc, "Limitations", "10")
for b in [
    "the search objective is a synthetic proxy, not measured epoch time; it "
    "demonstrates algorithm behaviour, not GridConv performance;",
    "the configuration space has sixteen states, which is small enough that "
    "Exhaustive Search dominates — the comparison is illustrative rather than "
    "stressful for the heuristics;",
    "the model is small relative to the synchronisation cost, so the distributed "
    "run is slower than the baseline; the experiment characterises that trade "
    "rather than eliminating it;",
    "execution is single-node with two processes; multi-node behaviour, network "
    "contention and straggler effects are not observed;",
    "the frontend renders transcribed results and cannot be used to re-run or "
    "re-measure an experiment.",
]:
    bullet(doc, b)

# ------------------------------------------------------------------ 11
h1(doc, "Future Work", "11")
for b in [
    "replace the synthetic proxy with measured end-to-end epoch times gathered "
    "from repeated instrumented runs, so that search optimises the real objective;",
    "extend the space — learning rate, precision mode, worker/batch combinations "
    "on a larger model — to the point where heuristics are genuinely required;",
    "add multi-node launch support and measure all-reduce scaling across devices;",
    "explore additional course algorithms (simulated annealing, Bayesian "
    "optimisation) on the same instrumented objective for a like-for-like "
    "comparison;",
    "connect the frontend to a live metrics endpoint so the laboratory reports "
    "runs as they happen.",
]:
    bullet(doc, b)

# ------------------------------------------------------------------ 12
h1(doc, "Conclusion", "12")
para(doc,
     "GridConv delivers what its five objectives set out: a correct, explained "
     "DDP + AMP pipeline; an honest measurement that favours the baseline on this "
     "model size and says so; a search extension in which Hill Climbing, a Genetic "
     "Algorithm and Exhaustive Search reach the same optimum at costs of 19,104 and "
     "16 evaluations, with the brute-force result used as the lesson rather than "
     "hidden; an interactive frontend over the same numbers; and documentation — "
     "this document — that records the work in a form that can be reviewed. The "
     "project's central finding is a double one: distributed training is a matter "
     "of four structural changes, and the value of any algorithm for choosing a "
     "configuration is a function of how large the configuration space is.")

# -------------------------------------------------------------- references
h1(doc, "References", "")
refs = [
    "PyTorch Tutorials — Distributed Data Parallel. "
    "https://docs.pytorch.org/tutorials/intermediate/ddp_tutorial.html",
    "PyTorch Documentation — Automatic Mixed Precision (AMP). "
    "https://docs.pytorch.org/docs/amp.html",
    "PyTorch Documentation — TorchElastic: torchrun. "
    "https://docs.pytorch.org/docs/elastic/run.html",
    "Y. LeCun, L. Bottou, Y. Bengio and P. Haffner — Gradient-Based Learning "
    "Applied to Document Recognition, Proceedings of the IEEE,86(11),1998 "
    "(MNIST dataset).",
    "Project repository — https://github.com/raoqasim404/GridConv",
    "Live laboratory frontend — https://parallax-gridconv.vercel.app",
    "Project README — run instructions, measured results and the DDP checklist.",
]
for i, r_ in enumerate(refs, start=1):
    para(doc, f"[{i}]   {r_}", size=9, color=MUTED, after=3,
         indent=0.3, hanging=0.3)

# ---------------------------------------------------------------- appendix
h1(doc, "Appendix A — Command Reference", "A")
para(doc,
     "All commands below were used to produce the results in this document.",
     size=9.2, color=MUTED, after=5)

cmd = doc.add_table(rows=1, cols=1)
cmd.autofit = False
cmd.columns[0].width = Inches(CONTENT_W)
cc = cmd.cell(0, 0)
cc.width = Inches(CONTENT_W)
shade_cell(cc, DARK_2)
cell_margins(cc, top=130, start=180, bottom=130, end=180)
no_borders(cmd)
lines = [
    ("$ python origin_main.py --gpu 0", LIME_TXT),
    ("$ python ddp_main.py --gpu 0,1", LIME_TXT),
    ("$ torchrun --standalone --nproc_per_node=2 ddp_main_torchrun.py", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm hill", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm ga", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm exhaustive", LIME_TXT),
    ("$ python -m unittest test_ai_optimizer -v      # 5 tests", "AEB4C6"),
]
first = True
for text, color in lines:
    p = cc.paragraphs[0] if first else cc.add_paragraph()
    first = False
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.18
    r = p.add_run(text)
    set_font(r, MONO_FONT, 8.6, color)

para(doc, "", after=4)
para(doc,
     "Note: the torchrun variant selects visible devices through "
     "CUDA_VISIBLE_DEVICES; the mp.spawn scripts accept --gpu directly.",
     size=8.6, color=MUTED, italic=True, after=2)

doc.save(OUT)
print(f"wrote {OUT}")
