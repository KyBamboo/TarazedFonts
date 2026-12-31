"""Tools for walking along center lines and reshaping finished outlines."""
import math
import random

from pathops import LineCap, LineJoin, Path, PathOp

from .effects import poly_of
from .engine import _clip, _same, both, circle, flatten, minus, polygon, raster, transform, union


def rng(*key):
    """Repeatable randomness: the same letter always gets the same accidents."""
    return random.Random("/".join(map(str, key)))


# ---------------------------------------------------------------- polylines

def thin_out(pts, tol=.6):
    """Drop points that lie on a straight run (Douglas-Peucker)."""
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    n = math.dist(a, b)
    best, k = -1, 0
    for i in range(1, len(pts) - 1):
        p = pts[i]
        d = abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / n if n > 1e-6 else math.dist(a, p)
        if d > best:
            best, k = d, i
    if best <= tol:
        return [a, b]
    return thin_out(pts[:k + 1], tol)[:-1] + thin_out(pts[k:], tol)


def ring_points(pts, tol=.6):
    """thin_out for a closed contour."""
    if len(pts) < 5:
        return pts
    k = len(pts) // 2
    return thin_out(pts[:k + 1], tol)[:-1] + thin_out(pts[k:] + pts[:1], tol)[:-1]


def pieces(segs):
    """Split a center line at its sharp corners into smooth runs of points."""
    pts, cuts = [], [0]
    last = None
    dense = []
    for s in segs:
        if s[0] == "M":
            last = s[1]
            dense.append(last)
            continue
        q = poly_of([("M", last), s], 24)[1:]
        dense += q
        last = s[-1]
    for p in dense:
        if not pts or math.dist(p, pts[-1]) > .5:
            pts.append(p)
    for i in range(1, len(pts) - 1):
        a = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        b = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > .5:
            cuts.append(i)
    cuts.append(len(pts) - 1)
    return pts, cuts


def resample(pts, step, closed=False, inset=0.0):
    """Evenly spaced (x, y, angle, distance) along a polyline."""
    if closed and math.dist(pts[0], pts[-1]) > .5:
        pts = pts + [pts[0]]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    total = cum[-1]
    lo, hi = inset, total - inset
    if hi <= lo:
        lo = hi = total / 2
    n = max(1, round((hi - lo) / step))
    out, j = [], 0
    for i in range(n if closed else n + 1):
        d = lo + (hi - lo) * i / n if n else lo
        while j < len(cum) - 2 and cum[j + 1] < d:
            j += 1
        a, b = pts[j], pts[j + 1]
        t = (d - cum[j]) / ((cum[j + 1] - cum[j]) or 1)
        # tangent over a short window so curves turn smoothly
        q, r = pts[max(0, j - 1)], pts[min(len(pts) - 1, j + 2)]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(r[1] - q[1], r[0] - q[0]) if len(pts) > 3 else math.atan2(b[1] - a[1], b[0] - a[0]), d))
    return out, total


# ---------------------------------------------------------------- outlines

def clean(path):
    """Merge overlaps inside one path, checked."""
    want = raster(path)
    for j in (0, .003, -.004, .007, .012, -.02):
        p = transform(path, 1 + j, j * .5, -j * .3, 1 - j * .4) if j else Path(path)
        try:
            p.simplify(fix_winding=True, keep_starting_points=False)
        except Exception:
            continue
        if _same(raster(p), want):
            return p
    p = _clip(path, Path(), PathOp.UNION)
    if _same(raster(p), want, False):
        return p
    raise RuntimeError("clean-up failed")


def join(paths):
    """Collect shapes that do not touch each other."""
    out = Path()
    for p in paths:
        p.draw(out.getPen())
    return out


def swell(segs, closed, width, step=12, ends="round", lean=None):
    """Stroke whose width changes: width(x, y, distance, total) -> thickness.

    ends is "round", "flat" or a pair, one for each end. lean(angle) scales the width
    by the direction the pen is moving.
    """
    pts, cuts = pieces(segs)
    if closed and math.dist(pts[0], pts[-1]) > .5:
        pts.append(pts[0])
        cuts[-1] = len(pts) - 1
    whole = [0.0]
    for a, b in zip(pts, pts[1:]):
        whole.append(whole[-1] + math.dist(a, b))
    total = whole[-1]
    parts = []
    smooth_loop = closed and len(cuts) == 2
    for a, b in zip(cuts, cuts[1:]):
        run = pts[a:b + 1]
        if len(run) < 2:
            continue
        s, _ = resample(run, step, closed=smooth_loop)
        L, R = [], []
        for x, y, t, d in s:
            w = width(x, y, whole[a] + d, total) / 2 * (lean(t) if lean else 1)
            nx, ny = -math.sin(t), math.cos(t)
            L.append((x + nx * w, y + ny * w))
            R.append((x - nx * w, y - ny * w))
        if smooth_loop:
            big, small = (L, R) if abs(area(L)) > abs(area(R)) else (R, L)
            parts.append(minus(clean(polygon(ring_points(big))), clean(polygon(ring_points(small)))))
        else:
            parts.append(clean(polygon(thin_out(L) + thin_out(R)[::-1])))
            for i, k in ((0, a), (-1, b)):
                x, y, t, d = s[i]
                inner = 0 < k < len(pts) - 1 or closed
                w = width(x, y, whole[a] + d, total) / 2 * (lean(t) if lean else 1)
                mode = ends if isinstance(ends, str) else ends[0 if i == 0 else 1]
                if (inner or mode == "round") and w > 3:
                    parts.append(circle(x, y, w))
    return union(parts)


def area(c):
    return sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))) / 2


def band(path, w, join_="miter"):
    """Strip of width 2w centerd on the outline of a shape."""
    p = Path(path)
    p.stroke(2 * w, LineCap.BUTT_CAP, {"miter": LineJoin.MITER_JOIN, "round": LineJoin.ROUND_JOIN}[join_], 4)
    p.convertConicsToQuads()
    return clean(p)


def shrink(path, w, join_="miter"):
    return minus(path, band(path, w, join_))


def grow(path, w, join_="miter"):
    return union([path, band(path, w, join_)])


def rim(path, w):
    """Just the edge of a shape, w thick, drawn inside it."""
    return both(path, band(path, w))


def soften(path, r):
    """Round off the outer corners."""
    q = shrink(path, r)
    return grow(q, r, "round") if list(q.segments) else path


def fill_holes(path):
    """Keep outer contours only."""
    cs = flatten(path, 8)
    outer = [polygon(c) for c in cs if len(c) > 2 and area(c) * (1 if _outer_sign(cs) > 0 else -1) > 0]
    return union(outer) if outer else path


def _outer_sign(cs):
    big = max(cs, key=lambda c: abs(area(c)))
    return area(big)


def bounds(path):
    pts = [p for c in flatten(path, 6) for p in c]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def warp(path, fn, step=40):
    """Bend a shape: every edge is cut into short pieces and moved by fn."""
    polys = []
    for c in flatten(path, 8):
        pts = []
        for a, b in zip(c, c[1:] + c[:1]):
            n = max(1, int(math.dist(a, b) / step))
            pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        polys.append(ring_points([fn(p) for p in pts], .5))
    out = Path()
    pen = out.getPen()
    for c in polys:
        if len(c) < 3:
            continue
        pen.moveTo(c[0])
        for p in c[1:]:
            pen.lineTo(p)
        pen.closePath()
    return clean(out)


def rect(x0, y0, x1, y1):
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def turned(x, y, ang, pts):
    """Points given around the origin, rotated by ang and moved to (x, y)."""
    c, s = math.cos(ang), math.sin(ang)
    return polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in pts])


def oval(x, y, rx, ry, ang=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return transform(circle(0, 0, rx, ry), c, s, -s, c, x, y)


def round_rect(x0, y0, x1, y1, r):
    from .engine import ARC
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    p = Path()
    pen = p.getPen()
    k = r * (1 - ARC)
    pen.moveTo((x0 + r, y0))
    pen.lineTo((x1 - r, y0))
    pen.curveTo((x1 - k, y0), (x1, y0 + k), (x1, y0 + r))
    pen.lineTo((x1, y1 - r))
    pen.curveTo((x1, y1 - k), (x1 - k, y1), (x1 - r, y1))
    pen.lineTo((x0 + r, y1))
    pen.curveTo((x0 + k, y1), (x0, y1 - k), (x0, y1 - r))
    pen.lineTo((x0, y0 + r))
    pen.curveTo((x0, y0 + k), (x0 + k, y0), (x0 + r, y0))
    pen.closePath()
    return p
