"""
Builds the GridConv Roman Urdu viva guide (.docx).

White A4 report with a dark title band, olive section rules, one results
figure, an algorithm table, a shaded command block and ten viva Q&As —
all body copy in plain Roman Urdu paragraphs, per the brief.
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
OUT = ROOT / "GridConv-Roman-Urdu-Viva-Guide.docx"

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
PANEL_2 = "EDEFF4"
LIME_TXT = "D6F36A"
WHITE = "FFFFFF"

HEAD_FONT = "Segoe UI Semibold"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"

CONTENT_W = 6.57  # A4 minus margins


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
         italic=False, before=0, after=5, spacing=1.14, align=None,
         indent=0, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.left_indent = Inches(indent)
    if align is not None:
        p.alignment = align
    if keep:
        pf.keep_with_next = True
    if text:
        r = p.add_run(text)
        set_font(r, font, size, color, bold, italic)
    return p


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


def shade_p(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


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


def h1(doc, text, num=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(13)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    if num:
        r = p.add_run(f"{num}  ")
        set_font(r, MONO_FONT, 11, OLIVE_L, bold=True)
    r = p.add_run(text)
    set_font(r, HEAD_FONT, 14, OLIVE, bold=True)
    rule(p)
    return p


def cell_text(cell, text, size=9, color=INK, font=BODY_FONT, bold=False,
              align=None, after=0, before=0, spacing=1.1):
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


def page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("GridConv  ·  Viva Guide  ·  parallax-gridconv.vercel.app     |     ")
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
core.title = "GridConv — Roman Urdu Viva Guide"
core.author = "Group: Qasim, Tabraiz, Khan, Jameel"

# ------------------------------------------------- title band (dark block)
band = doc.add_table(rows=1, cols=1)
band.alignment = WD_TABLE_ALIGNMENT.CENTER
band.autofit = False
band.columns[0].width = Inches(CONTENT_W)
cell = band.cell(0, 0)
cell.width = Inches(CONTENT_W)
shade_cell(cell, DARK)
cell_margins(cell, top=200, start=260, bottom=200, end=260)
no_borders(band)

p = cell.paragraphs[0]
p.paragraph_format.space_after = Pt(5)
r = p.add_run("ARTIFICIAL INTELLIGENCE  ·  SEMESTER PROJECT  ·  FALL 2026")
set_font(r, MONO_FONT, 7.8, LIME_TXT, spacing=1.4)

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(3)
r = p.add_run("GridConv — Viva Guide")
set_font(r, HEAD_FONT, 23, WHITE, bold=True)

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(8)
r = p.add_run("Masla, hal aur tayyar sawal-jawab — sab kuch plain Roman Urdu mein")
set_font(r, BODY_FONT, 10.5, "AEB4C6")

p = cell.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Muhammad\u00a0Ahmad\u00a0Qasim\u00a0(250002)   ·   Hammas\u00a0Tabraiz\u00a0(2501064)   ·   "
              "Rohim\u00a0Khan\u00a0(2501062)   ·   Sudais\u00a0Ahmed\u00a0Jameel\u00a0(2501008)")
set_font(r, BODY_FONT, 8.8, "C8CCDA")

p = cell.add_paragraph()
r = p.add_run("Live lab: parallax-gridconv.vercel.app    ·    Code: "
              "github.com/raoqasim404/GridConv")
set_font(r, MONO_FONT, 8.2, LIME_TXT)

spacer = doc.add_paragraph()
spacer.paragraph_format.space_after = Pt(2)
spacer.paragraph_format.space_before = Pt(0)

# ------------------------------------------------------------- 1 ta'aruf
h1(doc, "Project ka ta'aruf", "01")
para(doc,
     "Hamare project ka naam GridConv hai. Ye ek educational PyTorch project hai "
     "jisme MNIST handwritten digits par ek chhota ConvNet (1.58 million "
     "parameters) train hota hai. Iske teen hissay hain: ek single-GPU baseline "
     "(origin_main.py), ek distributed version jisme DistributedDataParallel (DDP) "
     "aur Automatic Mixed Precision (AMP) saath chalte hain (ddp_main.py), aur "
     "ek torchrun launch variant (ddp_main_torchrun.py). Do measured runs hain jo "
     "poori kahani ka anchor hain — baseline 91.55% accuracy 22.72 seconds mein, "
     "aur DDP + AMP run 89.21% accuracy 30.82 seconds mein.")
para(doc,
     "Doosra hissa Parallax naam ka live frontend hai (parallax-gridconv.vercel.app) "
     "— React aur three.js se bana 3D lab jo dikhata hai ke do GPUs par training "
     "kaise hoti hai: do model replicas, gradient all-reduce ring, precision mix "
     "aur loss/accuracy curves. Teesra hissa AI search extension hai — ai_optimizer.py "
     "— jo batch size aur data-loader workers ka configuration teen algorithms se "
     "choose karta hai: Hill Climbing, Genetic Algorithm aur Exhaustive Search. "
     "Isi extension ne project ko course ke AI syllabus se joda hai.")

# --------------------------------------------------------------- 2 masla
h1(doc, "Masla kya hai", "02")
para(doc,
     "Asal masla do tarah ka hai. Pehla: distributed training ka asli mechanism "
     "framework ke andar chupa hota hai — data kaise toota, gradients kaise sync "
     "hue, mixed precision ne kya kiya — student ko sirf final accuracy line "
     "dikhti hai, process nahi. Doosra: training chalate waqt batch size aur "
     "workers ka configuration choose karna aksar andaza hota hai; har combination "
     "ko manually try karna slow aur unstructured hai, aur jab space bari ho to "
     "mumkin hi nahi. Humne asal problem nahi badli — model ko sahi train karna "
     "aur DDP + AMP ka farq samjhana hi core hai — lekin uske saath ek "
     "course-aligned search extension joda jo configuration selection ko structured "
     "banata hai.")

# ------------------------------------------------------------- 3 hal
h1(doc, "Hal — humne kaise implement kiya", "03")
para(doc,
     "DDP ke liye sirf chaar structural changes kiye: (1) har process mein "
     "init_process_group(\"nccl\", env://); (2) DistributedSampler se data ka "
     "sharding — shuffle ke saath nahi — aur har epoch par set_epoch() taake "
     "order badle; (3) pehle convert_sync_batchnorm, phir DistributedDataParallel "
     "ka wrap; aur (4) test counts ko dist.reduce se rank 0 par jama karna. AMP ne "
     "do aur additions kiye: forward pass autocast() ke andar (fp16 compute, fp32 "
     "master weights) aur backward scaler.scale(loss).backward() → scaler.step() "
     "→ scaler.update() ke through, taake chhote gradients fp16 mein underflow na "
     "hon. Yehi changes poori modification hain.")
para(doc,
     "Search extension mein state = (batch size, workers) hai: batch {16, 32, 64, "
     "128} aur workers {0, 2, 4, 8} — 4 × 4 = 16 candidates. Objective ek "
     "transparent synthetic proxy score hai (kam behtar hai): 100/batch + batch/45 "
     "+ 0.8×|workers−4| + 0.12×workers. Hill Climbing (32, 2) se shuru hokar har "
     "qadam par best neighbor leta hai aur (64, 4) par ruk jata hai — 19 "
     "evaluations. Genetic Algorithm population 8, generations 12, elite selection "
     "+ uniform crossover + 20% mutation, seed 7 — 104 evaluations aur har baar "
     "bilkul same result. Exhaustive Search sab 16 states ek baar check karta hai "
     "— 16 evaluations aur guaranteed optimum. Teeno ne (64, 4) par score 3.465 "
     "diya.")
para(doc,
     "Results hum chhupate nahi: DDP + AMP run baseline se 8.1 seconds slow aur "
     "2.34 percentage points kam accurate nikla. Wajah —2 processes × batch 32 = "
     "effective batch 64 jabke learning rate 1e-4 fix thi, aur 1.58M parameter ka "
     "model itna chhota hai ke 164 ms ka all-reduce 236 ms ke compute ke peeche "
     "chhup nahi sakta. Yehi honest result project ki credibility hai.")

# ------------------------------------------------------ figure + commands
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(2)
p.add_run().add_picture(str(ASSETS / "01-results-bare.png"),
                        width=Inches(4.9))
para(doc, "Dono measured runs — baseline vs DDP + AMP (README se transcribed).",
     size=8.2, color=MUTED, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
     after=8)

h1(doc, "Commands aur demo", "04")
cmd = doc.add_table(rows=1, cols=1)
cmd.autofit = False
cmd.columns[0].width = Inches(CONTENT_W)
cc = cmd.cell(0, 0)
cc.width = Inches(CONTENT_W)
shade_cell(cc, DARK_2)
cell_margins(cc, top=120, start=180, bottom=120, end=180)
no_borders(cmd)
lines = [
    ("$ python origin_main.py --gpu 0", LIME_TXT),
    ("$ python ddp_main.py --gpu 0,1", LIME_TXT),
    ("$ torchrun --standalone --nproc_per_node=2 ddp_main_torchrun.py", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm hill", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm ga", LIME_TXT),
    ("$ python ai_optimizer.py --algorithm exhaustive", LIME_TXT),
    ("$ python -m unittest test_ai_optimizer -v      # 4 tests, green", "AEB4C6"),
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
     "Launch ka farq yaad rakhein: baseline aur DDP wala script --gpu leta hai, "
     "torchrun wala nahi — usme GPUs CUDA_VISIBLE_DEVICES se select hote hain. "
     "Tests chaar hain: state space theek 16 hai, teeno algorithms valid config "
     "return karte hain, exhaustive ka score sabse kam hai, aur GA do baar chalao "
     "to same result aata hai. Demo ka order: pehle frontend overview, phir "
     "terminal mein teeno algorithms (config, score, evaluations), phir unit tests, "
     "aur aakhir mein limitations — aur har baar yeh saaf kehna ke score synthetic "
     "hai, real GPU time nahi.", after=6)

# ------------------------------------------------------------- table
h1(doc, "Teeno algorithms ka comparison", "05")
headers = ["Algorithm", "Best config", "Score", "Evals", "Complexity", "Guarantee"]
rows_ = [
    ("Exhaustive Search", "(64, 4)", "3.465", "16", "O(N)", "global optimum"),
    ("Hill Climbing", "(64, 4)", "3.465", "19", "O(S × q)", "local optimum"),
    ("Genetic Algorithm", "(64, 4)", "3.465", "104", "O(G × P)", "probabilistic"),
]
widths = [1.55, 1.0, 0.72, 0.6, 1.1, 1.6]
tbl = doc.add_table(rows=1 + len(rows_), cols=len(headers))
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.autofit = False
table_borders(tbl)
for j, h_ in enumerate(headers):
    c = tbl.cell(0, j)
    c.width = Inches(widths[j])
    shade_cell(c, DARK)
    cell_margins(c, top=70, bottom=70)
    cell_text(c, h_.upper(), size=7.6, color=LIME_TXT, font=MONO_FONT,
              bold=False, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, row in enumerate(rows_):
    for j, v in enumerate(row):
        c = tbl.cell(i + 1, j)
        c.width = Inches(widths[j])
        shade_cell(c, PANEL if i % 2 == 0 else WHITE)
        cell_margins(c, top=60, bottom=60)
        cell_text(c, v, size=8.8,
                  color=INK if j in (0, 3) else MUTED,
                  font=HEAD_FONT if j == 0 else (MONO_FONT if j in (1, 2, 3, 4)
                                                else BODY_FONT),
                  bold=(j == 3),
                  align=WD_ALIGN_PARAGRAPH.CENTER if j else None)

para(doc, "", after=2)
para(doc,
     "Sab se bari baat: N=16 par brute force hi sabse sasta search hai —16 "
     "evaluations, Hill se bhi kam (19) aur GA se bohat kam (104). Search tab "
     "pay karti hai jab space memory mein fit na ho.",
     size=9.2, color=OLIVE, bold=True, after=4)

# ------------------------------------------------------------- viva Q&A
h1(doc, "Viva ke sawal aur jawab", "06")

qa = [
    ("Q1. Isme AI algorithm kahan hain — aapne BFS ya A* kyun nahi lagaya?",
     "BFS/A*/DFS graph ke nodes ke beech path dhoondte hain; hamare paas graph hi "
     "nahi hai, ek objective function hai 16 states par. Rubric khud kehti hai ke "
     "sirf woh technique use karo jo problem par naturally fit ho — is optimization "
     "task par Hill Climbing aur Genetic Algorithm course ke named topics hain, "
     "isi liye unhein choose kiya. Zabardasti graph search lagana ghalat "
     "formalization hoti."),
    ("Q2. Teeno algorithms mein se kaun sa best hai?",
     "Is space par Exhaustive — kyunki N=16 hai: 16 evaluations mein guaranteed "
     "optimum. Hill Climbing 19 mein de sakta hai lekin local optimum par atak "
     "sakta hai; GA 104 evaluations leta hai aur probabilistic hai. Rule yaad "
     "rakhein: N chhota ho to brute force, N bara aur landscape smooth ho to hill "
     "climbing, landscape rugged ho to GA. 'Best' algorithm space ke size par "
     "depend karta hai, fashion par nahi."),
    ("Q3. Time complexity kaise badalti agar koi doosra algorithm lagate?",
     "Exhaustive O(N) — N barhne par linear, aur jab N=10⁶ ho to impossible. Hill "
     "Climbing O(S × q) — steps × neighbors, memory halki hai lekin guarantee "
     "nahi. GA O(G × P) — generations × population. Agar score real GPU run ho to "
     "asal wall-clock complexity score calls se zyada benchmark time se tay hoti "
     "hai — har evaluation ek poori training run ban sakta hai. DDP wali side par "
     "ring all-reduce O(2(P−1)/P × S) hai per step, jahan P = processes aur "
     "S = gradient bytes."),
    ("Q4. Limitations kya hain?",
     "Chhe bari baatein: (1) score synthetic hai, real GPU time nahi — koi speedup "
     "claim nahi; (2) space sirf 16 states — scalability prove nahi hoti; (3) hill "
     "local optimum par atak sakta, GA probabilistic hai, sirf exhaustive exact "
     "hai; (4) DDP chhote model par slower nikla — 30.82s vs 22.72s; (5) frontend "
     "illustrative hai, live Python process connected nahi; (6) scope MNIST, 3 "
     "epochs, single node, ≤ 2 GPUs."),
    ("Q5. Scale-up kaise hoga?",
     "Search side: proxy ko real measured epoch times se replace karna (k repeats, "
     "median, same hardware), space barhana — lr, epochs, precision jodh kar N = 16 "
     "se 10⁶ — configurations ko parallel mein evaluate karna, aur agle algorithms "
     "jaise simulated annealing aur Bayesian optimization. Training side: zyada "
     "ranks aur multi-node torchrun, bade models (README khud kehta hai model size "
     "barhne par DDP + AMP significant acceleration deta hai), FSDP/ZeRO memory ke "
     "liye, aur torch.profiler se real traces."),
    ("Q6. Isay market mein kaise la sakte hain?",
     "Ye abhi academic prototype hai. Product banane ke liye chahiye: safe "
     "experiment runner, real benchmark database runs aur confidence intervals "
     "ke saath, hardware/environment metadata, monitoring aur failure recovery, "
     "multi-user security aur audit logs, aur cost/energy tracking. Har "
     "recommendation ko reproducible experiment se validate karna hoga, aur "
     "automatic resource changes se pehle human approval zaroori hai. Ek line mein: "
     "aap hardware aur budget do, ye best configuration evidence ke saath wapas "
     "de."),
    ("Q7. DDP 'distributed' hai phir bhi slower kyun?",
     "Teen wajah: effective batch 64 ho gaya (32 × 2) jabke lr fix 1e-4 thi; chhote "
     "model mein compute communication ko hide nahi kar pata — 236 ms forward vs "
     "164 ms reduce; aur is workload par communication overhead dominant ho gaya. "
     "README bhi yahi kehti hai — chhote models par farq marginal hai, model size "
     "barhne par DDP + AMP significant acceleration deta hai."),
    ("Q8. Synthetic score ko real performance kaise badlenge?",
     "Har configuration par same model, dataset, GPU, seed aur warm-up ke saath k "
     "multiple epoch times chahiye (median lena chahiye), phir proxy_score() ko "
     "measured function se replace karna hoga — baaki teen algorithms waise ke "
     "waise chalte rahenge. Tab hi koi speedup claim valid hoga."),
    ("Q9. GA do baar chalao to result same kyun aata hai?",
     "Kyunke random.Random(7) fixed seed se shuru hota hai — poori sequence "
     "deterministic hai. Unit test yehi prove karta hai: do calls identical Result "
     "return karti hain. Viva demo mein yeh zaroori hai ke live run fail na ho."),
    ("Q10. Aap yeh project khud samajhte hain ya AI tools ne likha?",
     "Code chal ke dekh lijiye: teeno algorithms ka output, evaluation counts aur "
     "tests yahin is workspace se nikle hain. Har line samajh ke bani hai — state "
     "space, neighborhood, crossover, seed — aur har number ka source code mein "
     "record hai. Demo mein khud commands chala kar dikhayenge."),
]

for q, a in qa:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(q)
    set_font(r, HEAD_FONT, 9.8, VIOLET, bold=True)
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(4)
    p2.paragraph_format.line_spacing = 1.13
    r2 = p2.add_run(a)
    set_font(r2, BODY_FONT, 9.5, INK)

# ------------------------------------------------------------- callout
call = doc.add_table(rows=1, cols=1)
call.autofit = False
call.columns[0].width = Inches(CONTENT_W)
kc = call.cell(0, 0)
kc.width = Inches(CONTENT_W)
shade_cell(kc, "F6F8EC")
cell_margins(kc, top=130, start=180, bottom=130, end=180)
table_borders(call, color=OLIVE_L, sz="6")
p = kc.paragraphs[0]
p.paragraph_format.space_after = Pt(3)
r = p.add_run("EK ZAROORI LINE — HAR DEMO MEIN")
set_font(r, MONO_FONT, 7.6, OLIVE, spacing=1.3)
p = kc.add_paragraph()
p.paragraph_format.line_spacing = 1.15
r = p.add_run(
    "“Score synthetic proxy hai — algorithm compare karne ke liye banaya gaya "
    "hai, asal GPU time nahi. Real performance claim se pehle measured epoch "
    "times chahiye.”  Is sentence ko yaad rakhein; examiner khud poochega aur "
    "aap pehle hi dekh denge.")
set_font(r, BODY_FONT, 9.3, INK, italic=True)

doc.save(OUT)
print("wrote", OUT)
