"""App icon concepts for Math Merge Match -> source/svg/icon_<concept>.svg (1024x1024, full-bleed, no rounded corners).
Digits are Fredoka Bold paths (fontTools); operator glyphs are drawn strokes (same language as the op markers)."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
font = TTFont(ROOT / "fonts" / "Fredoka-Bold.ttf")
gs, cmap = font.getGlyphSet(), font.getBestCmap()

# tile palettes: (light, base, lip, outline)
PAL = {
    "blue":   ("#5BB4FF", "#2F7BF2", "#1B4DB8", "#12348A"),
    "green":  ("#8CEB6A", "#34C77B", "#1F8F52", "#12683A"),
    "yellow": ("#FFE46B", "#FFC93C", "#D9921A", "#A8600C"),
    "red":    ("#FF8A8F", "#FF5C6C", "#C93448", "#8F1F30"),
}


def glyph(text, cx, cy, h, rot=0, fill="#fff", outline="#12348A", ow=16):
    bp = BoundsPen(gs)
    x = 0
    pl = []
    for ch in text:
        gn = cmap[ord(ch)]
        pl.append((gn, x))
        gs[gn].draw(TransformPen(bp, (1, 0, 0, 1, x, 0)))
        x += gs[gn].width
    x0, y0, x1, y1 = bp.bounds
    k = h / (y1 - y0)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    for gn, ox in pl:
        gs[gn].draw(TransformPen(pen, (k, 0, 0, -k, (ox - (x0 + x1) / 2) * k, ((y0 + y1) / 2) * k)))
    d = pen.getCommands()
    return (f'<g transform="translate({cx},{cy}) rotate({rot})">'
            f'<path d="{d}" fill="{outline}" stroke="{outline}" stroke-width="{ow}" stroke-linejoin="round" transform="translate(0,{ow*0.35})"/>'
            f'<path d="{d}" fill="{outline}" stroke="{outline}" stroke-width="{ow}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="{fill}"/></g>')


def opglyph(kind, cx, cy, r, rot=0, outline="#12683A", fill="#fff"):
    w = r * 0.62
    if kind == "+":
        d = f"M0 {-r} V{r} M{-r} 0 H{r}"
    elif kind == "x":
        a = r * 0.82
        d = f"M{-a} {-a} L{a} {a} M{a} {-a} L{-a} {a}"
    else:
        d = f"M{-r*1.05} 0 H{r*1.05}"
    return (f'<g transform="translate({cx},{cy}) rotate({rot})"><path d="{d}" stroke="{outline}" stroke-width="{w*1.42}" stroke-linecap="round" fill="none" transform="translate(0,{w*0.12})"/>'
            f'<path d="{d}" stroke="{outline}" stroke-width="{w*1.42}" stroke-linecap="round" fill="none"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" fill="none"/></g>')


_n = [0]


def tile(cx, cy, s, color, rot=0, content="", shadow=True):
    _n[0] += 1
    i = _n[0]
    l, b, lip, ol = PAL[color]
    r = s * 0.24
    h = s / 2
    return f'''<g transform="translate({cx},{cy}) rotate({rot})">
 <defs><linearGradient id="tg{i}" x1="0" y1="-{h}" x2="0" y2="{h}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{l}"/><stop offset="1" stop-color="{b}"/></linearGradient>
 <clipPath id="tc{i}"><rect x="-{h}" y="-{h}" width="{s}" height="{s}" rx="{r}"/></clipPath></defs>
 {'<g filter="url(#sh)" opacity="0.55"><rect x="-%s" y="%s" width="%s" height="%s" rx="%s" fill="#050A38"/></g>' % (h, -h + s*0.10, s, s, r) if shadow else ''}
 <rect x="-{h}" y="{-h + s*0.06}" width="{s}" height="{s}" rx="{r}" fill="{lip}"/>
 <rect x="-{h}" y="-{h}" width="{s}" height="{s}" rx="{r}" fill="url(#tg{i})"/>
 <g clip-path="url(#tc{i})">
   <rect x="-{h}" y="-{h}" width="{s}" height="{s*0.5}" fill="#fff" opacity="0.18"/>
   <ellipse cx="{-h*0.5}" cy="{-h*0.62}" rx="{s*0.2}" ry="{s*0.075}" fill="#fff" opacity="0.8" transform="rotate(-18 {-h*0.5} {-h*0.62})"/>
 </g>
 <rect x="{-h+s*0.012}" y="{-h+s*0.012}" width="{s*0.976}" height="{s*0.976}" rx="{r*0.95}" fill="none" stroke="#fff" stroke-opacity="0.35" stroke-width="{s*0.016}"/>
 {content}
</g>'''


def sparkle(cx, cy, r, op=1):
    k = r * 0.16
    return (f'<g filter="url(#gl)" opacity="{op}"><path d="M{cx} {cy-r} C{cx+k} {cy-k} {cx+k} {cy-k} {cx+r} {cy} C{cx+k} {cy+k} {cx+k} {cy+k} {cx} {cy+r} '
            f'C{cx-k} {cy+k} {cx-k} {cy+k} {cx-r} {cy} C{cx-k} {cy-k} {cx-k} {cy-k} {cx} {cy-r} Z" fill="#fff"/></g>'
            f'<path d="M{cx} {cy-r} C{cx+k} {cy-k} {cx+k} {cy-k} {cx+r} {cy} C{cx+k} {cy+k} {cx+k} {cy+k} {cx} {cy+r} '
            f'C{cx-k} {cy+k} {cx-k} {cy+k} {cx-r} {cy} C{cx-k} {cy-k} {cx-k} {cy-k} {cx} {cy-r} Z" fill="#fff"/>')


def dash(x, y, rot, l, col="#FFC93C"):
    return (f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-17" y="{-l/2}" width="34" height="{l}" rx="17" fill="#B8710F" transform="translate(0,5)"/>'
            f'<rect x="-17" y="{-l/2}" width="34" height="{l}" rx="17" fill="{col}"/></g>')


DEFS = '''<defs>
 <radialGradient id="bg" cx="50%" cy="42%" r="78%"><stop offset="0" stop-color="#4A5FE0"/><stop offset="0.45" stop-color="#2A3AB4"/><stop offset="1" stop-color="#12184F"/></radialGradient>
 <radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9DB6FF" stop-opacity="0.8"/><stop offset="1" stop-color="#9DB6FF" stop-opacity="0"/></radialGradient>
 <filter id="sh" filterUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><feGaussianBlur stdDeviation="16"/></filter>
 <filter id="gl" filterUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><feGaussianBlur stdDeviation="10"/></filter>
</defs>'''


def bg(extra=""):
    return ('<rect width="1024" height="1024" fill="url(#bg)"/>'
            '<circle cx="512" cy="520" r="520" fill="url(#halo)" opacity="0.55"/>' + extra)


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">{DEFS}{bg()}{body}</svg>'


concepts = {}

# A "Merge": hero result tile with a green + tile being dragged in
concepts["A_merge"] = (
    dash(150, 640, -62, 80) + dash(110, 540, -75, 60) + dash(205, 740, -50, 60) +
    tile(572, 596, 500, "blue", 0, glyph("8", 0, 8, 270, ow=20)) +
    tile(298, 322, 270, "green", -14, opglyph("+", 0, 0, 62, 0)) +
    sparkle(470, 440, 40) + sparkle(838, 250, 34, 0.9) + sparkle(884, 836, 26, 0.9)
)

# B "Trio": three operation tiles
concepts["B_trio"] = (
    tile(318, 360, 330, "green", -9, opglyph("+", 0, 0, 78)) +
    tile(706, 350, 330, "yellow", 8, opglyph("x", 0, 0, 78, outline="#A8600C")) +
    tile(512, 702, 330, "red", 0, opglyph("-", 0, 0, 78, outline="#8F1F30")) +
    sparkle(512, 470, 46) + sparkle(130, 150, 30, 0.9) + sparkle(900, 880, 30, 0.9)
)

# C "Stack": hero 7 tile fanned over green + yellow tiles
concepts["C_stack"] = (
    tile(330, 450, 400, "green", -20, "") + tile(702, 440, 400, "yellow", 18, "") +
    tile(512, 570, 520, "blue", 0, glyph("7", 0, 8, 290, ow=22)) +
    sparkle(160, 170, 34) + sparkle(870, 180, 40) + sparkle(130, 860, 26, 0.9)
)

# D "Target": hero 8 tile, golden target ring, green + badge top-right
ring = ''.join(f'<circle cx="512" cy="520" r="{r}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'
               for r, c, w, o in [(430, "#FFC93C", 34, 0.9), (350, "#FFE46B", 14, 0.55)])
concepts["D_target"] = (
    ring + tile(512, 540, 560, "blue", 0, glyph("8", 0, 10, 310, ow=24)) +
    tile(790, 262, 200, "green", 8, opglyph("+", 0, 0, 46)) +
    sparkle(150, 190, 36) + sparkle(880, 840, 34, 0.9)
)

# E "Stack + ops": hero 7 tile fanned over +, x and - tiles (math, not just numbers)
E_TILES = (
    tile(284, 392, 410, "green", -17, opglyph("+", -58, -104, 54)) +
    tile(740, 388, 410, "yellow", 16, opglyph("x", 58, -104, 50, outline="#A8600C")) +
    tile(512, 252, 360, "red", 0, opglyph("-", 0, -40, 64, outline="#8F1F30")) +
    tile(512, 652, 540, "blue", 0, glyph("7", 0, 8, 310, ow=24))
)
E_SPARK = sparkle(130, 150, 34) + sparkle(900, 150, 38) + sparkle(120, 890, 28, 0.9) + sparkle(910, 900, 28, 0.9)
concepts["E_stack_ops"] = E_TILES + E_SPARK

out = ROOT / "source" / "svg"
for k, v in concepts.items():
    (out / f"icon_{k}.svg").write_text(svg(v), encoding="utf-8")
V = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
(out / "icon_E_fg.svg").write_text(f"{V}{DEFS}{E_TILES}</svg>", encoding="utf-8")
(out / "icon_E_fg_flat.svg").write_text(f'{V}{DEFS}<rect width="1024" height="1024" fill="#283C9C"/>{E_TILES}</svg>', encoding="utf-8")
(out / "icon_E_bg.svg").write_text(f"{V}{DEFS}{bg()}{E_SPARK}</svg>", encoding="utf-8")
print("ok", list(concepts))
