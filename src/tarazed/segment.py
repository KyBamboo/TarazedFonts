"""Sixteen-segment display."""
import unicodedata

from .engine import circle, polygon, slant, transform, union

W, H, T, GAP = 520, 700, 84, 7     # digit width, height, segment thickness, gap


def bar(x0, y0, x1, y1, t=T):
    """Segment with pointed ends between two nodes."""
    h = t / 2
    if y0 == y1:
        a, b = x0 + GAP, x1 - GAP
        return polygon([(a, y0), (a + h, y0 + h), (b - h, y0 + h), (b, y0), (b - h, y0 - h), (a + h, y0 - h)])
    a, b = y0 + GAP, y1 - GAP
    return polygon([(x0, a), (x0 + h, a + h), (x0 + h, b - h), (x0, b), (x0 - h, b - h), (x0 - h, a + h)])


def shapes():
    h = T / 2
    l, m, r = h, W / 2, W - h
    b, c, t = h, H / 2, H - h
    s = {"A1": bar(l, t, m, t), "A2": bar(m, t, r, t), "B": bar(r, c, r, t), "C": bar(r, b, r, c), "D1": bar(l, b, m, b), "D2": bar(m, b, r, b),
         "E": bar(l, b, l, c), "F": bar(l, c, l, t), "G1": bar(l, c, m, c), "G2": bar(m, c, r, c), "I": bar(m, c, m, t), "L": bar(m, b, m, c)}
    # diagonals fill the windows between the straight segments
    g = GAP * 1.7
    x0, x1 = l + h + g, m - h - g
    y0, y1 = c + h + g, t - h - g
    v, u = 118, 50
    up = [(x0, y1), (x0 + u, y1), (x1, y0 + v), (x1, y0), (x1 - u, y0), (x0, y1 - v)]
    s["H"] = polygon(up)
    s["J"] = polygon([(W - x, y) for x, y in up])
    s["K"] = polygon([(x, H - y) for x, y in up])
    s["M"] = polygon([(W - x, H - y) for x, y in up])
    return s


LIT = {
"A": "A1 A2 B C E F G1 G2", "B": "A1 A2 B C D1 D2 G2 I L", "C": "A1 A2 D1 D2 E F", "D": "A1 A2 B C D1 D2 I L", "E": "A1 A2 D1 D2 E F G1", "F": "A1 A2 E F G1",
"G": "A1 A2 C D1 D2 E F G2", "H": "B C E F G1 G2", "I": "A1 A2 D1 D2 I L", "J": "B C D1 D2 E", "K": "E F G1 J M", "L": "D1 D2 E F", "M": "B C E F H J", "N": "B C E F H M",
"O": "A1 A2 B C D1 D2 E F", "P": "A1 A2 B E F G1 G2", "Q": "A1 A2 B C D1 D2 E F M", "R": "A1 A2 B E F G1 G2 M", "S": "A1 A2 C D1 D2 F G1 G2", "T": "A1 A2 I L", "U": "B C D1 D2 E F",
"V": "E F J K", "W": "B C E F K M", "X": "H J K M", "Y": "H J L", "Z": "A1 A2 D1 D2 J K",
"0": "A1 A2 B C D1 D2 E F J K", "1": "B C J", "2": "A1 A2 B D1 D2 E G1 G2", "3": "A1 A2 B C D1 D2 G2", "4": "B C F G1 G2", "5": "A1 A2 D1 D2 F G1 M", "6": "A1 A2 C D1 D2 E F G1 G2",
"7": "A1 A2 J L", "8": "A1 A2 B C D1 D2 E F G1 G2", "9": "A1 A2 B C D1 D2 F G1 G2",
"-": "G1 G2", "+": "G1 G2 I L", "*": "G1 G2 H I J K L M", "/": "J K", "\\": "H M", "_": "D1 D2", "=": "D1 D2 G1 G2", "(": "A2 D2 I L", ")": "A1 D1 I L", "[": "A1 D1 E F", "]": "A2 D2 B C",
"{": "A2 D2 G1 I L", "}": "A1 D1 G2 I L", "<": "J M", ">": "H K", "?": "A1 A2 B G2 L", '"': "F I", "'": "I", "`": "H", "|": "I L", "#": "B C D1 D2 G1 G2 I L", "$": "A1 A2 C D1 D2 F G1 G2 I L",
"%": "A1 C D2 F G1 G2 I J K L", "&": "A1 D1 D2 E G1 H I M", "@": "A1 A2 B D1 D2 E F G2 I", "^": "K M", "~": "G1 G2",
"°": "A1 F G1 I", "±": "D1 D2 G1 G2 I L", "×": "H J K M", "÷": "J K", "−": "G1 G2", "–": "G1 G2", "—": "G1 G2", "‘": "H", "’": "J", "“": "F I", "”": "F I", "´": "J",
"µ": "B E F G1 G2", "Ω": "A1 A2 B F K M", "¥": "G1 G2 H J L", "€": "A1 A2 D1 D2 E F G1 G2", "£": "A2 D1 D2 G1 G2 I L", "¢": "D1 D2 E G1 G2 I L", "¬": "C G1 G2", "¯": "A1 A2",
"→": "G1 G2 H K", "←": "G1 G2 J M", "↑": "I K L M", "↓": "H I J L", "Δ": "D1 D2 K M", "Σ": "A1 A2 D1 D2 H K", "π": "C E G1 G2", "λ": "H K M", "≠": "D1 D2 G1 G2 J K", "Ø": "A1 A2 B C D1 D2 E F J K",
"Æ": "A1 A2 E F G1 G2 I L D2", "Œ": "A1 A2 D1 D2 E F G2 I L", "ß": "A1 A2 C D2 E F G1 G2 J", "‹": "J M", "›": "H K", "\u00ad": "G1 G2",
}
LIT.update({"μ": LIT["µ"], "∆": LIT["Δ"], "∑": LIT["Σ"], "\u2126": LIT["Ω"], "⁄": LIT["/"]})


def lit(ch):
    if ch in LIT:
        return LIT[ch]
    up = {"ß": "ß", "æ": "Æ", "œ": "Œ", "ø": "Ø", "ı": "I"}.get(ch) or unicodedata.normalize("NFD", ch)[0].upper()
    return LIT.get(up) if ch.isalpha() else None


def build(chars, deg=8):
    seg = shapes()
    lsb = 70
    adv = W + 2 * lsb + 34
    out = {}
    place = lambda p, dx=lsb: transform(slant(p, deg), 1, 0, 0, 1, dx - 12, 0)
    r = T * .56
    for ch in chars:
        if ch in " \u00a0":
            out[ch] = (None, adv)
        elif ch in ".,:;!…·•":
            y2 = H * .62
            parts = {".": [(r, r)], ",": [(r, r)], ":": [(r, H * .26), (r, y2)], ";": [(r, H * .26), (r, y2)], "!": [(r, r)], "·": [(r, H / 2)], "•": [(r, H / 2)],
                     "…": [(r, r), (r + 170, r), (r + 340, r)]}[ch]
            p = [circle(x, y, r if ch != "•" else r * 1.6) for x, y in parts]
            if ch in ",;":
                x, y = parts[0]
                p.append(polygon([(x - r * .2, y - r * .4), (x + r, y), (x + r * .1, y - r * 2.1), (x - r * .75, y - r * 2.1)]))
            if ch == "!":
                p.append(bar(r, H * .24, r, H - T / 2 + T / 2))
            w = max(x for x, y in parts) + r
            out[ch] = (place(union(p), 62), round(w + 124))
        else:
            s = lit(ch)
            if s:
                p = union([seg[k] for k in s.split()])
                out[ch] = (place(p), adv)
    return out


def all_segments(deg=8):
    seg = shapes()
    return transform(slant(union(list(seg.values())), deg), 1, 0, 0, 1, 58, 0), W + 140 + 34
