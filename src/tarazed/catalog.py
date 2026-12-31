"""All twenty fonts in one place: name, blurb, sample line and how to build each."""
from . import assemble, matrix, pointfont, segment
from .styles import STYLES
from .symbols import CHARS

PREFIX = "Tarazed"          # change this one word to rename every font

META = dict(
    copyright="Copyright 2026 The Tarazed Fonts Project Authors (https://github.com/KyBamboo/TarazedFonts)",
    designer="Kyle Timothy Tucker",
    url="https://github.com/KyBamboo/TarazedFonts",
    vendor="TRZD",
)

# name: (sample line, one-line description, hint for small sizes)
FONTS = {
    "Sans": ("Clear for launch", "Clean everyday sans for text, labels and menus.", True),
    "Mono": ("if (id != 0) { }", "Fixed-width coding font with a slashed zero and distinct 1, l and I.", True),
    "Slab": ("The Morning Post", "Square-serifed workhorse, half typewriter, half poster.", True),
    "Round": ("Bubble Tea", "Fat, friendly strokes with fully rounded ends.", True),
    "Wide": ("ORBITER 07", "Extended square-round letters with an instrument-panel look.", True),
    "Poster": ("Tonight Only", "Tall, tight and heavy, made for headlines.", True),
    "Didone": ("Bon Voyage", "High-contrast serif with hairlines and ball terminals.", False),
    "Deco": ("Grand Hotel", "Hairline geometry with low waists and wide round bowls.", False),
    "Western": ("Wanted Alive", "Wanted-poster slab with thick feet and thin stems.", True),
    "Varsity": ("Home Team 42", "Cut-corner athletic block with slab feet.", True),
    "Stencil": ("FRAGILE No. 6", "Crate-marking letters with real bridges, so every letter and number can be cut out.", True),
    "Inline": ("Cinema Royal", "Bold letters with a line engraved down the middle.", False),
    "Shadow": ("Big Top!", "Hollow faces on solid drop blocks. Use it large.", False),
    "Draft": ("SECTION A-A 1:20", "Slanted single-weight lettering from the drawing board.", True),
    "Trace": ("VIA GND 3V3", "Circuit-board traces: 45-degree corners and a via on every loose end.", False),
    "Marker": ("back in 5 minutes", "Felt-pen handwriting. Three versions of every letter rotate as you type.", False),
    "Blackletter": ("Guild of Smiths", "Broad-nib gothic with diamond feet.", False),
    "Pixel": ("PRESS START", "Chunky two-pixel strokes. Sharpest at multiples of 10 px.", False),
    "Dot": ("DEPART 07:15", "5 x 7 LED matrix, one round lamp per dot.", False),
    "Segment": ("12:45:08 UTC", "Sixteen-segment display. Lowercase types capitals.", False),
}

VERT = dict(asc=960, desc=-260)


def make(name):
    """Returns (glyphs, extra glyphs, features, kerning, metrics, mono, italic angle)."""
    if name in STYLES:
        st = STYLES[name]
        f = st["params"]
        glyphs, kern = assemble.finish(f, assemble.paths_for(f, render=st["render"]))
        return glyphs, None, "", kern, dict(H=f.H, X=f.X, **VERT), bool(f.mono), f.slant
    if name == "Marker":
        f = pointfont.HAND_PEN
        paths, alts = pointfont.marker(CHARS)
        glyphs, kern = assemble.finish(f, paths)
        extra, fea = marker_alternates(f, glyphs, paths, alts)
        return glyphs, extra, fea, kern, dict(H=f.H, X=f.X, **VERT), False, 0
    if name == "Blackletter":
        f = pointfont.NIB
        glyphs, kern = assemble.finish(f, pointfont.blackletter(CHARS))
        return glyphs, None, "", kern, dict(H=f.H, X=f.X, **VERT), False, 0
    grid = dict(H=700, X=500, asc=1000, desc=-300)
    if name == "Pixel":
        return matrix.build(CHARS, True), None, "", None, grid, False, 0
    if name == "Dot":
        glyphs = matrix.build(CHARS, False)
        glyphs["\ue000"] = matrix.all_dots()
        return glyphs, None, "", None, grid, False, 0
    if name == "Segment":
        glyphs = segment.build(CHARS)
        glyphs["\ue000"] = segment.all_segments()
        return glyphs, None, "", None, grid, False, 8.0
    raise KeyError(name)


def marker_alternates(f, glyphs, paths, alts):
    """Second and third drawings of each letter, swapped in turn so repeats never match."""
    from .engine import transform
    from .fontfile import glyph_name
    from .spacing import profile
    extra = {}
    for ch, versions in alts.items():
        base = profile(glyphs[ch][0], -330, 1130)
        adv = glyphs[ch][1]
        x0, x1 = base[1].min(), base[2].max()
        for i, p in enumerate(versions, 1):
            _, L, R = profile(p, -330, 1130)
            a, b = L.min(), R.max()
            extra[f"{glyph_name(ch)}.alt{i}"] = (transform(p, 1, 0, 0, 1, x0 - a, 0), adv + (b - a) - (x1 - x0))
    n = [glyph_name(c) for c in alts]
    sets = [" ".join(n), " ".join(x + ".alt1" for x in n), " ".join(x + ".alt2" for x in n)]
    fea = "".join(f"@set{i} = [{s}];\n" for i, s in enumerate(sets))
    fea += "feature calt {\n  sub @set0 @set0' by @set1;\n  sub @set1 @set0' by @set2;\n} calt;\n"
    return extra, fea
