#!/usr/bin/env python3
"""Build every Tarazed font.

    pip install -r requirements.txt
    python build.py               all twenty
    python build.py Sans Trace    just these
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from tarazed import fontfile                                    # noqa: E402
from tarazed.catalog import FONTS, META, PREFIX, make           # noqa: E402


def build(name):
    sample, blurb, hint = FONTS[name]
    glyphs, extra, fea, kern, metrics, mono, italic = make(name)
    stem = f"{PREFIX}{name}-Regular"
    ttf = ROOT / "fonts" / "ttf" / f"{stem}.ttf"
    web = ROOT / "fonts" / "webfonts" / f"{stem}.woff2"
    for p in (ttf, web):
        p.parent.mkdir(parents=True, exist_ok=True)
    fontfile.build(ttf, f"{PREFIX} {name}", dict(META, description=blurb), glyphs, extra, fea, kern, metrics, mono, italic=italic)
    if hint:
        try:
            from ttfautohint import ttfautohint
            ttfautohint(in_file=str(ttf), out_file=str(ttf) + ".tmp", no_info=True)
            Path(str(ttf) + ".tmp").replace(ttf)
        except ImportError:
            print("  ttfautohint-py not installed, leaving", name, "unhinted")
    fontfile.to_woff2(ttf, web)
    return name, len(glyphs) + len(extra or {}), ttf.stat().st_size, web.stat().st_size


if __name__ == "__main__":
    names = sys.argv[1:] or list(FONTS)
    unknown = [n for n in names if n not in FONTS]
    if unknown:
        sys.exit(f"Unknown font: {', '.join(unknown)}. Choose from {', '.join(FONTS)}")
    with ProcessPoolExecutor() as pool:
        for name, n, a, b in pool.map(build, names):
            print(f"{PREFIX} {name:<12} {n:>4} glyphs   ttf {a / 1024:6.1f} KB   woff2 {b / 1024:6.1f} KB")
