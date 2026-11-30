# Playbook: app / store icons

## Rules of a good icon
- One bold motif, centered, high contrast, readable at 29–60 px. No text (no tiny letters, no game title).
- Full-bleed square art. **The OS applies the corner mask, so never draw rounded corners or a border.**
- Distinct from competitors on a store grid. Test it next to 4–6 other icons on a sheet.

## Procedure
1. Motif options: 3–4 ideas from the game's core hook (e.g. a tile + operation symbol, a mascot face). Ideas
   that need a symbol or number use SVG shapes, not generated glyphs.
2. Explore: `gen --preset app-icon --n 6` per motif, or compose in SVG using approved game assets. A combination
   (SVG foreground over a generated background) is often best.
3. Small-size test: `post.py resize master.png --sizes 180,120,60,40,29` and view them on one sheet.
4. Final master: 1024×1024, then export the platform set below.

## Platform exports (verify against current store docs before release)
| Target | Size | Alpha | Notes |
|---|---|---|---|
| iOS / App Store | 1024×1024 PNG | **no alpha** (`post.py flatten`) | Xcode generates the rest from the single 1024 image; no pre-rounded corners |
| Google Play listing | 512×512 PNG-32 | allowed | ≤ 1 MB; Play applies the mask and shadow |
| Android adaptive icon | foreground + background layers, 108 dp (432 px at xxxhdpi) | foreground yes | keep the motif inside the central 66 dp circle (264 px of 432); the outer area may be cropped by masks |
| Android legacy launcher | 48/72/96/144/192 px | yes | mdpi → xxxhdpi |

Deliver: `deliverables/app-icon/` with the master, platform exports, the adaptive layers (if Android), and a preview sheet
including a mask preview (circle + rounded square) at small sizes.
