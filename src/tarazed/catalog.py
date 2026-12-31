"""All one hundred fonts in one place: group, sample line, description, and how to build each."""
import re

from . import assemble, codes, grids, lines, matrix, pointfont, segment, textures, tiles
from .styles import STYLES, TILE_TEXT
from .symbols import CHARS

PREFIX = "Tarazed"          # change this one word to rename every font

META = dict(
    copyright="Copyright 2026 The Tarazed Fonts Project Authors (https://github.com/KyBamboo/TarazedFonts)",
    designer="Kyle Timothy Tucker",
    url="https://github.com/KyBamboo/TarazedFonts",
    vendor="TRZD",
)

# group: {name: (sample line, description)}
GROUPS = {
    "Sans": {
        "Sans": ("Clear for launch", "Clean everyday sans for text, labels and menus."),
        "Grotesk": ("Departures Hall", "Bold, tight and plain-spoken, with closed-up curves."),
        "Alley": ("Mind the narrow gap", "Condensed sans that fits a lot on one line."),
        "Panel": ("FUEL QTY 07.4", "Square-shouldered instrument lettering with a dotted zero."),
        "Wide": ("ORBITER 07", "Extended square-round letters with an instrument-panel look."),
        "Orbit": ("Low Earth", "Hairline and very wide, like a spaceship door."),
        "Skyline": ("Forty-second floor", "Thin letters stretched as tall as they will go."),
        "Poster": ("Tonight Only", "Tall, tight and heavy, made for headlines."),
        "Boxcar": ("FREIGHT", "Black, broad and low, with small square counters."),
        "Round": ("Bubble Tea", "Fat, friendly strokes with fully rounded ends."),
        "Deco": ("Grand Hotel", "Hairline geometry with low waists and wide round bowls."),
        "Kite": ("Goodnight Moon", "Every curve swapped for a point, so an O becomes a diamond."),
        "Flare": ("Harbor Lights", "Stems that open out towards their ends."),
        "Draft": ("SECTION A-A 1:20", "Slanted single-weight lettering from the drawing board."),
    },
    "Serif and slab": {
        "Novel": ("It was a dark night", "Book serif with soft brackets and a two-story g."),
        "Wedge": ("Stone & Mortar", "Sharp triangular serifs, like cut stone."),
        "Didone": ("Bon Voyage", "High-contrast serif with hairlines and ball terminals."),
        "FatFace": ("Grand Finale", "The same contrast pushed as far as it goes."),
        "Slab": ("The Morning Post", "Square-serifed workhorse, half typewriter, half poster."),
        "Ledger": ("Accounts Payable", "Sturdy bracketed slab with ball terminals."),
        "Western": ("Wanted Alive", "Wanted-poster slab with thick feet and thin stems."),
        "Saloon": ("Whiskey & Cards", "Slab with a pointed knuckle halfway up every stem."),
        "Varsity": ("Home Team 42", "Cut-corner athletic block with slab feet."),
        "Speakeasy": ("Jazz at Eleven", "Left side a slab, right side a hair."),
    },
    "Monospaced": {
        "Mono": ("if (id != 0) { }", "Coding font with a slashed zero and distinct 1, l and I."),
        "Terminal": ("C:\\> RUN DEMO", "Rounded square console font with a dotted zero."),
        "Typewriter": ("Dear Sir, I regret", "Inked ribbon on paper: soft corners and small flaws."),
    },
    "Pen and hand": {
        "Marker": ("back in 5 minutes", "Felt-pen handwriting. Three versions of every letter rotate as you type."),
        "Script": ("wish you were here", "Joined-up handwriting. The line runs unbroken through each word."),
        "Penman": ("With best wishes", "Formal joined script, thin going up and heavy coming down."),
        "Brush": ("Fresh Paint", "Loaded brush that presses in and lifts off."),
        "Chalk": ("Soup of the day", "Dusty stick on a rough board."),
        "Nib": ("Kind regards", "Upright broad-pen lettering."),
        "Chancery": ("By royal decree", "Slanted, narrow broad-pen italic."),
        "Uncial": ("Once upon a time", "Early manuscript hand, one alphabet for both cases."),
        "Blackletter": ("Guild of Smiths", "Broad-nib gothic with diamond feet."),
        "Cathedral": ("Anno Domini", "Hollow blackletter with a shaded edge."),
        "Sketch": ("rough idea no. 3", "Three quick passes of a fine pen."),
        "Toon": ("Boing! Splat!", "Soft cartoon letters, each tipped its own way."),
    },
    "Built from things": {
        "Trace": ("VIA GND 3V3", "Circuit-board traces: 45-degree corners and a via on every loose end."),
        "Tube": ("Paper Clip", "The edge of a round tube and nothing else."),
        "Neon": ("Open Late", "A bright line inside a glass outline."),
        "Prism": ("Roller Disco", "Three parallel lines, open at the ends."),
        "Track": ("Junction 9", "Railway line with rails and ties."),
        "Rope": ("Ahoy Sailor", "Twisted strands all the way round."),
        "Chain": ("Lock & Key", "Links seen flat and edge-on in turn."),
        "Stitch": ("Handmade", "Running thread with gaps between the stitches."),
        "Bulb": ("SHOWTIME", "Theater sign with a lamp every few inches."),
        "BarbedWire": ("KEEP OUT", "Fence wire with a twist of barbs."),
        "Bone": ("Dig Here", "Two knuckles on every loose end."),
        "Signpost": ("Next Exit", "Every loose end is an arrow."),
        "Bamboo": ("Tiki Garden", "Canes with bulging joints."),
        "Constellation": ("Aquila", "Stars joined by thin lines."),
    },
    "Cut, worn and grown over": {
        "Stencil": ("FRAGILE No. 6", "Crate-marking letters with real bridges, so every letter and number can be cut out."),
        "Inline": ("Cinema Royal", "Bold letters with a line engraved down the middle."),
        "Shadow": ("Big Top!", "Hollow faces on solid drop blocks. Use it large."),
        "Chisel": ("Est. 1887", "Outline with the shaded side filled in."),
        "Balloon": ("Party Time", "Inflated outline with a highlight."),
        "Patch": ("Scout Troop 12", "Embroidered badge with a stitched border."),
        "Scanline": ("PLAYER ONE", "Sliced into even horizontal bars."),
        "Sunset": ("Night Drive", "Slanted, with slots that widen towards the ground."),
        "Halftone": ("POP! Comics", "Printed dots that shrink as they climb."),
        "Brick": ("Corner Shop", "Courses of brick with mortar gaps."),
        "Hazard": ("HARD HAT AREA", "Cut corners filled with warning stripes."),
        "Waterline": ("Half Full", "Empty above, full below, waves between."),
        "Glitch": ("Signal Lost", "Bands of each letter knocked sideways."),
        "Shatter": ("Break Glass", "Cracked from a different point in every letter."),
        "Grunge": ("Garage Band", "Worn paint with ragged edges."),
        "Snowcap": ("Snow Day", "A drift of snow on every top edge."),
        "Drip": ("Wet Paint", "Paint running from the underside."),
        "Blot": ("Good Dog Bob", "Counters filled in solid."),
        "Ripple": ("Under Water", "Seen through moving water."),
        "Groovy": ("Flower Power", "Thin at the top, melting into heavy feet."),
        "Fang": ("Midnight Show", "Loose ends drawn out to sharp points."),
    },
    "Tiles and signs": {
        "Keycap": ("CTRL S", "Every letter on its own keyboard key."),
        "Badge": ("Top 10", "White letters on solid discs."),
        "Flip": ("GATE 22", "Split-flap departure board."),
        "Film": ("TAKE 5", "Frames on a strip of film that runs on from letter to letter."),
        "Label": ("SPARE FUSES", "Embossed label tape in one continuous strip."),
        "Stamp": ("Air Mail", "Postage stamps with perforated edges."),
        "Ransom": ("We have the cat", "Letters clipped from magazines."),
    },
    "Pixels and displays": {
        "Pixel": ("PRESS START", "Chunky two-pixel strokes. Sharpest at multiples of 10 px."),
        "Tiny": ("Small but it reads", "Letters three cells wide and five high."),
        "Arcade": ("HIGH SCORE", "Hollow pixels on a solid step."),
        "CrossStitch": ("Home Sweet", "One X of thread per cell."),
        "Knit": ("Warm Socks", "One V of yarn per cell."),
        "Hive": ("Busy Bees", "Honeycomb cells."),
        "Raster": ("Tracking...", "Each row of a letter is one rounded bar."),
        "Dot": ("DEPART 07:15", "5 x 7 LED matrix, one round lamp per dot."),
        "FlipDot": ("14 AIRPORT", "Bus-sign discs, with the unlit ones showing."),
        "Segment": ("12:45:08 UTC", "Sixteen-segment display. Lowercase types capitals."),
        "Seven": ("88.6 HELLO", "Seven-segment digits, with letters as close as seven bars allow."),
        "Vector": ("Asteroid Belt", "Straight beams with a bright dot at every turn. Lowercase types small capitals."),
    },
    "Codes and symbols": {
        "Barcode": ("*TARAZED*", "Working Code 39. Put a * before and after the text and scan it."),
        "Morse": ("SOS TARAZED", "Dots and dashes with correct spacing."),
        "Braille": ("Read by touch", "Uncontracted Braille for the screen. Capitals add their own sign."),
        "Semaphore": ("SEND HELP", "A signaller with two flags."),
        "NRZ": ("Tarazed", "The eight ASCII bits of each character as an NRZ-L waveform, captioned."),
        "PaperTape": ("PAPER TAPE TARAZED 2026", "Eight-track punched tape: seven ASCII bits and even parity."),
        "Schematic": ("vrlcdg", "Type a part's letter, get its circuit symbol."),
    },
}
FONTS = {n: v for g in GROUPS.values() for n, v in g.items()}
GROUP_OF = {n: g for g, d in GROUPS.items() for n in d}

# Plain shapes that gain from hinting at small sizes; the rest are display faces.
HINTED = set("Sans Grotesk Alley Panel Wide Poster Boxcar Round Kite Draft Wedge Slab Ledger Western Saloon Varsity Mono Terminal Stencil".split())

VERT = dict(asc=960, desc=-260)
GRID = dict(H=700, X=500, asc=1000, desc=-300)


def label(name):
    """CrossStitch -> Cross Stitch; NRZ stays as it is."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def _letters(kind):
    return assemble.paths_for(TILE_TEXT[kind])


def _hand(render, **pen):
    f = pointfont.HAND_PEN.clone(**pen)
    paths = {}
    for ch in CHARS:
        g = pointfont.hand_glyph(ch, 7, f)
        paths[ch] = render(g, f, ch) if g.items else None
    return f, paths


def _cathedral():
    f = pointfont.NIB
    paths = {}
    for ch in CHARS:
        g = pointfont.nib_glyph(ch)
        paths[ch] = textures.chisel(g, f, ch) if g.items else None
    return f, paths


# Fonts whose outlines still need spacing: name -> (params, {char: outline})
SPACED = {
    "Blackletter": lambda: (pointfont.NIB, pointfont.blackletter(CHARS)),
    "Cathedral": _cathedral,
    "Uncial": lambda: (pointfont.UNCIAL_NIB, pointfont.uncial(CHARS)),
    "Vector": lambda: (pointfont.BEAM_PEN, pointfont.vector(CHARS)),
    "Brush": lambda: _hand(lines.brush, sv=112, sh=112, ang=0, ds=120),
    "Chalk": lambda: _hand(textures.chalk, sv=108, sh=100, ang=0, ds=120),
}

# Fonts that set their own widths: name -> {char: (outline, advance)}
FIXED = {
    "Keycap": lambda: tiles.build(_letters("plain"), tiles.keycap),
    "Badge": lambda: tiles.build(_letters("plain"), tiles.badge),
    "Stamp": lambda: tiles.build(_letters("narrow"), tiles.stamp),
    "Flip": lambda: tiles.build(_letters("narrow"), tiles.flap),
    "Film": lambda: tiles.build(_letters("narrow"), tiles.film),
    "Label": lambda: tiles.build(_letters("bold"), tiles.label),
    "Ransom": lambda: tiles.build(_letters("bold"), tiles.ransom),
    "Pixel": lambda: matrix.build(CHARS, True),
    "Dot": lambda: {**matrix.build(CHARS, False), "\ue000": matrix.all_dots()},
    "Tiny": grids.tiny,
    "Arcade": lambda: grids.arcade(CHARS),
    "CrossStitch": lambda: grids.cross_stitch(CHARS),
    "Knit": lambda: grids.knit(CHARS),
    "Hive": lambda: grids.hive(CHARS),
    "Raster": lambda: grids.bars(CHARS),
    "FlipDot": lambda: grids.flipdots(CHARS),
    "Segment": lambda: {**segment.build(CHARS), "\ue000": segment.all_segments()},
    "Seven": lambda: {**codes.seven(), "\ue000": codes.seven(True)},
    "Barcode": codes.barcode,
    "Morse": codes.morse,
    "Braille": codes.braille,
    "Semaphore": codes.semaphore,
    "NRZ": codes.nrz,
    "PaperTape": codes.papertape,
    "Schematic": codes.schematic,
}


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
        extra, fea = marker_alternates(glyphs, alts)
        return glyphs, extra, fea, kern, dict(H=f.H, X=f.X, **VERT), False, 0
    if name in ("Script", "Penman"):
        f = pointfont.SCRIPT_PEN
        glyphs, extra, fea = pointfont.script(CHARS, name == "Penman")
        return glyphs, extra, fea, None, dict(H=f.H, X=f.X, **VERT), False, f.slant
    if name in SPACED:
        f, paths = SPACED[name]()
        glyphs, kern = assemble.finish(f, paths)
        return glyphs, None, "", kern, dict(H=f.H, X=f.X, **VERT), False, 0
    glyphs = FIXED[name]()
    mono = len({a for p, a in glyphs.values()}) == 1
    return glyphs, None, "", None, GRID, mono, 8.0 if name == "Segment" else 0


def marker_alternates(glyphs, alts):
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
