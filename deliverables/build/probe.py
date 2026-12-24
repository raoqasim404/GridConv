"""Pixel-probe: which slide part does a preview PNG actually show?"""
import importlib.util
import zipfile
from pathlib import Path

from lxml import etree
from PIL import Image, ImageChops

spec = importlib.util.spec_from_file_location(
    "pv", Path(__file__).resolve().parent / "preview.py")
pv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pv)

PPTX = Path(__file__).resolve().parent.parent / "GridConv-Viva-Presentation.pptx"
z = zipfile.ZipFile(PPTX)
names = z.namelist()


def render_part(part, out):
    rels = {}
    reln = part.replace("slides/", "slides/_rels/") + ".rels"
    if reln in names:
        rx = etree.fromstring(z.read(reln))
        for rel in rx:
            rels[rel.get("Id")] = rel.get("Target")
    xml = etree.fromstring(z.read(part))
    pv.render_slide(xml, rels, {}, out, 0)
    return Image.open(out).convert("RGB")


def main():
    import sys
    target_path = Path(sys.argv[1])
    target = Image.open(target_path).convert("RGB")
    for part in ("ppt/slides/slide8.xml", "ppt/slides/slide16.xml",
                 "ppt/slides/slide17.xml"):
        img = render_part(part, Path("/tmp") / ("probe-" + part.split("/")[-1] + ".png"))
        if img.size != target.size:
            print(part, "size mismatch")
            continue
        bbox = ImageChops.difference(img, target).getbbox()
        print(part, "-> matches", target_path.name, ":", bbox is None)


if __name__ == "__main__":
    main()
