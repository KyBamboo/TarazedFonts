"""Treatments cut into or grown onto a finished letter."""
import math
import unicodedata

from pathops import LineCap, LineJoin, Path

from .effects import poly_of
from .engine import both, circle, draw_segs, flatten, hobby, item_path, minus, outline, polygon, stroke, transform, union
from .walk import area, bounds, clean, fill_holes, grow, join, rect, rim, ring_points, rng, shrink, soften, warp


def _box(p):
    return bounds(p) if list(p.segments) else (0, 0, 1, 1)


def scanlines(g, f, ch, pitch=56, gap=20):
    """Even horizontal slots."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    n0, n1 = math.floor(y0 / pitch) - 1, math.ceil(y1 / pitch) + 1
    return minus(p, join([rect(x0 - 40, n * pitch + pitch / 2 - gap / 2, x1 + 40, n * pitch + pitch / 2 + gap / 2) for n in range(n0, n1)]))


def sunset(g, f, ch):
    """Slots that widen towards the baseline."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    cuts, y, gap = [], -8.0, 34.0
    while y > y0 - 60:
        y -= 74
    while y < f.H * .60:
        gap = 36 * max(0.0, 1 - max(0, y) / (f.H * .62)) + 5
        cuts.append(rect(x0 - 40, y, x1 + 40, y + gap))
        y += 74
    return minus(p, join(cuts))


def halftone(g, f, ch):
    """Printed dots that shrink as they climb."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    H = f.H if (ch.isupper() or ch.isdigit()) else f.A
    u = 62
    solid = both(p, rect(x0 - 40, y0 - 40, x1 + 40, H * .20))
    dots, row = [], 0
    y = H * .20 - u * .1
    while y < y1 + u:
        r = u * (.70 - .44 * max(0, min(1, (y - H * .2) / (H * .8))))
        x = x0 - u + (u / 2 if row % 2 else 0)
        while x < x1 + u:
            dots.append(circle(x, y, r))
            x += u
        y += u * .86
        row += 1
    return union([solid, both(p, union(dots))]) if list(solid.segments) else both(p, union(dots))


def bricks(g, f, ch):
    """Courses of brick with mortar gaps."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    h, w, m = 70, 150, 11
    cuts = []
    for n in range(math.floor(y0 / h) - 1, math.ceil(y1 / h) + 1):
        cuts.append(rect(x0 - 40, n * h - m / 2, x1 + 40, n * h + m / 2))
        x = math.floor(x0 / w) * w + (w / 2 if n % 2 else 0) - w
        while x < x1 + 40:
            cuts.append(rect(x - m / 2, n * h, x + m / 2, n * h + h))
            x += w
    return minus(p, union(cuts))


def hazard(g, f, ch):
    """Outline with broad warning stripes."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    h = y1 - y0 + 40
    lines, x = [], math.floor((x0 - h) / 118) * 118
    while x < x1 + 40:
        lines.append(polygon([(x, y0 - 20), (x + 59, y0 - 20), (x + 59 + h, y1 + 20), (x + h, y1 + 20)]))
        x += 118
    return union([rim(p, 20), both(p, join(lines))])


def waterline(g, f, ch):
    """Empty above, full below, with a rolling surface between."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    H = f.H if (ch.isupper() or ch.isdigit()) else f.X
    if y0 > H * .42 or y1 < H * .42 or ch in ".,…_":
        return rim(p, 18) if y0 > H * .42 else p
    n = 24
    x0, x1 = x0 - 60, x1 + 60
    top = [(x0 + (x1 - x0) * i / n, H * .42 + 20 * math.sin((x0 + (x1 - x0) * i / n) / 48)) for i in range(n + 1)]
    sea = polygon([(x0, y0 - 60), (x1, y0 - 60)] + top[::-1])
    return union([rim(p, 18), both(p, sea)])


def glitch(g, f, ch):
    """Bands of the letter knocked sideways."""
    p = outline(g)
    r = rng("glitch", ch)
    x0, y0, x1, y1 = _box(p)
    out, y = [], y0 - 10
    big = 0
    while y < y1 + 10:
        h = r.choice((34, 52, 80, 120, 170))
        dx = r.choice((0, 0, 0, 16, -16, 48, -44, 74)) if big < 3 else 0
        big += abs(dx) > 30
        part = both(p, rect(x0 - 40, y, x1 + 40, min(y + h, y1 + 20)))
        if list(part.segments):
            out.append(transform(part, 1, 0, 0, 1, dx, 0))
        y += h
    return union(out)


def shatter(g, f, ch):
    """Cracked glass: a burst of thin breaks."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    if y1 - y0 < 200 and x1 - x0 < 200:
        return p
    r = rng("shatter", ch)
    cx, cy = x0 + (x1 - x0) * r.uniform(.3, .7), y0 + (y1 - y0) * r.uniform(.3, .7)
    n = 9
    a0 = r.uniform(0, 1)
    rays = [a0 + (i + r.uniform(-.28, .28)) * 2 * math.pi / n for i in range(n)]
    cuts = []
    ring = []
    for a in rays:
        L, t = 1300, 7
        d = r.uniform(130, 230)
        ring.append((cx + d * math.cos(a), cy + d * math.sin(a)))
        nx, ny = -math.sin(a), math.cos(a)
        b = a + r.uniform(-.14, .14)
        mx, my = cx + 260 * math.cos(a), cy + 260 * math.sin(a)
        ex, ey = mx + L * math.cos(b), my + L * math.sin(b)
        cuts.append(polygon([(cx, cy), (mx + nx * t, my + ny * t), (ex + nx * t * 1.6, ey + ny * t * 1.6), (ex - nx * t * 1.6, ey - ny * t * 1.6), (mx - nx * t, my - ny * t)]))
    for scale in (1, 2.0):
        for i in range(n):
            if r.random() < .28:
                continue
            q = [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in (ring[i], ring[(i + 1) % n])]
            (ax, ay), (bx, by) = q
            L = math.dist(*q) or 1
            nx, ny = -(by - ay) / L * 6, (bx - ax) / L * 6
            cuts.append(polygon([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)]))
    return minus(p, union(cuts))


def rough(path, key, size=5.0, step=26, tol=.4):
    """Ragged edge."""
    r = rng("rough", key)
    out = Path()
    pen = out.getPen()
    for c in flatten(path, 8):
        pts = []
        for a, b in zip(c, c[1:] + c[:1]):
            L = math.dist(a, b)
            n = max(1, int(L / step))
            for i in range(n):
                t = i / n
                pts.append((a[0] + (b[0] - a[0]) * t + r.gauss(0, size * .5), a[1] + (b[1] - a[1]) * t + r.gauss(0, size * .5)))
        pts = ring_points(pts, tol)
        if len(pts) < 3 or abs(area(pts)) < 30:
            continue
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return clean(out)


def specks(path, key, n, lo, hi):
    """Irregular flecks scattered over a shape's box."""
    r = rng("specks", key)
    x0, y0, x1, y1 = _box(path)
    out, spots = [], []
    n = int(n * (x1 - x0) * (y1 - y0) / 350000) + 2
    for _ in range(n):
        x, y, q = r.uniform(x0, x1), r.uniform(y0, y1), lo + (hi - lo) * r.random() ** 2.4
        if any(math.dist((x, y), s[:2]) < (q + s[2]) * 1.35 + 3 for s in spots):
            continue
        spots.append((x, y, q))
        k = r.choice((5, 6, 7))
        out.append(polygon([(x + q * r.uniform(.55, 1.2) * math.cos(i * 2 * math.pi / k), y + q * r.uniform(.55, 1.2) * math.sin(i * 2 * math.pi / k)) for i in range(k)]))
    return join(out)


def grunge(g, f, ch):
    """Worn paint: ragged edges and missing flecks."""
    p = rough(outline(g), ch, 9, 24)
    return minus(p, specks(p, ch, 95, 4, 30))


def typed(g, f, ch):
    """Inked ribbon: soft corners, slight wobble, a fleck here and there."""
    p = outline(g)
    p = rough(p if ch in ",;'\"‘’‚“”„" else soften(p, 13), ch, 4.2, 30, .3)
    return minus(p, specks(p, ch, 16, 3, 10))


def chalk(g, f, ch):
    """Dusty stick on a rough board."""
    p = rough(outline(g), ch, 10, 24)
    return minus(p, specks(p, ch, 170, 4, 14))


def _surface(path, up=True, step=16):
    """Highest (or lowest) ink in each column, split where the letter breaks."""
    cs = flatten(path, 8)
    x0, y0, x1, y1 = _box(path)
    out, x = [], x0 + step / 2
    while x < x1:
        ys = []
        for c in cs:
            for a, b in zip(c, c[1:] + c[:1]):
                if (a[0] <= x) != (b[0] <= x):
                    ys.append(a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0]))
        out.append((x, (max(ys) if up else min(ys)) if ys else None))
        x += step
    return out


def snowcap(g, f, ch):
    """A drift of snow resting on every top edge."""
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    if y1 - y0 < 130 and ch in ",.:;'\"`´¨":
        return p
    r = rng("snow", ch)
    S = _surface(p)
    runs, cur = [], []
    for (x, y) in S:
        if y is None or (cur and abs(y - cur[-1][1]) > 34):
            if cur:
                runs.append(cur)
            cur = []
        if y is not None:
            cur.append((x, y))
    if cur:
        runs.append(cur)
    snow = []
    for run in runs:
        if len(run) < 3:
            continue
        L = len(run)
        top = [(x, y + 16 + 30 * math.sin(math.pi * (i + .5) / L) ** .6) for i, (x, y) in enumerate(run)]
        bot = [(x, y - 26 - 13 * math.sin(i * .9 + len(ch)) - (16 if 0 < i < L - 1 else 0)) for i, (x, y) in enumerate(run)]
        a, b = run[0], run[-1]
        pts = [(a[0] - 26, a[1] - 14), (a[0] - 18, a[1] + 14)] + top + [(b[0] + 18, b[1] + 14), (b[0] + 26, b[1] - 14)] + bot[::-1]
        k = [pts[0], pts[1]] + top[1:-1:max(1, L // 5)] + [pts[L + 2], pts[L + 3]] + bot[::-1][1:-1:3]
        q = Path()
        draw_segs(q, [("M", k[0])] + hobby(k, True), True)
        snow.append(clean(q))
    if not snow:
        return p
    s = union(snow)
    return union([minus(p, grow(s, 1, "round")), rim(s, 15)])


def drip(g, f, ch):
    """Wet paint running from the underside."""
    p = soften(outline(g), 16)
    x0, y0, x1, y1 = _box(p)
    if y1 - y0 < 110 and x1 - x0 < 110:
        return p
    r = rng("drip", ch)
    S = [(x, y) for x, y in _surface(p, False, 8) if y is not None]
    out, last = [], -999
    for x, y in S:
        if x - last < r.uniform(84, 170) or x - x0 < 18 or x1 - x < 18:
            continue
        last = x
        w, L = r.uniform(15, 26), r.choice((40, 60, 90, 130, 175))
        y += 24
        q = Path()
        b = y - 24 - L
        draw_segs(q, [("M", (x - w * 2.4, y)), ("C", (x - w * 1.2, y - 22), (x - w * .8, y - 40), (x - w * .75, b + w * 2)), ("C", (x - w * .9, b + w), (x - w * 1.15, b + w * .4), (x - w * 1.1, b)),
                      ("C", (x - w * 1.1, b - w * 1.5), (x + w * 1.1, b - w * 1.5), (x + w * 1.1, b)), ("C", (x + w * 1.15, b + w * .4), (x + w * .9, b + w), (x + w * .75, b + w * 2)),
                      ("C", (x + w * .8, y - 40), (x + w * 1.2, y - 22), (x + w * 2.4, y))], True)
        out.append(clean(q))
    return union([p] + out)


def chisel(g, f, ch):
    """Carved letter: light from the upper left, shade on the lower right."""
    p = outline(g)
    d = min(34, f.sv * .24)
    shade = minus(p, transform(p, 1, 0, 0, 1, -d, d))
    return union([rim(p, 11), shade])


def blot(g, f, ch):
    """Counters filled in."""
    return fill_holes(outline(g)) if ch not in "©®@%‰°ªº" else outline(g)


def balloon(g, f, ch):
    """Inflated outline with a highlight."""
    p = outline(g)
    edge = rim(p, 24)
    x0, y0, x1, y1 = _box(p)
    if f.sv < 90 or min(x1 - x0, y1 - y0) < 60:
        return edge
    core = shrink(p, 50, "round")
    if not list(core.segments):
        return edge
    glint = minus(core, transform(core, 1, 0, 0, 1, 17, -19))
    small = both(glint, rect(x0 - 10, y0 + (y1 - y0) * .5, x1 + 10, y1 + 10))
    return union([edge, small]) if list(small.segments) else edge


def patch(g, f, ch):
    """Embroidered patch: a stitched line runs just inside the edge."""
    p = outline(g)
    inner = shrink(p, 25)
    if not list(inner.segments):
        return p
    s = Path(inner)
    s.stroke(12, LineCap.ROUND_CAP, LineJoin.ROUND_JOIN, 4, dash_array=(30, 27), dash_offset=0)
    s.convertConicsToQuads()
    return minus(p, clean(s))


def ripple(g, f, ch):
    """Seen through moving water."""
    p = outline(g)
    return warp(p, lambda q: (q[0] + 21 * math.sin(q[1] / 62.0), q[1]), 22)


def toon(g, f, ch):
    """Cartoon lettering: soft, bouncing, each letter tipped its own way."""
    r = rng("toon", ch)
    p = soften(outline(g), 34)
    x0, y0, x1, y1 = _box(p)
    if y1 - y0 < 250:
        return p
    a = math.radians(r.choice((-6.5, -4, -2, 2.5, 4.5, 6.5)))
    k, dy = r.uniform(.95, 1.06), r.uniform(-26, 26)
    c, s = math.cos(a) * k, math.sin(a) * k
    cx, cy = (x0 + x1) / 2, f.X / 2
    return transform(p, c, s, -s, c, cx - cx * c + cy * s, cy - cx * s - cy * c + dy)


BOWLS = set("BCDGOPQRUabcdegopqu0689")


def lopsided(g, f, ch):
    """Jazz-age contrast: the left side of every letter is a slab, the rest is a hair."""
    thin, fat = f.thin, f.sv
    p = outline(g)
    x0, y0, x1, y1 = _box(p)
    mid = (x0 + x1) / 2
    base = unicodedata.normalize("NFD", ch)[0]
    if base not in BOWLS and base not in "AEFHIJKLMNTVWXYZfhijklmnrtvwxyz14":
        return p
    parts = []
    for it in g.items:
        small = isinstance(it[-1], tuple) and it[-1] and it[-1][0] == "params"
        if small or it[0] != "S":
            parts.append(item_path(f, it))
            continue
        s = it[1]
        first = s.segs[1]
        upright = first[0] == "L" and abs(s.segs[0][1][0] - first[1][0]) < 2
        if len(s.segs) == 2 and not upright:
            parts.append(item_path(f, it))
            continue
        # move the hairline out to the edge of the letter
        xs = [q[0] for z in s.segs for q in z[1:]]
        lo, hi = min(xs), max(xs)
        out = (fat - thin) / 2
        if len(s.segs) == 2:
            x = xs[0]
            w = fat if x <= mid + 20 or x1 - x0 < fat * 1.6 or base == "4" else thin
            dx = 0 if w == fat else out
            parts.append(stroke([(z[0], (z[1][0] + dx, z[1][1])) for z in s.segs], False, w, w))
            continue
        k = (hi - lo + 2 * out) / max(1, hi - lo)
        bend = lambda q: (lo - out + (q[0] - lo) * k, q[1])
        if base in "Jjft":
            x = xs[0]
            parts.append(stroke([("M", s.segs[0][1]), first], False, fat, fat))
            parts.append(stroke([("M", first[1])] + s.segs[2:], False, thin, thin))
            continue
        if base in "hnmr":
            bend = lambda q: (q[0] + out * (q[0] - lo) / max(1, hi - lo), q[1])
        segs = [(z[0],) + tuple(bend(q) for q in z[1:]) for z in s.segs]
        parts.append(stroke(segs, s.closed, thin, thin))
        if base in BOWLS and not (base in "g69" and not s.closed) and not (base == "a" and not s.closed):
            pts = poly_of(segs, 16)
            if upright and base in "Uu":
                pts.append((pts[-1][0], pts[0][1]))
            xm = min(q[0] for q in pts)
            blob = clean(polygon(ring_points(pts, .3)))
            parts.append(both(blob, rect(xm - 5, y0 - 40, xm + fat - thin / 2, y1 + 40)))
    return union(parts)


def spurs(g, f, ch):
    """Saloon lettering: a pointed knuckle halfway up every stem."""
    p = outline(g)
    add = []
    for it in g.items:
        if it[0] == "S" and len(it[1].segs) == 2:
            (x, a), (x2, b) = it[1].segs[0][1], it[1].segs[1][1]
            if abs(x - x2) < 1 and abs(a - b) > f.X * .7:
                m, h = (a + b) / 2, f.sv / 2 * it[1].k
                add.append(polygon([(x - h - 44, m), (x - h + 2, m + 52), (x + h - 2, m + 52), (x + h + 44, m), (x + h - 2, m - 52), (x - h + 2, m - 52)]))
    return union([p] + add)
