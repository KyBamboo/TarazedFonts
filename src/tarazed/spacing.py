"""Optical side bearings and kerning, measured from the finished outlines."""
import numpy as np

from .engine import flatten

STEP = 10


def profile(path, lo, hi):
    """Left and right edge of the ink at each sampled height."""
    ys = np.arange(lo + STEP / 2, hi, STEP)
    L = np.full(len(ys), np.inf)
    R = np.full(len(ys), -np.inf)
    for c in flatten(path, 6):
        a = np.array(c, float)
        b = np.roll(a, -1, axis=0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 == y1:
                continue
            m = (ys >= min(y0, y1)) & (ys <= max(y0, y1))
            if m.any():
                x = x0 + (ys[m] - y0) * (x1 - x0) / (y1 - y0)
                L[m] = np.minimum(L[m], x)
                R[m] = np.maximum(R[m], x)
    return ys, L, R


def bearings(prof, zone, target, clamp, alpha=.78, floor=8):
    ys, L, R = prof
    m = (ys > zone[0]) & (ys < zone[1])
    if not np.isfinite(L[m]).any():
        m = np.isfinite(L)
    xmin, xmax = L[np.isfinite(L)].min(), R[np.isfinite(R)].max()
    dl = np.minimum(np.where(np.isfinite(L[m]), L[m] - xmin, clamp), clamp).mean()
    dr = np.minimum(np.where(np.isfinite(R[m]), xmax - R[m], clamp), clamp).mean()
    return max(floor, target - alpha * dl), max(floor, target - alpha * dr), xmin, xmax


def kern_table(glyphs, target, clamp, zone, strength=.8, min_gap=None, limit=140, floor=10):
    """glyphs: {name: (ys, L, R, advance)} with outlines already placed."""
    names = list(glyphs)
    ys = glyphs[names[0]][0]
    m = (ys > zone[0]) & (ys < zone[1])
    Rr = np.array([np.where(np.isfinite(g[2]), g[3] - g[2], 9999) for g in glyphs.values()])
    Ll = np.array([np.where(np.isfinite(g[1]), g[1], 9999) for g in glyphs.values()])
    out = {}
    for i, a in enumerate(names):
        gap = Rr[i][None, :] + Ll
        both = np.minimum(gap[:, m], clamp)
        area = both.mean(axis=1)
        near = gap.min(axis=1)
        k = -(area - target) * strength
        if min_gap is not None:
            k = np.maximum(k, min_gap - near)
        k = np.clip(k, -limit, limit * .4)
        for j, b in enumerate(names):
            v = int(round(k[j]))
            if abs(v) >= floor:
                out[a, b] = v
    return out
