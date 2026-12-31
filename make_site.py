#!/usr/bin/env python3
"""Regenerate index.html, the preview images and the font lists in README.md."""
import json
import sys
from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from tarazed.catalog import FONTS, GROUPS, PREFIX, label       # noqa: E402

INK, SOFT, RULE, PAPER = (16, 36, 62), (76, 98, 126), (205, 219, 236), (255, 255, 255)
BLOCK = {"PaperTape", "Film", "Label", "Flip", "Stamp", "FlipDot", "Keycap", "Badge", "Semaphore", "Schematic"}   # taller than ordinary letters


def ttf(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / "ttf" / f"{PREFIX}{name}-Regular.ttf"), size)


def fit(name, text, width, size):
    """Largest size up to `size` that fits; pixel fonts stay on their grid."""
    if name in BLOCK:
        size = int(size * .8)
    while size > 20 and ttf(name, size).getlength(text) > width:
        size -= 10 if name == "Pixel" else 2
    return ttf(name, size)


def slug(group):
    return group.lower().replace(" ", "-").replace(",", "")


def previews():
    out = ROOT / "images"
    out.mkdir(exist_ok=True)
    for g, d in GROUPS.items():
        names = list(d)
        per = -(-len(names) // 2)
        im = Image.new("RGB", (1500, 24 + per * 142), PAPER)
        dr = ImageDraw.Draw(im)
        for i, n in enumerate(names):
            x, y = 20 + i // per * 750, 24 + i % per * 142
            dr.text((x, y + 20), label(n), font=ttf("Sans", 21), fill=SOFT, anchor="ls")
            dr.text((x, y + 102), d[n][0], font=fit(n, d[n][0], 700, 74), fill=INK, anchor="ls")
        im.quantize(32).save(out / f"{slug(g)}.png", optimize=True)

    cols, cw, row, head, pad = 4, 620, 118, 92, 60
    cells = []
    for g, d in GROUPS.items():
        cells.append((g, None))
        cells += [(n, v[0]) for n, v in d.items()]
    total = sum(head if s is None else row for _, s in cells)
    flow, h, c = [[]], 0, 0
    for i, (n, s) in enumerate(cells):
        k = head if s is None else row
        if h + k > total / cols + row * .6 and c < cols - 1:
            # keep a heading with its first font
            carry = [flow[c].pop()] if flow[c][-1][1] is None else []
            flow.append(carry)
            c, h = c + 1, head if carry else 0
        flow[c].append((n, s))
        h += k
    height = max(sum(head if s is None else row for _, s in col) for col in flow)
    im = Image.new("RGB", (pad * 2 + cols * cw, 230 + height + 40), PAPER)
    d = ImageDraw.Draw(im)
    d.text((pad, 124), f"{PREFIX} Fonts", font=ttf("Sans", 92), fill=INK, anchor="ls")
    d.text((pad + 2, 172), "One hundred original typefaces", font=ttf("Sans", 34), fill=SOFT, anchor="ls")
    for c, col in enumerate(flow):
        x, y = pad + c * cw, 230
        for n, s in col:
            if s is None:
                d.line([(x, y + 78), (x + cw - 50, y + 78)], fill=RULE, width=2)
                d.text((x, y + 64), n, font=ttf("Grotesk", 27), fill=INK, anchor="ls")
                y += head
                continue
            d.text((x, y + 26), label(n), font=ttf("Sans", 18), fill=SOFT, anchor="ls")
            d.text((x, y + 92), s, font=fit(n, s, cw - 60, 60), fill=INK, anchor="ls")
            y += row
    im.quantize(64).save(out / "overview.png", optimize=True)


def page():
    faces = "\n".join(f'@font-face{{font-family:"{PREFIX} {label(n)}";src:url("fonts/webfonts/{PREFIX}{n}-Regular.woff2") format("woff2");font-display:swap}}' for n in FONTS)
    jump, rows, sets = [], [], {}
    for g, d in GROUPS.items():
        key = slug(g)
        jump.append(f'<a href="#{key}">{escape(g)} <span>{len(d)}</span></a>')
        rows.append(f'  <section id="{key}">\n    <h2>{escape(g)}</h2>')
        for n, (s, b) in d.items():
            cmap = TTFont(ROOT / "fonts" / "ttf" / f"{PREFIX}{n}-Regular.ttf").getBestCmap()
            sets[n] = "".join(chr(u) for u in sorted(cmap) if u not in (0x20, 0xA0, 0xAD, 0x2126, 0x2206, 0x2211, 0x3BC))
            rows.append(f"""    <article class="font" data-name="{n}" data-sample="{escape(s)}">
      <header><h3>{label(n)}</h3><p>{escape(b)}</p>
        <div class="acts"><button type="button" aria-expanded="false">All characters</button><a href="fonts/ttf/{PREFIX}{n}-Regular.ttf" download>Download TTF</a></div></header>
      <div class="line" style="font-family:'{PREFIX} {label(n)}'">{escape(s)}</div>
      <div class="glyphs" style="font-family:'{PREFIX} {label(n)}'" hidden></div>
    </article>""")
        rows.append("  </section>")
    # most fonts share one character set, so store each distinct set once
    distinct = list(dict.fromkeys(sets.values()))
    which = {n: distinct.index(v) for n, v in sets.items()}
    t = (ROOT / "src" / "page.html").read_text(encoding="utf-8")
    t = t.replace("/*FACES*/", faces).replace("<!--JUMP-->", "\n    ".join(jump)).replace("<!--ROWS-->", "\n".join(rows)).replace("PREFIX", PREFIX)
    t = t.replace("/*SETS*/[]", json.dumps(distinct, ensure_ascii=False).replace("</", "<\\/")).replace("/*WHICH*/{}", json.dumps(which))
    (ROOT / "index.html").write_text(t, encoding="utf-8")


def readme():
    p = ROOT / "README.md"
    s = p.read_text(encoding="utf-8")
    a, b = "<!-- fonts:start -->", "<!-- fonts:end -->"
    rows = []
    for g, d in GROUPS.items():
        rows += [f"### {g}", "", f"![{g} fonts](images/{slug(g)}.png)", ""]
        rows += [f"- **{label(n)}**: {b_}" for n, (_, b_) in d.items()]
        rows.append("")
    s = s[:s.index(a) + len(a)] + "\n" + "\n".join(rows) + s[s.index(b):]
    p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    previews()
    page()
    readme()
    print("index.html, images/ and README.md updated")
