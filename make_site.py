#!/usr/bin/env python3
"""Regenerate index.html, the preview images and the font table in README.md."""
import json
import sys
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from tarazed.catalog import FONTS, PREFIX       # noqa: E402

INK, SOFT, RULE, PAPER = (16, 36, 62), (84, 104, 130), (205, 219, 236), (255, 255, 255)


def ttf(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / "ttf" / f"{PREFIX}{name}-Regular.ttf"), size)


def fit(name, text, width, size):
    """Largest size up to `size` that fits; pixel fonts stay on their grid."""
    while size > 20:
        f = ttf(name, size)
        if f.getlength(text) <= width:
            return f
        size -= 10 if name == "Pixel" else 2
    return ttf(name, size)


def previews():
    out = ROOT / "images"
    out.mkdir(exist_ok=True)
    for name, (sample, _, _) in FONTS.items():
        im = Image.new("RGB", (1200, 190), PAPER)
        f = fit(name, sample, 1130, 120)
        ImageDraw.Draw(im).text((34, 132), sample, font=f, fill=INK, anchor="ls")
        im.save(out / f"{name.lower()}.png", optimize=True)
    W, top, row = 1400, 210, 186
    im = Image.new("RGB", (W, top + row * len(FONTS) + 30), PAPER)
    d = ImageDraw.Draw(im)
    d.text((60, 118), f"{PREFIX} Fonts", font=ttf("Sans", 84), fill=INK, anchor="ls")
    d.text((62, 166), "Twenty original typefaces", font=ttf("Sans", 32), fill=SOFT, anchor="ls")
    for i, (name, (sample, _, _)) in enumerate(FONTS.items()):
        y = top + i * row
        d.line([(60, y), (W - 60, y)], fill=RULE, width=2)
        d.text((62, y + 38), name, font=ttf("Sans", 25), fill=SOFT, anchor="ls")
        d.text((60, y + 144), sample, font=fit(name, sample, W - 130, 104 if name != "Pixel" else 100), fill=INK, anchor="ls")
    im.save(out / "overview.png", optimize=True)


def page():
    faces = "\n".join(
        f'@font-face{{font-family:"{PREFIX} {n}";src:url("fonts/webfonts/{PREFIX}{n}-Regular.woff2") format("woff2");font-display:swap}}' for n in FONTS)
    rows = "\n".join(f"""    <article class="font" data-name="{n}" data-sample="{escape(s)}">
      <header><h2>{n}</h2><p>{escape(b)}</p>
        <div class="acts"><button type="button" aria-expanded="false">All characters</button><a href="fonts/ttf/{PREFIX}{n}-Regular.ttf" download>Download TTF</a></div></header>
      <div class="line" style="font-family:'{PREFIX} {n}'">{escape(s)}</div>
      <div class="glyphs" style="font-family:'{PREFIX} {n}'" hidden></div>
    </article>""" for n, (s, b, _) in FONTS.items())
    from tarazed.symbols import CHARS
    chars = [c for c in CHARS if c not in " \u00a0\u00ad\u2126∆∑μ"]
    seg = [c for c in chars if __import__("tarazed.segment", fromlist=["lit"]).lit(c) or c in ".,:;!…·•"]
    t = (ROOT / "src" / "page.html").read_text(encoding="utf-8")
    t = t.replace("/*FACES*/", faces).replace("<!--ROWS-->", rows).replace("PREFIX", PREFIX)
    t = t.replace("/*CHARS*/[]", json.dumps(chars, ensure_ascii=False)).replace("/*SEGMENT*/[]", json.dumps(seg, ensure_ascii=False))
    (ROOT / "index.html").write_text(t, encoding="utf-8")


def readme():
    p = ROOT / "README.md"
    s = p.read_text(encoding="utf-8")
    a, b = "<!-- fonts:start -->", "<!-- fonts:end -->"
    rows = ["| Font | Preview | What it is |", "| --- | --- | --- |"]
    rows += [f"| **{n}** | <img src=\"images/{n.lower()}.png\" width=\"420\" alt=\"{escape(s_)}\"> | {b_} |" for n, (s_, b_, _) in FONTS.items()]
    s = s[:s.index(a) + len(a)] + "\n" + "\n".join(rows) + "\n" + s[s.index(b):]
    p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    previews()
    page()
    readme()
    print("index.html, images/ and README.md updated")
