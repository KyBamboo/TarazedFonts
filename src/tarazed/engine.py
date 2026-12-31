"""Stroke engine: letters are center-line skeletons, a font is a pen plus parameters.

A glyph is a list of items (strokes, straight diagonals, dots, filled shapes).
Nothing here is traced from an existing font; every outline is computed.
"""
import copy
import math
from types import SimpleNamespace

import numpy as np
from pathops import LineCap, LineJoin, OpBuilder, Path, PathOp, PathVerb, op

ARC = 0.5523


class Params(SimpleNamespace):
    """Everything that makes one font different from another."""

    DEFAULTS = dict(
        H=700, X=500, A=740, D=-200, O=10,      # cap, x-height, ascender, descender, overshoot
        sv=90, sh=80,                           # stem and bar thickness
        wf=1.0, wl=None,                        # width factor caps / lowercase
        corner="super", k=0.57, r=120, drop=60, # bowl shape: super | rr | chamfer
        cap="butt", join="miter", ang=0.0,      # pen
        ap=0.62,                                # how far C, S, e close
        waist=0.52,                             # height of the middle bar
        mono=None,                              # fixed glyph width (outline)
        serif=None, sl=60, st=None, bracket=0,  # serif type, length, thickness
        ball=False, mod=False, thin=None,       # ball terminals, modulated strokes
        dot="square", ds=None,                  # shape and size of dots
        a="double", g="single", y="straight", l="plain", zero="plain",
        M="deep", G="bar", Iser=False, slant=0.0, t="curl",
        heavy=1.0,                              # pen factor for m, w, M, W
        space=None, track=0, digitw=None,
    )

    def __init__(self, **kw):
        d = copy.deepcopy(self.DEFAULTS)
        d.update(kw)
        super().__init__(**d)
        if self.st is None:
            self.st = self.sh
        if self.wl is None:
            self.wl = self.wf
        if self.ds is None:
            self.ds = self.sv * 1.14
        if self.thin is None:
            self.thin = self.sh * 1.2

    def clone(self, **kw):
        n = copy.copy(self)
        n.__dict__.update(kw)
        return n

    @property
    def e(self):
        """Inset for stroke ends so rounded caps still land on the baseline."""
        return self.sh / 2 if self.cap != "butt" else 0.0


# ---------------------------------------------------------------- curves

def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def split_cubic(p0, p1, p2, p3, t):
    a, b, c = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, c, t)
    m = _lerp(d, e, t)
    return (p0, a, d, m), (m, e, c, p3)


def quarter(f, p0, p1, first):
    """Quarter bowl p0 -> p1 leaving vertically ('v') or horizontally ('h')."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    if f.corner == "super":
        k = f.k
        if first == "v":
            return [("C", (x0, y0 + dy * k), (x1 - dx * k, y1), p1)]
        return [("C", (x0 + dx * k, y0), (x1, y1 - dy * k), p1)]
    r = min(f.r, abs(dx), abs(dy))
    sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    if first == "v":
        a, b, c = (x0, y1 - sy * r), (x0 + sx * r, y1), (x0, y1)
    else:
        a, b, c = (x1 - sx * r, y0), (x1, y0 + sy * r), (x1, y0)
    mid = ("C", _lerp(a, c, ARC), _lerp(b, c, ARC), b) if f.corner == "rr" else ("L", b)
    return [("L", a), mid, ("L", p1)]


def quarter_cut(f, p0, p1, first, t):
    """Start of a quarter bowl, cut at t (super) or just past the corner (rr, chamfer)."""
    segs = quarter(f, p0, p1, first)
    if f.corner == "super":
        s = segs[0]
        a, _ = split_cubic(p0, s[1], s[2], s[3], t)
        return [("C", a[1], a[2], a[3])]
    b = segs[1][-1]
    rem = math.dist(b, p1)
    need = f.sh * .5 + f.X * .11        # half the mouth of a C or c
    if f.corner == "rr" and rem < need:
        axis = 0 if first == "v" else 1
        c = segs[1]
        lo, hi = 0.0, 1.0
        for _ in range(20):
            m = (lo + hi) / 2
            q = split_cubic(segs[0][1], c[1], c[2], c[3], m)[0][3]
            lo, hi = (m, hi) if abs(q[axis] - p1[axis]) > need else (lo, m)
        a, _ = split_cubic(segs[0][1], c[1], c[2], c[3], max(.35, lo))
        return [segs[0], ("C", a[1], a[2], a[3])]
    drop = min(f.drop, rem)
    if rem > 0:
        return segs[:2] + [("L", _lerp(b, p1, drop / rem))]
    return segs[:2]


def reverse(p0, segs):
    pts = [p0] + [s[-1] for s in segs]
    out = []
    for i in range(len(segs) - 1, -1, -1):
        s = segs[i]
        out.append(("L", pts[i]) if s[0] == "L" else ("C", s[2], s[1], pts[i]))
    return pts[-1], out


def hobby(pts, closed=False, tension=1.0):
    """Smooth cubic spline through points (Hobby's method, as in Metafont)."""
    z = [complex(*p) for p in pts]
    n = len(z)
    if n == 2 and not closed:
        return [("L", pts[1])]
    m = n if closed else n - 1
    d = [abs(z[(i + 1) % n] - z[i]) or 1e-6 for i in range(m)]
    delta = [z[(i + 1) % n] - z[i] for i in range(m)]
    ph = lambda c: math.atan2(c.imag, c.real)
    turn = [0.0] * n
    for i in range(n) if closed else range(1, n - 1):
        a = ph(delta[i % m] / delta[(i - 1) % m])
        turn[i] = a
    M = np.zeros((n, n))
    R = np.zeros(n)
    for i in range(n):
        if closed or 0 < i < n - 1:
            pv, nx = (i - 1) % n, (i + 1) % n
            dp, dn = d[(i - 1) % m], d[i % m]
            M[i, pv] += 1 / dp
            M[i, i] += 2 / dp + 2 / dn
            M[i, nx] += 1 / dn
            R[i] = -(2 * turn[i] / dp + turn[nx] / dn)
    if not closed:
        M[0, 0], M[0, 1], R[0] = 1, 1, -turn[1]
        M[n - 1, n - 1], M[n - 1, n - 2] = 1, 1
        R[n - 1] = 0
    th = np.linalg.solve(M, R)
    out = []
    for i in range(m):
        j = (i + 1) % n
        phi = -turn[j] - th[j]
        t = th[i]
        rho = lambda a, b: (2 + math.sqrt(2) * (math.sin(a) - math.sin(b) / 16) * (math.sin(b) - math.sin(a) / 16) * (math.cos(a) - math.cos(b))) / (
            3 * (1 + 0.5 * (math.sqrt(5) - 1) * math.cos(a) + 0.5 * (3 - math.sqrt(5)) * math.cos(b)))
        c1 = z[i] + delta[i] * complex(math.cos(t), math.sin(t)) * rho(t, phi) / tension
        c2 = z[j] - delta[i] * complex(math.cos(-phi), math.sin(-phi)) * rho(phi, t) / tension
        out.append(("C", (c1.real, c1.imag), (c2.real, c2.imag), pts[j]))
    return out


# ---------------------------------------------------------------- glyph skeleton

class Stroke:
    """Path builder used by the letter functions."""

    def __init__(self, f, k=1.0, pen=None, owner=None):
        self.f, self.k, self.pen, self.segs, self.closed = f, k, pen, [], False
        self.owner, self.first, self.last = owner, None, None

    def _hair(self, segs):
        """In high-contrast fonts the open ends of C, a, 2... are drawn with the thin pen."""
        t = Stroke(self.f, self.k, "T", self.owner)
        t.segs = segs
        self.owner.items.append(["S", t])

    @property
    def begin(self):
        return self.first or self.segs[0][1]

    @property
    def end(self):
        return self.last or self.at

    @property
    def at(self):
        return self.segs[-1][-1]

    def M(self, x, y):
        self.segs.append(("M", (x, y)))
        return self

    def L(self, x, y):
        self.segs.append(("L", (x, y)))
        return self

    def C(self, a, b, c):
        self.segs.append(("C", a, b, c))
        return self

    def q(self, x, y, first):
        self.segs += quarter(self.f, self.at, (x, y), first)
        return self

    def qend(self, x, y, first, t=None):
        segs = quarter_cut(self.f, self.at, (x, y), first, self.f.ap if t is None else t)
        if self.f.mod and self.pen is None and not getattr(self.f, "whole", False):
            self._hair([("M", self.at)] + segs)
            self.last = segs[-1][-1]
        else:
            self.segs += segs
        return self

    def qstart(self, x0, y0, x1, y1, first, t=None):
        """Begin part-way along the bowl (x0,y0) -> (x1,y1)."""
        back = "h" if first == "v" else "v"
        segs = quarter_cut(self.f, (x1, y1), (x0, y0), back, self.f.ap if t is None else t)
        p, rev = reverse((x1, y1), segs)
        if self.f.mod and self.pen is None and not getattr(self.f, "whole", False):
            self._hair([("M", p)] + rev)
            self.first = p
            self.segs.append(("M", (x1, y1)))
        else:
            self.segs.append(("M", p))
            self.segs += rev
        return self

    def spline(self, pts, closed=False):
        self.segs.append(("M", pts[0]))
        self.segs += hobby(pts, closed)
        self.closed = closed
        return self

    def close(self):
        self.closed = True
        return self


class Glyph:
    def __init__(self, f):
        self.f, self.items, self.w = f, [], 0

    # --- primitives
    def p(self, k=1.0, pen=None):
        s = Stroke(self.f, k, pen, self)
        self.items.append(["S", s])
        return s

    def v(self, x, y0, y1, ser="", k=1.0, pen=None, sl=1.0):
        """Vertical stem between outline heights y0 and y1."""
        e = self.f.e
        self.p(k, pen).M(x, y0 + e).L(x, y1 - e)
        for c in ser.split():
            self.ser(x, y0 if c[0] == "b" else y1, c[0], c[1:] or "lr", sl, k, pen)

    def h(self, y, x0, x1, free="lr", k=1.0, pen=None):
        """Horizontal bar; free ends are pulled in for rounded caps."""
        e = self.f.sv / 2 * k if self.f.cap != "butt" else 0
        self.p(k, pen).M(x0 + (e if "l" in free else 0), y).L(x1 - (e if "r" in free else 0), y)

    def hx(self, dx, dy, k=1.0, pen=None):
        """Horizontal thickness of a diagonal with this slope."""
        n = math.hypot(dx, dy) or 1
        nx, ny = dy / n, -dx / n
        a, b = pen_size(self.f, k, pen)
        return 2 * math.hypot(nx * a / 2, ny * b / 2) / max(abs(nx), 1e-6)

    def d(self, x0, y0, x1, y1, k=1.0, pen=None, c0="h", c1="h", ser0="", ser1="", sl=1.0):
        """Diagonal, ends cut horizontally ('h') or square ('b')."""
        self.items.append(["D", (x0, y0), (x1, y1), k, pen, c0, c1])
        if ser0:
            self.ser(x0, y0, "b" if y0 < y1 else "t", ser0, sl, k, pen, self.hx(x1 - x0, y1 - y0, k, pen))
        if ser1:
            self.ser(x1, y1, "b" if y1 < y0 else "t", ser1, sl, k, pen, self.hx(x1 - x0, y1 - y0, k, pen))

    def dot(self, x, y, s=None):
        self.items.append(["O", (x, y), s or self.f.ds])

    def poly(self, *pts):
        self.items.append(["F", list(pts)])

    def rect(self, x0, y0, x1, y1):
        self.poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))

    # --- serifs
    def ser(self, x, y, end, sides="lr", sl=1.0, k=1.0, pen=None, width=None):
        f = self.f
        if not f.serif:
            return
        w = (width if width else pen_size(f, k, pen)[0]) / 2
        L = f.sl * sl
        x0 = x - w - (L if "l" in sides else 0)
        x1 = x + w + (L if "r" in sides else 0)
        s = 1 if end == "b" else -1
        if f.serif == "wedge":
            rise = f.st * 1.9
            tip = f.st * .16
            pts = [(x0, y), (x1, y), (x1, y + s * tip)] if "r" in sides else [(x0, y), (x + w, y)]
            pts += [(x + w, y + s * rise), (x - w, y + s * rise)]
            pts += [(x0, y + s * tip)] if "l" in sides else [(x - w, y)]
            self.poly(*pts)
            return
        self.rect(x0, min(y, y + s * f.st), x1, max(y, y + s * f.st))
        if f.bracket:
            for side, xs, xe in (("l", x - w, x0), ("r", x + w, x1)):
                if side in sides:
                    q = f.bracket
                    xe2 = xs + (xe - xs) * min(1, q / max(1, abs(xe - xs)))
                    y0 = y + s * f.st
                    path = [("M", (xs, y0 + s * q)), ("C", (xs, y0 + s * q * .45), (_lerp((xs, 0), (xe2, 0), .55)[0], y0), (xe2, y0)), ("L", (xs, y0))]
                    self.items.append(["P", path])

    def beak(self, x, y, up=0.0, down=0.0, side="r"):
        """Vertical serif on the end of an arm; x is the outline edge."""
        f = self.f
        if not f.serif:
            return
        t = f.beakw if hasattr(f, "beakw") else f.st
        x0, x1 = (x - t, x) if side == "r" else (x, x + t)
        self.rect(x0, y - down, x1, y + up)

    def term(self, s, which, edge, H):
        """Serif on an open curve end: which = 'begin' or 'end', edge = outline height it reaches."""
        f = self.f
        if not f.serif or f.corner == "chamfer":
            return
        up = edge > 0
        if f.mod:
            x, y = s.begin if which == "begin" else s.end
            q = 1 if up else -1
            xr = x + q * f.sv * .16
            depth = H * .30
            xi = x - q * H * .22
            t = f.st
            self.items.append(["P", [("M", (xr, edge)), ("L", (xr, edge - q * depth)), ("L", (xr - q * t * .8, edge - q * depth)),
                                     ("C", (xr - q * t * 1.6, edge - q * depth * .45), (x - q * H * .07, edge - q * t * 1.2), (xi, edge - q * t * .8)), ("L", (xi, edge - q * t * .2))]])
            return
        segs = s.segs if which == "begin" else reverse(s.segs[0][1], s.segs[1:])
        if which == "begin":
            (x, y), n = segs[0][1], segs[1]
        else:
            (x, y), n = segs[0], segs[1][0]
        dx, dy = n[1][0] - x, n[1][1] - y
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * f.sv / 2, dx / L * f.sh / 2
        t = getattr(f, "beakw", f.st * .95)
        lo, hi = y - abs(ny) - 6, y + abs(ny) + 6
        if up:
            xr = x + abs(nx) + 2
            self.rect(xr - t, lo, xr, edge)
        else:
            xl = x - abs(nx) - 2
            self.rect(xl, edge, xl + t, hi)

    # --- whole-glyph transforms
    def map(self, fn):
        for it in self.items:
            if it[0] == "S":
                it[1].segs = [(s[0],) + tuple(fn(q) for q in s[1:]) for s in it[1].segs]
            elif it[0] == "D":
                it[1], it[2] = fn(it[1]), fn(it[2])
            elif it[0] == "O":
                it[1] = fn(it[1])
            elif it[0] == "F":
                it[1] = [fn(q) for q in it[1]]
            elif it[0] == "P":
                it[1] = [(s[0],) + tuple(fn(q) for q in s[1:]) for s in it[1]]
        return self

    def rot180(self, w, h):
        return self.map(lambda p: (w - p[0], h - p[1]))

    def add(self, other, dx=0, dy=0):
        other = copy.deepcopy(other).map(lambda p: (p[0] + dx, p[1] + dy))
        for it in other.items:
            if it[0] in ("S", "D", "O"):
                it.append(("params", other.f))
        self.items += other.items
        return self

    def lines(self, along=False):
        """Center lines only, as (segments, closed).

        along=True keeps the slope of diagonals when their ends are pulled in.
        """
        out = []
        for it in self.items:
            if it[0] == "S":
                out.append((it[1].segs, it[1].closed))
            elif it[0] == "D":
                e = self.f.e
                (x0, y0), (x1, y1) = it[1], it[2]
                s = 1 if y1 > y0 else -1
                if along:
                    m = (x1 - x0) / (y1 - y0) * s * e
                    a = (x0 + m, y0 + s * e) if it[5] == "h" else (x0, y0)
                    b = (x1 - m, y1 - s * e) if it[6] == "h" else (x1, y1)
                    out.append(([("M", a), ("L", b)], False))
                    continue
                out.append(([("M", (x0, y0 + s * e)), ("L", (x1, y1 - s * e))], False))
        return out


# ---------------------------------------------------------------- outlines

def pen_size(f, k=1.0, mode=None):
    if mode and f.mod:
        t = f.sv * .93 if mode == "K" else f.thin
        return t * k, t * k
    return f.sv * k, f.sh * k


CAPS = {"butt": LineCap.BUTT_CAP, "round": LineCap.ROUND_CAP, "square": LineCap.SQUARE_CAP}
JOINS = {"miter": LineJoin.MITER_JOIN, "round": LineJoin.ROUND_JOIN, "bevel": LineJoin.BEVEL_JOIN}


def draw_segs(path, segs, closed, m=None):
    pen = path.getPen()
    t = (lambda p: p) if m is None else (lambda p: (m[0] * p[0] + m[2] * p[1], m[1] * p[0] + m[3] * p[1]))
    started = False
    for s in segs:
        if s[0] == "M":
            if started:
                pen.endPath()
            pen.moveTo(t(s[1]))
            started = True
        elif s[0] == "L":
            pen.lineTo(t(s[1]))
        else:
            pen.curveTo(*(t(q) for q in s[1:]))
    pen.closePath() if closed else pen.endPath()


def transform(path, a, b, c, d, e=0, f=0):
    """x' = a x + c y + e,  y' = b x + d y + f"""
    out = Path()
    pen = out.getPen()
    t = lambda p: (a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f)
    is_open = False
    for verb, pts in path:
        if verb == PathVerb.MOVE:
            if is_open:
                pen.endPath()
            pen.moveTo(t(pts[0]))
            is_open = True
        elif verb == PathVerb.LINE:
            pen.lineTo(t(pts[0]))
        elif verb == PathVerb.QUAD:
            pen.qCurveTo(*(t(q) for q in pts))
        elif verb == PathVerb.CUBIC:
            pen.curveTo(*(t(q) for q in pts))
        elif verb == PathVerb.CLOSE:
            pen.closePath()
            is_open = False
    if is_open:
        pen.endPath()
    return out


def clean_segs(segs):
    out, last = [], None
    for s in segs:
        if s[0] == "L" and last is not None and math.dist(s[1], last) < 0.05:
            continue
        out.append(s)
        last = s[-1]
    return out


def stroke(segs, closed, sv, sh, ang=0.0, cap="butt", join="miter"):
    """Sweep an elliptical pen (sv wide, sh tall, turned by ang degrees) along a path."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q = sh / sv
    # forward matrix: pen space -> glyph space = rotate * squash
    inv = (c, -s / q, s, c / q)
    path = Path()
    draw_segs(path, clean_segs(segs), closed, inv)
    path.stroke(sv, CAPS[cap], JOINS[join], 6)
    path.convertConicsToQuads()
    raw = transform(path, c, s, -s * q, c * q)
    want = raster(raw)
    for j in (0, .003, -.004, .007, .012):
        path = transform(raw, 1 + j, j * .5, -j * .3, 1 - j * .4) if j else Path(raw)
        try:
            path.simplify(fix_winding=True, keep_starting_points=False)
        except Exception:
            continue
        if _same(raster(path), want):
            return path
    path = _clip(raw, Path(), PathOp.UNION)
    if _same(raster(path), want, False):
        return path
    raise RuntimeError("stroke clean-up failed")


def polygon(pts):
    p = Path()
    pen = p.getPen()
    area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return p


def circle(x, y, r, ry=None):
    ry = ry or r
    p = Path()
    pen = p.getPen()
    k = ARC
    pen.moveTo((x + r, y))
    pen.curveTo((x + r, y + ry * k), (x + r * k, y + ry), (x, y + ry))
    pen.curveTo((x - r * k, y + ry), (x - r, y + ry * k), (x - r, y))
    pen.curveTo((x - r, y - ry * k), (x - r * k, y - ry), (x, y - ry))
    pen.curveTo((x + r * k, y - ry), (x + r, y - ry * k), (x + r, y))
    pen.closePath()
    return p


# --- checked boolean operations
# The path library occasionally drops a contour when edges coincide. Every result is
# compared with a coarse raster of what it should be, and retried with a hair of offset.

_X0, _DX, _NX = -500.0, 5.0, 600
_YS = np.arange(-400, 1200, 27.0) + 0.37


def raster(path):
    d = np.zeros((len(_YS), _NX + 1), int)
    for c in flatten(path, 5):
        a = np.array(c, float)
        b = np.roll(a, -1, axis=0)
        up = np.sign(b[:, 1] - a[:, 1]).astype(int)
        for i, y in enumerate(_YS):
            m = (np.minimum(a[:, 1], b[:, 1]) <= y) & (np.maximum(a[:, 1], b[:, 1]) > y)
            if m.any():
                x = a[m, 0] + (y - a[m, 1]) * (b[m, 0] - a[m, 0]) / (b[m, 1] - a[m, 1])
                k = np.clip(np.ceil((x - _X0) / _DX).astype(int), 0, _NX)
                np.add.at(d[i], k, up[m])
    return np.cumsum(d, axis=1)[:, :_NX] != 0


def _same(got, want, strict=True):
    """Do two rasters agree? A single row grazing a flat curve does not count."""
    bad = got != want
    run = bad[:, :-2] & bad[:, 1:-1] & bad[:, 2:]
    rows = run.any(axis=1).sum()
    if not rows:
        return True
    longest = run.sum(axis=1).max() + 2
    return rows <= (1 if strict else 2) and longest <= (5 if strict else 9)


def _clip(a, b, kind):
    """Fallback on flattened outlines when the curve library cannot cope."""
    import pyclipper
    S = 64
    pc = pyclipper.Pyclipper()
    for p, role in ((a, pyclipper.PT_SUBJECT), (b, pyclipper.PT_CLIP)):
        for c in flatten(p, 7):
            q = [(round(x * S), round(y * S)) for x, y in c]
            if len(set(q)) > 2:
                try:
                    pc.AddPath(q, role, True)
                except pyclipper.ClipperException:
                    pass
    how = {PathOp.UNION: pyclipper.CT_UNION, PathOp.DIFFERENCE: pyclipper.CT_DIFFERENCE, PathOp.INTERSECTION: pyclipper.CT_INTERSECTION}[kind]
    out = Path()
    pen = out.getPen()
    for c in pc.Execute(how, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO):
        c = [(x / S, y / S) for x, y in pyclipper.CleanPolygon(c, 12)]
        if len(c) > 2:
            pen.moveTo(c[0])
            for q in c[1:]:
                pen.lineTo(q)
            pen.closePath()
    return out


def _checked(a, b, kind, want):
    best = None
    for j in (0, .11, .23, -.17, .41, -.37, .8):
        q = b if not j else transform(b, 1, 0, 0, 1, j, j * .7)
        try:
            out = op(a, q, kind, fix_winding=True)
        except Exception:
            continue
        got = raster(out)
        if _same(got, want):
            return out
        if best is None and _same(got, want, False):
            best = out
    if best is not None:
        return best
    out = _clip(a, b, kind)
    if _same(raster(out), want, False):
        return out
    raise RuntimeError("boolean operation failed")


def union(paths):
    paths = [p for p in paths if list(p.segments)]
    if len(paths) > 2:
        # fast path: merge everything at once, keep it only if the raster agrees
        b = OpBuilder(fix_winding=True, keep_starting_points=False)
        want = raster(paths[0])
        for p in paths:
            b.add(p, PathOp.UNION)
            want = want | raster(p)
        try:
            out = b.resolve()
            if _same(raster(out), want):
                return out
        except Exception:
            pass
    out, have = None, None
    for p in paths:
        if not list(p.segments):
            continue
        r = raster(p)
        if out is None:
            out, have = p, r
            continue
        want = have | r
        out = _checked(out, p, PathOp.UNION, want)
        have = want
    return out if out is not None else Path()


def minus(a, b):
    if not list(b.segments):
        return a
    return _checked(a, b, PathOp.DIFFERENCE, raster(a) & ~raster(b))


def both(a, b):
    return _checked(a, b, PathOp.INTERSECTION, raster(a) & raster(b))


def diag_poly(f, it):
    (x0, y0), (x1, y1), k, pen, c0, c1 = it[1:7]
    if c1 == "none":
        return Path()
    a, b = pen_size(f, k, pen)
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    nx, ny = -uy, ux
    t = math.hypot(nx * a / 2, ny * b / 2)
    hx = t / max(abs(uy), 1e-6)
    side = 1 if nx > 0 else -1

    def ends(x, y, c):
        if c == "h":
            return (x + side * hx, y), (x - side * hx, y)
        return (x + nx * t, y + ny * t), (x - nx * t, y - ny * t)

    a0, b0 = ends(x0, y0, c0)
    a1, b1 = ends(x1, y1, c1)
    return polygon([a0, a1, b1, b0])


def item_path(f, it):
    if isinstance(it[-1], tuple) and it[-1] and it[-1][0] == "params":
        f = it[-1][1]
    kind = it[0]
    if kind == "S":
        s = it[1]
        a, b = pen_size(f, s.k, s.pen)
        return stroke(s.segs, s.closed, a, b, f.ang, f.cap, f.join)
    if kind == "D":
        if f.cap == "butt" and not f.ang:
            return diag_poly(f, it)
        (x0, y0), (x1, y1), k, pen = it[1:5]
        a, b = pen_size(f, k, pen)
        s = (1 if y1 > y0 else -1) * f.e
        ya = y0 + s if it[5] == "h" else y0
        yb = y1 - s if it[6] == "h" else y1
        return stroke([("M", (x0, ya)), ("L", (x1, yb))], False, a, b, f.ang, f.cap, f.join)
    if kind == "O":
        (x, y), s = it[1], it[2]
        if f.dot == "round":
            return circle(x, y, s / 2)
        if f.dot == "diamond":
            return polygon([(x - s * .7, y), (x, y - s * .7), (x + s * .7, y), (x, y + s * .7)])
        if f.dot == "oct":
            q, c = s / 2, s * .28
            return polygon([(x - q + c, y - q), (x + q - c, y - q), (x + q, y - q + c), (x + q, y + q - c),
                            (x + q - c, y + q), (x - q + c, y + q), (x - q, y + q - c), (x - q, y - q + c)])
        return polygon([(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)])
    if kind == "F":
        return polygon(it[1])
    if kind == "P":
        p = Path()
        draw_segs(p, it[1], True)
        p.simplify(fix_winding=True)
        return p
    raise ValueError(kind)


def outline(g):
    """Plain outline of a glyph: every item inked and merged."""
    return union([item_path(g.f, it) for it in g.items])


def slant(path, deg):
    return transform(path, 1, 0, math.tan(math.radians(deg)), 1) if deg else path


def sweep(path, dx, dy, steps=6):
    """Solid extrusion of a shape along a vector."""
    polys = [path, transform(path, 1, 0, 0, 1, dx, dy)]
    for c in flatten(path, steps):
        for i in range(len(c)):
            p, q = c[i - 1], c[i]
            if abs((q[0] - p[0]) * dy - (q[1] - p[1]) * dx) < 1:
                continue
            polys.append(polygon([p, q, (q[0] + dx, q[1] + dy), (p[0] + dx, p[1] + dy)]))
    return union(polys)


def flatten(path, steps=8):
    """Contours as point lists."""
    out, cur = [], []
    for verb, pts in path:
        if verb == PathVerb.MOVE:
            if len(cur) > 1:
                out.append(cur)
            cur = [pts[0]]
        elif verb == PathVerb.LINE:
            cur.append(pts[0])
        elif verb == PathVerb.QUAD:
            p0 = cur[-1]
            c, e = pts
            for j in range(1, steps + 1):
                t = j / steps
                cur.append(_lerp(_lerp(p0, c, t), _lerp(c, e, t), t))
        elif verb == PathVerb.CUBIC:
            p0 = cur[-1]
            for j in range(1, steps + 1):
                cur.append(split_cubic(p0, *pts, j / steps)[0][3])
        elif verb == PathVerb.CLOSE:
            if len(cur) > 1:
                out.append(cur)
            cur = []
    if len(cur) > 1:
        out.append(cur)
    return out
