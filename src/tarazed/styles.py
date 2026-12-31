"""Fonts made from numbers. Change one, run build.py, get a new font."""
from . import effects, lines, textures
from .engine import Params

P = Params
STYLES = {}


def font(name, params, render=None):
    STYLES[name] = dict(params=params, render=render)


font("Sans",
     P(sv=88, sh=76, k=.585, l="tail"))

font("Round",
     P(sv=138, sh=128, k=.5523, cap="round", join="round", dot="round", ds=150, a="single", X=520, wf=1.0, wl=1.06, ap=.55, heavy=.92, M="mid", D=-215, waistA=.3))

font("Deco",
     P(sv=30, sh=30, k=.5523, X=400, A=760, D=-250, waist=.33, waistA=.17, a="single", dot="round", ds=52, wf=1, wl=1.02, ap=.7, O=6,
       widths=dict(O=770, C=730, G=770, Q=770, D=690, E=360, F=345, L=350, B=430, P=420, R=440, S=390, T=430, H=560, N=620, M=800, U=560, J=300, K=500, A=640, V=640, W=980, X=560, Y=540, Z=520)))

font("Mono",
     P(sv=80, sh=72, k=.62, mono=490, monoadv=600, zero="slash", heavy=.74, G="spur", M="high", X=520, A=740, D=-200, wmid=.72))

font("Slab",
     P(sv=94, sh=72, k=.60, serif="slab", sl=54, st=68, X=500, dot="round", heavy=.92, wf=1.02))

font("Didone",
     P(sv=122, sh=21, thin=24, k=.56, serif="hair", sl=58, st=21, mod=True, ball=True, dot="round", ds=122, g="binoc", a="double", X=470, A=740, D=-220,
       ap=.5, heavy=.92, wf=1.02, wl=1.04))

font("Poster",
     P(sv=148, sh=112, k=.80, wf=.60, wl=.68, X=560, A=760, D=-170, ap=.72, heavy=.9, M="high", H=740, O=8, drop=40, digitw=390,
       widths=dict(M=600, W=640, m=610, w=580)))

font("Wide",
     P(sv=98, sh=82, corner="rr", r=165, wf=1.18, wl=1.2, G="spur", l="tail", drop=20, X=510, O=0, heavy=.95, digitw=640, M="mid"))

font("Stencil",
     P(sv=140, sh=112, k=.62, wf=.94, wl=.98, X=520, ap=.5, heavy=.84, G="spur", M="mid"), effects.stencil)

font("Inline",
     P(sv=172, sh=158, k=.62, wf=1.0, wl=1.1, X=540, A=760, ap=.52, heavy=.86, M="mid", a="single", dot="round", ds=180), effects.inline)

font("Shadow",
     P(sv=128, sh=112, k=.62, wf=.92, wl=.98, X=520, ap=.5, heavy=.84, M="mid", a="single"), effects.shadow)

font("Western",
     P(sv=66, sh=150, thin=60, k=.62, serif="slab", sl=44, st=150, wf=.74, wl=.84, X=520, A=740, D=-200, ap=.45, bracket=0, beakw=62, dot="round", ds=130, M="mid", waist=.5, a="double", heavy=.9))

font("Varsity",
     P(sv=128, sh=118, corner="chamfer", r=105, serif="slab", sl=36, st=78, wf=.88, wl=.98, X=530, A=740, D=-190, O=0, beakw=62, dot="oct", ds=140, heavy=.92, M="mid", drop=46, a="double"))

font("Draft",
     P(sv=50, sh=50, k=.62, cap="round", join="round", dot="round", ds=66, wf=.80, wl=.86, X=470, A=720, D=-200, slant=13, a="single", M="mid", ap=.6, y="straight"))

font("Trace",
     P(sv=54, sh=54, corner="chamfer", r=135, cap="round", join="round", dot="round", ds=150, wf=1.0, wl=1.04, X=520, A=760, D=-220, O=0, drop=0, a="single", y="u", M="mid", G="bar", ttop=1.0), effects.trace)


# ---------------------------------------------------------------- more text faces

font("Grotesk",
     P(sv=116, sh=96, k=.66, X=545, A=745, D=-190, wf=.93, wl=.95, ap=.82, G="spur", heavy=.9, M="deep", l="plain"))

font("Alley",
     P(sv=78, sh=68, k=.74, X=540, A=760, D=-190, wf=.60, wl=.66, ap=.78, M="mid", heavy=.95, digitw=330))

font("Panel",
     P(sv=86, sh=80, corner="rr", r=95, X=520, O=0, wf=.84, wl=.88, G="spur", drop=60, M="mid", heavy=.95, l="tail", zero="dot"))

font("Boxcar",
     P(sv=212, sh=158, corner="rr", r=190, X=570, A=745, D=-180, O=0, wf=1.12, wl=1.18, drop=20, M="mid", heavy=.86, G="spur", digitw=700,
       widths=dict(M=1150, W=1250, m=1080, w=1000)))

font("Orbit",
     P(sv=36, sh=36, corner="rr", r=300, X=480, A=700, D=-200, O=0, wf=1.55, wl=1.65, drop=40, M="mid", a="single", dot="round", ds=52,
       digitw=820, cap="round", join="round"))

font("Skyline",
     P(sv=42, sh=42, k=.92, H=760, X=600, A=800, D=-170, wf=.42, wl=.46, ap=.8, M="mid", O=6, a="single", dot="square", ds=52, digitw=230,
       widths=dict(M=430, W=480, m=400, w=380)))

font("Kite",
     P(sv=80, sh=74, k=.02, X=510, A=750, D=-220, wf=.92, wl=1.0, ap=.66, M="mid", a="single", dot="diamond", ds=104, O=26))

font("Novel",
     P(sv=84, sh=34, thin=38, k=.565, serif="slab", sl=56, st=26, bracket=58, mod=True, ball=True, dot="round", ds=100, g="binoc", X=455, A=740,
       D=-225, ap=.52, heavy=.95))

font("Wedge",
     P(sv=104, sh=42, thin=46, k=.57, serif="wedge", sl=62, st=48, mod=True, dot="round", ds=112, X=480, A=740, D=-210, ap=.5, heavy=.94, wf=.96))

font("Ledger",
     P(sv=136, sh=66, thin=72, k=.60, serif="slab", sl=50, st=54, bracket=54, mod=True, ball=True, dot="round", ds=138, X=500, A=740, D=-210,
       ap=.5, heavy=.92, wf=1.04, wl=1.08))

font("FatFace",
     P(sv=232, sh=20, thin=24, k=.56, serif="hair", sl=52, st=20, mod=True, ball=True, dot="round", ds=186, X=500, A=745, D=-220, ap=.5,
       heavy=.86, wf=1.16, wl=1.24, M="mid", digitw=700))

font("Saloon",
     P(sv=104, sh=92, k=.60, serif="slab", sl=54, st=74, bracket=26, X=520, A=745, D=-200, ap=.48, heavy=.9, wf=.80, wl=.92, beakw=60,
       dot="diamond", ds=122), textures.spurs)

font("Speakeasy",
     P(whole=True, sv=212, sh=24, thin=24, k=.5523, mod=True, X=490, A=745, D=-210, wf=1.0, wl=1.12, ap=.6, a="single", dot="round", ds=150,
       heavy=1, M="deep", y="straight", O=6), textures.lopsided)

font("Terminal",
     P(sv=74, sh=70, corner="rr", r=120, mono=470, monoadv=600, zero="dot", heavy=.88, G="spur", M="high", X=520, A=730, D=-190, O=0, wmid=.7,
       drop=40, cap="round", join="round", dot="round", ds=100))

font("Nib",
     P(sv=106, sh=30, ang=30, k=.555, X=460, A=740, D=-240, a="single", dot="diamond", ds=112, ap=.66, wf=.94, wl=1.02, M="deep", even=66))

font("Chancery",
     P(sv=92, sh=16, ang=42, k=.62, X=430, A=760, D=-280, a="single", dot="diamond", ds=98, ap=.7, wf=.76, wl=.80, M="deep", slant=9, even=54))

font("Toon",
     P(sv=182, sh=160, k=.62, X=560, A=750, D=-180, wf=.92, wl=1.0, ap=.55, heavy=.86, M="mid", a="single", dot="round", ds=190), textures.toon)


# ---------------------------------------------------------------- built along the center line

LINE = dict(cap="round", join="round", dot="round", a="single", M="mid", X=520, A=760, D=-220)

font("Tube",
     P(sv=124, sh=124, ds=140, k=.56, wl=1.05, ap=.6, **LINE), lines.tube)

font("Neon",
     P(sv=118, sh=118, ds=130, k=.62, wf=.9, wl=.98, ap=.6, **LINE), lines.neon)

font("Prism",
     P(sv=150, sh=150, ds=160, k=.5523, wf=1.02, wl=1.15, ap=.6, **LINE), lines.prism)

font("Track",
     P(sv=132, sh=132, ds=130, k=.5523, wf=1.05, wl=1.15, ap=.6, **LINE), lines.rails)

font("Rope",
     P(sv=112, sh=112, ds=130, k=.5523, wf=1.0, wl=1.1, ap=.62, **LINE), lines.rope)

font("Chain",
     P(sv=100, sh=100, ds=120, k=.5523, wf=1.0, wl=1.1, ap=.62, **LINE), lines.chain)

font("Stitch",
     P(sv=74, sh=74, ds=90, k=.5523, wf=.95, wl=1.05, ap=.62, **LINE), lines.stitch)

font("Bulb",
     P(sv=178, sh=168, ds=190, k=.62, wf=1.05, wl=1.15, ap=.55, heavy=.86, **{**LINE, "X": 550}), lines.bulbs)

font("BarbedWire",
     P(sv=60, sh=60, ds=80, k=.5523, wf=.95, wl=1.05, ap=.62, **LINE), lines.barbs)

font("Bone",
     P(sv=100, sh=100, ds=130, k=.5523, wf=1.0, wl=1.05, ap=.62, **LINE), lines.bone)

font("Signpost",
     P(sv=70, sh=70, ds=100, k=.6, wf=1.0, wl=1.1, ap=.6, **{**LINE, "join": "miter"}), lines.arrows)

font("Bamboo",
     P(sv=92, sh=92, ds=120, k=.5523, wf=.98, wl=1.08, ap=.62, **LINE), lines.bamboo)

font("Constellation",
     P(sv=64, sh=64, ds=80, k=.5523, wf=1.1, wl=1.2, ap=.62, **LINE), lines.constellation)

font("Sketch",
     P(sv=80, sh=80, ds=90, k=.5523, wf=.95, wl=1.02, ap=.62, **LINE), lines.sketch)

font("Groovy",
     P(sv=132, sh=118, ds=150, k=.5523, wf=1.0, wl=1.12, ap=.6, **{**LINE, "X": 540}), lines.groovy)

font("Flare",
     P(sv=84, sh=76, ds=104, k=.56, wf=1.0, wl=1.08, ap=.55, **LINE), lines.flare)

font("Fang",
     P(sv=112, sh=104, ds=130, k=.5, wf=.86, wl=.95, ap=.62, **LINE), lines.fang)


# ---------------------------------------------------------------- cut, worn and grown over

font("Scanline",
     P(sv=150, sh=132, k=.66, wf=.95, wl=1.0, X=530, ap=.55, heavy=.88, M="mid", G="spur"), textures.scanlines)

font("Sunset",
     P(sv=168, sh=140, k=.70, wf=1.02, wl=1.08, X=540, ap=.6, heavy=.86, M="mid", slant=10, a="single"), textures.sunset)

font("Halftone",
     P(sv=172, sh=150, k=.60, wf=1.0, wl=1.06, X=540, ap=.5, heavy=.88, M="mid"), textures.halftone)

font("Brick",
     P(sv=184, sh=162, k=.80, wf=.95, wl=1.02, X=560, ap=.72, heavy=.88, M="mid"), textures.bricks)

font("Hazard",
     P(sv=160, sh=140, corner="chamfer", r=120, wf=.98, wl=1.04, X=540, O=0, heavy=.9, M="mid", drop=50), textures.hazard)

font("Waterline",
     P(sv=140, sh=124, k=.60, wf=.96, wl=1.02, X=520, ap=.52, heavy=.9, M="mid", a="single"), textures.waterline)

font("Glitch",
     P(sv=124, sh=104, k=.70, wf=.88, wl=.94, X=530, ap=.6, heavy=.9, M="mid", G="spur"), textures.glitch)

font("Shatter",
     P(sv=170, sh=146, k=.74, wf=.86, wl=.94, X=550, ap=.65, heavy=.9, M="mid"), textures.shatter)

font("Grunge",
     P(sv=140, sh=118, k=.72, wf=.74, wl=.82, X=550, ap=.68, heavy=.9, M="mid"), textures.grunge)

font("Typewriter",
     P(sv=62, sh=56, k=.58, mono=430, monoadv=600, serif="slab", sl=44, st=52, X=470, A=700, D=-190, dot="round", ds=88, heavy=.86, M="high",
       wmid=.7, O=8), textures.typed)

font("Snowcap",
     P(sv=150, sh=134, k=.60, cap="round", join="round", dot="round", ds=160, wf=.96, wl=1.04, X=530, ap=.5, heavy=.9, M="mid", a="single"), textures.snowcap)

font("Drip",
     P(sv=144, sh=122, k=.62, wf=.88, wl=.95, X=530, ap=.52, heavy=.9, M="mid", a="single"), textures.drip)

font("Chisel",
     P(sv=150, sh=120, k=.60, wf=.96, wl=1.02, X=520, ap=.52, heavy=.9, M="mid"), textures.chisel)

font("Blot",
     P(sv=100, sh=88, k=.5523, wf=.9, wl=.96, X=500, ap=.62, M="deep", a="single"), textures.blot)

font("Balloon",
     P(sv=176, sh=166, k=.5523, cap="round", join="round", dot="round", ds=182, wf=1.06, wl=1.22, X=560, A=770, D=-230, ap=.4, heavy=.84, M="mid",
       a="single"), textures.balloon)

font("Patch",
     P(sv=186, sh=170, k=.68, wf=1.0, wl=1.08, X=560, ap=.55, heavy=.9, M="mid", a="single"), textures.patch)

font("Ripple",
     P(sv=110, sh=92, k=.60, wf=.92, wl=1.0, X=520, ap=.58, heavy=.92, M="mid"), textures.ripple)


# ---------------------------------------------------------------- letters that sit on tiles

TILE_TEXT = {
    "plain": P(sv=112, sh=96, k=.62, wf=.95, wl=1.0, X=520, ap=.58, heavy=.92, M="mid"),
    "narrow": P(sv=120, sh=96, k=.80, wf=.66, wl=.74, X=550, A=740, D=-150, ap=.72, heavy=.88, M="mid"),
    "bold": P(sv=128, sh=104, k=.66, wf=.84, wl=.92, X=530, ap=.6, heavy=.9, M="mid"),
}
