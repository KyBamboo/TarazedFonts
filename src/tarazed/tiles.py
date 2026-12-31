"""Letters set into objects: keys, badges, split-flap boards, film, labels, stamps."""
import math

from pathops import Path

from .engine import both, circle, minus, polygon, transform, union
from .walk import bounds, clean, grow, join, rect, rim, rng, round_rect


def seat(p, cx, cy, w, h, scale=None, mid=350):
    """Scale a letter (cap height 700) into a w x h window centerd on (cx, cy)."""
    x0, y0, x1, y1 = bounds(p)
    s = scale or 1.0
    s = min(s, w / max(1, x1 - x0))
    top, bot = (y1 - mid) * s, (y0 - mid) * s
    if top - bot > h:
        s *= h / (top - bot)
    dy = 0
    if (y1 - mid) * s > h / 2:
        dy = h / 2 - (y1 - mid) * s
    if (y0 - mid) * s + dy < -h / 2:
        dy = -h / 2 - (y0 - mid) * s
    return transform(p, s, 0, 0, s, cx - (x0 + x1) / 2 * s, cy - mid * s + dy)


def keycap(p, ch):
    """Computer key: rounded cap, sloping sides, letter in the upper left."""
    out = round_rect(0, -170, 860, 760, 120)
    top = round_rect(92, -40, 768, 722, 95)
    k = [rim(out, 24), rim(top, 16)]
    if p is not None:
        k.append(seat(p, 430, 345, 520, 600, .74))
    return union(k), 900


def badge(p, ch):
    """White letter on a solid disc."""
    disc = circle(430, 330, 430)
    if p is None:
        return disc, 900
    return minus(disc, seat(p, 430, 330, 520, 560, .80)), 900


def flap(p, ch):
    """Split-flap departure board."""
    w = 640
    body = round_rect(0, -130, w, 830, 46)
    if p is not None:
        body = minus(body, seat(p, w / 2, 350, w - 130, 800, .96))
    gap = rect(-10, 341, w + 10, 359)
    pins = [rect(-10, 300, 22, 400), rect(w - 22, 300, w + 10, 400)]
    return minus(body, union([gap] + pins)), w + 40


def film(p, ch):
    """Strip of film: frames run on from letter to letter."""
    w = 720
    strip = rect(-4, -230, w + 4, 930)
    holes = [round_rect(x - 38, y - 32, x + 38, y + 32, 14) for y in (-164, 864) for x in (90, 270, 450, 630)]
    frame = round_rect(34, -84, w - 34, 784, 34)
    body = minus(strip, join(holes + [frame]))
    if p is not None:
        body = union([body, seat(p, w / 2, 350, w - 150, 760, .90)])
    return body, w


def label(p, ch):
    """Embossed tape: one continuous strip with raised white letters."""
    if p is None:
        return rect(-4, -170, 334, 870), 330
    x0, y0, x1, y1 = bounds(p)
    w = max(300, (x1 - x0) * .92 + 120)
    q = seat(p, w / 2, 350, w - 100, 940, .92)
    return minus(rect(-4, -170, w + 4, 870), q), w


def stamp(p, ch):
    """Postage stamp with perforated edges."""
    w, y0, y1 = 760, -210, 910
    r, n, m = 27, 8, 12
    body = rect(0, y0, w, y1)
    bites = []
    for i in range(n + 1):
        bites += [circle(i * w / n, y0, r), circle(i * w / n, y1, r)]
    for i in range(1, m):
        bites += [circle(0, y0 + (y1 - y0) * i / m, r), circle(w, y0 + (y1 - y0) * i / m, r)]
    paper = minus(body, join(bites))
    inner = rect(82, y0 + 82, w - 82, y1 - 82)
    parts = [rim(paper, 13), inner if p is None else minus(inner, seat(p, w / 2, 350, w - 280, 800, .92))]
    return union(parts), w + 34


def ransom(p, ch):
    """Cut from a magazine: every letter on its own scrap, some reversed."""
    r = rng("ransom", ch)
    if p is None:
        return None, 260
    x0, y0, x1, y1 = bounds(p)
    a = math.radians(r.uniform(-7, 7))
    pad = 74
    w, h = x1 - x0 + 2 * pad, max(620, y1 - y0 + 2 * pad)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 if y1 - y0 > 480 else 330
    j = lambda: r.uniform(-34, 26)
    k = [(-w / 2 + j(), -h / 2 + j()), (w / 2 - j(), -h / 2 + j())]
    if r.random() < .5:
        k.append((w / 2 + r.uniform(0, 26), r.uniform(-90, 90)))
    k += [(w / 2 - j(), h / 2 - j()), (-w / 2 + j(), h / 2 - j())]
    c, s = math.cos(a), math.sin(a)
    scrap = polygon([(cx + x * c - y * s, cy + x * s + y * c) for x, y in k])
    b = a * .55 + math.radians(r.uniform(-3, 3))
    c, s = math.cos(b), math.sin(b)
    q = transform(p, c, s, -s, c, cx - cx * c + cy * s, cy - cx * s - cy * c)
    out = minus(scrap, both(q, scrap)) if r.random() < .52 else union([rim(scrap, 15), q])
    x0, y0, x1, y1 = bounds(out)
    dy = r.uniform(-24, 24)
    return transform(out, 1, 0, 0, 1, 12 - x0, dy), x1 - x0 + 24


def build(letters, fn):
    """letters {ch: outline or None} -> {ch: (outline, advance)}"""
    return {ch: fn(p, ch) for ch, p in letters.items()}
