"""Letters built by walking something along the center line: tubes, rope, rails, thorns."""
import math

from pathops import Path

from .effects import free_ends, trim
from .engine import circle, draw_segs, item_path, minus, outline, polygon, stroke, union
from .walk import join, oval, pieces, resample, rng, swell, turned


def strands(g, f, tol=.8, own=3):
    """Every center line with its pen width and whether each end is loose."""
    lines = g.lines()
    ends = free_ends(lines, f.sv * tol, own=f.sv * own)
    out = []
    for it, (segs, closed), e in zip([i for i in g.items if i[0] in "SD"], lines, ends):
        q = it[-1][1] if isinstance(it[-1], tuple) and it[-1] and it[-1][0] == "params" else f
        w = q.sv * (it[1].k if it[0] == "S" else it[3])
        if q is not f and w < f.sv * .87:
            e = (False, False)          # accents and superscripts keep plain ends
        out.append((segs, closed, w, e))
    return out


def dots_of(g):
    return [(it[1], it[2] / 2) for it in g.items if it[0] == "O"]


def fills(g):
    return [item_path(g.f, it) for it in g.items if it[0] in "FP"]


def walked(segs, closed, step, inset=0):
    """Evenly spaced stations along a strand, corner to corner."""
    pts, cuts = pieces(segs)
    if closed and len(cuts) == 2:
        return [resample(pts, step, True)[0]]
    return [resample(pts[a:b + 1], step, inset=inset)[0] for a, b in zip(cuts, cuts[1:]) if b > a]


# ---------------------------------------------------------------- parallel lines

def tube(g, f, ch, line=24):
    """Hollow tube: only the edge of a round stroke."""
    S = strands(g, f)
    dots = dots_of(g)
    outer = union([stroke(s, c, w, w, 0, "round", "round") for s, c, w, e in S] + [circle(*p, r) for p, r in dots] + fills(g))
    inner = [stroke(s, c, w - 2 * line, w - 2 * line, 0, "round", "round") for s, c, w, e in S if w > 2.8 * line] + [circle(*p, r - line) for p, r in dots if r > 1.6 * line]
    return minus(outer, union(inner)) if inner else outer


def neon(g, f, ch):
    """A bright line inside a thin glass outline."""
    S = strands(g, f)
    glass = tube(g, f, ch, 15)
    core = [stroke(s, c, max(20, w * .26), max(20, w * .26), 0, "round", "round") for s, c, w, e in S if w > 70] + [circle(*p, r * .42) for p, r in dots_of(g) if r > 40]
    return union([glass] + core)


def prism(g, f, ch):
    """Three parallel lines, open at the ends."""
    S = strands(g, f)

    def ink(k, cap):
        return union([stroke(s, c, w * k, w * k, 0, cap, "miter") for s, c, w, e in S if w > 40 or k == 1] + [circle(*p, r * k) for p, r in dots_of(g)] + (fills(g) if k == 1 else []))
    if not S and not dots_of(g):
        return outline(g)
    return union([minus(ink(1, "butt"), ink(.61, "square")), ink(.22, "butt")])


# ---------------------------------------------------------------- things laid along the line

def rails(g, f, ch):
    """Railway track: two rails and a tie every few steps."""
    S = strands(g, f)
    ties, big, small = [], [], []
    for s, c, w, e in S:
        t = w * .17
        big.append(stroke(s, c, w * .72, w * .72, 0, "butt", "miter"))
        small.append(stroke(s, c, w * .72 - 2 * t, w * .72 - 2 * t, 0, "square", "miter"))
        for run in walked(s, c, w * .52, inset=w * .16):
            ties += [turned(x, y, a, [(-t * .55, -w * .56), (t * .55, -w * .56), (t * .55, w * .56), (-t * .55, w * .56)]) for x, y, a, d in run]
    if not S:
        return outline(g)
    track = minus(union(big), union(small))
    return union([track, union(ties)] + [circle(*p, r) for p, r in dots_of(g)] + fills(g))


def rope(g, f, ch):
    """Twisted strands: a slanted lozenge at every step."""
    out = []
    for s, c, w, e in strands(g, f):
        for run in walked(s, c, w * .40, inset=w * .22):
            for x, y, a, d in run:
                h, b, k = w * .5, w * .15, w * .24
                p = Path()
                co, si = math.cos(a), math.sin(a)
                q = lambda u, v: (x + u * co - v * si, y + u * si + v * co)
                draw_segs(p, [("M", q(-k - b, -h * .72)), ("C", q(-k + b * .2, -h * 1.06), q(-k + b * 1.6, -h * .95), q(-k + b * 1.5, -h * .55)),
                              ("C", q(-k + b * 1.9, -h * .1), q(k - b * .3, h * .2), q(k + b, h * .72)), ("C", q(k - b * .2, h * 1.06), q(k - b * 1.6, h * .95), q(k - b * 1.5, h * .55)),
                              ("C", q(k - b * 1.9, h * .1), q(-k + b * .3, -h * .2), q(-k - b, -h * .72))], True)
                out.append(p)
    if not out:
        return outline(g)
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g))


def chain(g, f, ch):
    """Links seen flat and edge-on in turn."""
    flat, edge, holes = [], [], []
    for s, c, w, e in strands(g, f):
        for run in walked(s, c, w * .74, inset=w * .42):
            if len(run) == 1:
                x, y, a, d = run[0]
                flat.append(oval(x, y, w * .5, w * .4, a))
                holes.append(oval(x, y, w * .28, w * .17, a))
                continue
            for i, (x, y, a, d) in enumerate(run):
                if i % 2 == 0:
                    flat.append(oval(x, y, w * .60, w * .40, a))
                    holes.append(oval(x, y, w * .38, w * .17, a))
                else:
                    edge.append(stroke([("M", (x - w * .42 * math.cos(a), y - w * .42 * math.sin(a))), ("L", (x + w * .42 * math.cos(a), y + w * .42 * math.sin(a)))], False, w * .2, w * .2, 0, "round", "round"))
    body = union(flat + [circle(*p, r) for p, r in dots_of(g)] + fills(g))
    if holes:
        body = minus(body, union(holes))
    return union([body] + edge)


def stitch(g, f, ch):
    """Loose running thread: short dashes with a gap between them."""
    out = []
    for s, c, w, e in strands(g, f):
        L = w * 1.15
        for run in walked(s, c, L * 1.62, inset=L * .5):
            for x, y, a, d in run:
                dx, dy = L / 2 * math.cos(a), L / 2 * math.sin(a)
                out.append(stroke([("M", (x - dx, y - dy)), ("L", (x + dx, y + dy))], False, w * .62, w * .62, 0, "round", "round"))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g))


def bulbs(g, f, ch):
    """Theater sign: a heavy letter with a row of lamps along every stroke."""
    body = outline(g)
    holes = []
    for s, c, w, e in strands(g, f):
        for run in walked(s, c, w * .74, inset=0):
            for x, y, a, d in run:
                if all(math.dist((x, y), h[0]) > w * .5 for h in holes):
                    holes.append(((x, y), w * .24))
    for p, r in dots_of(g):
        holes.append((p, r * .5))
    if not holes:
        return body
    return minus(body, join([circle(*p, r) for p, r in holes]))


def barbs(g, f, ch):
    """Wire with a twist of barbs every few steps."""
    out = []
    for i, (s, c, w, e) in enumerate(strands(g, f)):
        out.append(stroke(s, c, w * .5, w * .5, 0, "round", "round"))
        for run in walked(s, c, w * 2.9, inset=w * .9):
            for x, y, a, d in run:
                for k in (.95, 2.2):
                    dx, dy = w * 1.5 * math.cos(a + k), w * 1.5 * math.sin(a + k)
                    n = w * .2
                    nx, ny = -math.sin(a + k) * n, math.cos(a + k) * n
                    out.append(polygon([(x - dx, y - dy), (x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)]))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def bone(g, f, ch):
    """Two knuckles on every loose end."""
    out = []
    for s, c, w, (a, b) in strands(g, f):
        R = w * .50
        s = trim(s, R * .75 if a else 0, R * .75 if b else 0)
        out.append(stroke(s, c, w * .74, w * .74, 0, "round", "round"))
        for on, seq in ((a, s), (b, None)):
            if not on:
                continue
            pts, _ = pieces(s)
            if seq is None:
                pts = pts[::-1]
            (x, y), q = pts[0], pts[min(3, len(pts) - 1)]
            t = math.atan2(q[1] - y, q[0] - x)
            for k in (1, -1):
                out.append(circle(x + math.cos(t + k * math.pi / 2) * R * .82, y + math.sin(t + k * math.pi / 2) * R * .82, R))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def arrows(g, f, ch):
    """Every loose end points somewhere."""
    out = []
    for s, c, w, (a, b) in strands(g, f):
        h = w * 1.9
        ln = sum(math.dist(p, q) for p, q in zip(pieces(s)[0], pieces(s)[0][1:]))
        if ln < h * 1.6:
            a = b = False
        elif ln < h * 2.8 and a and b:
            a = False
        raw, _ = pieces(s)
        tips = []
        for on, pts in ((a, raw), (b, raw[::-1])):
            if on:
                (x, y), q = pts[0], pts[min(len(pts) - 1, max(3, len(pts) // 8))]
                tips.append((x, y, math.atan2(y - q[1], x - q[0])))
        s = trim(s, h * .55 if a else 0, h * .55 if b else 0)
        out.append(stroke(s, c, w, w, 0, "butt", "miter"))
        for x, y, t in tips:
            x, y = x + math.cos(t) * w * .3, y + math.sin(t) * w * .3
            out.append(turned(x, y, t, [(0, 0), (-h * .95, h * .62), (-h * .95, -h * .62)]))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def bamboo(g, f, ch):
    """Canes: bulging joints with a thin gap between them."""
    out = []
    for s, c, w, e in strands(g, f):
        for run in walked(s, c, w * 2.1, inset=0):
            for p, q in zip(run, run[1:] + ([run[0]] if c and len(run) > 2 else [])):
                x0, y0, x1, y1 = p[0], p[1], q[0], q[1]
                L = math.dist((x0, y0), (x1, y1))
                if L < w * .5:
                    continue
                t = math.atan2(y1 - y0, x1 - x0)
                a, b = 9, L - 9
                h, m, j = w * .5, w * .39, min(w * .42, L * .3)
                out.append(turned(x0, y0, t, [(a, -h), (a, h), (a + j * .35, h), (a + j, m), (b - j, m), (b - j * .35, h), (b, h), (b, -h), (b - j * .35, -h), (b - j, -m), (a + j, -m), (a + j * .35, -h)]))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def star(x, y, r, n=4, inner=.34, turn=0.0):
    return polygon([(x + math.cos(turn + math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else r * inner),
                     y + math.sin(turn + math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)])


def constellation(g, f, ch):
    """Stars joined by thin lines."""
    r = rng("stars", ch)
    nodes, links = [], []

    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) < 62:
                return i
        nodes.append(p)
        return len(nodes) - 1

    for s, c, w, e in strands(g, f):
        for run in walked(s, c, 190 if w > f.sv * .7 else 150):
            ids = [node((x, y)) for x, y, a, d in run]
            if c:
                ids.append(ids[0])
            links += [(a, b) for a, b in zip(ids, ids[1:]) if a != b]
    size = [r.choice((36, 42, 48, 68)) for _ in nodes]
    out = []
    for a, b in dict.fromkeys(tuple(sorted(k)) for k in links):
        (x0, y0), (x1, y1) = nodes[a], nodes[b]
        L = math.dist(nodes[a], nodes[b])
        u, v = (x1 - x0) / L, (y1 - y0) / L
        ga, gb = size[a] * .8 + 12, size[b] * .8 + 12
        if L > ga + gb + 14:
            out.append(stroke([("M", (x0 + u * ga, y0 + v * ga)), ("L", (x1 - u * gb, y1 - v * gb))], False, 19, 19, 0, "butt", "miter"))
    for (x, y), k in zip(nodes, size):
        out.append(star(x, y, k * 1.35) if k > 60 else star(x, y, k * 1.15, 5, .45))
    out += [star(*p, max(28, q * .8), 5, .45) for p, q in dots_of(g)]
    return union(out + fills(g)) if out else outline(g)


def sketch(g, f, ch):
    """Three quick passes of a fine pen."""
    r = rng("sketch", ch)
    out = []
    for s, c, w, e in strands(g, f):
        pts, cuts = pieces(s)
        for k in range(3):
            a0, b0 = r.uniform(-19, 19), r.uniform(-19, 19)
            a1, b1 = r.uniform(-19, 19), r.uniform(-19, 19)
            n = len(pts) - 1 or 1
            seg = [("M" if i == 0 else "L", (x + a0 + (a1 - a0) * i / n, y + b0 + (b1 - b0) * i / n)) for i, (x, y) in enumerate(pts)]
            t = max(9, w * .24)
            out.append(swell(seg, False, lambda x, y, d, L: t * (.75 + .5 * math.sin(d / 90 + k)), 14))
    return union(out + [circle(*p, r_ * .8) for p, r_ in dots_of(g)] + fills(g)) if out else outline(g)


# ---------------------------------------------------------------- strokes that change width

def groovy(g, f, ch):
    """Thin at the top, melting into heavy feet."""
    H = f.H if ch.isupper() or ch.isdigit() else f.A
    lo = f.D * .75 if ch in "gjpqy" else 0
    big = f.sv * (1.62 if not lo else 1.35)
    small = f.sv * .55

    def w(x, y, d, L):
        t = max(0.0, min(1.0, (y - lo) / (H - lo)))
        return small + (big - small) * (1 - t) ** 1.5
    return _swelled(g, f, w)


def flare(g, f, ch):
    """Stems that open out towards every loose end."""
    out = []
    for s, c, w, (a, b) in strands(g, f):
        def fn(x, y, d, L, w=w, a=a, b=b):
            k = 1.0
            r = min(150, L * .42)
            if a:
                k += .85 * math.exp(-d / r * 2.6)
            if b:
                k += .85 * math.exp(-(L - d) / r * 2.6)
            return w * k
        out.append(swell(s, c, fn, 12, ("flat" if a else "round", "flat" if b else "round")))
    return union(out + [circle(*p, r) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def fang(g, f, ch):
    """Loose ends drawn out to sharp points."""
    out = []
    for s, c, w, (a, b) in strands(g, f):
        s = trim_out(s, w * .55 if a else 0, w * .55 if b else 0) if not c else s

        def fn(x, y, d, L, w=w, a=a, b=b):
            k = 1.12
            r = min(260, L * (.5 if a and b else .8))
            if a:
                k *= min(1, (d / r) ** .72)
            if b:
                k *= min(1, (max(0, L - d) / r) ** .72)
            return max(1.0, w * k)
        out.append(swell(s, c, fn, 11, ("flat" if a else "round", "flat" if b else "round")))
    return union(out + [oval(p[0], p[1], r * .72, r * 1.15) for p, r in dots_of(g)] + fills(g)) if out else outline(g)


def trim_out(segs, a, b):
    """Lengthen both ends of a center line in the direction they already point."""
    pts, _ = pieces(segs)
    (x, y), q = pts[0], pts[min(2, len(pts) - 1)]
    t = math.atan2(y - q[1], x - q[0])
    p0 = (x + math.cos(t) * a, y + math.sin(t) * a)
    (x, y), q = pts[-1], pts[max(-3, -len(pts))]
    t = math.atan2(y - q[1], x - q[0])
    p1 = (x + math.cos(t) * b, y + math.sin(t) * b)
    out = [("M", p0)] if a else [("M", segs[0][1])]
    if a:
        out.append(("L", segs[0][1]))
    out += segs[1:]
    if b:
        out.append(("L", p1))
    return out


def brush(g, f, ch):
    """Loaded brush: presses in, lifts off."""
    r = rng("brush", ch)
    out = []
    for s, c, w, e in strands(g, f):
        q = r.uniform(.9, 1.1)
        ph = r.uniform(0, 3)

        def fn(x, y, d, L, w=w):
            t = d / L if L else 0
            press = .62 + .85 * math.sin(math.pi * min(1, t * 1.25 + .12)) ** 1.2
            tail = min(1, (1 - t) * 5 + .22)
            return w * q * press * tail * (1 + .05 * math.sin(d / 37 + ph))
        out.append(swell(s, c, fn, 11))
    return union(out + [circle(*p, r_) for p, r_ in dots_of(g)] + fills(g)) if out else outline(g)


def _swelled(g, f, fn):
    out = []
    for s, c, w, e in strands(g, f):
        k = w / f.sv
        out.append(swell(s, c, lambda x, y, d, L: fn(x, y, d, L) * k, 12))
    dots = [circle(p[0], p[1], max(r, fn(*p, 0, 1) * .5)) for p, r in dots_of(g)]
    return union(out + dots + fills(g)) if out or dots else outline(g)
