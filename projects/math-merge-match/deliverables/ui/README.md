# Math Merge Match — UI asset delivery 1 (core board set)

Approved 2026-12-01 from GDD palette A "Night board". All PNG-32, straight alpha, rendered from the
SVG masters in `svg/` (edit there, re-render, don't edit PNGs). Palette is tunable design tokens —
change the tint, not the sprite.

## Palette tokens (working pick)
| Token | Hex | Use |
|---|---|---|
| board | `#14182B` | night board base |
| add | `#34C77B` | addition tile tint |
| mul | `#FFC93C` | multiplication tile tint (lightest) |
| sub | `#FF5C6C` | subtraction tile tint (darkest) |
| target | `#8B93FF` | target pill tint |
| target-done | `#6A70C4` | completed pill tint (same hue, darker) |
| ink | `#14182B` | tile numbers, op glyphs, bubble text, bubble outline |

Lightness order yellow > green > red keeps operations distinguishable for color-blind players;
the +, ×, − glyphs are the second (non-color) signal.

## Files

| File | Size | What it is |
|---|---|---|
| `board_1024.png` | 1024×1024 | **The board asset** (per `reference/board-ref.png`): flat indigo-navy panel `#171C3A` + bright indigo glow rim hugging the inside edge (peak `#6670EA`), corner radius ~9%, **transparent outside the rounded corners** so it floats over the screen background. No cells baked in — cells are runtime sprites. Not quantized (soft glow gradient). |
| `board_bg_1024.png` | 1024×1024 | Optional full-screen night surface behind the board (soft depth + vignette). Use as the page background; the framed board sits on top. |
| `grid_slot_512.png` | 512×512 | Reusable cell guide, inset-socket shading in the **board frame indigo family** (top `#3E4092` → `#4D4F9E` → bottom `#575AAE`, matching the style sheet where cells echo the frame color). Draw once per cell; do not export 25 cells. |
| `grid_slot_highlight_512.png` | 512×512 | Valid drop-target state: white stroke + translucent fill + soft glow. Draw over the slot; tint `#BFC6FF`-ish or leave white. |
| `tile_base_512.png` | 512×512 | Neutral white rounded-square tile, **tintable** (engine multiply-tint). Gray bottom band reads as a darker shade of the tint. |
| `tile_gloss_512.png` | 512×512 | Untinted gloss overlay (white + alpha). See "Using `tile_gloss`" below. |
| `op_add_512.png` / `op_mul_512.png` / `op_sub_512.png` | 512×512 | Operation glyphs, transparent background, ink navy. Scale to ~25–30% of tile width, place top-right. |
| `target_pill_base_512.png` | 512×512 | Capsule, tintable, 9-slice to any pill size. |
| `target_pill_gloss_512.png` | 512×512 | Untinted gloss for the pill (active state only). |
| `target_pill_check_512.png` | 512×512 | Completed overlay: white coin + navy check, **centered in the canvas** — position it in Unity (e.g. left cap of the pill). |
| `equation_bubble_v2_1024.png` | 1024×1024 | **Approved equation bubble** per the style sheet: cream pill (`#FFFBF4→#FBE5CB`), peach bevel edge (`#FBE6CF→#E9C6A6`), soft top highlight, tail at lower-left merged seamlessly into the body. No dark outline, no baked shadow (add in engine). Transparent outside. |
| `equation_bubble_v2_body_1024.png` | 1024×1024 | v2 bubble without the tail, **9-slice master** (body vertically centered, body bounds x 88–936, y 227–797 in the canvas). Borders L/R/T/B = 190 (corner radius 150 + 16 edge + margin). Stretch-tested to 900×420. Text drawn by TMP in ink `#14182B`. |
| `star_filled_512.png` / `star_empty_512.png` | 512×512 | Star states: gold (`#FFE07A→#F8B82A`, outline `#B86A10`, arm-aligned gloss) and lavender-grey (`#A7B0D0→#8A93B8`, outline `#5F6890`). Identical silhouettes. |
| `panel_base_512.png` | 512×512 | Win/fail panel base, **tintable** — multiply-tint cream `#FBF0DC` for the style-sheet look. 9-slice: L/R/T = 78, B = 96. |
| `ribbon_win_1024.png` / `ribbon_fail_1024.png` | 1024×280 | Ribbon headers with gradient-fold tails and V-notches (win: green `#6FD24A→#4CAF2E` / fail: purple `#9A6CE6→#7B4FD6`, outlines `#2E7D2A` / `#5B37A8`). Title text is TMP drawn over the band. |
| `button_base_512.png` + `button_gloss_512.png` | 512×512 | Tintable capsule button + untinted gloss. Tints: green Next `#5BBF3A`, blue Retry/Home `#3D8BEA`, purple `#8A4FD8`, yellow `#F6B93B`; disabled = `#9AA3C7` at ~60% alpha; pressed = scale ~0.95, drop gloss. Labels are TMP. |
| `tutorial_hand_512.png` | 512×512 | *Awaiting user-supplied image.* |
| `splash_logo_v4.png` | 959×637 | **Approved splash logo** "Math Merge Match", transparent bg, with the +/×/− glyphs and accent dashes. Fredoka Bold paths (SVG) arched like the reference, then img2img-polished in ComfyUI (see `knowledge/polish-pass.md`). SVG base: `svg/splash_logo_v4_base_alpha.svg` (generator: `source/build_splash.py`). Fonts in `projects/math-merge-match/fonts/` (Fredoka, SIL OFL). |
| `splash_bg_base.png` | 1536×1024 | Splash background base: opaque blue gradient (stretch to any screen; `svg/splash_bg_base.svg`). Decor sits on top as separate sprites below. |
| `decor_glow.png` | 512×512 | Splash/background glow: perfectly round, gaussian falloff, alpha is 0 well inside the canvas (no clipped edge). White, tintable (e.g. `#7DA2FF`, ~0.8 alpha, scale ~700 px at 1536 width). |
| `decor_sparkle.png` | 512×512 | Existing four-point sparkle silhouette with layered glow baked in. White, tintable. Scale per instance. |
| `decor_tile.png` | 512×512 | One rounded-square decor tile: glassy white-alpha with top gloss, soft inner lip and light rim. Tint (e.g. `#6E82FF`), opacity (~0.5), rotation and size are set per instance in Unity. |
| `sparkle_256.png` / `dash_256.png` / `glow_512.png` | 256 / 256 / 512 | White tintable VFX: four-point sparkle (star reveal, target burst), rounded motion dash (tint warm `#FFC93C` for merge emphasis / tutorial motion), soft radial glow (selected-tile halo `#FFC93C`, merge pop base). |

## Using `tile_gloss` (why it is a separate sprite)
Engines tint by multiplying `sprite_rgb × tint`. If the gloss were baked into the tintable base,
white highlights would also be multiplied — e.g. a green tint would turn white gloss green and kill
the shine. So:
1. Draw `tile_base_512` as an Image/SpriteRenderer tinted with the operation color.
2. Draw `tile_gloss_512` **untinted** directly on top (same 512 canvas, aligned 1:1, no offset).
3. Draw the TMP number and the op glyph above that.
Fade or hide the gloss for pressed/claimed states if you want a flatter look. The glint is in the
top-LEFT of the gloss, so put the op glyph badge top-RIGHT.

## 9-slice borders (px at the exported size)
- `tile_base_512`: L/R/T = 128, B = 150 (corner radius 112 + bottom lip 22)
- `target_pill_base_512`: L/R/T/B = 128
- `equation_bubble_v2_body_1024`: L/R/T/B = 190 (corner radius 150 + 16 edge + margin)
- `panel_base_512`: L/R/T = 78, B = 96 (corner radius 56 + bottom lip 18)
- `grid_slot_*`, `op_*`, `star_*`, `ribbon_*`, `button_*`, `sparkle/dash/glow`: fixed sprites, no 9-slice

## Layer stacks (engine)
- **Tile:** `tile_base` (tinted with the operation color) → `tile_gloss` → TMP number (ink, centered) → op glyph (ink, top-right)
- **Target HUD:** `target_pill_base` tinted `target` → `target_pill_gloss` → TMP value. Completed: tint `target-done`, drop the gloss, add `target_pill_check`.
- **Win / fail screen:** dim the board → `panel_base` tinted cream `#FBF0DC` → ribbon over the top edge → TMP title → star row → par / fail copy (TMP) → buttons (tinted base + gloss + TMP label). Fail = same stack with the purple ribbon and no stars.

## Text spec (live text, not artwork)
- Tile numbers / target values / equation text: **Fredoka SemiBold**, ink `#14182B`, centered.
- Auto-fit numbers within the tile safe area; test the widest values `−999`, `999` and `0` at tile size.
- Equation copy example per GDD operand order: `3 − 5 = −2` (true minus, not hyphen).
- Everything else (labels, buttons, level number): Fredoka or Nunito ExtraBold for small text.

## QA
Programmatic pass: exact sizes, straight-alpha hard edges (no fringe), pixel colors verified against
the palette tokens, transparent backgrounds on glyphs confirmed, 9-slice border zones uniform.
Review previews: `../../work/mock_board_preview.png`, `../../work/sheet_*.png`.

`archived/` holds superseded versions (old splash logo renders and SVGs); not for use.
