"""
Chart + diagram generator for the GridConv deliverables.

Design rule: every diagram is laid out on an explicit coordinate grid with an
aspect-locked axis, so 1 unit on x equals 1 unit on y. Shapes never distort and
nothing can collide, because the header and footer bands are reserved up front.

DATA HONESTY
------------
Only four numbers in this whole project are measured, and all four come from
README.md:

    baseline : 91.55 %   22.72 s
    DDP+AMP  : 89.21 %   30.82 s

Everything else — curves, latency breakdown, utilisation, the fp16/fp32 split —
is ILLUSTRATIVE and is labelled as such on the canvas itself.
"""

from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Wedge
from matplotlib.path import Path as MPath
import matplotlib.patches as mpatches

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palette
BG = "#0B0D12"
PANEL = "#141722"
PANEL_2 = "#1B1F2C"
INK = "#EEF0F6"
SOFT = "#C8CCDA"
MUTED = "#8B91A6"
QUIET = "#5F6579"
LINE = "#232838"
LIME = "#D6F36A"
VIOLET = "#A99CFF"
CYAN = "#6EE7E0"
AMBER = "#F0C46A"
ROSE = "#FF8F7A"
GREEN = "#7EE0A3"

BARE = False      # when True, the figure renders without its own header band
SUFFIX = ""       # filename suffix for the bare variants

SANS = "DejaVu Sans"
MONO = "DejaVu Sans Mono"
K = 0.124  # inches per grid unit


def canvas(gw, gh):
    """Blank aspect-locked canvas of gw x gh grid units."""
    fig = plt.figure(figsize=(gw * K, gh * K), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, gw)
    ax.set_ylim(0, gh)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor(BG)
    return fig, ax


BARE_CROP_UNITS = 6.6   # header band reserved by header(); never drawn into


def save(fig, name):
    if SUFFIX:
        name = name.replace(".png", f"{SUFFIX}.png")
    p = OUT / name
    if BARE:
        # The header band is reserved space that content never uses, so trimming
        # it off the top is lossless — it cannot clip a shape.
        import io
        from PIL import Image
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, facecolor=BG)
        buf.seek(0)
        im = Image.open(buf)
        gh_units = (fig.get_size_inches()[1]) / K
        cut = int(round(im.height * BARE_CROP_UNITS / gh_units))
        im = im.crop((0, cut, im.width, im.height))
        im.save(p)
    else:
        fig.savefig(p, dpi=200, facecolor=BG)
    plt.close(fig)
    print("  wrote", p.name)


def header(ax, gw, gh, kicker, title, sub=None):
    """Reserved header band at the very top of the canvas."""
    if BARE:
        return
    ax.text(0.0, gh - 0.9, kicker, fontsize=7.6, color=QUIET, family=MONO, va="top")
    ax.text(0.0, gh - 4.3, title, fontsize=13.5, color=INK, family=SANS,
            fontweight="bold", va="top")
    if sub:
        ax.text(0.0, gh - 7.9, sub, fontsize=8.4, color=MUTED, family=SANS, va="top")


def footnote(ax, gw, text, y=0.9):
    ax.text(0.0, y, text, fontsize=7.2, color=QUIET, family=MONO, va="bottom")


def box(ax, x, y, w, h, edge=None, fill=PANEL, alpha=0.0, lw=1.3, r=0.7, z=3):
    """Rounded panel. r is in grid units and stays visually consistent."""
    kw = dict(boxstyle=f"round,pad=0,rounding_size={r}", facecolor=PANEL_2 if fill is None else fill,
              edgecolor=edge if edge else "none", lw=lw, zorder=z)
    ax.add_patch(FancyBboxPatch((x, y), w, h, **kw))
    if edge and alpha:
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle=f"round,pad=0,rounding_size={r}",
                                    facecolor=edge, alpha=alpha, lw=0, zorder=z - 1))


def arrow(ax, p1, p2, col=QUIET, lw=1.2, ms=10, style="-|>", rad=0.0, z=4):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=ms,
                                 color=col, lw=lw, zorder=z,
                                 connectionstyle=f"arc3,rad={rad}"))


# ======================================================================
# 1 · the measured results
# ======================================================================
def chart_results():
    GW, GH = 100, 40
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "REFERENCE OUTPUTS  ·  transcribed from README.md",
           "The only measured results in the project",
           "Everything else in these documents is illustrative and says so.")

    panels = [
        dict(x=0.8, w=47.4, title="Test accuracy", vals=[91.55, 89.21],
             lo=84, hi=94.5, better="higher is better", fmt="{:.2f}%"),
        dict(x=51.8, w=47.4, title="Wall-clock duration", vals=[22.72, 30.82],
             lo=0, hi=36, better="lower is better", fmt="{:.2f} s"),
    ]
    labels = [("Baseline", "1 GPU · FP32"), ("DDP + AMP", "2 procs · NCCL")]
    cols = [VIOLET, LIME]

    for p in panels:
        x0, w = p["x"], p["w"]
        fy, fh = 1.4, 27.6
        ax.add_patch(Rectangle((x0, fy), w, fh, facecolor=PANEL,
                               edgecolor=LINE, lw=1.0, zorder=1))
        ax.text(x0 + 2.4, fy + fh - 2.6, p["title"], fontsize=10.0, color=INK,
                fontweight="bold", family=SANS, va="center", zorder=4)
        ax.text(x0 + w - 2.4, fy + fh - 2.6, p["better"], fontsize=6.4, color=QUIET,
                family=MONO, va="center", ha="right", zorder=4)

        bot, top = 6.2, 22.4
        ph = top - bot
        for i in range(5):
            gy = bot + ph * i / 4
            ax.plot([x0 + 2.4, x0 + w - 2.4], [gy, gy], color=LINE, lw=0.8, zorder=2)
            ax.text(x0 + 3.2, gy + 0.85, f"{p['lo'] + (p['hi'] - p['lo']) * i / 4:.0f}",
                    fontsize=6.0, color=QUIET, family=MONO, ha="left", va="center")

        bw = 9.0
        gap = 7.0
        start = x0 + (w - (2 * bw + gap)) / 2
        for i, (v, c, lab) in enumerate(zip(p["vals"], cols, labels)):
            bx = start + i * (bw + gap)
            bh = max(1.6, ph * (v - p["lo"]) / (p["hi"] - p["lo"]))
            ax.add_patch(Rectangle((bx, bot), bw, bh, facecolor=c, alpha=0.95,
                                   edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((bx, bot), bw, 0.30, facecolor="#FFFFFF",
                                   alpha=0.4, edgecolor="none", zorder=4))
            # value inside the bar head: no collision with anything
            ax.text(bx + bw / 2, bot + bh - 2.1, p["fmt"].format(v), fontsize=11.4,
                    color="#12141A", fontweight="bold", family=MONO,
                    ha="center", va="center", zorder=5)
            ax.text(bx + bw / 2, fy + 3.6, lab[0], fontsize=7.6, color=SOFT,
                    ha="center", va="center", zorder=5)
            ax.text(bx + bw / 2, fy + 1.9, lab[1], fontsize=6.2, color=QUIET,
                    family=MONO, ha="center", va="center", zorder=5)

    footnote(ax, GW, "MNIST · ConvNet · 3 epochs · batch 32/process · SGD lr 1e-4   —   "
                     "one machine, no seed sweep, no repeat trials: not a benchmark.", y=0.4)
    save(fig, "01-results.png")


# ======================================================================
# 2 · architecture
# ======================================================================
def chart_architecture():
    GW, GH = 100, 34
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "MODEL  ·  identical in origin_main.py and ddp_main.py",
           "ConvNet — 1 578 826 parameters",
           "MNIST 28×28×1 in, 10 logits out. DDP and AMP add no layers.")

    blocks = [
        ("Input", "28×28×1", "1×28×28", VIOLET),
        ("Conv1", "5×5·16 p2", "16×28×28", CYAN),
        ("MaxPool", "2×2 / 2", "16×14×14", QUIET),
        ("Conv2", "5×5·32 p2", "32×14×14", CYAN),
        ("MaxPool", "2×2 / 2", "32×7×7", QUIET),
        ("Flatten", "—", "1 568", QUIET),
        ("Linear", "1568→10", "10", LIME),
        ("Loss", "CrossEnt", "10 probs", LIME),
    ]
    n = len(blocks)
    bw, gap = 10.4, 2.2
    total = n * bw + (n - 1) * gap
    x_start = (GW - total) / 2
    y, bh = 9.4, 13.2

    for i, (name, sub, shape, col) in enumerate(blocks):
        x = x_start + i * (bw + gap)
        box(ax, x, y, bw, bh, edge=col, fill=PANEL, alpha=0.09, lw=1.4)
        ax.text(x + bw / 2, y + bh - 2.6, name, fontsize=9.6, color=INK,
                fontweight="bold", ha="center", va="center", zorder=4)
        ax.text(x + bw / 2, y + bh - 6.2, sub, fontsize=6.6, color=MUTED,
                family=MONO, ha="center", va="center", zorder=4)
        ax.text(x + bw / 2, y + 2.2, shape, fontsize=7.2, color=SOFT,
                family=MONO, ha="center", va="center", zorder=4)
        if i < n - 1:
            arrow(ax, (x + bw + 0.2, y + bh / 2), (x + bw + gap - 0.2, y + bh / 2),
                  col=QUIET, lw=1.0, ms=8)

    # BN/ReLU chips for the two conv blocks
    for i in (1, 3):
        x = x_start + i * (bw + gap)
        ax.add_patch(Rectangle((x + 0.9, y - 4.0), bw - 1.8, 2.5,
                               facecolor=VIOLET, alpha=0.16, edgecolor="none", zorder=3))
        ax.text(x + bw / 2, y - 2.75, "BN · ReLU", fontsize=6.4, color=VIOLET,
                family=MONO, ha="center", va="center", zorder=4)

    footnote(ax, GW, "Conv2d 5×5 → BatchNorm2d → ReLU → MaxPool2d 2×2 → Flatten → "
                     "Linear(1568, 10) → CrossEntropyLoss")
    save(fig, "02-architecture.png")


# ======================================================================
# 3 · topology
# ======================================================================
def chart_topology():
    GW, GH = 100, 54
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "TOPOLOGY  ·  from ddp_main.py",
           "Two replicas, one process group",
           "nccl · MASTER_PORT 19198 · world_size = device_count()")

    # ---- control plane
    cx, cw, cy, chh = 32.0, 40.0, 40.0, 7.6
    box(ax, cx, cy, cw, chh, edge=LINE, fill=PANEL, lw=1.1)
    ax.text(cx + cw / 2, cy + chh - 2.4, "Process group  ·  NCCL", fontsize=9.8,
            color=INK, fontweight="bold", ha="center", va="center", zorder=4)
    ax.text(cx + cw / 2, cy + chh - 5.4, "init_process_group(backend='nccl', init_method='env://')",
            fontsize=6.2, color=MUTED, family=MONO, ha="center", va="center", zorder=4)

    # ---- GPU cards
    for x, col, rank, dev, role in ((3.0, LIME, "0", "cuda:0", "coordinator"),
                                    (64.0, VIOLET, "1", "cuda:1", "worker")):
        box(ax, x, 17.0, 33.0, 16.0, edge=col, fill=PANEL, alpha=0.09, lw=1.7)
        ax.text(x + 16.5, 29.8, f"RANK {rank}", fontsize=8.2, color=col,
                fontweight="bold", family=MONO, ha="center", va="center", zorder=4)
        ax.text(x + 16.5, 25.8, dev, fontsize=12.0, color=INK, fontweight="bold",
                ha="center", va="center", zorder=4)
        ax.text(x + 16.5, 22.2, role, fontsize=7.2, color=MUTED, ha="center",
                va="center", zorder=4)
        ax.text(x + 16.5, 19.4, "30 000 images", fontsize=6.8, color=SOFT,
                family=MONO, ha="center", va="center", zorder=4)
        # stub up to the control bus
        mid = x + 16.5
        ax.plot([mid, mid], [33.0, 36.4], color=LINE, lw=1.0, zorder=1)

    # ---- control bus into the process group
    ax.plot([19.5, 80.5], [36.4, 36.4], color=LINE, lw=1.0, zorder=1)
    ax.plot([52.0, 52.0], [36.4, 40.0], color=LINE, lw=1.0, zorder=1)
    ax.add_patch(Circle((52.0, 36.4), 0.38, facecolor=QUIET, edgecolor="none", zorder=3))

    # ---- two sync channels
    for h, col, lbl in ((6.4, CYAN, "all-reduce  →  gradients"),
                        (11.8, VIOLET, "SyncBatchNorm  →  running stats")):
        verts = [(36.4, 24.0), (50.0, 24.0 + h), (63.6, 24.0)]
        ax.add_patch(mpatches.PathPatch(MPath(verts, [MPath.MOVETO, MPath.CURVE3, MPath.CURVE3]),
                                        fill=False, edgecolor=col, lw=1.4,
                                        linestyle=(0, (4, 3)), alpha=0.9, zorder=4))
        # label parked well clear of the arc apex
        ax.text(50.0, 24.0 + h + 2.2, lbl, fontsize=6.8, color=col, family=MONO,
                ha="center", va="bottom", zorder=5)
        arrow(ax, (55.4, 24.0 + h * 0.60), (59.4, 24.0 + h * 0.38),
              col=col, lw=1.0, ms=8)

    # ---- data plane
    ax.text(50.0, 12.6, "MNIST train 60 000  →  DistributedSampler  →  two disjoint shards",
            fontsize=7.4, color=MUTED, ha="center", va="center", zorder=4)
    ax.add_patch(Rectangle((22.0, 6.0), 56.0, 3.4, facecolor=VIOLET, alpha=0.13,
                           edgecolor="none", zorder=3))
    ax.text(50.0, 7.7, "set_epoch(epoch)  →  a new permutation every epoch",
            fontsize=7.2, color=VIOLET, family=MONO, ha="center", va="center", zorder=4)

    footnote(ax, GW, "dist.destroy_process_group() runs once the loop ends — the mirror "
                     "image of init_process_group.", y=0.5)
    save(fig, "03-topology.png")


# ======================================================================
# 4 · step pipeline
# ======================================================================
def chart_pipeline():
    GW, GH = 100, 34
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "RUNTIME  ·  schematic breakdown",
           "Where the time goes",
           "Illustrative proportions — init runs once, the rest repeats every batch. "
           "No profiler trace ships with the repo.")

    stages = [
        ("init_process_group", 118, VIOLET),
        ("set_epoch", 42, CYAN),
        ("forward · autocast", 236, LIME),
        ("backward · scaled", 388, AMBER),
        ("all-reduce", 164, ROSE),
        ("step / update", 88, GREEN),
    ]
    total = sum(s[1] for s in stages)

    # stacked bar
    bx, bw = 2.0, 96.0
    by, bh = 16.0, 4.6
    ax.add_patch(Rectangle((bx, by), bw, bh, facecolor=PANEL_2, edgecolor="none", zorder=1))
    x = bx
    for name, ms, col in stages:
        w = bw * ms / total
        ax.add_patch(Rectangle((x, by), w, bh, facecolor=col, alpha=0.95,
                               edgecolor=BG, lw=0.8, zorder=3))
        x += w

    # legend grid, 3 columns x 2 rows, each cell shows swatch + name + ms
    cols_n, rows_n = 3, 2
    cw, ch = 32.0, 6.0
    x0, y0 = 2.0, 9.6
    for i, (name, ms, col) in enumerate(stages):
        r, c = divmod(i, cols_n)
        cx = x0 + c * cw
        cy = y0 - r * ch
        ax.add_patch(Rectangle((cx, cy + 0.55), 1.8, 1.8, facecolor=col, alpha=0.95,
                               edgecolor="none", zorder=4))
        ax.text(cx + 3.0, cy + 1.45, name, fontsize=7.4, color=SOFT, va="center", zorder=4)
        ax.text(cx + cw - 2.0, cy + 1.45, f"{ms} ms", fontsize=7.4, color=col,
                family=MONO, ha="right", va="center", zorder=4)
        ax.text(cx + cw - 2.0, cy + 1.45, f"{ms} ms", fontsize=7.4, color=col,
                family=MONO, ha="right", va="center", zorder=4)

    ax.text(2.0, 23.2, f"≈ {total} ms per step  ·  recomputed for every batch",
            fontsize=9.0, color=INK, fontweight="bold", family=MONO,
            ha="left", va="center")
    ax.text(2.0, 13.0, "autocast shrinks the forward matmuls  ·  all-reduce is the DDP tax",
            fontsize=7.2, color=QUIET, family=MONO, ha="left", va="center")

    footnote(ax, GW, "Derived from the code path in ddp_main.py — not a measured profile.")
    save(fig, "04-pipeline.png")


# ======================================================================
# 5 · precision
# ======================================================================
def chart_precision():
    GW, GH = 100, 40
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "AUTOMATIC MIXED PRECISION",
           "autocast + GradScaler",
           "FP16 where it pays, FP32 where it must.")

    # donut
    dcx, dcy, r = 16.0, 19.0, 8.6
    ax.add_patch(Wedge((dcx, dcy), r, 0, 360, width=2.6, facecolor=LINE, lw=0, zorder=2))
    ax.add_patch(Wedge((dcx, dcy), r, 90, 90 + 360 * 0.82, width=2.6,
                       facecolor=LIME, lw=0, zorder=3))
    ax.add_patch(Wedge((dcx, dcy), r, 90 + 360 * 0.82, 450, width=2.6,
                       facecolor=VIOLET, lw=0, zorder=3))
    ax.text(dcx, dcy + 1.0, "82 / 18", fontsize=13.5, color=INK, fontweight="bold",
            family=MONO, ha="center", va="center", zorder=4)
    ax.text(dcx, dcy - 3.2, "fp16 : fp32", fontsize=7.2, color=MUTED, family=MONO,
            ha="center", va="center", zorder=4)
    ax.text(dcx, dcy - 11.6, "illustrative split", fontsize=6.6, color=QUIET,
            family=MONO, ha="center", va="center")

    # policy table
    rows = [
        ("conv / matmul", "fp16", LIME),
        ("BatchNorm", "fp32", VIOLET),
        ("CrossEntropyLoss", "fp32", VIOLET),
        ("master weights", "fp32", VIOLET),
        ("gradients", "scaled → unscaled", AMBER),
    ]
    tx, tw = 38.0, 60.0
    ty = 26.6
    ax.text(tx, ty + 3.2, "PRECISION POLICY", fontsize=7.2, color=QUIET, family=MONO)
    for i, (name, prec, col) in enumerate(rows):
        y = ty - i * 5.6
        ax.add_patch(Rectangle((tx, y - 1.0), tw, 0.18, facecolor=LINE, edgecolor="none"))
        ax.add_patch(Circle((tx + 1.2, y + 1.6), 0.85, facecolor=col, edgecolor="none", zorder=4))
        ax.text(tx + 3.6, y + 1.6, name, fontsize=8.6, color=SOFT, va="center", zorder=4)
        ax.text(tx + tw, y + 1.6, prec, fontsize=7.4, color=col, family=MONO,
                ha="right", va="center", zorder=4)

    footnote(ax, GW, "PyTorch picks precision per operator. Nothing in this table is logged "
                     "by the demo — it describes the documented autocast policy.")
    save(fig, "05-precision.png")


# ======================================================================
# 6 · interface map
# ======================================================================
def chart_interface():
    GW, GH = 100, 58
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "INTERFACE MAP  ·  schematic of the live layout, not a screenshot",
           "Parallax — the running front end",
           "parallax-gridconv.vercel.app · React 18 · three.js · Vercel")

    # ---- browser shell
    bx, by, bw = 0.8, 1.4, 98.4
    b_top = 43.6
    ax.add_patch(Rectangle((bx, by), bw, b_top - by, facecolor=BG,
                           edgecolor=LINE, lw=1.1, zorder=1))
    ax.add_patch(Rectangle((bx, b_top - 3.6), bw, 3.6, facecolor=PANEL,
                           edgecolor="none", zorder=2))
    ax.plot([bx, bx + bw], [b_top - 3.6, b_top - 3.6], color=LINE, lw=0.9, zorder=3)
    for i, c in enumerate((ROSE, AMBER, GREEN)):
        ax.add_patch(Circle((bx + 2.4 + i * 2.1, b_top - 1.8), 0.5,
                            facecolor=c, alpha=0.85, edgecolor="none", zorder=4))
    ax.add_patch(Rectangle((bx + 10.5, b_top - 2.8), 38.0, 2.0, facecolor=PANEL_2,
                           edgecolor="none", zorder=3))
    ax.text(bx + 29.5, b_top - 1.8, "parallax-gridconv.vercel.app", fontsize=6.0,
            color=MUTED, family=MONO, ha="center", va="center", zorder=4)

    # ---- sidebar
    sbx, sby = bx + 0.7, by + 0.7
    sbh = (b_top - 3.6) - sby - 0.25
    sbw = 15.8
    ax.add_patch(Rectangle((sbx, sby), sbw, sbh, facecolor="#0D0F16",
                           edgecolor="none", zorder=2))
    ax.add_patch(Circle((sbx + 3.2, sby + sbh - 3.2), 1.25, facecolor=LIME,
                        alpha=0.92, edgecolor="none", zorder=4))
    ax.text(sbx + 5.6, sby + sbh - 3.2, "parallax", fontsize=7.6, color=INK,
            va="center", fontweight="bold", zorder=4)
    ax.text(sbx + 5.6, sby + sbh - 5.6, "distributed lab", fontsize=5.2, color=QUIET,
            va="center", family=MONO, zorder=4)
    for i, (lbl, on) in enumerate((("Overview", True), ("Experiments", False),
                                   ("GPU cluster", False), ("Project guide", False))):
        y = sby + sbh - 10.6 - i * 4.9
        if on:
            ax.add_patch(FancyBboxPatch((sbx + 1.0, y - 1.7), 13.2, 3.5,
                                        boxstyle="round,pad=0,rounding_size=0.42",
                                        facecolor=LIME, alpha=0.14, edgecolor=LIME,
                                        lw=0.6, zorder=3))
        ax.add_patch(Circle((sbx + 2.9, y), 0.55, facecolor=LIME if on else QUIET,
                            alpha=0.95 if on else 0.5, edgecolor="none", zorder=4))
        ax.text(sbx + 4.7, y, lbl, fontsize=6.2, color=INK if on else MUTED,
                va="center", zorder=4)

    # ---- content column
    cx0, cx1 = 18.2, 98.4

    # hero band 26.2 .. 41.2
    hx, hy, hw, hh = cx0 + 0.6, 24.8, cx1 - cx0 - 1.2, 14.0
    ax.add_patch(FancyBboxPatch((hx, hy), hw, hh,
                                boxstyle="round,pad=0,rounding_size=0.7",
                                facecolor="#0A1020", edgecolor=LINE, lw=0.9, zorder=2))
    ax.text(hx + 2.0, hy + hh - 2.3, "PYTORCH · DISTRIBUTEDDATAPARALLEL · AMP",
            fontsize=5.0, color=QUIET, family=MONO, va="center", zorder=4)
    ax.text(hx + 2.0, hy + hh - 5.9, "See the gradient", fontsize=11.6, color=INK,
            fontweight="bold", va="center", zorder=4)
    ax.text(hx + 2.0, hy + hh - 9.1, "travel.", fontsize=11.6, color=LIME,
            fontweight="bold", va="center", zorder=4)
    ax.add_patch(FancyBboxPatch((hx + 2.0, hy + 1.3), 12.6, 2.5,
                                boxstyle="round,pad=0,rounding_size=0.38",
                                facecolor=LIME, edgecolor="none", zorder=4))
    ax.text(hx + 8.3, hy + 2.55, "Open experiment", fontsize=5.2, color="#1D2410",
            ha="center", va="center", fontweight="bold", zorder=5)

    # mini 3D scene, fully inside the hero band
    rcx, rcy = hx + hw - 17.5, hy + hh / 2
    for rad, a in ((7.0, 0.15), (5.4, 0.12), (3.9, 0.09)):
        ax.add_patch(Circle((rcx, rcy), rad, facecolor="none", edgecolor=VIOLET,
                            lw=0.6, alpha=a, zorder=3))
    r1x, r2x = rcx - 7.0, rcx + 7.0
    for rx, col in ((r1x, LIME), (r2x, VIOLET)):
        ax.add_patch(FancyBboxPatch((rx - 2.1, rcy - 3.6), 4.2, 7.2,
                                    boxstyle="round,pad=0,rounding_size=0.45",
                                    facecolor="#101319", edgecolor=col, lw=0.9, zorder=4))
    rng = np.random.default_rng(7)
    span = (r2x - 2.1) - (r1x + 2.1)
    for k, col in enumerate((CYAN, LIME, VIOLET)):
        ts = np.linspace(0, 1, 60)
        ax.plot(r1x + 2.1 + ts * span,
                rcy + np.sin(ts * np.pi) * (1.7 + k * 0.9),
                color=col, lw=0.6, alpha=0.5, zorder=4)
    for _ in range(24):
        t = rng.random()
        ax.add_patch(Circle((r1x + 2.1 + t * span,
                             rcy + np.sin(t * np.pi) * (1.7 + rng.integers(0, 3) * 0.9)),
                            0.16, facecolor=LIME, alpha=0.9, edgecolor="none", zorder=5))
    ax.text(rcx, hy + 0.9, "WebGL hero · pointer-parallax", fontsize=4.8,
            color=QUIET, ha="center", family=MONO, zorder=4)

    # ---- metric cards 16.6 .. 24.6
    cw = (cx1 - cx0 - 1.2 - 3 * 0.9) / 4
    for i, (lbl, val, col) in enumerate((
        ("Latest accuracy", "89.21%", VIOLET),
        ("Reference duration", "30.82 s", INK),
        ("Training mode", "DDP + AMP", GREEN),
        ("Worker processes", "02", AMBER),
    )):
        x = cx0 + 0.6 + i * (cw + 0.9)
        ax.add_patch(FancyBboxPatch((x, 15.2), cw, 8.2,
                                    boxstyle="round,pad=0,rounding_size=0.45",
                                    facecolor=PANEL, edgecolor=LINE, lw=0.8, zorder=2))
        ax.text(x + 1.3, 21.2, lbl, fontsize=5.2, color=MUTED, family=MONO, zorder=4)
        ax.text(x + 1.3, 17.6, val, fontsize=8.8, color=col, fontweight="bold",
                family=MONO, zorder=4)

    # ---- bottom row: chart + rail  2.6 .. 14.8
    chx, chy, chw, chh = cx0 + 0.6, 2.6, 47.0, 11.6
    ax.add_patch(FancyBboxPatch((chx, chy), chw, chh,
                                boxstyle="round,pad=0,rounding_size=0.45",
                                facecolor=PANEL, edgecolor=LINE, lw=0.8, zorder=2))
    ax.text(chx + 1.3, chy + chh - 1.7, "Training dynamics", fontsize=5.8,
            color=INK, fontweight="bold", zorder=4)
    for gy in (2.2, 4.0):
        ax.plot([chx + 1.5, chx + chw - 1.5], [chy + gy, chy + gy], color=LINE,
                lw=0.5, zorder=3)
    ts = np.linspace(0, 1, 120)
    for col, ls, amp in ((LIME, "-", 5.2), (VIOLET, (0, (3, 2)), 4.2)):
        ax.plot(chx + 1.6 + ts * (chw - 3.2),
                chy + 6.8 - (1 - np.exp(-ts * 2.8)) * amp,
                color=col, lw=0.9, linestyle=ls, alpha=0.9, zorder=4)

    rx0 = cx0 + 0.6 + 47.0 + 0.9
    rw = cx1 - rx0 - 0.6
    ax.add_patch(FancyBboxPatch((rx0, chy), rw, chh,
                                boxstyle="round,pad=0,rounding_size=0.45",
                                facecolor=PANEL, edgecolor=LINE, lw=0.8, zorder=2))
    ax.text(rx0 + 1.3, chy + chh - 1.7, "Run health", fontsize=5.8, color=INK,
            fontweight="bold", zorder=4)
    ax.add_patch(FancyBboxPatch((rx0 + 1.3, chy + chh - 4.0), rw - 2.6, 1.2,
                                boxstyle="round,pad=0,rounding_size=0.45",
                                facecolor=LIME, edgecolor="none", alpha=0.9, zorder=4))
    for i, (lbl, col) in enumerate((("fp16", LIME), ("fp32", VIOLET), ("sync", CYAN))):
        gx = rx0 + 5.4 + i * 8.0
        ax.add_patch(Circle((gx, chy + 4.6), 1.9, facecolor="none", edgecolor=col,
                            lw=1.0, alpha=0.8, zorder=4))
        ax.text(gx, chy + 4.6, lbl, fontsize=4.2, color=MUTED, ha="center",
                va="center", zorder=5)
    ax.text(rx0 + 1.3, chy + 1.3, "GradScaler 65536 · SyncBN on", fontsize=4.6,
            color=QUIET, family=MONO, zorder=4)

    save(fig, "06-interface.png")


# ======================================================================
# 7 · should you reach for DDP?
# ======================================================================
def chart_decision():
    GW, GH = 100, 46
    fig, ax = canvas(GW, GH)
    header(ax, GW, GH, "GUIDANCE  ·  synthesised from the README's own caveats",
           "Should this run use DDP?",
           "Communication has to cost less than the compute it saves.")

    def node(x, y, w, h, title, sub, col, filled=False):
        box(ax, x, y, w, h, edge=col, fill=PANEL, alpha=0.10, lw=1.4)
        ax.text(x + w / 2, y + h / 2 + 1.5, title, fontsize=8.4, color=INK,
                fontweight="bold", ha="center", va="center", zorder=4)
        ax.text(x + w / 2, y + h / 2 - 2.1, sub, fontsize=6.6, color=col,
                family=MONO, ha="center", va="center", zorder=4)

    node(1.0, 18.0, 22.0, 9.5, "Fit on one GPU?", "memory is the limit", VIOLET)
    node(39.0, 25.0, 22.0, 9.5, "No → use DDP", "shard the batch", LIME)
    node(39.0, 6.0, 22.0, 9.5, "Yes → single GPU", "skip the group", QUIET)
    node(76.0, 25.0, 22.0, 9.5, "comms < compute?", "measure it", CYAN)
    node(76.0, 6.0, 22.0, 9.5, "overhead wins", "this MNIST run", ROSE)

    arrow(ax, (23.4, 25.8), (38.6, 29.8), col=SOFT, lw=1.2, ms=10, rad=-0.12)
    arrow(ax, (23.4, 19.7), (38.6, 10.8), col=SOFT, lw=1.2, ms=10, rad=0.12)
    ax.text(30.4, 29.2, "no", fontsize=6.8, color=SOFT, family=MONO, ha="center")
    ax.text(30.4, 14.6, "yes", fontsize=6.8, color=SOFT, family=MONO, ha="center")

    arrow(ax, (61.4, 30.0), (75.6, 30.0), col=CYAN, lw=1.2, ms=10)
    arrow(ax, (61.4, 10.6), (75.6, 10.6), col=QUIET, lw=1.2, ms=10)
    ax.text(68.5, 31.4, "then", fontsize=6.8, color=CYAN, family=MONO, ha="center")
    ax.text(68.5, 12.0, "e.g.", fontsize=6.8, color=QUIET, family=MONO, ha="center")

    footnote(ax, GW, "On this ConvNet, 2 replicas doubled the effective batch to 64 while "
                     "all-reduce consumed more time than the parallel forward saved.")
    save(fig, "07-decision.png")




# ======================================================================
# 8 · cover artwork
# ======================================================================
def chart_cover():
    GW, GH = 100, 56
    fig, ax = canvas(GW, GH)
    rng = np.random.default_rng(11)

    # perspective grid floor
    for i in range(26):
        y = 1.0 + i * 0.95
        a = 0.16 * (1 - i / 27)
        ax.plot([0, GW], [y, y], color=CYAN, lw=0.45, alpha=a, zorder=1)
    for i in range(-16, 30):
        x0 = i * 5.0
        ax.plot([x0, x0 + 26], [0, 15], color=CYAN, lw=0.4, alpha=0.055, zorder=1)

    # orbit rings
    for rad, a, col in ((26, 0.16, VIOLET), (21, 0.12, LIME), (16, 0.10, CYAN)):
        t = np.linspace(0, 2 * np.pi, 400)
        ax.plot(72 + np.cos(t) * rad, 30 + np.sin(t) * rad * 0.62,
                color=col, lw=0.6, alpha=a, zorder=2)

    # the two replicas, floating right
    for cx, col in ((70.0, LIME), (90.0, VIOLET)):
        ax.add_patch(FancyBboxPatch((cx - 2.4, 26.0), 4.8, 9.4,
                                    boxstyle="round,pad=0,rounding_size=0.45",
                                    facecolor="#0D1017", edgecolor=col, lw=1.1,
                                    alpha=0.95, zorder=4))
        for gy in range(4):
            for gx in range(2):
                ax.add_patch(Rectangle((cx - 1.5 + gx * 1.6, 27.4 + gy * 1.9), 1.2, 1.4,
                                       facecolor=col, alpha=0.22 + 0.1 * rng.random(),
                                       edgecolor="none", zorder=5))

    # arcs + packets
    for k, col in enumerate((CYAN, LIME, VIOLET)):
        ts = np.linspace(0, 1, 120)
        ax.plot(64.4 + ts * 15.2, 30.7 + np.sin(ts * np.pi) * (3.2 + k * 1.5),
                color=col, lw=0.9, alpha=0.5, zorder=5)
    for _ in range(70):
        t = rng.random()
        k = rng.integers(0, 3)
        ax.add_patch(Circle((64.4 + t * 15.2,
                             30.7 + np.sin(t * np.pi) * (3.2 + k * 1.5)),
                            0.16 + rng.random() * 0.14, facecolor=LIME,
                            alpha=0.35 + rng.random() * 0.55, edgecolor="none", zorder=6))

    # scattered dust
    for _ in range(150):
        ax.add_patch(Circle((rng.random() * GW, rng.random() * GH),
                            0.06 + rng.random() * 0.12,
                            facecolor=[INK, LIME, VIOLET, CYAN][rng.integers(0, 4)],
                            alpha=0.10 + rng.random() * 0.3, edgecolor="none", zorder=2))
    save(fig, "00-cover.png")




# ----------------------------------------------------------------------
# Embed variants: crop the figure's own header band so the deck slide title
# does not repeat it. Content is bottom-anchored, so this only removes the
# reserved header whitespace.
# ----------------------------------------------------------------------
EMBED_FIGS = (chart_results, chart_architecture, chart_topology, chart_pipeline,
              chart_precision, chart_interface, chart_decision)


def make_embeds():
    """Re-render the diagram figures without their own header band.

    The deck supplies the title, so the images must not repeat it — and because
    the header band is reserved space that content never uses, skipping it leaves
    every shape exactly where it was. No cropping, no clipped text.
    """
    global BARE, SUFFIX
    BARE, SUFFIX = True, "-bare"
    for fn in EMBED_FIGS:
        fn()
    BARE, SUFFIX = False, ""


if __name__ == "__main__":
    print("rendering figures ->", OUT)
    for fn in (chart_cover, chart_results, chart_architecture, chart_topology,
               chart_pipeline, chart_precision, chart_interface, chart_decision):
        fn()
    make_embeds()
    print("done")
