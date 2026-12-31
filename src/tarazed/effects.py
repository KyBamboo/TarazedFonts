"""Treatments applied to a skeleton or an outline: stencil, inline, shadow, trace pads."""
import math

from pathops import LineCap, LineJoin, Path

from .engine import (both, circle, flatten, item_path, minus, outline, polygon, split_cubic, stroke, sweep, transform, union)


# ---------------------------------------------------------------- center-line helpers

def poly_of(segs, n=10):
    out, cur = [], None
    for s in segs:
        if s[0] == "M":
            cur = s[1]
            out.append(cur)
        elif s[0] == "L":
            for i in range(1, n + 1):
                out.append((cur[0] + (s[1][0] - cur[0]) * i / n, cur[1] + (s[1][1] - cur[1]) * i / n))
            cur = s[1]
        else:
            for i in range(1, n + 1):
                out.append(split_cubic(cur, s[1], s[2], s[3], i / n)[0][3])
            cur = s[3]
    return out


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def poly_dist(p, poly):
    return min(seg_dist(p, a, b) for a, b in zip(poly, poly[1:]))


def free_ends(lines, tol, own=0):
    """For each open center line: is its (start, end) clear of every other line?

    own > 0 also checks the line against itself beyond that distance from the end.
    """
    polys = [poly_of(s) + ([poly_of(s)[0]] if c else []) for s, c in lines]
    out = []
    for i, (segs, closed) in enumerate(lines):
        if closed:
            out.append((False, False))
            continue
        res = []
        for p in (polys[i][0], polys[i][-1]):
            ok = all(poly_dist(p, q) > tol for j, q in enumerate(polys) if j != i)
            if ok and own:
                seq = polys[i] if p == polys[i][0] else polys[i][::-1]
                run, k = 0, 0
                while k + 1 < len(seq) and run < own:
                    run += math.dist(seq[k], seq[k + 1])
                    k += 1
                if len(seq) - k > 2:
                    ok = poly_dist(p, seq[k:]) > tol
            res.append(ok)
        out.append(tuple(res))
    return out


def seg_len(p, s):
    pts = poly_of([("M", p), s], 16)
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def trim_end(segs, m):
    """Shorten a center line at its end by length m."""
    segs = list(segs)
    while m > 0 and len(segs) > 1:
        p = segs[-2][-1]
        s = segs[-1]
        n = seg_len(p, s)
        if n <= m and len(segs) > 2:
            segs.pop()
            m -= n
            continue
        t = max(.05, 1 - m / n) if n else 1
        if s[0] == "L":
            segs[-1] = ("L", (p[0] + (s[1][0] - p[0]) * t, p[1] + (s[1][1] - p[1]) * t))
        else:
            a, _ = split_cubic(p, s[1], s[2], s[3], t)
            segs[-1] = ("C", a[1], a[2], a[3])
        break
    return segs


def rev(segs):
    from .engine import reverse
    p, r = reverse(segs[0][1], segs[1:])
    return [("M", p)] + r


def trim(segs, start, end):
    if end:
        segs = trim_end(segs, end)
    if start:
        segs = rev(trim_end(rev(segs), start))
    return segs


# ---------------------------------------------------------------- effects

def inline(g, f, ch, width=26, margin=44):
    """Solid letter with a line engraved along its spine."""
    from .symbols import skeleton
    body = outline(g)
    q = f.clone(cap="square", join="miter", serif=None)
    spine = skeleton(q, ch)
    cuts, pens = [], []
    items = [i for i in spine.items if i[0] in "SD"]
    for it, (segs, closed) in zip(items, spine.lines(along=True)):
        params = it[-1][1] if isinstance(it[-1], tuple) and it[-1] and it[-1][0] == "params" else f
        pen = min(params.sv, params.sh) * (it[1].k if it[0] == "S" else it[3])
        pens.append(pen)
        if pen > width * 2.6:
            cuts.append(stroke(segs, closed, width, width, 0, "butt", "miter"))
    for it in spine.items:
        if it[0] == "O" and it[2] > width * 4:
            cuts.append(circle(*it[1], width * .9))
    if not cuts:
        return body
    m = min([margin] + [(p - width) / 2 * .8 for p in pens if p > width * 2.6])
    rim = Path(body)
    rim.stroke(2 * m, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 4)
    rim.convertConicsToQuads()
    rim.simplify(fix_winding=True)
    return minus(body, minus(union(cuts), rim))


def shadow(g, f, ch, line=20, depth=(78, -78)):
    """Hollow face with a solid block behind it."""
    face = outline(g)
    rim = Path(face)
    rim.stroke(line * 2, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 4)
    rim.convertConicsToQuads()
    rim.simplify(fix_winding=True)
    hollow = minus(face, rim)
    return minus(sweep(face, *depth), hollow)


PAD = 1.62


def trace(g, f, ch, hole=.62):
    """Board trace: 45-degree corners, plated via on every loose end."""
    lines = g.lines()
    ends = free_ends(lines, f.sv * .8, own=f.sv * 3)
    items = [i for i in g.items if i[0] in "SD"]
    parts, vias = [], []
    for it, (segs, closed), (a, b) in zip(items, lines, ends):
        params = it[-1][1] if isinstance(it[-1], tuple) and it[-1] and it[-1][0] == "params" else f
        k = it[1].k if it[0] == "S" else it[3]
        w = params.sv * k
        R = w * PAD * (1.0 if w > 36 else .9)
        d = R - w / 2
        if ch in "*=≈≠" or (params is not f and w < f.sv * .87):
            a = b = False       # small parts such as accents stay plain
        if len(segs) == 2 and seg_len(segs[0][1], segs[1]) < (3.3 if a and b else 1.7) * R:
            a = b = False
        segs = trim(segs, d if a else 0, d if b else 0)
        parts.append(stroke(segs, closed, w, w, 0, "round", "round"))
        for on, q in ((a, segs[0][1]), (b, segs[-1][-1])):
            if on and all(math.dist(q, v[0]) > R + v[1] + 14 for v in vias):
                vias.append((q, R, w))
    for it in g.items:
        if it[0] == "O":
            vias.append((it[1], it[2] / 2, f.sv))
        elif it[0] in "FP":
            parts.append(item_path(f, it))
    out = union(parts + [circle(*p, R) for p, R, w in vias])
    holes = [circle(*p, R * hole * .82) for p, R, w in vias if R > 30]
    return minus(out, union(holes)) if holes else out


GAP = 40
AFTER = set("BDEFKLPRÞþbhkpnmr") | set("NMß")
BEFORE = set("dqagu") | set("NM")
MIDDLE = set("OCGQSUocse0386925") | {"&", "@", "Ω", "θ", "φ", "€", "∞"}


def stencil(g, f, ch):
    """Bridges cut through the letter so every counter stays attached."""
    import unicodedata
    base = unicodedata.normalize("NFD", ch)[0]
    base = {"Ø": "O", "ø": "o", "Ð": "D", "ı": "i"}.get(base, base)
    body = outline(g)
    if not list(body.segments):
        return body
    pts = [p for c in flatten(body, 4) for p in c]
    top = f.H if base.isupper() or base.isdigit() else f.X
    main = [p for p in pts if -30 <= p[1] <= top + 20] or pts
    x0, x1 = min(p[0] for p in main), max(p[0] for p in main)
    if base in "IÎÌÍÏ":
        return body
    cuts = []

    def vert(x, lo=None, hi=None):
        lo = -260 if lo is None else lo
        hi = (top + 30 if base.isupper() or base in "aegosunmqpr0123456789" else 900) if hi is None else hi
        cuts.append(polygon([(x - GAP / 2, lo), (x + GAP / 2, lo), (x + GAP / 2, hi), (x - GAP / 2, hi)]))

    if f.serif and base in "BDEFKLPRÞþbhkpnmrNMßdqau":
        x0 += f.sl if base not in "dqau" else 0
        x1 -= f.sl if base in "NMdqau" else 0
    s = f.sv * (f.heavy if base in "Mm" else 1)
    mid = (x0 + x1) / 2
    if base in AFTER:
        vert(x0 + s + GAP / 2 - 2)
    if base in BEFORE and base not in "gq":
        vert(x1 - s - GAP / 2 + 2, hi=top + 30)
    if base in "gq":
        vert(x1 - s - GAP / 2 + 2, hi=top + 30)
    if base in MIDDLE:
        vert(mid)
    if base == "A":
        vert(mid, 0, f.H * .45)
    elif base == "4":
        vert(x0 + (x1 - x0) * .74 - s / 2 - GAP / 2 + 1, 0, f.H * .42)
    elif base == "H":
        vert(mid)
    elif base == "Z" or base == "z" or base == "7":
        n = top
        y = n * .5
        cuts.append(polygon([(x0 - 9, y - GAP * .6), (x1 + 9, y - GAP * .6), (x1 + 9, y + GAP * .6), (x0 - 9, y + GAP * .6)]))
    elif base in "Tt":
        cuts.append(polygon([(x0 - 9, top - f.sh - GAP), (x1 + 9, top - f.sh - GAP), (x1 + 9, top - f.sh), (x0 - 9, top - f.sh)]))
    elif base in "VvWwYyXx":
        y = {"V": .36, "v": .36, "W": .4, "w": .4, "Y": .36, "y": -1, "X": -1, "x": -1}[base] * top
        if y > 0:
            cuts.append(polygon([(x0 - 9, y), (x1 + 9, y), (x1 + 9, y + GAP), (x0 - 9, y + GAP)]))
    elif base == "J":
        vert(mid)
    elif base == "l" or base == "j" or base == "f":
        if base == "f":
            cuts.append(polygon([(x0 - 9, top - f.sh - GAP), (x1 + 99, top - f.sh - GAP), (x1 + 99, top - f.sh), (x0 - 9, top - f.sh)]))
    elif ch == "%":
        w0 = 300 * f.wf + (f.sv - 90) * .3
        vert(x0 + w0 / 2, f.H * .4, f.H + 30)
        vert(x1 - w0 / 2, -30, f.H * .6)
    if ch in "©®":
        vert(mid)
    return minus(body, union(cuts)) if cuts else body
