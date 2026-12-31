"""The fifteen parametric fonts. Change a number, run build.py, get a new font."""
from . import effects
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
