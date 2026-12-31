"""Skeletons -> outlines -> spacing -> kerning, for the parametric fonts."""
import numpy as np

from . import spacing
from .engine import outline, slant, transform
from .symbols import CHARS, skeleton

KERN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,-:;'\"’”‘“/?!()"


def place(paths, f):
    """paths {ch: Path} -> {ch: (Path, advance)} with side bearings applied."""
    X, H, D = f.X, f.H, f.D
    sp = f.space if f.space is not None else None
    out, prof = {}, {}
    base = .155 * X * f.wl + (90 - f.sv) * .12
    lo, hi = -330, 1130
    for ch, p in paths.items():
        if p is None or not list(p.segments):
            out[ch] = (None, sp or 250 * f.wf + (0 if f.sv < 140 else 10))
            continue
        pr = spacing.profile(p, lo, hi)
        ys, L, R = pr
        up = ch.isupper() or ch.isdigit() or ch in "&%$#@£€¥§?!Ω∑ΣΔ∆√()[]{}/\\"
        zone = (0, H) if up else (0, X)
        if ch in "\"'‘’“”*°^¹²³ªº™`´¨ˆ˜˚ˇ¯":
            zone = (X, f.A)
        tgt = base * (1.16 if up else 1.0)
        l, r, x0, x1 = spacing.bearings(pr, zone, tgt, clamp=.18 * H)
        if ch in ".,:;…‚„":
            l = r = base * .62
        if ch in "-–—_\u00ad":
            l = r = base * (.62 if ch not in "—_" else .3)
        if ch in "!?":
            l, r = max(l, base * .6), max(r, base * .6)
        if ch.isdigit() or ch in "+−=<>±×÷≈≠≤≥~¬":
            l = r = (l + r) / 2
        if f.mono:
            adv = f.monoadv
            dx = (adv - (x1 - x0)) / 2 - x0
            if x1 - x0 > adv - 10 and ch not in "—":
                s = (adv - 14) / (x1 - x0)
                p = transform(p, s, 0, 0, 1)
                dx = 7 - x0 * s
        else:
            dx = l - x0
            adv = x1 - x0 + l + r + f.track
        q = transform(p, 1, 0, 0, 1, dx, 0)
        out[ch] = (q, round(adv))
        prof[ch] = (ys, L + dx, R + dx, round(adv))
    # figures share one width
    if not f.mono:
        digs = [c for c in "0123456789" if c in out]
        if digs and getattr(f, "tabular", True):
            wmax = max(out[c][1] for c in digs if c != "1")
            for c in digs:
                q, a = out[c]
                d = (wmax - a) / 2
                out[c] = (transform(q, 1, 0, 0, 1, d, 0), wmax)
    if f.mono:
        out = {c: (p, f.monoadv) for c, (p, a) in out.items()}
    return out, prof, base


def kerning(prof, f, base):
    """Even out the white between letter pairs."""
    if f.mono:
        return {}
    keep = {c: prof[c] for c in KERN if c in prof}
    X, H = f.X, f.H
    clamp = 2 * base + .20 * H
    table = {}
    low = [c for c in keep if c.islower()]
    cap = [c for c in keep if c.isupper()]

    def run(A, B, zone, ra, rb, close=.62):
        both = {c: keep[c] for c in dict.fromkeys(A + B + [ra, rb])}
        k = spacing.kern_table(both, 0, clamp, zone, strength=1.0, limit=10 ** 6, floor=0)
        ref = k[ra, rb]
        ys = keep[ra][0]
        for a in A:
            for b in B:
                v = (k[a, b] - ref) * .72
                near = np.min(np.where(np.isfinite(keep[a][2]) & np.isfinite(keep[b][1]), keep[a][3] - keep[a][2] + keep[b][1], 9999))
                v = min(0, max(v, base * close - near)) if v < 0 else min(v, 30)
                v = int(round(max(-.17 * H, v)))
                if abs(v) >= 9:
                    table[a, b] = v
    run(low, low, (0, X), "n", "n", 1.0)
    run(cap, cap, (0, H), "H", "H")
    run(cap, low, (0, X), "H", "n")
    dots = [c for c in ".," if c in keep]
    quotes = [c for c in "’”'\"" if c in keep]
    run([c for c in "FPTVWYrvwyfkx" if c in keep], dots, (0, X * .5), "H", ".")
    run([c for c in "LAR" if c in keep], quotes, (X, f.A), "H", "’")
    run([c for c in "“‘" if c in keep], [c for c in "AJ" if c in keep], (X * .8, f.A), "“", "H")
    run([c for c in "TVYLK" if c in keep], ["-"], (0, X), "H", "-")
    run(["-"], [c for c in "TVYXA" if c in keep], (0, X), "-", "H")
    # digits and l/i stacks never tighten
    return {p: v for p, v in table.items() if not (p[0] in "HIMNil" and p[1] in "HIMNil")}


def paths_for(f, chars=CHARS, render=None):
    out = {}
    for ch in chars:
        g = skeleton(f, ch)
        if not g.items:
            out[ch] = None
            continue
        out[ch] = render(g, f, ch) if render else outline(g)
    return out


def finish(f, paths, post=None):
    """Space, kern, slant."""
    placed, prof, base = place(paths, f)
    kern = kerning(prof, f, base)
    if f.slant:
        placed = {c: (slant(p, f.slant) if p is not None else None, a) for c, (p, a) in placed.items()}
    if post:
        placed = {c: (post(p, c) if p is not None else None, a) for c, (p, a) in placed.items()}
    return placed, kern
