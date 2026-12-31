"""Letter skeletons shared by the parametric fonts.

Coordinates: w is the outline width, l and r the center lines of the outer
stems, b and t the center lines of bottom and top bars.
"""
import math

from .engine import Glyph

DRAW = {}

CAPW = dict(A=660, B=560, C=640, D=640, E=490, F=470, G=680, H=640, J=430, K=600, L=450, M=790, N=670,
            O=720, P=540, Q=720, R=580, S=530, T=560, U=630, V=640, W=930, X=610, Y=610, Z=570)
LOWW = dict(a=475, b=530, c=460, d=530, e=510, f=310, g=530, h=500, k=480, m=780, n=500, o=545, p=530,
            q=530, r=330, s=430, t=320, u=500, v=490, w=740, x=480, y=490, z=440, j=230)


def glyph(*names):
    def deco(fn):
        for n in names:
            DRAW[n] = fn
        return fn
    return deco


def width(f, ch):
    o = getattr(f, "widths", {}).get(ch)
    if o:
        return o
    if f.mono:
        return f.mono
    if ch.isdigit():
        return f.digitw or 530 * f.wf + (f.sv - 90) * .5
    if ch in CAPW:
        extra = 1.5 if ch in "MW" else .5
        return CAPW[ch] * f.wf + (f.sv - 90) * extra
    extra = 1.5 if ch in "mw" else .5
    return LOWW[ch] * f.wl * (f.X / 500) ** .5 + (f.sv - 90) * extra


def dims(f, ch, top):
    w = width(f, ch)
    return w, f.sv / 2, w - f.sv / 2, f.sh / 2, top - f.sh / 2


# ================================================================ capitals

@glyph("A")
def _A(g, f):
    w, l, r, b, t = dims(f, "A", f.H)
    a, mid = l * 1.12, w / 2
    H = f.H
    for _ in range(3):
        a = g.hx(mid - a, H, pen="T") / 2
    g.d(a, 0, mid, H, pen="T", ser0="lr", sl=.9)
    a2 = l
    for _ in range(3):
        a2 = g.hx(mid - a2, H, pen="K") / 2
    g.d(w - a2, 0, mid, H, pen="K", ser0="lr", sl=.9)
    y = H * getattr(f, "waistA", .28)
    g.h(y, a + (mid - a) * y / H, w - a2 - (w - a2 - mid) * y / H, free="")


@glyph("B")
def _B(g, f):
    w, l, r, b, t = dims(f, "B", f.H)
    m = f.H * f.waist
    ru = r - w * .05
    xm = l + (r - l) * .42
    g.v(l, 0, f.H, "bl tl")
    g.p().M(l, t).L(xm, t).q(ru, (t + m) / 2, "h").q(xm, m, "v").L(l, m)
    g.p().M(l, m).L(xm, m).q(r, (b + m) / 2, "h").q(xm, b, "v").L(l, b)


@glyph("C")
def _C(g, f):
    w, l, r, b, t = dims(f, "C", f.H)
    O = f.O
    mid, cy = w / 2, f.H / 2
    s = g.p().qstart(r, cy, mid, t + O, "v").q(l, cy, "h").q(mid, b - O, "v").qend(r, cy, "h")
    g.term(s, "begin", f.H, f.H)


@glyph("D")
def _D(g, f):
    w, l, r, b, t = dims(f, "D", f.H)
    xm = l + (r - l) * .36
    g.v(l, 0, f.H, "bl tl")
    g.p().M(l, t).L(xm, t).q(r, f.H / 2, "h").q(xm, b, "v").L(l, b)


@glyph("E")
def _E(g, f, bottom=True, ch="E"):
    w, l, r, b, t = dims(f, ch, f.H)
    m = f.H * f.waist
    bk = f.H * .15
    g.v(l, 0, f.H, "bl tl" if bottom else "blr tl")
    g.h(t, l, w, "r")
    g.beak(w, t, down=bk)
    mw = w * (.86 if not f.serif else .78)
    g.h(m, l, mw, "r")
    g.beak(mw, m, up=bk * .75, down=bk * .75)
    if bottom:
        g.h(b, l, w, "r")
        g.beak(w, b, up=bk)


@glyph("F")
def _F(g, f):
    _E(g, f, False, "F")


@glyph("G")
def _G(g, f):
    w, l, r, b, t = dims(f, "G", f.H)
    O = f.O
    mid, cy = w / 2, f.H / 2
    yb = f.H * (.46 if f.waist > .45 else f.waist)
    s = g.p().qstart(r, cy, mid, t + O, "v").q(l, cy, "h").q(mid, b - O, "v")
    if f.G == "spur":
        s.q(r, f.H * .32, "h")
        g.v(r, 0, yb + b, "")
    else:
        s.q(r, f.H * .30, "h").L(r, yb)
    g.h(yb, mid + w * .06, r + (0 if f.G != "spur" else 0), "l")
    if f.cap == "butt":
        g.rect(r - f.sv / 2, yb - b, r + f.sv / 2, yb + b)
    g.term(s, "begin", f.H, f.H)


@glyph("H")
def _H(g, f):
    w, l, r, b, t = dims(f, "H", f.H)
    g.v(l, 0, f.H, "b t")
    g.v(r, 0, f.H, "b t")
    g.h(f.H * f.waist, l, r, "")


@glyph("I")
def _I(g, f):
    if f.mono or f.Iser:
        w = f.mono * .78 if f.mono else f.sv * 3
        g.v(w / 2, 0, f.H)
        g.h(f.sh / 2, 0, w)
        g.h(f.H - f.sh / 2, 0, w)
    else:
        g.v(f.sv / 2, 0, f.H, "b t")


@glyph("J")
def _J(g, f):
    w, l, r, b, t = dims(f, "J", f.H)
    y = f.H * .28
    g.ser(r, f.H, "t", "lr")
    if f.mono:
        g.h(t, w * .3, r, "l")
    s = g.p().M(r, f.H - f.e).L(r, y).q(w / 2, b - f.O, "v").qend(l, y, "h", min(1, f.ap + .2))
    if f.ball:
        g.items.append(["O", (s.end[0] + f.ds * .3, s.end[1] + f.ds * .15), f.ds * 1.05])


@glyph("K")
def _K(g, f, top=None, ch="K", stem=None):
    H = top or f.H
    w, l, r, b, t = dims(f, ch, H)
    g.v(l, 0, stem or H, "b t" if ch == "K" else "b tl", sl=.9)
    y = H * .33
    a = g.hx(w * .6, H - y, pen="T") / 2
    x1 = w - a - w * .02
    n = math.hypot(x1 - l, H - y)
    pa, pb = (f.thin, f.thin) if f.mod else (f.sv, f.sh)
    nx, ny = (H - y) / n, (x1 - l) / n
    xs = max(l, math.hypot(nx * pa / 2, ny * pb / 2) * nx)
    ys = y + (H - y) * (xs - l) / (x1 - l)
    g.d(xs, ys, x1, H, pen="T", c0="b", ser1="lr", sl=.8)
    q = .38 if f.sv < 130 else .3
    xk, yk = l + (x1 - l) * q, y + (H - y) * q
    a = g.hx(w * .5, yk, pen="K") / 2
    g.d(w - a, 0, xk, yk, pen="K", c1="b", ser0="lr", sl=.8)


@glyph("L")
def _L(g, f):
    w, l, r, b, t = dims(f, "L", f.H)
    g.v(l, 0, f.H, "bl t")
    g.h(b, l, w, "r")
    g.beak(w, b, up=f.H * .17)


@glyph("M")
def _M(g, f):
    w, l, r, b, t = dims(f, "M", f.H)
    k = f.heavy
    H, mid = f.H, w / 2
    l, r = f.sv * k / 2, w - f.sv * k / 2
    yv = {"deep": 0, "mid": H * .3, "high": H * .42}[f.M]
    if f.mod:
        g.v(l, 0, H, "b tl", pen="T", sl=.9)
        g.v(r, 0, H, "b tr", sl=.9)
        lx = f.thin / 2
    else:
        g.v(l, 0, H, "b tl", k=k, sl=.8)
        g.v(r, 0, H, "b tr", k=k, sl=.8)
        lx = f.sv * k / 2
    a = g.hx(mid, H - yv, k, "K") / 2
    c = g.hx(mid, H - yv, k, "T") / 2
    if f.cap == "butt" and not f.ang:
        g.d(l - lx + a, H, mid, yv, k, "K")
        g.d(r + f.sv * k / 2 - c, H, mid, yv, k, "T")
    else:
        g.p(k).M(l, H - f.e).L(mid, yv + f.e).L(r, H - f.e)


@glyph("N")
def _N(g, f):
    w, l, r, b, t = dims(f, "N", f.H)
    H = f.H
    if f.mod:
        l, r = f.thin / 2, w - f.thin / 2
    k = min(1, f.heavy * 1.05)
    g.v(l, 0, H, "b tl", pen="T")
    g.v(r, 0, H, "t", pen="T")
    e = f.thin / 2 if f.mod else f.sv / 2
    a = e
    for _ in range(3):
        a = g.hx(r - l, H, k, "K") / 2 - (0 if f.cap == "butt" else 0)
    if f.cap == "butt" and not f.ang:
        g.d(l - e + a, H, r + e - a, 0, k, "K")
    else:
        g.p(k).M(l, H - f.e).L(r, f.e)


@glyph("O")
def _O(g, f, ch="O", top=None):
    H = top or f.H
    w, l, r, b, t = dims(f, ch, H)
    O, mid, cy = f.O, w / 2, H / 2
    g.p().M(mid, t + O).q(l, cy, "h").q(mid, b - O, "v").q(r, cy, "h").q(mid, t + O, "v").close()


@glyph("P")
def _P(g, f):
    w, l, r, b, t = dims(f, "P", f.H)
    m = f.H * (f.waist - .06)
    xm = l + (r - l) * .42
    g.v(l, 0, f.H, "b tl")
    g.p().M(l, t).L(xm, t).q(r, (t + m) / 2, "h").q(xm, m, "v").L(l, m)


@glyph("Q")
def _Q(g, f):
    _O(g, f, "Q")
    w = width(f, "Q")
    g.d(w * .57, f.H * .22, w * .97, -f.H * .035, k=1 if not f.mod else .8, pen="K", c0="b", c1="h" if f.cap == "butt" else "b")


@glyph("R")
def _R(g, f):
    w, l, r, b, t = dims(f, "R", f.H)
    m = f.H * (f.waist - .04)
    ru = r - w * .035
    xm = l + (ru - l) * .42
    g.v(l, 0, f.H, "b tl")
    g.p().M(l, t).L(xm, t).q(ru, (t + m) / 2, "h").q(xm, m, "v").L(l, m)
    x0 = l + (r - l) * .46
    a = g.hx(w * .4, m, pen="K") / 2
    g.d(w - a, 0, x0, m, pen="K", ser0="r" if f.serif else "")


def s_curve(g, f, w, H, k=1.0, ap=None):
    """S spine used by S, s, $ and section."""
    sv, sh = f.sv * k, f.sh * k
    l, r, b, t = sv / 2, w - sv / 2, sh / 2 - f.O, H - sh / 2 + f.O
    lu, ru = l + w * .035, r - w * .03
    mid = w / 2
    ym = H * .515
    yu, yl = (t + ym) / 2 + H * .005, (b + ym) / 2 - H * .005
    ap = f.ap * .92 if ap is None else ap
    s = g.p(k)
    if f.corner != "super":
        s.f = f.clone(r=min(f.r, (t - ym) * .5 * .66), drop=(t - ym) * .5 * .3)
    if f.corner == "super":
        s.qstart(ru, yu, mid, t, "v", ap).q(lu, yu, "h")
        kk = .62
        slope = .2
        dx = w * .20
        s.C((lu, yu - (yu - ym) * kk), (mid - dx, ym + dx * slope * 1.6), (mid, ym))
        s.C((mid + dx, ym - dx * slope * 1.6), (r, yl + (ym - yl) * kk), (r, yl))
        s.q(mid, b, "v").qend(l, yl, "h", ap)
    else:
        s.qstart(r, yu, mid, t, "v").q(l, yu, "h").q(mid, ym, "v").q(r, yl, "h").q(mid, b, "v").qend(l, yl, "h")
    return s


@glyph("S")
def _S(g, f):
    w = width(f, "S")
    s = s_curve(g, f, w, f.H)
    _s_serifs(g, f, s, f.H)


def _s_serifs(g, f, s, H):
    g.term(s, "begin", H, H)
    g.term(s, "end", 0, H)


@glyph("T")
def _T(g, f):
    w, l, r, b, t = dims(f, "T", f.H)
    g.v(w / 2, 0, f.H, "b")
    g.h(t, 0, w)
    g.beak(w, t, down=f.H * .17)
    g.beak(0, t, down=f.H * .17, side="l")


@glyph("U")
def _U(g, f):
    w, l, r, b, t = dims(f, "U", f.H)
    y, mid = f.H * .34, w / 2
    g.ser(l, f.H, "t")
    if f.mod and not getattr(f, "whole", False):
        r = w - f.thin / 2
        g.p().M(l, f.H).L(l, y).q(mid, b - f.O, "v")
        g.p(pen="T").M(mid, b - f.O).q(r, y, "h").L(r, f.H)
        g.ser(r, f.H, "t", pen="T")
    else:
        g.p().M(l, f.H - f.e).L(l, y).q(mid, b - f.O, "v").q(r, y, "h").L(r, f.H - f.e)
        g.ser(r, f.H, "t")


def vee(g, f, x0, x1, y0, y1, xm, k=1.0, ser="lr", kinds="KT"):
    a = g.hx(xm - x0, y1 - y0, k, kinds[0]) / 2
    c = g.hx(x1 - xm, y1 - y0, k, kinds[1]) / 2
    g.d(x0 + a, y1, xm, y0, k, kinds[0], ser0=ser, sl=.85)
    g.d(x1 - c, y1, xm, y0, k, kinds[1], ser0=ser, sl=.85)


@glyph("V")
def _V(g, f):
    w = width(f, "V")
    vee(g, f, 0, w, 0, f.H, w / 2)


def _double_v(g, f, w, H, ser):
    k = f.heavy
    a = g.hx(w / 4, H, k, "K") / 2
    c = g.hx(w / 4, H, k, "T") / 2
    q = (w - a - c) / 4
    pts = [a, a + q, a + 2 * q, a + 3 * q, w - c]
    top = H * getattr(f, "wmid", 1.0)
    g.d(pts[0], H, pts[1], 0, k, "K", ser0=ser, sl=.8)
    g.d(pts[2], top, pts[1], 0, k, "T")
    g.d(pts[2], top, pts[3], 0, k, "K")
    g.d(pts[4], H, pts[3], 0, k, "T", ser0=ser, sl=.8)


@glyph("W")
def _W(g, f):
    _double_v(g, f, width(f, "W"), f.H, "lr")


def _ex(g, f, w, H, ser="lr"):
    a = g.hx(w * .8, H, pen="K") / 2
    c = g.hx(w * .8, H, pen="T") / 2
    g.d(c, 0, w - c - w * .03, H, pen="T", ser0=ser, ser1=ser, sl=.75)
    g.d(a + w * .02, H, w - a, 0, pen="K", ser0=ser, ser1=ser, sl=.75)


@glyph("X")
def _X(g, f):
    _ex(g, f, width(f, "X"), f.H)


@glyph("Y")
def _Y(g, f):
    w, l, r, b, t = dims(f, "Y", f.H)
    H, mid, yj = f.H, w / 2, f.H * .41
    g.v(mid, 0, yj + f.sh * .2 + f.e, "b")
    a = g.hx(mid, H - yj, pen="K") / 2
    c = g.hx(mid, H - yj, pen="T") / 2
    if f.cap == "butt" and not f.ang:
        hv = f.sv / 2
        g.d(a, H, mid, yj, pen="K", c1="none", ser0="lr", sl=.8)
        g.d(w - c, H, mid, yj, pen="T", c1="none", ser0="lr", sl=.8)
        # inner edges run parallel to the outer ones and meet above the stem
        s1, s2 = (mid - hv) / (yj - H), (mid + hv - w) / (yj - H)
        y = (w - 2 * c - 2 * a) / (s1 - s2) + H
        g.poly((0, H), (2 * a, H), (2 * a + s1 * (y - H), y), (w - 2 * c, H), (w, H), (mid + hv, yj), (mid - hv, yj))
    else:
        g.d(a, H, mid, yj, c1="b")
        g.d(w - c, H, mid, yj, c1="b")


def _zed(g, f, w, H):
    b, t = f.sh / 2, H - f.sh / 2
    a = g.hx(w * .8, H, pen="K") / 2
    g.h(t, w * .03, w)
    g.h(b, 0, w)
    if f.cap == "butt" and not f.ang:
        g.d(a, 0, w - a, H, pen="K")
    else:
        g.p().M(f.sv / 2, b).L(w - f.sv / 2, t)
    g.beak(w * .03, t, down=H * .14, side="l")
    g.beak(w, b, up=H * .14)


@glyph("Z")
def _Z(g, f):
    _zed(g, f, width(f, "Z"), f.H)


# ================================================================ lowercase

@glyph("a")
def _a(g, f):
    X = f.X
    w, l, r, b, t = dims(f, "a", X)
    O = f.O
    mid = w / 2
    if f.a == "single":
        _bowl(g, f, l, r, X)
        g.v(r, 0, X, "br")
        return
    mid = w * .49
    if f.corner == "super":
        s = g.p().qstart(l + w * .045, X * .66, mid, t + O, "v", f.ap * .82).q(r, X * .66, "h").L(r, f.e)
        yb = X * .565
        g.p().M(r, yb).L(mid * 1.05, yb).q(l, X * .285, "h").q(mid * .94, b - O, "v").q(r, X * .30, "h")
    else:
        s = g.p().M(l + w * .02 + f.e, t).L(mid, t).q(r, X * .6, "h").L(r, f.e)
        yb = X * .55
        g.p().M(r, yb).L(mid, yb).q(l, (yb + b) / 2, "h").q(mid, b, "v").L(r, b)
    g.ser(r, 0, "b", "r")
    if f.ball:
        x, y = s.begin
        g.items.append(["O", (x + f.ds * .15, y - f.ds * .1), f.ds])


def _bowl(g, f, l, r, X, k=1.0):
    b, t = f.sh * k / 2 - f.O, X - f.sh * k / 2 + f.O
    mid, cy = (l + r) / 2, X / 2
    g.p(k).M(mid, t).q(l, cy, "h").q(mid, b, "v").q(r, cy, "h").q(mid, t, "v").close()


@glyph("b")
def _b(g, f):
    w, l, r, b, t = dims(f, "b", f.X)
    g.v(l, 0, f.A, "tl")
    _bowl(g, f, l, r, f.X)


@glyph("c")
def _c(g, f):
    w, l, r, b, t = dims(f, "c", f.X)
    mid, cy = w / 2 + w * .01, f.X / 2
    s = g.p().qstart(r, cy, mid, t + f.O, "v").q(l, cy, "h").q(mid, b - f.O, "v").qend(r, cy, "h")
    if f.ball:
        x, y = s.begin
        g.items.append(["O", (x - f.ds * .12, y - f.ds * .12), f.ds])
    else:
        g.term(s, "begin", f.X, f.X)


@glyph("d")
def _d(g, f):
    w, l, r, b, t = dims(f, "d", f.X)
    g.v(r, 0, f.A, "br tl")
    _bowl(g, f, l, r, f.X)


@glyph("e")
def _e(g, f):
    w, l, r, b, t = dims(f, "e", f.X)
    mid, cy = w / 2, f.X * .5
    if f.corner == "super":
        g.p().M(l, cy).L(r, cy).q(mid, t + f.O, "v").q(l, cy, "h").q(mid, b - f.O, "v").qend(r, cy, "h", min(.8, f.ap + .06 if f.sv < 110 else f.ap - .06))
    else:
        g.p().M(l, cy).L(r, cy).q(mid, t, "v").q(l, cy, "h").q(mid, b, "v").L(w - w * .06 - f.e, b)


@glyph("f")
def _f(g, f):
    w, l, r, b, t = dims(f, "f", f.X)
    xs = w * .42 if not f.mono else w * .45
    top = f.A - f.sh / 2
    rad = min((w - xs), f.A - f.X) * 1.0
    g.v(xs, 0, f.X, "b")
    s = g.p().M(xs, f.X * .5).L(xs, top - rad).q(w - (f.e), top + (f.O if f.corner == "super" else 0), "v")
    g.h(t, 0, w * .92)
    if f.ball:
        g.items.append(["O", (w - f.ds * .2, top - f.ds * .25), f.ds])


@glyph("g")
def _g(g, f):
    w, l, r, b, t = dims(f, "g", f.X)
    X, D = f.X, f.D
    if f.g == "binoc":
        _g2(g, f, w)
        return
    _bowl(g, f, l, r, X)
    if f.corner == "super":
        y = max(D * .3, D + (r - l) * .42)
        g.p().M(r, X - f.e).L(r, y).q(w / 2, D + b, "v").qend(l, y, "h", min(1, f.ap + .1))
    else:
        g.p().M(r, X - f.e).L(r, D * .5).q(w / 2, D + b, "v").L(l + w * .02 + f.e, D + b)
    g.ser(r, X, "t", "r")


def _g2(g, f, w):
    """Two-story g for the high-contrast serif."""
    X, D, sh = f.X, f.D, f.sh
    l, r = f.sv / 2 + w * .06, w * .80 - f.sv / 2
    y0 = X * .36
    t, b = X - sh / 2 + f.O, y0 + sh / 2
    mid, cy = (l + r) / 2, (t + b) / 2
    g.p(.9).M(mid, t).q(l, cy, "h").q(mid, b, "v").q(r, cy, "h").q(mid, t, "v").close()
    L, R = f.sv * .42, w - f.sv * .30
    d = D + sh / 2
    g.p(.62).M(mid - w * .1, b + X * .03).C((w * .12, X * .30), (w * .05, X * .16), (w * .2, X * .1))
    g.p(1.0).M(w * .15, X * .115).C((w * .3, X * .05), (w * .55, X * .1), (w * .72, X * .05))
    g.p(.62).M(w * .60, X * .085).C((w * .85, X * .06), (R, -X * .02), (R, D * .42)).C((R, D * .8), (w * .72, d), (w * .45, d)).C(
        (w * .2, d), (L, D * .82), (L, D * .5)).C((L, D * .25), (w * .1, D * .05), (w * .28, X * .06))
    g.p(pen="T").M(r - w * .03, X * .86).C((r + w * .06, X * .98), (w * .88, X * 1.0), (w * .93, X * .95))
    g.items.append(["O", (w * .95, X * .93), f.ds * .72])


@glyph("h")
def _h(g, f, top=None, ch="h"):
    w, l, r, b, t = dims(f, ch, f.X)
    g.v(l, 0, top or f.A, "b tl", sl=.9)
    _arch(g, f, l, r, 0)
    g.ser(r, 0, "b", "lr", .9)


def _arch(g, f, l, r, y0, k=1.0, start=.5):
    X = f.X
    t = X - f.sh * k / 2 + f.O
    mid = (l + r) / 2 + (r - l) * .03
    if f.corner == "super":
        s = g.p(k).M(l, X * start).q(mid, t, "v").q(r, X * .6, "h").L(r, y0 + f.e)
    else:
        t -= f.O
        s = g.p(k).M(l, t).L(max(l, r - f.r * 1.05), t).q(r, X * .5, "h").L(r, y0 + f.e)
    return s


@glyph("n")
def _n(g, f):
    _h(g, f, f.X, "n")


@glyph("m")
def _m(g, f):
    w = width(f, "m")
    k = f.heavy
    l, r = f.sv * k / 2, w - f.sv * k / 2
    m = w / 2
    sl = .55 if not f.mono else .3
    if f.mono and f.serif:
        sl = .25
    g.v(l, 0, f.X, "b tl", k=k, sl=sl)
    if f.corner == "super":
        _arch(g, f, l, m, 0, k)
    else:
        g.p(k).M(m, f.X - f.sh * k / 2).L(m, f.e)
    _arch(g, f, l if f.corner != "super" else m, r, 0, k)
    g.ser(m, 0, "b", "lr", sl, k)
    g.ser(r, 0, "b", "lr", sl, k)


def _dot_y(f):
    return max(f.X + f.ds * .55 + max(40, (f.A - f.X) * .32), f.H - f.ds / 2 if f.H - f.X > f.ds * 1.35 else 0)


@glyph("i", "ı")
def _i(g, f, dot=True):
    if f.mono:
        w = f.mono * .84
        x = w * .5
        g.v(x, 0, f.X)
        g.h(f.X - f.sh / 2, w * .1, x, "l")
        g.h(f.sh / 2, 0, w)
    else:
        x = f.sv / 2
        g.v(x, 0, f.X, "b tl")
    if dot:
        g.dot(x, _dot_y(f))


@glyph("j", "ȷ")
def _j(g, f, dot=True):
    w = width(f, "j") * (.72 if f.mono else 1)
    x = w - f.sv / 2
    D, b = f.D, f.D + f.sh / 2
    g.ser(x, f.X, "t", "l")
    if f.mono:
        g.h(f.X - f.sh / 2, x - w * .42, x, "l")
    rad = min(x, -D * .95)
    s = g.p().M(x, f.X - f.e).L(x, b + rad).q(0 + f.e, b, "v")
    if dot:
        g.dot(x, _dot_y(f))
    if f.ball:
        g.items.append(["O", (f.ds * .15, b + f.ds * .3), f.ds])


@glyph("k")
def _k(g, f):
    _K(g, f, f.X, "k", f.A)


@glyph("l")
def _l(g, f):
    if f.mono:
        w = f.mono * .84
        x = w * .5
        g.v(x, 0, f.A)
        g.h(f.A - f.sh / 2, w * .1, x, "l")
        g.h(f.sh / 2, 0, w)
    elif f.l == "tail":
        x = f.sv / 2
        w = f.sv + 95 * f.wl
        rad = 105 * f.wl + f.sh / 2
        g.p().M(x, f.A - f.e).L(x, f.sh / 2 + rad).q(w - f.e, f.sh / 2, "v")
    else:
        g.v(f.sv / 2, 0, f.A, "b tl")


@glyph("o")
def _o(g, f):
    _O(g, f, "o", f.X)


@glyph("p")
def _p(g, f):
    w, l, r, b, t = dims(f, "p", f.X)
    g.v(l, f.D, f.X, "b tl")
    _bowl(g, f, l, r, f.X)


@glyph("q")
def _q(g, f):
    w, l, r, b, t = dims(f, "q", f.X)
    g.v(r, f.D, f.X, "b")
    _bowl(g, f, l, r, f.X)


@glyph("r")
def _r(g, f):
    w, l, r, b, t = dims(f, "r", f.X)
    if f.mono:
        l = w * .24
        w = w * .94
        g.h(f.sh / 2, 0, w * .62) if f.serif is None else None
        g.h(f.X - f.sh / 2, 0, l, "l") if f.serif is None else None
    g.v(l, 0, f.X, "b tl")
    if f.corner == "super":
        g.p().M(l, f.X * .52).q(w - f.e, t + f.O * .6, "v")
    else:
        g.p().M(l, t).L(w - f.e, t)
    if f.ball:
        g.items.append(["O", (w - f.ds * .25, t - f.ds * .25), f.ds])


@glyph("s")
def _s(g, f):
    s = s_curve(g, f, width(f, "s"), f.X)
    _s_serifs(g, f, s, f.X)


@glyph("t")
def _t(g, f):
    w, l, r, b, t = dims(f, "t", f.X)
    xs = max(f.sv / 2 + w * .1, w * .34)
    top = f.X + (f.A - f.X) * getattr(f, "ttop", .62)
    g.h(t, 0, w * .94)
    rad = min(w - xs, f.X * .4)
    if f.t == "cross":
        g.v(xs, 0, top, "b")
    else:
        g.p().M(xs, top - f.e).L(xs, b + rad).q(w - f.e, b - (f.O if f.corner == "super" else 0), "v")


@glyph("u")
def _u(g, f):
    w, l, r, b, t = dims(f, "u", f.X)
    X = f.X
    mid = (l + r) / 2 - (r - l) * .03
    g.v(r, 0, X, "br tl", sl=.9)
    g.ser(l, X, "t", "l", .9)
    if f.corner == "super":
        g.p().M(l, X - f.e).L(l, X * .4).q(mid, b - f.O, "v").q(r, X * .5, "h")
    else:
        g.p().M(l, X - f.e).L(l, X * .5).q(mid, b, "v").L(r, b)


@glyph("v")
def _v(g, f):
    w = width(f, "v")
    vee(g, f, 0, w, 0, f.X, w / 2)


@glyph("w")
def _w(g, f):
    _double_v(g, f, width(f, "w"), f.X, "lr")


@glyph("x")
def _x(g, f):
    _ex(g, f, width(f, "x"), f.X)


@glyph("y")
def _y(g, f):
    w, l, r, b, t = dims(f, "y", f.X)
    X, D = f.X, f.D
    if f.y == "u":
        g.p().M(l, X - f.e).L(l, X * .4).q(w / 2, b - f.O, "v").q(r, X * .5, "h")
        if f.corner == "super":
            y = max(D * .3, D + (r - l) * .42)
            g.p().M(r, X - f.e).L(r, y).q(w / 2, D + b, "v").qend(l, y, "h", min(1, f.ap + .1))
        else:
            g.p().M(r, X - f.e).L(r, D * .5).q(w / 2, D + b, "v").L(l + w * .02 + f.e, D + b)
        g.ser(l, X, "t", "l", .9)
        g.ser(r, X, "t", "l", .9)
        return
    mid = w / 2
    a = g.hx(mid, X, pen="K") / 2
    c = g.hx(mid, X, pen="T") / 2
    x1 = w - c
    xd = mid - (x1 - mid) * (-D) / X
    if f.cap != "butt":
        # one long arm, one short arm meeting it on the center line
        g.p().M(x1, X - f.e).L(xd + (mid - xd) * .15, D + f.e)
        q = .06
        g.p().M(a, X - f.e).L(mid + (x1 - mid) * q, X * q)
    else:
        g.d(x1, X, xd, D, pen="T", ser0="lr", sl=.85)
        g.d(a, X, mid, 0, pen="K", ser0="lr", sl=.85)
    if f.ball:
        g.items.append(["O", (xd - f.ds * .1, D + f.ds * .45), f.ds])


@glyph("z")
def _z(g, f):
    _zed(g, f, width(f, "z"), f.X)


# ================================================================ figures

@glyph("0")
def _0(g, f):
    _O(g, f, "0")
    w = width(f, "0")
    if f.zero == "slash":
        g.p(.75).M(w * .33, f.H * .30).L(w * .67, f.H * .70)
    elif f.zero == "dot":
        g.dot(w / 2, f.H / 2, f.ds * .95)


@glyph("1")
def _1(g, f):
    H = f.H
    w = width(f, "1") * (.62 if not (f.mono or f.serif) else .8)
    base = f.mono or f.serif
    xs = w - f.sv / 2 if not base else w * .54
    g.v(xs, 0, H, "b" if f.serif and not f.mono else "")
    if f.mono:
        g.h(f.sh / 2, 0, w)
    if f.corner == "super":
        g.d(xs, H - f.sh * .62, xs - w * .5, H * .77, pen="T", c0="b", c1="b")
    else:
        g.h(H - f.sh / 2, xs - w * .36, xs, "l")


@glyph("2")
def _2(g, f):
    w, l, r, b, t = dims(f, "2", f.H)
    H = f.H
    if f.corner == "super":
        rr = r - w * .02
        yu = H * .71
        s = g.p().qstart(l + w * .02, yu, w * .5, t + f.O, "v", f.ap).q(rr, yu, "h")
        a = f.sv * .62
        s.C((rr, H * .52), (w * .60, H * .38), (a, b + f.sh * .1))
        g.h(b, 0, w)
        if f.ball:
            x, y = s.begin
            g.items.append(["O", (x + f.ds * .1, y - f.ds * .1), f.ds])
    else:
        m = H * .5
        g.p().M(w * .03 + f.e, t).L(w * .5, t).q(r, (t + m) / 2, "h").q(w * .5, m, "v").q(l, (m + b) / 2, "h").L(l, b).L(w - f.e, b)


@glyph("3")
def _3(g, f):
    w, l, r, b, t = dims(f, "3", f.H)
    H = f.H
    m, mid = H * .525, w * .49
    ru = r - w * .045
    if f.corner == "super":
        yu, yl = (t + m) / 2, (b + m) / 2
        s = g.p().qstart(l + w * .02, yu, mid, t + f.O, "v", f.ap * .85).q(ru, yu, "h").q(mid * .95, m, "v")
        s2 = g.p().M(mid * .95, m).q(r, yl, "h").q(mid, b - f.O, "v").qend(l, yl, "h", f.ap)
        g.h(m, mid * .68, mid, "l")
        if f.ball:
            for q, dy in ((s.begin, -.1), (s2.end, .1)):
                g.items.append(["O", (q[0] + f.ds * .15, q[1] + f.ds * dy), f.ds])
    else:
        g.p().M(w * .03 + f.e, t).L(mid, t).q(r, (t + m) / 2, "h").q(mid, m, "v").L(w * .2 + f.e, m)
        g.p().M(mid, m).q(r, (b + m) / 2, "h").q(mid, b, "v").L(w * .02 + f.e, b)


@glyph("4")
def _4(g, f):
    w, l, r, b, t = dims(f, "4", f.H)
    H = f.H
    yb = H * .235
    xs = w * .74
    g.v(xs, 0, H, "b" if f.serif else "")
    g.h(yb, 0, w)
    if f.cap == "butt" and not f.ang:
        a = g.hx(xs, H - yb, pen="T") / 2
        g.d(a, yb - b, xs + f.sv / 2 - a, H, pen="T")
    else:
        g.p().M(f.sv / 2, yb).L(xs, H - f.e)


@glyph("5")
def _5(g, f):
    w, l, r, b, t = dims(f, "5", f.H)
    H = f.H
    l5 = l + w * .06
    if f.corner == "super":
        g.h(t, l5 - (l if f.cap == "butt" else 0) + 1, w * .92, "r")
        yt = H * .60
        yl = (yt + b) / 2
        mid = w * .47
        x5 = l5 + (f.thin / 2 - l if f.mod else 0)
        g.p(pen="T" if f.mod else None).M(x5, H - f.e).L(x5, H * .455 - (b * .9 if f.cap == "butt" else 0) * (0 if f.mod else 1))
        s = g.p().M(l5, H * .455).C((l5 + w * .1, H * .56), (mid - w * .06, yt), (mid, yt)).q(r, yl, "h").q(mid, b - f.O, "v").qend(l, yl, "h", f.ap)
        if f.ball:
            g.items.append(["O", (s.end[0] + f.ds * .3, s.end[1] + f.ds * .1), f.ds])
    else:
        m = H * .54
        g.p().M(w * .95 - f.e, t).L(l, t).L(l, m).L(w * .5, m).q(r, (m + b) / 2, "h").q(w * .5, b, "v").L(w * .03 + f.e, b)


@glyph("6")
def _6(g, f, ch="6"):
    w, l, r, b, t = dims(f, ch, f.H)
    H = f.H
    mid = w / 2
    yt = H * .605
    yl = (yt + b) / 2
    if f.corner == "super":
        g.p().M(mid, yt).q(l, yl, "h").q(mid, b - f.O, "v").q(r, yl, "h").q(mid, yt, "v").close()
        s = g.p().M(l, yl).C((l, H * .75), (l + w * .16, t + f.O), (mid + w * .06, t + f.O))
        s.qend(r, H * .73, "h", min(.75, f.ap))
        if f.ball:
            g.items.append(["O", (s.end[0] - f.ds * .25, s.end[1] - f.ds * .1), f.ds])
    else:
        yt = H * .56
        g.p().M(w * .94 - f.e, t).L(mid, t).q(l, H * .5, "h").q(mid, b, "v").q(r, (yt + b) / 2, "h").q(mid, yt, "v").L(l, yt)


@glyph("7")
def _7(g, f):
    w, l, r, b, t = dims(f, "7", f.H)
    H = f.H
    g.h(t, 0, w)
    a = g.hx(w * .6, H, pen="K") / 2
    if f.cap == "butt" and not f.ang:
        g.d(w * .30, 0, w - a, H, pen="K")
    else:
        g.p().M(w * .32, f.e).L(w - f.sv / 2, t)
    g.beak(0, t, down=H * .14, side="l")


@glyph("8")
def _8(g, f):
    w, l, r, b, t = dims(f, "8", f.H)
    H = f.H
    m, mid = H * .53, w / 2
    lu, ru = l + w * .045, r - w * .045
    if f.corner != "super":
        lu, ru = l, r
    yu, yl = (t + m) / 2, (b + m) / 2
    O = f.O if f.corner == "super" else 0
    g.p().M(mid, t + O).q(lu, yu, "h").q(mid, m, "v").q(ru, yu, "h").q(mid, t + O, "v").close()
    g.p().M(mid, m).q(l, yl, "h").q(mid, b - O, "v").q(r, yl, "h").q(mid, m, "v").close()


@glyph("9")
def _9(g, f):
    _6(g, f, "9")
    g.rot180(width(f, "9"), f.H)
