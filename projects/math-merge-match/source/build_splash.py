"""Builds source/svg/splash_full.svg (1536x1024, 1:1 with reference/logo-ref.png) and splash_logo.svg (logo only).
Text is converted to paths with fontTools (Fredoka Bold, OFL), each word scaled to fit a target box."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
font = TTFont(ROOT / "fonts" / "Fredoka-Bold.ttf")
gs = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm


def word_path(text, box, tracking=0, arch=0, tilt=0):
    """box = (x0, y0, x1, y1) target ink bbox in output px. Returns svg path d (y flipped)."""
    x = 0
    placed = []
    for ch in text:
        gn = cmap[ord(ch)]
        placed.append((gn, x))
        x += gs[gn].width + tracking
    bp = BoundsPen(gs)
    for gn, ox in placed:
        gs[gn].draw(TransformPen(bp, (1, 0, 0, 1, ox, 0)))
    bx0, by0, bx1, by1 = bp.bounds
    sx = (box[2] - box[0]) / (bx1 - bx0)
    sy = (box[3] - box[1]) / (by1 - by0)
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    rec = DecomposingRecordingPen(gs)
    for gn, ox in placed:
        t = (sx, 0, 0, -sy, box[0] + (ox - bx0) * sx, box[3] + by0 * sy)
        gs[gn].draw(TransformPen(rec, t))
    cx, hw = (box[0] + box[2]) / 2, (box[2] - box[0]) / 2
    def warp(pt):
        u = (pt[0] - cx) / hw
        return (pt[0], pt[1] - arch * (1 - u * u) + tilt * u)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}")
    for op, args in rec.value:
        getattr(pen, op)(*[warp(a) for a in args])
    return pen.getCommands()


# ink boxes measured from the reference (1536x1024)
MATH = word_path("Math", (528, 260, 1008, 396), arch=8)
MERGE = word_path("Merge", (436, 428, 1216, 618), arch=22, tilt=12)
MATCH = word_path("Match", (528, 648, 1148, 808), arch=16)


def sparkle(cx, cy, r, fill="#fff", op=1):
    k = r * 0.16
    return (f'<path d="M{cx} {cy-r} C{cx+k} {cy-k} {cx+k} {cy-k} {cx+r} {cy} C{cx+k} {cy+k} {cx+k} {cy+k} {cx} {cy+r} '
            f'C{cx-k} {cy+k} {cx-k} {cy+k} {cx-r} {cy} C{cx-k} {cy-k} {cx-k} {cy-k} {cx} {cy-r} Z" fill="{fill}" opacity="{op}"/>')


def ghost(cx, cy, s, rot, op):
    return (f'<rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="{s*0.24}" fill="#5B6FFF" opacity="{op}" '
            f'transform="translate({cx},{cy}) rotate({rot})"/>')


defs = f'''
<defs>
  <radialGradient id="bg" cx="50%" cy="46%" r="75%">
    <stop offset="0" stop-color="#4668F2"/><stop offset="0.45" stop-color="#2E49D8"/>
    <stop offset="0.8" stop-color="#1B2A9E"/><stop offset="1" stop-color="#0F1766"/>
  </radialGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#7DA2FF" stop-opacity="0.75"/><stop offset="1" stop-color="#7DA2FF" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="ray" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7FA0FF" stop-opacity="0.28"/><stop offset="1" stop-color="#7FA0FF" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="white" gradientUnits="userSpaceOnUse" x1="0" y1="260" x2="0" y2="396">
    <stop offset="0" stop-color="#FFFFFF"/><stop offset="0.6" stop-color="#F6F7FF"/><stop offset="1" stop-color="#D9DEFA"/>
  </linearGradient>
  <linearGradient id="white2" gradientUnits="userSpaceOnUse" x1="0" y1="648" x2="0" y2="808">
    <stop offset="0" stop-color="#FFFFFF"/><stop offset="0.6" stop-color="#F6F7FF"/><stop offset="1" stop-color="#D9DEFA"/>
  </linearGradient>
  <linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="428" x2="0" y2="618">
    <stop offset="0" stop-color="#FFE23A"/><stop offset="0.5" stop-color="#FFC929"/><stop offset="1" stop-color="#FF9A12"/>
  </linearGradient>
  <linearGradient id="green" gradientUnits="userSpaceOnUse" x1="0" y1="-60" x2="0" y2="60"><stop offset="0" stop-color="#C4F24A"/><stop offset="1" stop-color="#6CC42A"/></linearGradient>
  <linearGradient id="orange" gradientUnits="userSpaceOnUse" x1="0" y1="-50" x2="0" y2="50"><stop offset="0" stop-color="#FFD22E"/><stop offset="1" stop-color="#FF9514"/></linearGradient>
  <linearGradient id="red" gradientUnits="userSpaceOnUse" x1="0" y1="-30" x2="0" y2="30"><stop offset="0" stop-color="#FF7A6E"/><stop offset="1" stop-color="#E8352E"/></linearGradient>
  <filter id="blur6" filterUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur14" filterUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="blur2" filterUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000"><feGaussianBlur stdDeviation="2"/></filter>
  <path id="pMath" d="{MATH}"/><path id="pMerge" d="{MERGE}"/><path id="pMatch" d="{MATCH}"/>
</defs>'''

bg_rect = '<rect width="1536" height="1024" fill="url(#bg)"/>'
bg_decor = f'''
<g opacity="0.9" filter="url(#blur14)">
  <polygon points="768,512 520,-40 700,-40" fill="url(#ray)" transform="rotate(0)"/>
  <polygon points="768,512 900,-40 1080,-40" fill="url(#ray)"/>
  <polygon points="768,512 1576,120 1576,330" fill="url(#ray)" opacity="0.6"/>
  <polygon points="768,512 -40,120 -40,330" fill="url(#ray)" opacity="0.6"/>
  <polygon points="768,512 180,1064 420,1064" fill="url(#ray)" opacity="0.5"/>
  <polygon points="768,512 1120,1064 1360,1064" fill="url(#ray)" opacity="0.5"/>
</g>
{ghost(162,128,128,-16,0.45)}{ghost(1392,232,128,12,0.45)}{ghost(68,498,98,-10,0.45)}
{ghost(1390,792,132,-12,0.45)}{ghost(150,888,134,14,0.45)}{ghost(1452,590,50,8,0.0)}
<ellipse cx="768" cy="520" rx="600" ry="380" fill="url(#halo)" opacity="0.55"/>
'''

# plate = union of all three words fattened by strokes (round joins merge letters into one organic blob)
def plate(sw, col, extra=""):
    bridge = f'<rect x="{500-(sw-82)/2}" y="{540-(sw-82)/2}" width="{650+(sw-82)}" height="{140+(sw-82)}" rx="60" fill="{col}"/>'
    return bridge + "".join(f'<use href="#{p}" fill="{col}" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
                   for p in ("pMath", "pMerge", "pMatch"))

plate_svg = f'''
<g filter="url(#blur14)" opacity="0.7" transform="translate(0,14)">{plate(118, "#0A1160")}</g>
<g>{plate(112, "#1A2AB4")}{plate(100, "#3D5BF0")}{plate(78, "#2638C8")}{plate(70, "#1E2EB0")}</g>
<g opacity="0.55" filter="url(#blur6)" transform="translate(0,-5)">{plate(96, "none").replace('fill="none"','fill="none"').replace('stroke="none"','stroke="#7C9BFF"')}</g>
'''
# the highlight above is a thin lighter rim along the top edge; clipped by the dark band painted later
plate_svg = f'''
<g filter="url(#blur14)" opacity="0.65" transform="translate(0,16)">{plate(138, "#08105A")}</g>
<g>{plate(134, "#16239E")}<g transform="translate(0,-5)">{plate(128, "#7C9AFF")}</g>{plate(124, "#3F5EF2")}<g transform="translate(0,3)">{plate(112, "#2B40D8")}</g>{plate(96, "#2A3DD0")}{plate(82, "#1F2FB6")}<g transform="translate(0,-4)" opacity="0.5">{plate(70, "#1A27A4")}</g></g>
'''

def word(pid, fill, outline, outline_w, lip_col, lip_dy, grad_extra=""):
    return f'''
<use href="#{pid}" fill="{lip_col}" stroke="{lip_col}" stroke-width="{outline_w}" stroke-linejoin="round" transform="translate(0,{lip_dy})"/>
<use href="#{pid}" fill="{outline}" stroke="{outline}" stroke-width="{outline_w}" stroke-linejoin="round"/>
<use href="#{pid}" fill="{fill}" stroke="{fill}" stroke-width="5" stroke-linejoin="round"/>'''

words = (
    word("pMath", "url(#white)", "#2B3AC0", 22, "#5662F0", 9)
    + word("pMerge", "url(#gold)", "#9A3005", 40, "#6E1E03", 8)
    + '<use href="#pMerge" fill="#E8630A" stroke="#E8630A" stroke-width="28" stroke-linejoin="round"/>'
    + '<use href="#pMerge" fill="#FFD52E" stroke="#FFD52E" stroke-width="10" stroke-linejoin="round"/>'
    + '<use href="#pMerge" fill="url(#gold)" stroke="url(#gold)" stroke-width="5" stroke-linejoin="round"/>'
    + word("pMatch", "url(#white2)", "#2B3AC0", 22, "#5662F0", 9)
)
# extra orange inner rim for Merge (lighter orange stroke inset look)
merge_rim = '<use href="#pMerge" fill="none" stroke="#F77D0A" stroke-width="7" stroke-linejoin="round" opacity="0.9"/>'
merge_hl = '<use href="#pMerge" fill="none" stroke="#FFF59A" stroke-width="3" stroke-linejoin="round" opacity="0.55" transform="translate(-2,-3)"/>'
white_hl = ('<use href="#pMath" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="0.9" transform="translate(-1,-2)"/>'
            '<use href="#pMatch" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="0.9" transform="translate(-1,-2)"/>')


def cross(cx, cy, arm, w, rot, grad, dark, rim):
    d = f"M0 {-arm} V{arm} M{-arm} 0 H{arm}"
    return f'''<g transform="translate({cx},{cy}) rotate({rot})">
 <g filter="url(#blur6)" opacity="0.55" transform="translate(0,12)"><path d="{d}" stroke="#0A1160" stroke-width="{w+30}" stroke-linecap="round" fill="none"/></g>
 <path d="{d}" stroke="{dark}" stroke-width="{w+24}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="{rim}" stroke-width="{w+8}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="url(#{grad})" stroke-width="{w-6}" stroke-linecap="round" fill="none" transform="translate(0,-2)"/>
 <g stroke="#fff" stroke-linecap="round" fill="none" opacity="0.75">
  <path d="M{-arm*0.55} {-w*0.28} H{arm*0.55}" stroke-width="9" transform="translate(0,{-arm*0.1})" filter="url(#blur2)"/>
 </g>
</g>'''


def plus():
    cx, cy, rot = 377, 297, -8
    arm, w = 58, 62
    d = f"M0 {-arm} V{arm} M{-arm} 0 H{arm}"
    return f'''<g transform="translate({cx},{cy}) rotate({rot})">
 <g filter="url(#blur6)" opacity="0.5" transform="translate(0,12)"><path d="{d}" stroke="#0A1160" stroke-width="{w+28}" stroke-linecap="round" fill="none"/></g>
 <path d="{d}" stroke="#17770F" stroke-width="{w+22}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="#3E9C16" stroke-width="{w+8}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="url(#green)" stroke-width="{w-4}" stroke-linecap="round" fill="none" transform="translate(0,-2)"/>
 <path d="M-34 -52 Q0 -68 34 -52" stroke="#fff" stroke-width="12" stroke-linecap="round" fill="none" opacity="0.7" filter="url(#blur2)" transform="translate(-4,-4)"/>
 <path d="M-50 -22 Q-70 -14 -52 -4" stroke="#fff" stroke-width="9" stroke-linecap="round" fill="none" opacity="0.55" filter="url(#blur2)"/>
</g>'''


def times():
    cx, cy = 1203, 357
    a, w = 44, 62
    d = f"M{-a} {-a} L{a} {a} M{a} {-a} L{-a} {a}"
    return f'''<g transform="translate({cx},{cy}) rotate(2)">
 <g filter="url(#blur14)" opacity="0.8"><path d="{d}" stroke="#FFAA20" stroke-width="{w+40}" stroke-linecap="round" fill="none"/></g>
 <g filter="url(#blur6)" opacity="0.45" transform="translate(0,12)"><path d="{d}" stroke="#0A1160" stroke-width="{w+28}" stroke-linecap="round" fill="none"/></g>
 <path d="{d}" stroke="#A33305" stroke-width="{w+22}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="#E2640A" stroke-width="{w+8}" stroke-linecap="round" fill="none"/>
 <path d="{d}" stroke="url(#orange)" stroke-width="{w-4}" stroke-linecap="round" fill="none" transform="translate(0,-2)"/>
 <path d="M-38 -44 L-6 -12" stroke="#fff" stroke-width="10" stroke-linecap="round" fill="none" opacity="0.7" filter="url(#blur2)" transform="translate(-4,-6)"/>
 <path d="M44 -46 L58 -34" stroke="#fff" stroke-width="8" stroke-linecap="round" fill="none" opacity="0.55" filter="url(#blur2)"/>
</g>'''


def minus():
    cx, cy, rot = 312, 582, -20
    return f'''<g transform="translate({cx},{cy}) rotate({rot})">
 <g filter="url(#blur6)" opacity="0.5" transform="translate(0,12)"><path d="M-48 0 H48" stroke="#0A1160" stroke-width="86" stroke-linecap="round"/></g>
 <path d="M-48 0 H48" stroke="#9E1C10" stroke-width="80" stroke-linecap="round"/>
 <path d="M-48 0 H48" stroke="#D8301F" stroke-width="68" stroke-linecap="round"/>
 <path d="M-48 -2 H48" stroke="url(#red)" stroke-width="56" stroke-linecap="round"/>
 <path d="M-40 -14 H20" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity="0.65" filter="url(#blur2)"/>
</g>'''


def dash(x, y, rot, l):
    return (f'<g transform="translate({x},{y}) rotate({rot})"><g filter="url(#blur6)" opacity="0.7"><rect x="-9" y="{-l/2}" width="18" height="{l}" rx="8" fill="#FFB42A"/></g>'
            f'<path d="M-9 {-l/2+4} Q-9 {-l/2-3} 0 {-l/2-3} Q9 {-l/2-3} 9 {-l/2+4} L5 {l/2-4} Q3 {l/2} 0 {l/2} Q-3 {l/2} -5 {l/2-4} Z" fill="url(#orange)"/></g>')


sparkles = (sparkle(738, 156, 28) + sparkle(797, 203, 14) + sparkle(282, 405, 36) + sparkle(342, 716, 34)
            + sparkle(738, 892, 24) + sparkle(1325, 428, 22) + sparkle(1255, 740, 28))
background = bg_rect + bg_decor
sparkle_glow = '<g filter="url(#blur6)" opacity="0.9">' + sparkles + '</g>'

deco = plus() + times() + minus() + dash(1088, 205, 18, 70) + dash(1148, 218, 52, 66)

logo_group = plate_svg + words + deco
full = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1536 1024">{defs}{background}{logo_group}{sparkle_glow}{sparkles}</svg>'
(ROOT / "source" / "svg" / "splash_full.svg").write_text(full, encoding="utf-8")

# logo only, cropped viewBox with margin, transparent bg
logo_only = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="200 130 1160 780">{defs}'
             f'{logo_group}{sparkle_glow}{sparkles}</svg>')
(ROOT / "source" / "svg" / "splash_logo_new.svg").write_text(logo_only, encoding="utf-8")
print("ok")

V = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1536 1024">'
SV = ROOT / "source" / "svg"
(SV / "splash_bg_base.svg").write_text(f"{V}{defs}{bg_rect}</svg>", encoding="utf-8")
(SV / "splash_bg_decor.svg").write_text(f"{V}{defs}{bg_decor}{sparkle_glow}{sparkles}</svg>", encoding="utf-8")
(SV / "splash_logo_flat.svg").write_text(f'{V}{defs}<rect width="1536" height="1024" fill="#2E49D8"/>{logo_group}</svg>', encoding="utf-8")
(SV / "splash_logo_alpha.svg").write_text(f"{V}{defs}{logo_group}</svg>", encoding="utf-8")
