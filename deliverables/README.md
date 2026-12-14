# Deliverables

Two artefacts, both generated from the repository's own sources — no invented numbers.

| File | What it is |
| --- | --- |
| `GridConv-Parallax-Deck.pptx` | 15-slide 16:9 technical deck. PyTorch DDP + AMP walkthrough, with speaker notes on every slide. |
| `GridConv-Technical-Report.docx` | 15-page A4 technical report. Same material in long form, with a live table-of-contents field. |

## Rebuilding

Both are produced by scripts, not by hand. Requires Python 3 with
`python-pptx`, `python-docx`, `pillow`, `matplotlib` and `lxml`:

```bash
python3 -m venv .venv-docs
.venv-docs/bin/pip install python-pptx python-docx pillow matplotlib lxml

cd deliverables/build
../../.venv-docs/bin/python charts.py        # figures + bare variants -> deliverables/assets
../../.venv-docs/bin/python deck.py          # -> GridConv-Parallax-Deck.pptx
../../.venv-docs/bin/python report.py        # -> GridConv-Technical-Report.docx
```

## Verifying layout

There is no LibreOffice in this environment, so both builders ship a renderer
that unzips the OOXML, walks the shape/paragraph tree and paints it with PIL.
Text is measured with DejaVu, which is metrically wider and taller than Segoe UI
and Calibri, so anything that fits in the preview fits in Office.

```bash
../../.venv-docs/bin/python preview.py       # -> preview/slide-NN.png
../../.venv-docs/bin/python docx_preview.py  # -> preview-docx/page-NN.png
```

`preview.py` reports one warning on slide 1 by design: the three-line display
headline intentionally overflows its declared box height without colliding with
the body copy.

## A note on data

Only two numbers in either document are measured, and both are transcribed from
the repository README: **91.55% / 22.72 s** for the single-GPU baseline and
**89.21% / 30.82 s** for DDP + AMP. Training curves, the per-step latency
breakdown, utilisation figures and the FP16/FP32 split are illustrative and
labelled as such wherever they appear. Appendix A of the report classifies every
figure.
