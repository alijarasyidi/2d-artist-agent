# Playbook: game assets

## Decide the path per asset
| Asset | Path | Notes |
|---|---|---|
| Item, currency, booster or reward icons; stars, gems, coins | ComfyUI `icon` preset | cut-out, `fit` to a square canvas |
| Tile, slot, button, pill, panel, bubble, progress bar | SVG (`vector-ui.md`) | tintable base + untinted gloss; 9-slice |
| Ribbon or banner headers, decorative frames | SVG first; ComfyUI `ui-element` if ornate | no text in art |
| Tutorial hand / gesture cue | ComfyUI (`icon` or project `hand-cue` preset) | side view; deliver pointing **right**, the engine flips it |
| Characters / mascots | ComfyUI `character` | identity drifts between poses, so plan img2img and cleanup |
| Backgrounds | ComfyUI `background` (portrait 768×1344), then upscale/resize | keep the center calm behind gameplay |
| VFX sprites (sparkle, burst, glow) | SVG or Pillow procedural (soft shapes, radial gradients) | tiny, white or grayscale, tinted in engine |
| Text, numbers, symbols | engine text (TMP etc.) | give a text spec only |

## Icon set procedure
1. Write the list of subjects with 2–4 traits each. Check against the project's asset list.
2. Explore the first, hardest item: `gen --preset icon --n 6`. Make a sheet, pick a style seed with the user.
3. Produce the rest with the same preset, plus the locked seed or `--init` from the approved first icon.
4. Run `fit --size 512 --margin 0.06`, review all items on one sheet (dark + light), fix outliers.
5. `resize --sizes 256,128` (or what the spec says), `quantize`, deliver with the hand-off note.

## UI primitive procedure (SVG)
1. Extract tokens from the project: palette, corner radius, lip depth, outline, shadow.
2. Write the SVG master for the neutral (white/gray) base, plus the untinted overlay.
3. Render at 2× display size, `tint` preview with each operation or state color, `sheet` on the game background.
4. State variants (pressed, disabled, selected) are usually engine-side (scale, tint, glow). Only make a separate
   sprite when shape or ornament changes (e.g. a selection glow ring).
5. Deliver PNGs, SVG sources, 9-slice borders and tint colors in the note.

## Sprite export spec (default unless the project says otherwise)
- PNG-32, straight alpha, 4–8 px transparent padding.
- 2× of the display size at the reference resolution (e.g. 1080×1920 portrait).
- One asset per file (atlases are built in the engine). Don't bake device-specific sizes.
- Pivot or anchor notes in the hand-off when they aren't centered (e.g. the hand fingertip).
