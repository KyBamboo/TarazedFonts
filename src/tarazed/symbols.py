"""Punctuation, math, arrows, currency and accents for the parametric fonts."""
import math

from .engine import Glyph
from .letters import DRAW, glyph, s_curve, width


def lite(f, wt=.82, **kw):
    """Same font, lighter pen, for dense symbols."""
    return f.clone(**{**dict(sv=f.sv * wt, sh=f.sh * wt, thin=f.thin * wt, serif=None, ball=False, st=f.st * wt), **kw})


def small(f, s, weight=1.28, **kw):
    """Reduced letter with the weight put back: superscripts, fractions, (c)."""
    k = s * weight
    d = dict(H=f.H * s, X=f.X * s, A=f.A * s, D=f.D * s, O=f.O * s, sv=f.sv * k, sh=f.sh * k, thin=f.thin * k,
             ds=f.ds * k, st=f.st * k, sl=f.sl * s, bracket=f.bracket * s, r=f.r * s, drop=f.drop * s)
    n = f.clone(**d)
    n.widths = {c: v * s for c, v in getattr(f, "widths", {}).items()}
    if f.mono:
        n.mono = f.mono * s
    n.wf, n.wl = f.wf * s, f.wl * s
    n.digitw = (f.digitw or 530 * f.wf + (f.sv - 90) * .5) * s
    n.space_small = True
    n.__dict__.update(kw)
    return n


def sub(f, ch):
    g = Glyph(f)
    DRAW[ch](g, f)
    return g


def round_(g, f, cx, cy, rx, ry=None, k=1.0):
    ry = ry or rx
    g.p(k).M(cx, cy + ry).q(cx - rx, cy, "h").q(cx, cy - ry, "v").q(cx + rx, cy, "h").q(cx, cy + ry, "v").close()


def line(g, k, *pts):
    s = g.p(k).M(*pts[0])
    for q in pts[1:]:
        s.L(*q)
    return s


# ---------------------------------------------------------------- points and quotes

def _tick(g, f, x, y, s=None):
    """Comma or apostrophe; (x, y) is the dot center."""
    s = s or f.ds
    if f.cap != "butt" and f.sv > 100:
        k = .92
        g.p(k).M(x, y).L(x - s * .30, y - s * .95)
        return
    if f.dot == "square" and f.sv > 110:
        g.poly((x - s / 2, y + s / 2), (x + s / 2, y + s / 2), (x + s / 2, y - s * .5), (x + s * .1, y - s * 1.35), (x - s * .6, y - s * 1.35), (x - s * .2, y - s / 2), (x - s / 2, y - s / 2))
    elif f.dot == "square":
        g.poly((x - s / 2, y + s / 2), (x + s / 2, y + s / 2), (x + s / 2, y - s * .35), (x + s * .02, y - s * 1.35), (x - s * .42, y - s * 1.35), (x - s * .02, y - s / 2), (x - s / 2, y - s / 2))
    elif f.dot == "round":
        g.items.append(["O", (x, y), s])
        g.items.append(["P", [("M", (x + s / 2, y)), ("C", (x + s / 2, y - s * .6), (x + s * .1, y - s * 1.15), (x - s * .42, y - s * 1.35)),
                              ("L", (x - s * .5, y - s * 1.15)), ("C", (x - s * .1, y - s * .95), (x + s * .05, y - s * .7), (x, y - s * .3))]])
    else:
        g.items.append(["O", (x, y), s])
        g.poly((x - s * .1, y), (x + s * .5, y), (x + s * .5, y - s * .3), (x - s * .1, y - s * 1.35), (x - s * .5, y - s * 1.35))


def _quote(g, f, x, y, flip=False):
    n = Glyph(f)
    _tick(n, f, 0, 0)
    if flip:
        n.map(lambda p: (-p[0], -p[1]))
        n.map(lambda p: (p[0], p[1] - f.ds * .85))
    g.add(n, x, y)


@glyph("space", "\u00a0")
def _space(g, f):
    pass


@glyph(".")
def _period(g, f):
    g.dot(f.ds / 2, f.ds / 2)


@glyph(",")
def _comma(g, f):
    _tick(g, f, f.ds / 2, f.ds / 2)


@glyph(":")
def _colon(g, f):
    g.dot(f.ds / 2, f.ds / 2)
    g.dot(f.ds / 2, f.X - f.ds / 2)


@glyph(";")
def _semi(g, f):
    _tick(g, f, f.ds / 2, f.ds / 2)
    g.dot(f.ds / 2, f.X - f.ds / 2)


@glyph("…")
def _ellipsis(g, f):
    for i in range(3):
        g.dot(f.ds / 2 + i * f.ds * 2.1, f.ds / 2)


@glyph("·")
def _mid(g, f):
    g.dot(f.ds / 2, f.H * .42)


@glyph("•")
def _bullet(g, f):
    g.dot(f.ds, f.H * .42, max(f.ds * 1.7, 170))


@glyph("!")
def _bang(g, f, flip=False):
    s = f.ds
    y0 = s + max(50, f.H * .08)
    x = max(s, f.sv) / 2
    if f.cap == "butt" and not f.ang:
        a, b = f.sv * .56, f.sv * .36
        g.poly((x - a, f.H), (x + a, f.H), (x + b, y0), (x - b, y0))
    else:
        g.v(x, y0, f.H)
    g.dot(x, s / 2)
    if flip:
        g.rot180(2 * x, f.X)


@glyph("¡")
def _ibang(g, f):
    _bang(g, f, True)


@glyph("?")
def _query(g, f, flip=False):
    w = width(f, "2") * .88
    l, r, t = f.sv / 2, w - f.sv / 2, f.H - f.sh / 2 + f.O
    y0 = f.ds + max(50, f.H * .08)
    mid = w * .5
    yu = f.H * .74
    if f.corner == "super":
        s = g.p().qstart(l, yu, mid, t, "v", f.ap * .9).q(r, yu, "h")
        s.C((r, f.H * .53), (mid, f.H * .52), (mid, f.H * .33)).L(mid, y0 + f.e)
        if f.ball:
            g.items.append(["O", (s.begin[0] + f.ds * .25, s.begin[1] - f.ds * .1), f.ds])
    else:
        g.p().M(f.e, t - f.O).L(mid, t - f.O).q(r, f.H * .68, "h").q(mid, f.H * .44, "v").L(mid, y0 + f.e)
    g.dot(mid, f.ds / 2)
    if flip:
        g.rot180(w, f.X)


@glyph("¿")
def _iquery(g, f):
    _query(g, f, True)


@glyph("'")
def _apos(g, f):
    a, h = f.sv * .5, f.H * .3
    if f.cap == "butt" and not f.ang:
        g.poly((0, f.A), (2 * a, f.A), (2 * a * .82, f.A - h), (2 * a * .18, f.A - h))
    else:
        g.v(a, f.A - h, f.A)


@glyph('"')
def _dq(g, f):
    n = Glyph(f)
    _apos(n, f)
    g.add(n)
    g.add(n, max(110, f.sv * 1.75))


for name, flip, top, n in (("’", 0, 1, 1), ("‘", 1, 1, 1), ("”", 0, 1, 2), ("“", 1, 1, 2), ("‚", 0, 0, 1), ("„", 0, 0, 2)):
    def _q(g, f, flip=flip, top=top, n=n):
        y = f.A - f.ds / 2 if top else f.ds / 2
        for i in range(n):
            _quote(g, f, f.ds / 2 + i * f.ds * 1.45, y, bool(flip))
    DRAW[name] = _q


def _guil(g, f, n, right):
    h, cy = f.X * .62, f.X * .5
    w = h * .48
    k = .8
    for i in range(n):
        x = f.sv / 2 + i * (w * .75 + f.sv * .55)
        a, b = (x, x + w) if right else (x + w, x)
        line(g, k, (a, cy + h / 2), (b, cy), (a, cy - h / 2))


for name, n, right in (("«", 2, 0), ("»", 2, 1), ("‹", 1, 0), ("›", 1, 1)):
    DRAW[name] = lambda g, f, n=n, right=right: _guil(g, f, n, right)


# ---------------------------------------------------------------- bars and brackets

def _mw(f, w):
    return min(w, f.mono) if f.mono else w


def _y(f):
    return f.H * .40


@glyph("-", "\u00ad")
def _hyphen(g, f):
    g.h(f.X * .5, 0, _mw(f, 270 * f.wf + f.sv * .4))


@glyph("–")
def _en(g, f):
    g.h(f.X * .5, 0, _mw(f, 480 * f.wf + 20))


@glyph("—")
def _em(g, f):
    g.h(f.X * .5, 0, _mw(f, 860 * f.wf + 40))


@glyph("_")
def _under(g, f):
    g.h(-f.sh * 1.1, 0, _mw(f, 520 * f.wf))


@glyph("¯")
def _macron(g, f):
    g.h(f.A - f.sh / 2, 0, 320 * f.wf, k=.85)


def _par(g, f, right):
    w = 150 * f.wf + f.sv
    t, b = f.A + 20, f.D * .62
    l = f.sv / 2
    s = g.p(.95)
    if f.corner == "super":
        s.M(w - f.sv * .3, t).C((l + (w - l) * .28, t - (t - b) * .2), (l, t - (t - b) * .33), (l, (t + b) / 2)).C(
            (l, b + (t - b) * .33), (l + (w - l) * .28, b + (t - b) * .2), (w - f.sv * .3, b))
    else:
        s.M(w - f.e, t - f.sh / 2).q(l, (t + b) / 2, "h").q(w - f.e, b + f.sh / 2, "v")
    if right:
        g.map(lambda p: (w - p[0], p[1]))


DRAW["("] = lambda g, f: _par(g, f, 0)
DRAW[")"] = lambda g, f: _par(g, f, 1)


def _brk(g, f, right):
    w = 140 * f.wf + f.sv * .9
    t, b = f.A + 20, f.D * .62
    g.p(.95).M(w - f.e, t - f.sh / 2).L(f.sv / 2, t - f.sh / 2).L(f.sv / 2, b + f.sh / 2).L(w - f.e, b + f.sh / 2)
    if right:
        g.map(lambda p: (w - p[0], p[1]))


DRAW["["] = lambda g, f: _brk(g, f, 0)
DRAW["]"] = lambda g, f: _brk(g, f, 1)


def _brace(g, f, right):
    w = 200 * f.wf + f.sv
    t, b = f.A + 20 - f.sh / 2, f.D * .62 + f.sh / 2
    m, x = (t + b) / 2, w * .52
    u = lite(f, .92, corner="super" if f.corner == "super" else f.corner, r=min(f.r, 70))
    n = Glyph(u)
    rr = (t - m) * .42
    n.p().M(w - u.e, t).q(x, t - rr, "h").L(x, m + rr).q(u.sv * .3, m, "v").q(x, m - rr, "h").L(x, b + rr).q(w - u.e, b, "v")
    g.add(n)
    if right:
        g.map(lambda p: (w - p[0], p[1]))


DRAW["{"] = lambda g, f: _brace(g, f, 0)
DRAW["}"] = lambda g, f: _brace(g, f, 1)


@glyph("/", "⁄")
def _slash(g, f):
    w = 330 * f.wf + f.sv * .6
    a = g.hx(w * .7, f.A - f.D, .92) / 2
    g.d(a, f.D * .5, w - a, f.A + 10, .92)


@glyph("\\")
def _bslash(g, f):
    w = 330 * f.wf + f.sv * .6
    a = g.hx(w * .7, f.A - f.D, .92) / 2
    g.d(a, f.A + 10, w - a, f.D * .5, .92)


@glyph("|")
def _bar(g, f):
    g.v(f.sv / 2, f.D, f.A + 30, k=.85)


@glyph("¦")
def _bbar(g, f):
    m = (f.D + f.A + 30) / 2
    g.v(f.sv / 2, f.D, m - 50, k=.85)
    g.v(f.sv / 2, m + 50, f.A + 30, k=.85)


# ---------------------------------------------------------------- math

def _msz(f):
    return _mw(f, 500 * max(f.wf, .8) + 20)


@glyph("+")
def _plus(g, f, dy=0):
    w = _msz(f)
    y = _y(f) + dy
    g.h(y, 0, w, k=.92)
    g.v(w / 2, y - w / 2, y + w / 2, k=.92)


@glyph("−")
def _minus(g, f):
    g.h(_y(f), 0, _msz(f), k=.92)


@glyph("±")
def _pm(g, f):
    w = _msz(f)
    y = _y(f) + 60
    s = w * .43
    g.h(y, 0, w, k=.88)
    g.v(w / 2, y - s, y + s, k=.88)
    g.h(y - s - f.sh * .9 - 15, 0, w, k=.88)


@glyph("=")
def _eq(g, f):
    w = _msz(f)
    dy = max(85, f.sh * 1.02)
    g.h(_y(f) + dy, 0, w, k=.92)
    g.h(_y(f) - dy, 0, w, k=.92)


@glyph("≠")
def _ne(g, f):
    _eq(g, f)
    w = _msz(f)
    y = _y(f)
    line(g, .8, (w * .3, y - 215), (w * .7, y + 215))


@glyph("×")
def _times(g, f):
    s = _msz(f) * .40
    c = s + f.sv * .32
    y = _y(f)
    line(g, .92, (c - s, y - s), (c + s, y + s))
    line(g, .92, (c - s, y + s), (c + s, y - s))


@glyph("÷")
def _div(g, f):
    w = _msz(f)
    y = _y(f)
    g.h(y, 0, w, k=.92)
    q = f.sh / 2 + f.ds * .5 + 55
    g.dot(w / 2, y + q, f.ds * .95)
    g.dot(w / 2, y - q, f.ds * .95)


def _angle(g, f, right, bar=False):
    w = _msz(f)
    y = _y(f) + (55 if bar else 0)
    h = w * .82 * (.8 if bar else 1)
    x0, x1 = f.sv * .35, w - f.sv * .35
    a, b = (x0, x1) if right else (x1, x0)
    line(g, .9, (a, y + h / 2), (b, y), (a, y - h / 2))
    if bar:
        g.h(y - h / 2 - f.sh * .9 - 35, 0, w, k=.88)


for name, right, bar in (("<", 0, 0), (">", 1, 0), ("≤", 0, 1), ("≥", 1, 1)):
    DRAW[name] = lambda g, f, right=right, bar=bar: _angle(g, f, right, bar)


def _wave(g, f, w, y, a, k=.9):
    if f.corner == "chamfer":
        line(g, k, (f.sv * .3, y - a * .6), (w * .3, y + a * .7), (w * .7, y - a * .7), (w - f.sv * .3, y + a * .6))
    else:
        g.p(k).spline([(f.sv * .35, y - a), (w * .27, y + a * .8), (w * .5, y), (w * .73, y - a * .8), (w - f.sv * .35, y + a)])


@glyph("~")
def _tilde(g, f):
    _wave(g, f, _msz(f), _y(f), 60 + f.sh * .15)


@glyph("≈")
def _approx(g, f):
    d = max(90, f.sh * .95)
    _wave(g, f, _msz(f), _y(f) + d, 45 + f.sh * .1, .82)
    _wave(g, f, _msz(f), _y(f) - d, 45 + f.sh * .1, .82)


@glyph("¬")
def _not(g, f):
    w = _msz(f)
    y = _y(f) + 60
    g.p(.92).M(f.e, y).L(w - f.sv * .46, y).L(w - f.sv * .46, y - 210)


@glyph("^")
def _caret(g, f):
    w = _msz(f) * .84
    k = .85 if f.sv < 110 else .66
    y = f.H * .56
    if f.cap == "butt" and not f.ang:
        a = g.hx(w / 2, f.A - y, k) / 2
        g.d(a, y, w / 2, f.A, k)
        g.d(w - a, y, w / 2, f.A, k)
    else:
        line(g, k, (f.sv * .4, y), (w / 2, f.A - f.sh * .4), (w - f.sv * .4, y))


@glyph("*")
def _star(g, f):
    R = 150 * max(.8, min(1.15, f.wf)) + f.sv * .1
    cx, cy = R, f.A - R
    for i in range(3 if f.sv > 120 else 5):
        n = 3 if f.sv > 120 else 5
        a = math.pi / 2 + i * (math.pi if n == 3 else 2 * math.pi) / n
        p1 = (cx + R * math.cos(a), cy + R * math.sin(a))
        p0 = (cx - R * math.cos(a), cy - R * math.sin(a)) if n == 3 else (cx, cy)
        line(g, .72, p0, p1)


@glyph("%")
def _pct(g, f, n=2):
    s = small(f, .52, 1.32 if f.sv < 110 else 1.08 if f.wf > .7 else .86, zero="plain")
    s.digitw = (f.mono * .47 if f.mono else 300 * f.wf + (f.sv - 90) * .3)
    s.widths = {}
    s.mono = None
    if f.mono:
        s = s.clone(sv=s.sv * .85, sh=s.sh * .85, H=s.H * .92)
    z = Glyph(s)
    DRAW["0"](z, s)
    w0 = s.digitw
    gap = 95 * f.wf if not f.mono else f.mono - 2 * w0 - 5
    w = w0 * 2 + gap
    g.add(z, 0, f.H - s.H)
    g.add(z, w0 + gap, 0)
    if n == 3:
        g.add(z, 2 * w0 + gap * 1.2, 0)
    g.d(w * .24, 0, w * .76, f.H, .7)


DRAW["‰"] = lambda g, f: _pct(g, f, 3)


@glyph("∞")
def _inf(g, f):
    R = 125 * f.wf + f.sv * .25
    y = _y(f)
    x1, x2 = R + f.sv * .4, 3 * R + f.sv * .4 + 30
    m = (x1 + x2) / 2
    g.p(.88).spline([(m, y), (x1 + R * .25, y + R * .95), (x1 - R, y), (x1 + R * .25, y - R * .95), (m, y), (x2 - R * .25, y + R * .95), (x2 + R, y), (x2 - R * .25, y - R * .95)], True)


@glyph("√")
def _sqrt(g, f):
    w = 620 * f.wf + 20
    line(g, .85, (f.e, f.H * .36), (w * .16, f.H * .42), (w * .36, f.sh), (w * .62, f.A), (w - f.e, f.A))


@glyph("Σ", "∑")
def _sum(g, f):
    w = 540 * f.wf + (f.sv - 90) * .5
    b, t = f.sh / 2, f.H - f.sh / 2
    n = f.clone(join="miter" if f.join == "miter" else f.join)
    g.p().M(w - f.e, t).L(f.sv * .62, t).L(w * .58, f.H * .5).L(f.sv * .62, b).L(w - f.e, b)
    g.beak(w, t, down=f.H * .14)
    g.beak(w, b, up=f.H * .14)


@glyph("Δ", "∆")
def _delta(g, f):
    w = width(f, "A") if f.mono else CAPA(f)
    a = f.sv * .5
    b = f.sh / 2
    g.d(a, 0, w / 2, f.H, pen="T")
    g.d(w - a, 0, w / 2, f.H, pen="K")
    g.h(b, a * .8, w - a * .8, "")


def CAPA(f):
    return width(f, "A")


@glyph("Ω", "\u2126")
def _omega(g, f):
    w = f.mono or 690 * f.wf + (f.sv - 90) * .5
    l, r = f.sv / 2 + w * .02, w * .98 - f.sv / 2
    b, t = f.sh / 2, f.H - f.sh / 2 + f.O
    cy, mid = f.H * .56, w / 2
    x = w * .33
    g.p().M(f.e, b).L(x, b).L(x, b + f.sh * .7).C((x - w * .08, f.H * .2), (l, f.H * .34), (l, cy)).q(mid, t, "v").q(r, cy, "h").C(
        (r, f.H * .34), (w - x + w * .08, f.H * .2), (w - x, b + f.sh * .7)).L(w - x, b).L(w - f.e, b)


@glyph("µ", "μ")
def _mu(g, f):
    from .letters import DRAW as D
    n = f.clone(serif=None)
    m = Glyph(n)
    D["u"](m, n)
    m.v(f.sv / 2, f.D, f.X)
    g.add(m)


@glyph("π")
def _pi(g, f):
    w = f.mono or 560 * f.wl + (f.sv - 90) * .5
    t = f.X - f.sh / 2
    g.h(t, 0, w)
    g.v(w * .27, 0, f.X)
    y = f.X * .28
    g.p().M(w * .71, t).L(w * .71, y).q(w * .96 - f.e, f.sh / 2, "v")


@glyph("θ")
def _theta(g, f):
    w = width(f, "0") * .95
    round_(g, f, w / 2, f.H / 2, w / 2 - f.sv / 2, f.H / 2 - f.sh / 2 + f.O)
    g.h(f.H / 2, f.sv / 2, w - f.sv / 2, "")


@glyph("λ")
def _lambda(g, f):
    w = f.mono or 500 * f.wl + (f.sv - 90) * .5
    a = f.sv * .55
    g.d(w - a, 0, w * .26, f.A, pen="K")
    y = f.A * .52
    x = w - a + (w * .26 - w + a) * y / f.A
    g.d(a, 0, x, y, pen="T", c1="b")


@glyph("φ")
def _phi(g, f):
    w = f.mono or 620 * f.wl + (f.sv - 90) * .5
    round_(g, f, w / 2, f.X / 2, w / 2 - f.sv / 2, f.X / 2 - f.sh / 2 + f.O)
    g.v(w / 2, f.D, f.A, k=.9)


@glyph("°")
def _deg(g, f):
    R = 105 + f.sv * .12
    s = lite(f, .72, corner="super" if f.corner != "chamfer" else "chamfer", k=max(f.k, .5523), r=60)
    n = Glyph(s)
    round_(n, s, R, f.A - R, R - s.sv / 2, R - s.sh / 2)
    g.add(n)


# ---------------------------------------------------------------- arrows

def _arrow(g, f, dx, dy):
    L = _mw(f, 640 * f.wf + 60)
    h = L * .27
    e = f.sv * .5
    pts = [(-L / 2 + f.e, 0), (L / 2 - e * .9, 0)], [(L / 2 - h - e * .4, h), (L / 2 - e * .6, 0), (L / 2 - h - e * .4, -h)]
    rot = lambda p: (p[0] * dx - p[1] * dy + (L / 2 if dx else h + e), p[0] * dy + p[1] * dx + f.H * .42)
    for q in pts:
        line(g, .9, *map(rot, q))


for name, dx, dy in (("→", 1, 0), ("←", -1, 0), ("↑", 0, 1), ("↓", 0, -1)):
    DRAW[name] = lambda g, f, dx=dx, dy=dy: _arrow(g, f, dx, dy)


# ---------------------------------------------------------------- signs

@glyph("#")
def _hash(g, f):
    w = f.mono or 600 * f.wf + (f.sv - 90) * .8
    k = .74 if f.sv > 110 or f.mono else .86
    H = f.H
    s = w * .10
    for x in (w * .27, w * .62):
        g.d(x, 0, x + s, H, k)
    for y in (H * .33, H * .67):
        g.h(y, 0, w, k=k)


@glyph("$")
def _dollar(g, f):
    w = width(f, "S") * .98
    s_curve(g, f, w, f.H)
    k = .74
    g.v(w / 2, f.H - f.sh * .5, f.H + 85, k=k)
    g.v(w / 2, -85, f.sh * .5, k=k)


@glyph("¢")
def _cent(g, f):
    n = f.clone(serif=None, ball=False)
    g.add(sub(n, "c"))
    w = width(f, "c")
    g.v(w * .52, f.X - f.sh * .5, f.X + 90, k=.74)
    g.v(w * .52, -90, f.sh * .5, k=.74)


@glyph("£")
def _pound(g, f):
    w = f.mono or 550 * f.wf + (f.sv - 90) * .5
    H = f.H
    x = w * .27
    r = w - f.sv * .5
    t = H - f.sh / 2 + f.O
    s = g.p().qstart(r, H * .70, w * .60, t, "v", .5).q(x, H * .68, "h").L(x, f.sh / 2)
    g.h(f.sh / 2, 0, w)
    g.h(H * .43, 0, w * .78, k=.9)


@glyph("€")
def _euro(g, f):
    w = f.mono or 610 * f.wf + (f.sv - 90) * .5
    n = f.clone(serif=None, ball=False)
    n.widths = dict(getattr(f, "widths", {}))
    n.widths["C"] = w * .88
    if f.mono:
        n.mono = w * .88
    g.add(sub(n, "C"), w * .12)
    d = max(62, f.sh * .72)
    g.h(f.H / 2 + d, 0, w * .72, k=.7)
    g.h(f.H / 2 - d, 0, w * .66, k=.7)


@glyph("¥")
def _yen(g, f):
    n = f.clone(serif=None)
    g.add(sub(n, "Y"))
    w = width(f, "Y")
    d = max(70, f.sh * .85)
    g.h(f.H * .33, w * .14, w * .86, k=.72)
    g.h(f.H * .33 - d * 1.35, w * .14, w * .86, k=.72)


@glyph("¤")
def _curr(g, f):
    w = _msz(f)
    y, c, R = f.H * .45, w / 2, w * .28
    round_(g, f, c, y, R, k=.8)
    for a in (45, 135, 225, 315):
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        line(g, .8, (c + u * R * .95, y + v * R * .95), (c + u * R * 1.75, y + v * R * 1.75))


@glyph("&")
def _amp(g, f):
    w = f.mono or 690 * f.wf + (f.sv - 90) * .7
    H, b, t = f.H, f.sh / 2, f.H - f.sh / 2
    k = .94 if f.sv < 110 else .82
    if f.corner == "super":
        l = f.sv * k / 2
        a = g.hx(w * .6, H * .58, k, "K") / 2
        q = (w * .33, H * .58)
        s = g.p(k).spline([(w * .87, H * .40), (w * .70, H * .13), (w * .36, b - f.O), (l + w * .02, H * .235), (w * .42, H * .47),
                           (w * .60, H * .60), (w * .635, H * .78), (w * .43, t + f.O), (w * .225, H * .79), q])
        s.L(q[0] + (w - a - q[0]) * .2, q[1] * .8)
        g.d(w - a, 0, *q, k, "K", c1="b")
    else:
        m = H * .54
        x0, x1 = w * .14 + f.sv / 2, w * .72
        yb = m
        g.p(k).M(x1, t - H * .06).L(x1, t).q(x0, (t + m) / 2, "h").L(x0, m).L(w * .82, m)
        g.p(k).M(x0 + w * .02, m).q(f.sv / 2, (m + b) / 2, "h").q(w * .4, b, "v").q(w * .76, H * .3, "h").L(w * .76, m)
        g.h(m, w * .3, w)


@glyph("@")
def _at(g, f):
    w = f.mono or 860 * f.wf + (f.sv - 90) * .6
    k = .66 if not f.mono else .62
    u = lite(f, k if f.sv < 130 else k * .8, k=.5523)
    n = Glyph(u)
    y0, y1 = f.D * .55, f.H + 10
    cy, mid = (y0 + y1) / 2, w / 2
    l, r = u.sv / 2, w - u.sv / 2
    ri = w * .69
    rx, ry = w * .20, (y1 - y0) * .22
    cx = ri - rx
    yb = cy - ry * .8
    if f.corner == "super":
        n.p().M(ri, cy + ry * 1.05).L(ri, cy - ry * .3).C((ri, cy - ry * 1.25), (r, cy - ry * 1.3), (r, cy + ry * .15)).q(mid, y1 - u.sh / 2, "v").q(l, cy, "h").q(mid, y0 + u.sh / 2, "v").C(
            (w * .62, y0 + u.sh / 2), (w * .74, y0 + u.sh), (w * .82, y0 + (y1 - y0) * .1))
    else:
        n.p().M(ri, cy + ry).L(ri, cy - ry).L(r, cy - ry).L(r, cy).q(mid, y1 - u.sh / 2, "v").q(l, cy, "h").q(mid, y0 + u.sh / 2, "v").L(w * .84, y0 + u.sh / 2)
    round_(n, u, cx, cy, rx, ry)
    g.add(n)


@glyph("§")
def _sect(g, f):
    n = f.clone(serif=None, ball=False)
    w = width(f, "s") * .98
    k = .82
    H = f.X * .92
    a = Glyph(n)
    s_curve(a, n, w, H, k)
    g.add(a, 0, f.A - H)
    g.add(a, 0, f.A - H - f.X * .52)


@glyph("¶")
def _para(g, f):
    w = f.mono or 560 * f.wf + (f.sv - 90) * .5
    r = w - f.sv * .4
    x = w * .60
    g.v(r, f.D * .5, f.H, k=.8)
    g.v(x, f.D * .5, f.H, k=.8)
    g.h(f.H - f.sh * .4, x, r, "", k=.8)
    R = f.H * .27
    from .engine import ARC
    cy = f.H - R
    g.items.append(["P", [("M", (x, f.H)), ("L", (R, f.H)), ("C", (R - R * ARC, f.H), (0, cy + R * ARC), (0, cy)), ("C", (0, cy - R * ARC), (R - R * ARC, f.H - 2 * R), (R, f.H - 2 * R)), ("L", (x, f.H - 2 * R))]])


def _ring_letter(g, f, ch):
    R = 370 * max(.8, min(1.1, f.wf)) if not f.mono else f.mono * .52
    cy = f.H / 2
    u = lite(f, .52 if f.sv > 110 else .62, corner="super", k=.5523)
    n = Glyph(u)
    round_(n, u, R, cy, R - u.sv / 2, R - u.sh / 2)
    s = .50 if not f.mono else .42
    q = small(f, s, 1.05 if f.sv > 110 else 1.25, serif=None, ball=False)
    if f.mono:
        q.mono = None
        q.wf = q.wl = f.H * s / 700 * .8
    c = sub(q, ch)
    w = width(q, ch)
    n.add(c, R - w / 2, cy - q.H / 2)
    g.add(n)


DRAW["©"] = lambda g, f: _ring_letter(g, f, "C")
DRAW["®"] = lambda g, f: _ring_letter(g, f, "R")


@glyph("™")
def _tm(g, f):
    q = small(f, .46, 1.15 if f.sv < 120 else .9, serif=None)
    if f.mono:
        q.mono = f.mono * .46
    g.add(sub(q, "T"), 0, f.H - q.H)
    g.add(sub(q, "M"), width(q, "T") + 45, f.H - q.H)


def _sup(g, f, ch, low=False):
    q = small(f, .58, 1.2 if f.sv < 130 else 1.0, zero="plain")
    if f.mono:
        q.mono = f.mono * .62
    top = q.X if ch in "ao" else q.H
    g.add(sub(q, ch), 0, f.H - top)
    if low:
        g.h(f.H - top - 70 - f.sh * .3, 0, width(q, ch), k=.62)


for name, ch, low in (("¹", "1", 0), ("²", "2", 0), ("³", "3", 0), ("ª", "a", 1), ("º", "o", 1)):
    DRAW[name] = lambda g, f, ch=ch, low=low: _sup(g, f, ch, low)


def _frac(g, f, a, b):
    q = small(f, .54, 1.2 if f.sv < 130 else .95, zero="plain")
    if f.mono:
        q.mono = f.mono * .46
        q.sv, q.sh = q.sv * .8, q.sh * .8
    A, B = sub(q, a), sub(q, b)
    wa = width(q, a)
    if a == "1" and not (f.mono or f.serif):
        wa *= .66
    gap = 120 * f.wf if not f.mono else f.mono * .1
    g.add(A, 0, f.H - q.H)
    g.add(B, wa + gap, 0)
    m = wa + gap / 2
    g.d(m - f.H * .22, 0, m + f.H * .22, f.H, .62)


for name, a, b in (("½", "1", "2"), ("¼", "1", "4"), ("¾", "3", "4")):
    DRAW[name] = lambda g, f, a=a, b=b: _frac(g, f, a, b)


# ---------------------------------------------------------------- extra letters

@glyph("ß")
def _eszett(g, f):
    w = f.mono or 540 * f.wl + (f.sv - 90) * .5
    l, r = f.sv / 2, w - f.sv / 2
    b, t = f.sh / 2 - f.O, f.A - f.sh / 2 + f.O
    m = f.A * .55
    mid = w * .5
    ru = r - w * .05
    g.ser(l, 0, "b")
    g.p().M(l, f.e).L(l, f.A * .72).q(mid, t, "v").q(ru, (t + m) / 2, "h").q(mid, m, "v")
    g.p().M(mid * .85, m).L(mid, m).q(r, (m + b) / 2, "h").q(mid, b, "v").L(w * .38 + f.e, b)


@glyph("Æ")
def _AE(g, f):
    w = f.mono or 900 * f.wf + (f.sv - 90)
    x = w * .52
    b, t = f.sh / 2, f.H - f.sh / 2
    a = g.hx(x, f.H, pen="T") / 2
    k = 1 if not f.mono else .85
    g.v(x, 0, f.H, k=k)
    g.d(a, 0, x + f.sv * k / 2 - a, f.H, k, "T", ser0="lr" if not f.mono else "")
    g.h(t, x, w, "r")
    g.h(b, x, w, "r")
    m = f.H * f.waist
    g.h(m, x, w * .93, "r")
    y = f.H * .26
    g.h(y, a + (x - a) * y / f.H, x, "")
    g.beak(w, t, down=f.H * .14)
    g.beak(w, b, up=f.H * .14)


@glyph("Œ")
def _OE(g, f):
    w = f.mono or 1000 * f.wf + (f.sv - 90)
    x = w * .54
    b, t = f.sh / 2, f.H - f.sh / 2
    l = f.sv / 2
    k = 1 if not f.mono else .85
    g.v(x, 0, f.H, k=k)
    s = g.p(k).M(x, t).L(x * .82, t).q(l, f.H / 2, "h").q(x * .82, b, "v").L(x, b)
    g.h(t, x, w, "r")
    g.h(b, x, w, "r")
    g.h(f.H * f.waist, x, w * .93, "r")
    g.beak(w, t, down=f.H * .14)
    g.beak(w, b, up=f.H * .14)


@glyph("æ")
def _ae(g, f):
    w = f.mono or 800 * f.wl + (f.sv - 90)
    k = .8 if f.mono else .95
    n = f.clone(sv=f.sv * k, serif=None, ball=False, a="double")
    n.widths = dict(getattr(f, "widths", {}))
    q = w * .54
    n.widths["a"], n.widths["e"] = q, w - q + n.sv
    n.mono = None
    g.add(sub(n, "a"))
    g.add(sub(n, "e"), q - n.sv)


@glyph("œ")
def _oe(g, f):
    w = f.mono or 870 * f.wl + (f.sv - 90)
    k = .8 if f.mono else .95
    n = f.clone(sv=f.sv * k, serif=None, ball=False)
    n.widths = dict(getattr(f, "widths", {}))
    q = w * .52
    n.widths["o"], n.widths["e"] = q, w - q + n.sv
    n.mono = None
    g.add(sub(n, "o"))
    g.add(sub(n, "e"), q - n.sv)


@glyph("Ø")
def _Oslash(g, f):
    DRAW["O"](g, f)
    w = width(f, "O")
    line(g, .66, (w * .12, -f.H * .04), (w * .88, f.H * 1.04))


@glyph("ø")
def _oslash(g, f):
    DRAW["o"](g, f)
    w = width(f, "o")
    line(g, .66, (w * .10, -f.X * .06), (w * .90, f.X * 1.06))


@glyph("Ð")
def _Eth(g, f):
    DRAW["D"](g, f)
    w = width(f, "D")
    g.h(f.H * .5, -w * .08, w * .44, k=.85)


@glyph("ð")
def _eth(g, f):
    w = width(f, "o")
    l, r = f.sv / 2, w - f.sv / 2
    b, t = f.sh / 2 - f.O, f.X - f.sh / 2 + f.O
    round_(g, f, w / 2, (b + t) / 2, r - w / 2, (t - b) / 2)
    g.p().M(r, f.X * .5).C((r, f.X * .95), (w * .6, f.A * .92), (w * .24, f.A - f.sh * .3))
    line(g, .72, (w * .26, f.X + (f.A - f.X) * .28), (w * .84, f.X + (f.A - f.X) * .88))


@glyph("Þ")
def _Thorn(g, f):
    w = width(f, "P")
    l, r = f.sv / 2, w - f.sv / 2
    g.v(l, 0, f.H, "b t")
    t, b = f.H * .81 - f.sh / 2, f.H * .2 + f.sh / 2
    xm = l + (r - l) * .42
    g.p().M(l, t).L(xm, t).q(r, (t + b) / 2, "h").q(xm, b, "v").L(l, b)


@glyph("þ")
def _thorn(g, f):
    from .letters import _bowl
    w = width(f, "p")
    g.v(f.sv / 2, f.D, f.A, "b tl")
    _bowl(g, f, f.sv / 2, w - f.sv / 2, f.X)


# ---------------------------------------------------------------- accents

def mark(f, name, cap=False):
    """Accent centerd on x=0 with its foot at y=0; returns (glyph, height)."""
    k = .82 if f.sv <= 110 else .62
    u = lite(f, k, k=.5523 if f.corner == "super" else f.k, r=min(f.r, 60))
    g = Glyph(u)
    h = 150 if not cap else 125
    s, q = u.sv, u.sh
    c = u.cap != "butt" or u.ang
    if name in ("acute", "grave"):
        d = 1 if name == "acute" else -1
        if c:
            line(g, 1, (-d * 38, q / 2), (d * 42, h - q / 2))
        else:
            a = s * .5
            g.poly((-d * (45 + a), 0), (-d * (45 - a * .7), 0), (d * (45 + a * 1.3), h), (d * (45 - a * 1.1), h))
    elif name in ("circ", "caron"):
        w = 105 + s * .35
        y0, y1 = (q * .35, h - q * .3) if name == "circ" else (h - q * .35, q * .3)
        line(g, .92, (-w, y0), (0, y1), (w, y0))
    elif name == "dier":
        x = max(88, f.ds * .5 * .92 + 32)
        r = f.ds * (.95 if f.sv < 120 else .78)
        x = max(x, r / 2 + 28)
        g.items.append(["O", (-x, r / 2 + 10), r])
        g.items.append(["O", (x, r / 2 + 10), r])
        h = r + 10
    elif name == "ring":
        R = 62 + s * .5
        v = lite(f, k * .82, corner="super", k=.5523)
        n = Glyph(v)
        round_(n, v, 0, R, R - v.sv / 2, R - v.sh / 2)
        g.add(n)
        h = 2 * R
    elif name == "tilde":
        a = 28 + q * .1
        w = 135 + s * .3
        y = h * .5
        if f.corner == "chamfer":
            line(g, .85, (-w, y - a), (-w * .4, y + a), (w * .4, y - a), (w, y + a))
        else:
            g.p(.85).spline([(-w, y - a * 1.2), (-w * .5, y + a), (0, y), (w * .5, y - a), (w, y + a * 1.2)])
    elif name == "cedilla":
        g.p(.75).M(0, u.sh * .3).L(-8, -45).C((60, -45), (85, -80), (80, -120)).C((75, -165), (10, -185), (-65, -165))
    return g, h


ACCENTS = {}
for base, names in {
    "A": "ÀÁÂÃÄÅ", "E": "ÈÉÊ.Ë", "I": "ÌÍÎ.Ï", "O": "ÒÓÔÕÖ", "U": "ÙÚÛ.Ü",
    "a": "àáâãäå", "e": "èéê.ë", "ı": "ìíî.ï", "o": "òóôõö", "u": "ùúû.ü",
}.items():
    for ch, m in zip(names, ("grave", "acute", "circ", "tilde", "dier", "ring")):
        if ch != ".":
            ACCENTS[ch] = (base, m)
ACCENTS.update({"Ñ": ("N", "tilde"), "ñ": ("n", "tilde"), "Ç": ("C", "cedilla"), "ç": ("c", "cedilla"), "Ý": ("Y", "acute"),
                "ý": ("y", "acute"), "ÿ": ("y", "dier"), "Ÿ": ("Y", "dier"), "Š": ("S", "caron"), "š": ("s", "caron"), "Ž": ("Z", "caron"), "ž": ("z", "caron")})
SPACING_MARKS = {"`": "grave", "´": "acute", "¨": "dier", "¸": "cedilla", "ˆ": "circ", "˜": "tilde", "˚": "ring", "ˇ": "caron"}


def accented(f, ch):
    base, m = ACCENTS[ch]
    g = Glyph(f)
    if base == "ı":
        DRAW["i"](g, f, dot=False)
    else:
        DRAW[base](g, f)
    cap = base.isupper()
    a, h = mark(f, m, cap)
    w = {"ı": f.sv, "I": f.sv}.get(base) or width(f, base)
    if base in "ıI" and f.mono:
        w = f.mono * (.84 if base == "ı" else .78)
    elif base == "I" and f.Iser:
        w = f.sv * 3
    top = f.H if cap else f.X
    gap = 45 if cap else 60
    if m == "cedilla":
        g.add(a, w * .52, 0)
    else:
        g.add(a, w * (.5 if base not in "a" else .49), top + gap)
    return g


def _dotless(g, f):
    DRAW["i"](g, f, dot=False)


DRAW["ı"] = _dotless

EXTRA_ORDER = "ß"
CHARS = (
    " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"
    "\u00a0¡¢£¤¥¦§¨©ª«¬\u00ad®¯°±²³´µ¶·¸¹º»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿ"
    "ıŒœŠšŸŽžˆˇ˚˜–—‘’‚“”„•…‰‹›€™"
    "ΔΣΩθλμπφ\u2126←↑→↓∆∑−√∞≈≠≤≥"
)


EVEN = set("#%+-<=>[]^_{}|~()/\\*@$¢£¥€§¤¬¯°±·×÷–—‹›«»←↑→↓−√∞≈≠≤≥¦©®™‰\u00ad⁄")


def skeleton(f, ch):
    """Skeleton for any supported character."""
    if ch in EVEN and max(f.sv, f.sh) > 1.7 * min(f.sv, f.sh):
        # strongly modulated fonts get plain, even symbols
        q = getattr(f, "even", (f.sv + f.sh) * .45)
        f = f.clone(sv=q, sh=q, thin=q, mod=False, serif=None, ball=False)
    if ch in ACCENTS:
        return accented(f, ch)
    g = Glyph(f)
    if ch in SPACING_MARKS:
        a, h = mark(f, SPACING_MARKS[ch])
        y = 0 if ch == "¸" else f.X + 60
        g.add(a, 0, y)
        return g
    DRAW["space" if ch == " " else ch](g, f)
    return g
