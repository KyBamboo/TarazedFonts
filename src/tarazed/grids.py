"""Other ways to light a cell: thread, stitches, honeycomb, bars, blocks, goo."""
import math

from pathops import Path

from .engine import circle, draw_segs, minus, polygon, transform
from .matrix import cells, squares
from .walk import clean, join, rim, round_rect

U = 100


def _set(chars, bold, draw, gap=1, fixed=False, space=4):
    out = {}
    for ch in chars:
        if ch in " \u00a0":
            out[ch] = (None, space * U)
            continue
        on, w = cells(ch, bold)
        if on is None:
            continue
        cols = max(5, w) if fixed else w
        dx = (cols - w) // 2
        p = draw({(x + dx, y) for x, y in on}, cols)
        out[ch] = (transform(p, 1, 0, 0, 1, gap * U / 2, 0), (cols + gap) * U)
    return out


def cross_stitch(chars):
    """One X of thread per cell."""
    def draw(on, w):
        out = []
        for x, y in sorted(on):
            cx, cy, h, t = (x + .5) * U, (y + .5) * U, 45, 15
            out.append(polygon([(cx - h, cy - h + t), (cx - h, cy - h), (cx - h + t, cy - h), (cx, cy - t), (cx + h - t, cy - h), (cx + h, cy - h), (cx + h, cy - h + t), (cx + t, cy),
                                (cx + h, cy + h - t), (cx + h, cy + h), (cx + h - t, cy + h), (cx, cy + t), (cx - h + t, cy + h), (cx - h, cy + h), (cx - h, cy + h - t), (cx - t, cy)]))
        return join(out)
    return _set(chars, True, draw)


def knit(chars):
    """Stocking stitch: a V of yarn per cell."""
    def leaf(cx, cy, s):
        q = Path()
        draw_segs(q, [("M", (cx + s * 4, cy - 58)), ("C", (cx + s * 22, cy - 46), (cx + s * 50, cy - 8), (cx + s * 46, cy + 48)), ("C", (cx + s * 34, cy + 52), (cx + s * 4, cy + 22), (cx + s * 4, cy - 58))], True)
        return clean(q)

    def draw(on, w):
        return join([leaf((x + .5) * U, (y + .5) * U, s) for x, y in sorted(on) for s in (-1, 1)])
    return _set(chars, True, draw)


def hive(chars):
    """Honeycomb: hexagons, every other column half a step down."""
    r = 55
    def draw(on, w):
        out = []
        for x, y in sorted(on):
            cx, cy = (x + .5) * U * .92, (y + .5) * U - (U / 2 if x % 2 else 0) + 25
            out.append(polygon([(cx + r * math.cos(k * math.pi / 3), cy + r * math.sin(k * math.pi / 3)) for k in range(6)]))
        return join(out)
    return _set(chars, True, draw)


def bars(chars):
    """Each row of a letter becomes one rounded bar."""
    def draw(on, w):
        out = []
        for y in sorted({y for x, y in on}):
            xs = sorted(x for x, yy in on if yy == y)
            a = xs[0]
            for i, x in enumerate(xs):
                if i + 1 == len(xs) or xs[i + 1] != x + 1:
                    out.append(round_rect(a * U + 6, y * U + 17, (x + 1) * U - 6, y * U + 83, 33))
                    if i + 1 < len(xs):
                        a = xs[i + 1]
        return join(out)
    return _set(chars, True, draw)


def arcade(chars):
    """Title-screen lettering: hollow face, solid step behind it."""
    def draw(on, w):
        face = squares(on, U)
        back = squares({(x + 1, y - 1) for x, y in on} | on | {(x + 1, y) for x, y in on if (x + 1, y - 1) in on} | {(x, y - 1) for x, y in on}, U)
        inner = minus(face, rim(face, 22))
        return minus(back, inner)
    return _set(chars, True, draw, gap=2)


def flipdots(chars):
    """Bus-sign discs: lit ones solid, the rest just rings."""
    def draw(on, w):
        out = []
        for x in range(w + 1):
            for y in range(-2, 7):
                if (x, y) not in on:
                    c = ((x + .5) * U, (y + .5) * U)
                    out.append(minus(circle(*c, 40), circle(*c, 33)))
        return join(out + [circle((x + .5) * U, (y + .5) * U, 44) for x, y in sorted(on)])
    d = _set(chars, False, draw, gap=1, fixed=True)
    d[" "] = d["\u00a0"] = (transform(draw(set(), 3), 1, 0, 0, 1, U / 2, 0), 4 * U)
    return d


# ---------------------------------------------------------------- a font three cells wide

TINY = {
"A": ".#./#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": ".##/#../#../#../.##", "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###", "F": "###/#../##./#../#..",
"G": ".##/#../#.#/#.#/.##", "H": "#.#/#.#/###/#.#/#.#", "I": "###/.#./.#./.#./###", "J": "..#/..#/..#/#.#/.#.", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###",
"M": "#...#/##.##/#.#.#/#...#/#...#", "N": "#..#/##.#/#.##/#..#/#..#", "O": "###/#.#/#.#/#.#/###", "P": "##./#.#/##./#../#..", "Q": "###/#.#/#.#/###/..#", "R": "##./#.#/##./#.#/#.#",
"S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.", "U": "#.#/#.#/#.#/#.#/###", "V": "#.#/#.#/#.#/#.#/.#.", "W": "#...#/#...#/#.#.#/##.##/#...#", "X": "#.#/#.#/.#./#.#/#.#",
"Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###",
"a": ".../.##/#.#/#.#/.##", "b": "#../##./#.#/#.#/##.", "c": ".../.##/#../#../.##", "d": "..#/.##/#.#/#.#/.##", "e": ".../.#./###/#../.##", "f": ".#/#./##/#./#.",
"g": ".../.##/#.#/#.#/.##/..#/##.", "h": "#../##./#.#/#.#/#.#", "i": "#/./#/#/#", "j": ".#/../.#/.#/.#/.#/#.", "k": "#../#.#/##./#.#/#.#", "l": "#/#/#/#/#", "m": "...../####./#.#.#/#.#.#/#.#.#",
"n": ".../##./#.#/#.#/#.#", "o": ".../.#./#.#/#.#/.#.", "p": ".../##./#.#/#.#/##./#../#..", "q": ".../.##/#.#/#.#/.##/..#/..#", "r": "../.#/#./#./#.", "s": ".../.##/##./..#/##.",
"t": "#./##/#./#./.#", "u": ".../#.#/#.#/#.#/.##", "v": ".../#.#/#.#/#.#/.#.", "w": "...../#.#.#/#.#.#/#.#.#/.####", "x": ".../#.#/.#./.#./#.#", "y": ".../#.#/#.#/#.#/.##/..#/##.", "z": ".../###/.##/#../###",
"0": "###/#.#/#.#/#.#/###", "1": "##./.#./.#./.#./###", "2": "##./..#/.#./#../###", "3": "###/..#/.##/..#/###", "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.",
"6": ".##/#../###/#.#/###", "7": "###/..#/..#/.#./.#.", "8": "###/#.#/###/#.#/###", "9": "###/#.#/###/..#/##.",
"!": "#/#/#/./#", '"': "#.#/#.#/.../.../...", "#": ".#.#./#####/.#.#./#####/.#.#.", "$": ".##/##./.#./.##/##.", "%": "#.#/..#/.#./#../#.#", "&": ".#../#.#./.#../#.#./.#.#", "'": "#/#/././.",
"(": ".#/#./#./#./.#", ")": "#./.#/.#/.#/#.", "*": ".../#.#/.#./#.#/...", "+": ".../.#./###/.#./...", ",": "../../../../.#/#.", "-": ".../.../###/.../...", ".": "././././#", "/": "..#/..#/.#./#../#..",
":": "./#/./#/.", ";": "../.#/../../.#/#.", "<": "..#/.#./#../.#./..#", "=": ".../###/.../###/...", ">": "#../.#./..#/.#./#..", "?": "##./..#/.#./.../.#.", "@": ".##./#..#/#.##/#.../.###",
"[": "##/#./#./#./##", "\\": "#../#../.#./..#/..#", "]": "##/.#/.#/.#/##", "^": ".#./#.#/.../.../...", "_": ".../.../.../.../###", "`": "#./.#/../../..", "{": ".##/.#./#../.#./.##", "|": "#/#/#/#/#",
"}": "##./.#./..#/.#./##.", "~": "..../.#.#/#.#./..../....", "°": ".#./#.#/.#./.../...", "±": ".#./###/.#./.../###", "µ": ".../#.#/#.#/#.#/##./#../#..", "Ω": ".#./#.#/#.#/.#./#.#", "×": ".../#.#/.#./#.#/...",
"÷": ".#./.../###/.../.#.", "–": ".../.../###/.../...", "—": "...../...../#####/...../.....", "•": "../##/##/../..", "…": "...../...../...../...../#.#.#", "’": ".#/#./../../..", "‘": "#./.#/../../..", "“": "#.#/#.#/.../.../...", "”": "#.#/#.#/.../.../...",
"→": "...../...#./#####/...#./.....", "←": "...../.#.../#####/.#.../.....", "£": ".##/#../##./#../###", "€": ".##/#../##./#../.##",
}


def tiny():
    """Three by five: the smallest letters that still read."""
    u = 140
    out = {" ": (None, 2.4 * u), "\u00a0": (None, 2.4 * u)}
    for ch, art in TINY.items():
        rows = art.split("/")
        on = {(x, 4 - i) for i, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}
        out[ch] = (transform(squares(on, u), 1, 0, 0, 1, u / 2, 0), (len(rows[0]) + 1) * u)
    return out
