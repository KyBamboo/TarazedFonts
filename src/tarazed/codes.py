"""Fonts that say it another way: bar code, Morse, Braille, flags, bit streams, parts."""
import math

from pathops import Path

from .engine import Params, circle, minus, outline, polygon, stroke, transform, union
from .symbols import skeleton
from .walk import bounds, join, oval, rect, rim, round_rect

LABEL = Params(sv=88, sh=76, k=.585, l="tail")


def caption(ch, cx, y, size):
    """Small plain letter centerd on cx, standing on y; size is its cap height."""
    g = skeleton(LABEL, ch)
    if not g.items:
        return None
    p = outline(g)
    x0, _, x1, _ = bounds(p)
    s = size / 700
    return transform(p, s, 0, 0, s, cx - (x0 + x1) / 2 * s, y)


def both_cases(table):
    return {**table, **{k.lower(): v for k, v in table.items() if k.isalpha() and k.lower() not in table}}


# ---------------------------------------------------------------- Code 39

C39 = {
    "0": "nnnwwnwnn", "1": "wnnwnnnnw", "2": "nnwwnnnnw", "3": "wnwwnnnnn", "4": "nnnwwnnnw", "5": "wnnwwnnnn", "6": "nnwwwnnnn", "7": "nnnwnnwnw", "8": "wnnwnnwnn", "9": "nnwwnnwnn",
    "A": "wnnnnwnnw", "B": "nnwnnwnnw", "C": "wnwnnwnnn", "D": "nnnnwwnnw", "E": "wnnnwwnnn", "F": "nnwnwwnnn", "G": "nnnnnwwnw", "H": "wnnnnwwnn", "I": "nnwnnwwnn", "J": "nnnnwwwnn",
    "K": "wnnnnnnww", "L": "nnwnnnnww", "M": "wnwnnnnwn", "N": "nnnnwnnww", "O": "wnnnwnnwn", "P": "nnwnwnnwn", "Q": "nnnnnnwww", "R": "wnnnnnwwn", "S": "nnwnnnwwn", "T": "nnnnwnwwn",
    "U": "wwnnnnnnw", "V": "nwwnnnnnw", "W": "wwwnnnnnn", "X": "nwnnwnnnw", "Y": "wwnnwnnnn", "Z": "nwwnwnnnn",
    "-": "nwnnnnwnw", ".": "wwnnnnwnn", " ": "nwwnnnwnn", "*": "nwnnwnwnn", "$": "nwnwnwnnn", "/": "nwnwnnnwn", "+": "nwnnnwnwn", "%": "nnnwnwnwn",
}


def barcode():
    """Code 39. Bars and spaces are 1 or 3 modules wide; every character is 16 modules."""
    m = 34
    out = {}
    for ch, code in both_cases(C39).items():
        x, parts = 0, []
        for i, c in enumerate(code):
            w = m * (3 if c == "w" else 1)
            if i % 2 == 0:
                parts.append(rect(x, 0, x + w, 700))
            x += w
        if ch not in " ":
            parts.append(caption(ch.upper(), x / 2, -190, 135) if ch != "*" else caption("*", x / 2, -270, 135))
        out[ch] = (join([p for p in parts if p is not None]), x + m)
    return out


# ---------------------------------------------------------------- Morse and Braille

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.",
    "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--", "/": "-..-.", "(": "-.--.", ")": "-.--.-", "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-", "+": ".-.-.",
    "-": "-....-", "_": "..--.-", '"': ".-..-.", "$": "...-..-", "@": ".--.-.",
}


def morse():
    """Dash is three dots long, the gap inside a letter is one dot, between letters three."""
    u, y, h = 78, 310, 46
    out = {" ": (None, 4 * u), "\u00a0": (None, 4 * u)}
    for ch, code in both_cases(MORSE).items():
        x, parts = 0, []
        for c in code:
            w = u if c == "." else 3 * u
            parts.append(circle(x + u / 2, y, h) if c == "." else round_rect(x - 7, y - h, x + w + 7, y + h, h))
            x += w + u
        out[ch] = (transform(join(parts), 1, 0, 0, 1, u, 0), x - u + 3 * u)
    return out


BRAILLE = {"a": "1", "b": "12", "c": "14", "d": "145", "e": "15", "f": "124", "g": "1245", "h": "125", "i": "24", "j": "245", "k": "13", "l": "123", "m": "134", "n": "1345", "o": "135", "p": "1234",
           "q": "12345", "r": "1235", "s": "234", "t": "2345", "u": "136", "v": "1236", "w": "2456", "x": "1346", "y": "13456", "z": "1356",
           "1": "1", "2": "12", "3": "14", "4": "145", "5": "15", "6": "124", "7": "1245", "8": "125", "9": "24", "0": "245",
           "#": "3456", ",": "2", ";": "23", ":": "25", ".": "256", "!": "235", "?": "236", "'": "3", "-": "36"}


def braille():
    """Uncontracted Braille. Capitals bring their own dot-6 sign; faint pips mark the empty dots."""
    pos = {"1": (0, 2), "2": (0, 1), "3": (0, 0), "4": (1, 2), "5": (1, 1), "6": (1, 0)}
    s, x0 = 230, 110

    def cell(dots, dx=0):
        return [circle(dx + x0 + s * a, 120 + s * b, 74 if k in dots else 15) for k, (a, b) in pos.items()]
    adv = 2 * x0 + s + 70
    out = {" ": (join(cell("")), adv), "\u00a0": (join(cell("")), adv)}
    for ch, d in BRAILLE.items():
        out[ch] = (join(cell(d)), adv)
        if ch.isalpha():
            out[ch.upper()] = (join(cell("6") + cell(d, adv)), 2 * adv)
    for i in range(256):
        if i < 64:
            out[chr(0x2800 + i)] = (join(cell("".join(str(k + 1) for k in range(6) if i >> k & 1))), adv)
    return out


# ---------------------------------------------------------------- Semaphore

# Arm directions as the reader sees them, clockwise from straight down.
S, SW, W, NW, N, NE, E, SE = range(8)
FLAGS = {"A": (S, SW), "B": (S, W), "C": (S, NW), "D": (S, N), "E": (S, NE), "F": (S, E), "G": (S, SE), "H": (SW, W), "I": (SW, NW), "J": (N, E), "K": (SW, N), "L": (SW, NE), "M": (SW, E), "N": (SW, SE),
         "O": (W, NW), "P": (W, N), "Q": (W, NE), "R": (W, E), "S": (W, SE), "T": (NW, N), "U": (NW, NE), "V": (N, SE), "W": (NE, E), "X": (NE, SE), "Y": (NW, E), "Z": (E, SE)}


def semaphore():
    """A signaller with two flags. Digits use A to I and K, as on the wire."""
    cx, cy, w = 480, 430, 960

    def figure(arms):
        body = [circle(cx, 640, 70), polygon([(cx - 78, 545), (cx + 78, 545), (cx + 58, 250), (cx - 58, 250)]), rect(cx - 56, -20, cx - 10, 270), rect(cx + 10, -20, cx + 56, 270)]
        flags = []
        for k, d in enumerate(arms):
            a = -math.pi / 2 - d * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            sx = cx + (52 if c > .1 else -52 if c < -.1 else (52 if k else -52)) * 1.0
            sy = 505
            L = 400
            ex, ey = sx + c * L, sy + s * L
            body.append(stroke([("M", (sx, sy)), ("L", (sx + c * 205, sy + s * 205))], False, 44, 44, 0, "round", "round"))
            body.append(stroke([("M", (sx + c * 190, sy + s * 190)), ("L", (ex, ey))], False, 15, 15))
            side = 1 if (c < -.1 or (abs(c) <= .1 and k == 0)) else -1
            if s < -.1 and abs(c) > .1:
                side = -side
            nx, ny = -s * side * 165, c * side * 165
            q0, q1 = (sx + c * 235, sy + s * 235), (ex, ey)
            f = polygon([q0, q1, (q1[0] + nx, q1[1] + ny), (q0[0] + nx, q0[1] + ny)])
            flags.append(union([rim(f, 14), polygon([q0, q1, (q1[0] + nx, q1[1] + ny)])]))
        return union(body + flags)
    out = {}
    for ch, arms in FLAGS.items():
        out[ch] = out[ch.lower()] = (figure(arms), w)
    for ch, k in zip("1234567890", "ABCDEFGHIK"):
        out[ch] = out[k]
    out[" "] = out["\u00a0"] = (figure((S, S)), w)
    return out


# ---------------------------------------------------------------- bit streams

def nrz():
    """Each character as its eight ASCII bits, most significant first, NRZ-L, with a caption.

    Seven-bit ASCII always starts with a 0, so every trace begins low and the letters join up.
    """
    b, lo, hi, t = 120, 130, 560, 30
    out = {}
    for i in range(32, 127):
        ch = chr(i)
        bits = [i >> k & 1 for k in range(7, -1, -1)]
        pts, y = [(0, lo)], lo
        for k, v in enumerate(bits):
            ny = hi if v else lo
            if ny != y:
                pts += [(k * b, y), (k * b, ny)]
                y = ny
        pts.append((8 * b, y))
        if y == hi:
            pts.append((8 * b, lo))
        segs = [("M", pts[0])] + [("L", q) for q in pts[1:]]
        parts = [stroke(segs, False, t, t, 0, "square", "miter")]
        parts += [rect(k * b - 5, 40, k * b + 5, 72) for k in range(8)]
        parts.append(rect(-7, 40, 7, 96))
        lab = caption(ch, 4 * b, -165, 150)
        if lab is not None:
            parts.append(lab)
        out[ch] = (union(parts), 8 * b)
    return out


def papertape():
    """One-inch punched tape: seven ASCII bits, even parity in track 8, sprocket hole after track 3."""
    u = 118
    out = {}
    for i in range(32, 127):
        bits = [i >> k & 1 for k in range(7)]
        bits.append(sum(bits) & 1)
        rows = bits[:3] + [None] + bits[3:]
        tape = rect(-4, -230, u + 4, -230 + 9.6 * u)
        holes = []
        for k, v in enumerate(rows):
            y = -230 + (k + .8) * u
            if v is None:
                holes.append(circle(u / 2, y, 19))
            elif v:
                holes.append(circle(u / 2, y, 42))
        out[chr(i)] = (minus(tape, join(holes)), u)
    out["\u00a0"] = out[" "]
    return out


# ---------------------------------------------------------------- schematic symbols

def _parts():
    t = 26
    ln = lambda *p, w=t: stroke([("M", p[0])] + [("L", q) for q in p[1:]], False, w, w, 0, "round", "round")
    ring = lambda x, y, r, w=t: minus(circle(x, y, r + w / 2), circle(x, y, r - w / 2))
    y = 350
    arrow = lambda x, yy, a, s=70: polygon([(x, yy), (x - s * math.cos(a - .42), yy - s * math.sin(a - .42)), (x - s * math.cos(a + .42), yy - s * math.sin(a + .42))])
    W = 1000
    lead = [ln((0, y), (250, y)), ln((750, y), (W, y))]
    P = {}
    zig = [(250, y)] + [(250 + 500 * (i + .5) / 6, y + (110 if i % 2 == 0 else -110)) for i in range(6)] + [(750, y)]
    P["R"] = lead + [ln(*zig)]
    P["C"] = [ln((0, y), (455, y)), ln((545, y), (W, y)), ln((455, y - 190), (455, y + 190)), ln((545, y - 190), (545, y + 190))]
    coil = [("M", (0, y)), ("L", (220, y))]
    for i in range(4):
        x = 220 + 140 * i
        coil += [("C", (x, y + 105), (x + 140, y + 105), (x + 140, y))]
    coil.append(("L", (W, y)))
    P["L"] = [stroke(coil, False, t, t, 0, "round", "round")]
    tri = polygon([(350, y + 170), (350, y - 170), (640, y)])
    P["D"] = [ln((0, y), (W, y)), tri, ln((640, y - 170), (640, y + 170))]
    P["Z"] = [ln((0, y), (W, y)), tri, ln((575, y - 215), (640, y - 170), (640, y + 170), (705, y + 215))]
    P["E"] = P["D"] + [ln((560, y + 210), (660, y + 330)), arrow(690, y + 366, .876), ln((690, y + 170), (790, y + 290)), arrow(820, y + 326, .876)]
    P["K"] = [ln((0, y), (W, y)), tri, ln((575, y - 120), (575, y - 170), (640, y - 170), (640, y + 170), (705, y + 170), (705, y + 120))]

    def bjt(npn):
        c = [ln((0, y), (400, y)), ln((400, y - 170), (400, y + 170), w=34), ln((400, y + 70), (640, y + 230), (640, y + 420)), ln((400, y - 70), (640, y - 230), (640, y - 420)), ring(500, y, 290)]
        a = math.atan2(-160, 240)
        c.append(arrow(590, y - 197, a, 95) if npn else arrow(430, y - 90, a + math.pi, 95))
        return c
    P["Q"], P["P"] = bjt(True), bjt(False)
    P["M"] = [ln((0, y - 130), (330, y - 130), (330, y + 150)), ln((420, y + 190), (420, y + 90)), ln((420, y + 50), (420, y - 50)), ln((420, y - 90), (420, y - 190)), ln((420, y + 140), (700, y + 140), (700, y + 420)),
              ln((420, y - 140), (700, y - 140), (700, y - 420)), ln((420, y), (700, y), (700, y - 140)), arrow(440, y, math.pi, 100)]
    amp = [ln((260, y + 330), (260, y - 330), (820, y), (260, y + 330)), ln((820, y), (W, y))]
    P["O"] = amp + [ln((0, y + 165), (260, y + 165)), ln((0, y - 165), (260, y - 165)), ln((320, y + 165), (410, y + 165)), ln((320, y - 165), (410, y - 165)), ln((365, y - 210), (365, y - 120))]
    P["A"] = [ln((500, -70), (500, 720)), ln((250, 720), (500, 380), (750, 720), (250, 720))]
    P["G"] = [ln((500, 640), (500, 330)), ln((270, 330), (730, 330)), ln((350, 220), (650, 220)), ln((430, 110), (570, 110))]
    P["H"] = [ln((500, 640), (500, 300)), ln((290, 300), (710, 300)), ln((300, 300), (210, 130)), ln((500, 300), (410, 130)), ln((700, 300), (610, 130))]
    P["B"] = [ln((0, y), (345, y)), ln((655, y), (W, y))] + [ln((x, y - h), (x, y + h), w=t if h > 120 else 40) for x, h in ((345, 210), (448, 100), (551, 210), (655, 100))]
    src = [ln((500, -70), (500, 110)), ln((500, 590), (500, 770)), ring(500, y, 240)]
    P["V"] = src + [ln((500, 440), (500, 530)), ln((455, 485), (545, 485)), ln((455, 215), (545, 215))]
    P["I"] = src + [ln((500, 200), (500, 420)), arrow(500, 510, math.pi / 2, 110)]
    P["W"] = src + [stroke([("M", (350, y)), ("C", (400, y + 190), (450, y + 190), (500, y)), ("C", (550, y - 190), (600, y - 190), (650, y))], False, t, t, 0, "round", "round")]
    P["S"] = [ln((0, y), (290, y)), ln((710, y), (W, y)), ln((325, y + 12), (690, y + 200)), ring(320, y, 30), ring(680, y, 30)]
    P["F"] = [ln((0, y), (W, y)), ln((250, y - 100), (750, y - 100), (750, y + 100), (250, y + 100), (250, y - 100))]
    P["X"] = [ln((0, y), (370, y)), ln((630, y), (W, y)), ln((370, y - 180), (370, y + 180)), ln((630, y - 180), (630, y + 180)), ln((440, y - 210), (560, y - 210), (560, y + 210), (440, y + 210), (440, y - 210))]

    def winding(x, d):
        s = [("M", (x - d * 180, 740)), ("L", (x, 740)), ("L", (x, 630))]
        for i in range(4):
            a = 630 - 140 * i
            s.append(("C", (x + d * 105, a), (x + d * 105, a - 140), (x, a - 140)))
        return s + [("L", (x, -40)), ("L", (x - d * 180, -40))]
    P["T"] = [stroke(winding(300, 1), False, t, t, 0, "round", "round"), stroke(winding(700, -1), False, t, t, 0, "round", "round"), ln((470, 40), (470, 660)), ln((530, 40), (530, 660))]
    P["N"] = [ln((0, y), (260, y)), ln((260, y + 260), (260, y - 260), (690, y), (260, y + 260)), ring(735, y, 42), ln((780, y), (W, y))]
    gate = [("M", (250, y - 240)), ("L", (250, y + 240)), ("L", (480, y + 240)), ("C", (800, y + 240), (800, y - 240), (480, y - 240)), ("L", (250, y - 240))]
    pins = [ln((0, y + 120), (250, y + 120)), ln((0, y - 120), (250, y - 120))]
    P["Y"] = pins + [stroke(gate, False, t, t, 0, "round", "round"), ln((722, y), (W, y))]
    org = [("M", (230, y - 240)), ("C", (330, y - 90), (330, y + 90), (230, y + 240)), ("L", (420, y + 240)), ("C", (600, y + 240), (720, y + 120), (780, y)), ("C", (720, y - 120), (600, y - 240), (420, y - 240)), ("L", (230, y - 240))]
    P["U"] = [ln((0, y + 120), (290, y + 120)), ln((0, y - 120), (290, y - 120)), stroke(org, False, t, t, 0, "round", "round"), ln((780, y), (W, y))]
    P["J"] = [ln((0, y), (W, y)), ln((500, y), (500, -70)), circle(500, y, 48)]
    P["+"] = [ln((0, y), (W, y)), ln((500, 770), (500, -70))]
    P["-"] = [ln((0, y), (W, y))]
    P["|"] = [ln((500, 770), (500, -70))]
    P["."] = [circle(500, y, 48)]
    return P


SYMBOL_NAMES = {"A": "antenna", "B": "battery", "C": "capacitor", "D": "diode", "E": "LED", "F": "fuse", "G": "ground", "H": "chassis ground", "I": "current source", "J": "junction", "K": "Schottky diode",
                "L": "inductor", "M": "N-channel MOSFET", "N": "inverter", "O": "op amp", "P": "PNP transistor", "Q": "NPN transistor", "R": "resistor", "S": "switch", "T": "transformer", "U": "OR gate",
                "V": "voltage source", "W": "AC source", "X": "crystal", "Y": "AND gate", "Z": "Zener diode"}


def schematic():
    """Type the reference letter, get the part. Every symbol is one em wide so they chain."""
    out = {" ": (None, 1000), "\u00a0": (None, 1000)}
    for ch, parts in both_cases(_parts()).items():
        out[ch] = (union(parts), 1000)
    return out


# ---------------------------------------------------------------- seven segments

SEVEN = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
         "A": "abcefg", "B": "cdefg", "C": "adef", "D": "bcdeg", "E": "adefg", "F": "aefg", "G": "acdef", "H": "bcefg", "I": "ef", "J": "bcde", "K": "acefg", "L": "def", "M": "abcefm", "N": "abcef", "O": "abcdef",
         "P": "abefg", "Q": "abcfg", "R": "aef", "S": "afgcd", "T": "defg", "U": "bcdef", "V": "cde", "W": "bcdefm", "X": "bcefg", "Y": "bcdfg", "Z": "abged",
         "b": "cdefg", "c": "deg", "d": "bcdeg", "h": "cefg", "i": "c", "l": "ef", "n": "ceg", "o": "cdeg", "q": "abcfg", "r": "eg", "t": "defg", "u": "cde",
         "-": "g", "_": "d", "=": "dg", "°": "abfg", "'": "f", '"': "bf", "[": "adef", "]": "abcd", "(": "adef", ")": "abcd", "?": "abeg", "±": "g", "−": "g", "–": "g", "—": "g"}


def seven(ghost=False):
    """Seven-segment digits, upright, with letters as close as seven bars allow."""
    w, h, t, g = 420, 720, 92, 8
    s = t / 2
    m = h / 2

    def hbar(y, cut):
        a, b = g + s * .2, w - g - s * .2
        if cut == "top":
            return polygon([(a, y + s), (b, y + s), (b - t, y - s), (a + t, y - s)])
        if cut == "bot":
            return polygon([(a, y - s), (b, y - s), (b - t, y + s), (a + t, y + s)])
        return polygon([(a + s * .4, y), (a + s * 1.3, y + s), (b - s * 1.3, y + s), (b - s * .4, y), (b - s * 1.3, y - s), (a + s * 1.3, y - s)])

    def vbar(right, up):
        y0, y1 = (m + g, h - g - s * .2) if up else (g + s * .2, m - g)
        q = [(0, y1), (0, y0 + s * .15), (s * .9, y0 - s * 0 + s * .0), (t, y0 + s * .95), (t, y1 - t)] if up else [(0, y0), (0, y1 - s * .15), (s * .9, y1), (t, y1 - s * .95), (t, y0 + t)]
        return polygon([(w - x, y) for x, y in q] if right else q)
    seg = {"a": hbar(h - s, "top"), "d": hbar(s, "bot"), "g": hbar(m, "mid"), "f": vbar(False, True), "e": vbar(False, False), "b": vbar(True, True), "c": vbar(True, False),
           "m": rect(w / 2 - s * .8, m + g + s * 1.2, w / 2 + s * .8, h - t - g)}
    adv, dx = w + 150, 75
    put = lambda p: transform(p, 1, 0, 0, 1, dx, 0)
    if ghost:
        return put(join([seg[k] for k in "abcdefg"])), adv
    out = {" ": (None, adv), "\u00a0": (None, adv)}
    for ch in {**SEVEN, **{k.lower(): v for k, v in SEVEN.items() if k.isalpha()}}:
        code = SEVEN.get(ch) or SEVEN[ch.upper()]
        parts = [seg[k] for k in code if k != "m"]
        if "m" in code:
            parts.append(seg["m"] if ch.upper() == "M" else transform(seg["m"], 1, 0, 0, 1, 0, -(m - s * .2)))
        out[ch] = (put(join(parts)), adv)
    r = 50
    out["."] = (circle(75, r, r), 150)
    out[","] = (union([circle(75, r, r), polygon([(60, 30), (125, 50), (85, -75), (35, -75)])]), 150)
    out[":"] = (join([circle(85, h * .28, r), circle(85, h * .70, r)]), 170)
    return out
