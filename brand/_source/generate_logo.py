"""Algorithmo logo v3: modern bold font (real weight, no synthetic bolding) + approved owl as the first "o".

usage: gen3.py FONT.ttf OUTDIR [sheet-name]
"""
import sys, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import resvg_py

FONT, OUT = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)

INK = "#1E1B4B"
BODY = "#5B5BF0"
ACC = "#FF6A2B"
WHITE = "#FFFFFF"
OWL_INDEX = 3      # a l g [o] r i t h m o
OWL_WX = 1.27      # approved owl proportions (body 1.27 x wider than the base drawing)
OWL_SCALE = 1.0    # owl body height relative to the font's "o"
PAD = 60

f = TTFont(FONT)
gs = f.getGlyphSet()
upm = f["head"].unitsPerEm
S = 1000 / upm     # normalise everything to 1000 units/em
hbfont = hb.Font(hb.Face(hb.Blob.from_file_path(FONT)))


def ntos(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def contours(name):
    r = DecomposingRecordingPen(gs); gs[name].draw(r)
    out, cur = [], []
    for op, args in r.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            out.append(cur); cur = []
    return out


def cbounds(c):
    bp = BoundsPen(None)
    for op, a in c:
        getattr(bp, op)(*a)
    return bp.bounds


def gbounds(name):
    bp = BoundsPen(gs); gs[name].draw(bp)
    return bp.bounds


# ---- shaping
buf = hb.Buffer(); buf.add_str("algorithmo"); buf.guess_segment_properties()
hb.shape(hbfont, buf, {"kern": True})
names = [f.getGlyphName(i.codepoint) for i in buf.glyph_infos]
advs = [p.x_advance for p in buf.glyph_positions]

ob = gbounds(names[OWL_INDEX])              # font "o" bounds
o_h = (ob[3] - ob[1]) * S
o_cy = (ob[3] + ob[1]) / 2 * S
K = (o_h / 2 * OWL_SCALE) / 280
RX = 264 * OWL_WX * K
lsb, rsb = ob[0] * S, (advs[OWL_INDEX] - ob[2]) * S
owl_adv = lsb + 2 * RX + rsb

xs, x = [], 0.0
for i, n in enumerate(names):
    xs.append(x)
    x += owl_adv if i == OWL_INDEX else advs[i] * S
total = x

# ---- vertical extents
tops, bots = [], []
for n in names:
    b = gbounds(n); tops.append(b[3] * S); bots.append(b[1] * S)
tops.append(o_cy + (372 + 22) * K); bots.append(o_cy - (286) * K)
TOP, BOT = max(tops), min(bots)
BASE = PAD + TOP
W = total + 2 * PAD
H = TOP - BOT + 2 * PAD
CX = PAD + xs[OWL_INDEX] + lsb + RX
CY = BASE - o_cy

xh = gbounds(names[names.index("i")])  # noqa: just to make sure glyph exists


def path_d(cs, tx):
    pen = SVGPathPen(None, ntos=ntos)
    tp = TransformPen(pen, (S, 0, 0, -S, tx + PAD, BASE))
    for c in cs:
        for op, a in c:
            getattr(tp, op)(*a)
    return pen.getCommands()


ink_d, dot_d = [], []
for i, n in enumerate(names):
    if i == OWL_INDEX:
        continue
    cs = contours(n)
    if n.startswith("i"):
        xheight = ob[3]
        dot = [c for c in cs if cbounds(c)[1] > xheight * 0.95]
        stem = [c for c in cs if c not in dot]
        ink_d.append(path_d(stem, xs[i])); dot_d.append(path_d(dot, xs[i]))
    else:
        ink_d.append(path_d(cs, xs[i]))
INK_D, DOT_D = "".join(ink_d), "".join(dot_d)


def tri(pts, fill, r):
    d = "M" + " L".join(f"{ntos(a)},{ntos(b)}" for a, b in pts) + "Z"
    return f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width="{r}" stroke-linejoin="round"/>'


def owl(look=(14, -16), wx=1.0):
    """Approved owl, drawn around (0,0), body 264*wx by 280; caller scales it uniformly."""
    lx, ly = look
    s = [tri([(-252 * wx, -100), (-40 * wx, -266), (-236 * wx, -372)], BODY, 44),
         tri([(252 * wx, -100), (40 * wx, -266), (236 * wx, -372)], BODY, 44),
         f'<ellipse cx="0" cy="0" rx="{ntos(264 * wx)}" ry="280" fill="{BODY}"/>']
    ex = 90 * (1 + (wx - 1) * 0.6)
    for sx in (-1, 1):
        s.append(f'<circle cx="{ntos(sx*ex)}" cy="-22" r="{ntos(100 * (1 + (wx - 1) * 0.5))}" fill="{WHITE}"/>')
        s.append(f'<circle cx="{ntos(sx*ex + lx)}" cy="{-22 + ly}" r="56" fill="{INK}"/>')
        s.append(f'<circle cx="{ntos(sx*ex + lx + 18)}" cy="{-22 + ly - 20}" r="15" fill="{WHITE}"/>')
    s.append(tri([(-30, 70), (30, 70), (0, 118)], ACC, 24))
    for sx in (-1, 1):
        s.append(f'<rect x="{sx*92 - 46}" y="236" width="92" height="50" rx="25" fill="{ACC}"/>')
    return "".join(s)


def logo_svg(ink_col=INK, bg=None):
    bgr = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ntos(W)} {ntos(H)}" '
            f'width="{ntos(W/4)}" height="{ntos(H/4)}" role="img" aria-label="Algorithmo">'
            f'<title>Algorithmo</title>{bgr}<path fill="{ink_col}" d="{INK_D}"/>'
            f'<path fill="{ACC}" d="{DOT_D}"/>'
            f'<g transform="translate({ntos(CX)} {ntos(CY)}) scale({K:.4f})">{owl(wx=OWL_WX)}</g></svg>')


def icon_svg(bg=None):
    bgr = f'<rect x="-500" y="-560" width="1000" height="1000" rx="220" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -560 1000 1000" width="512" height="512" '
            f'role="img" aria-label="Algorithmo"><title>Algorithmo</title>{bgr}'
            f'<g transform="scale(1.12)">{owl()}</g></svg>')


def write(name, svg, png_w):
    with open(os.path.join(OUT, name + ".svg"), "w") as fh:
        fh.write(svg)
    with open(os.path.join(OUT, name + ".png"), "wb") as fh:
        fh.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=png_w)))


if SHEET:
    write(SHEET, logo_svg(), 1600)
else:
    write("algorithmo-logo", logo_svg(), 2400)
    write("algorithmo-logo-on-dark", logo_svg(ink_col=WHITE), 2400)
    write("algorithmo-icon", icon_svg(), 1024)
    write("algorithmo-icon-tile", icon_svg(bg=INK), 1024)
print("ok", os.path.basename(FONT), ntos(W), ntos(H))


# ---------------------------------------------------------------- website hero (inline SVG with hooks)
def owl_hero(wx):
    s = [tri([(-252 * wx, -100), (-40 * wx, -266), (-236 * wx, -372)], BODY, 44),
         tri([(252 * wx, -100), (40 * wx, -266), (236 * wx, -372)], BODY, 44),
         f'<ellipse cx="0" cy="0" rx="{ntos(264 * wx)}" ry="280" fill="{BODY}"/>',
         '<g class="owl-eyes">']
    ex = 90 * (1 + (wx - 1) * 0.6)
    for sx in (-1, 1):
        s.append(f'<circle cx="{ntos(sx*ex)}" cy="-22" r="{ntos(100 * (1 + (wx - 1) * 0.5))}" fill="{WHITE}"/>')
    s.append('<g class="owl-pupils" transform="translate(14 -16)">')
    for sx in (-1, 1):
        s.append(f'<circle cx="{ntos(sx*ex)}" cy="-22" r="56" fill="{INK}"/>')
        s.append(f'<circle cx="{ntos(sx*ex + 18)}" cy="-42" r="15" fill="{WHITE}"/>')
    s.append('</g></g>')
    s.append(tri([(-30, 70), (30, 70), (0, 118)], ACC, 24))
    for sx in (-1, 1):
        s.append(f'<rect x="{sx*92 - 46}" y="236" width="92" height="50" rx="25" fill="{ACC}"/>')
    return "".join(s)


def hero_svg():
    return (f'<svg class="logo" viewBox="0 0 {ntos(W)} {ntos(H)}" role="img" aria-labelledby="logo-title" '
            f'data-owl-x="{CX / W:.4f}" data-owl-y="{CY / H:.4f}">'
            f'<title id="logo-title">Algorithmo</title>'
            f'<path class="logo-text" d="{INK_D}"/><path fill="{ACC}" d="{DOT_D}"/>'
            f'<g class="owl" transform="translate({ntos(CX)} {ntos(CY)}) scale({K:.4f})">{owl_hero(OWL_WX)}</g></svg>')


if os.environ.get("HERO_OUT"):
    with open(os.environ["HERO_OUT"], "w") as fh:
        fh.write(hero_svg())
    print("hero owl at", f"{CX / W:.4f}", f"{CY / H:.4f}", "K", f"{K:.4f}")
