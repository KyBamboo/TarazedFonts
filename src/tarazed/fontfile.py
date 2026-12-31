"""Turn finished outlines into TTF and WOFF2 files."""
import unicodedata

from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable

VERSION = "1.100"
UPM = 1000


def glyph_name(ch):
    u = ord(ch)
    fixed = {0xA0: "uni00A0", 0xAD: "uni00AD", 0x2126: "uni2126", 0x2206: "uni2206", 0x2211: "summation", 0x3BC: "uni03BC", 0xB5: "mu",
             0x3A9: "uni03A9", 0x394: "uni0394", 0x2219: "uni2219", 0x2C9: "uni02C9"}
    return fixed.get(u) or UV2AGL.get(u) or "uni%04X" % u


def tt_glyph(path):
    pen = TTGlyphPen(None)
    if path is not None:
        path.draw(Cu2QuPen(RoundingPen(pen), 0.6))
    return pen.glyph(dropImpliedOnCurves=True)


def build(out, family, meta, glyphs, extra=None, features="", kern=None, metrics=None, mono=False, weight=400, italic=0.0):
    """glyphs: {char: (path, advance)}; extra: {name: (path, advance)}; metrics: dict H X A D asc desc."""
    m = metrics
    names = {ch: glyph_name(ch) for ch in glyphs}
    order = [".notdef"] + [names[c] for c in glyphs] + list(extra or {})
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({ord(c): names[c] for c in glyphs})
    nd = TTGlyphPen(None)
    w = 500 if not mono else int(next(iter(glyphs.values()))[1])
    for x0, y0, x1, y1, cw in ((50, 0, w - 50, m["H"], 1), (100, 50, w - 100, m["H"] - 50, 0)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if not cw:
            pts.reverse()
        nd.moveTo(pts[0])
        for q in pts[1:]:
            nd.lineTo(q)
        nd.closePath()
    tt, adv = {".notdef": nd.glyph()}, {".notdef": w}
    for key, (path, a) in list(glyphs.items()) + list((extra or {}).items()):
        n = names.get(key, key)
        tt[n], adv[n] = tt_glyph(path), int(round(a))
    fb.setupGlyf(tt)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (adv[n], getattr(glyf[n], "xMin", 0) if glyf[n].numberOfContours else 0) for n in order})
    fb.setupHorizontalHeader(ascent=m["asc"], descent=m["desc"], lineGap=0)
    ps = family.replace(" ", "")
    fb.setupNameTable({
        "copyright": meta["copyright"],
        "familyName": family,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};{meta['vendor']};{ps}-Regular",
        "fullName": f"{family} Regular",
        "version": f"Version {VERSION}",
        "psName": f"{ps}-Regular",
        "designer": meta["designer"],
        "description": meta["description"],
        "vendorURL": meta["url"],
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        "licenseInfoURL": "https://openfontlicense.org",
    }, mac=False)
    ymax = max([getattr(glyf[n], "yMax", 0) or 0 for n in order if glyf[n].numberOfContours])
    ymin = min([getattr(glyf[n], "yMin", 0) or 0 for n in order if glyf[n].numberOfContours])
    fb.setupOS2(version=4, usWeightClass=weight, usWidthClass=5, fsType=0, fsSelection=0x40 | 0x80 | 0x100, achVendID=meta["vendor"],
                sTypoAscender=m["asc"], sTypoDescender=m["desc"], sTypoLineGap=0, usWinAscent=max(m["asc"], ymax), usWinDescent=max(-m["desc"], -ymin),
                sxHeight=int(m["X"]), sCapHeight=int(m["H"]), xAvgCharWidth=int(sum(adv.values()) / len(adv)),
                yStrikeoutPosition=int(m["X"] * .55), yStrikeoutSize=60, ySubscriptXSize=600, ySubscriptYSize=600, ySubscriptYOffset=100,
                ySuperscriptXSize=600, ySuperscriptYSize=600, ySuperscriptYOffset=350, ySubscriptXOffset=0, ySuperscriptXOffset=0,
                ulCodePageRange1=0x00000001, ulCodePageRange2=0)
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    if mono:
        fb.font["OS/2"].panose.bFamilyType = 2
        fb.font["OS/2"].panose.bProportion = 9
    fb.setupPost(isFixedPitch=1 if mono else 0, underlinePosition=-110, underlineThickness=55, italicAngle=-italic)
    fb.font["hhea"].caretSlopeRise = 1
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 15}
    fb.font["gasp"] = gasp
    prep = newTable("prep")
    from fontTools.ttLib.tables.ttProgram import Program
    prep.program = Program()
    prep.program.fromBytecode(b"\xb8\x01\xff\x85\xb0\x04\x8d")
    fb.font["prep"] = prep
    fb.font["head"].flags |= 1 << 3
    fea = features
    if kern:
        fea += kern_fea(kern, names, glyphs, extra or {})
    if fea:
        addOpenTypeFeaturesFromString(fb.font, "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n" + fea)
    fb.save(out)
    return fb.font


def base_of(ch):
    d = unicodedata.normalize("NFD", ch)
    if len(d) > 1:
        return d[0]
    return {"ı": "i", "Ø": "O", "ø": "o"}.get(ch, ch)


def kern_fea(kern, names, glyphs, extra=()):
    """Class kerning: accented letters and alternates follow their base letter."""
    fam = {}
    for ch in glyphs:
        fam.setdefault(base_of(ch), []).extend([names[ch]] + [x for x in extra if x.split(".")[0] == names[ch]])
    used = sorted({c for p in kern for c in p})
    s = []
    for c in used:
        s.append("@L_%04X = [%s];" % (ord(c), " ".join(fam.get(c, [names[c]]))))
        s.append("@R_%04X = [%s];" % (ord(c), " ".join(fam.get(c, [names[c]]))))
    s.append("feature kern {")
    for (a, b), v in sorted(kern.items()):
        s.append("  pos @L_%04X @R_%04X %d;" % (ord(a), ord(b), v))
    s.append("} kern;")
    return "\n".join(s) + "\n"


def to_woff2(ttf, out):
    from fontTools.ttLib import TTFont
    f = TTFont(ttf)
    f.flavor = "woff2"
    f.save(out)
