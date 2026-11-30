# Learnings

- 2026-11-30 [setup] DreamShaper XL Lightning at 6 steps / cfg 2 / dpmpp_sde karras gives clean toon icons at 1024²
  in ~30 s on the 4 GB RTX 3050 (incl. BiRefNet); ~22 s once warm. Test prompts "game icon of a golden treasure
  chest / red health potion / purple magic gem" + the icon template all came out usable on the first seed.
- 2026-11-30 [setup] BiRefNet-general removes the soft ground shadow along with the background (good for icons),
  but renders glass bottles fully opaque.
- 2026-11-30 [setup] The generated "plain white background" is often a light gray or tinted gradient, not pure
  white. BiRefNet still separates it fine.
- 2026-11-30 [setup] BiRefNet interiors come out at alpha ~250 (2% see-through). comfy.py now hardens alpha; UI-made
  cut-outs don't get it.
- 2026-11-30 [technique] SDXL can't hit a specific hand gesture from text: "hand pointing right with index finger"
  gave thumbs-up and peace signs (4/4 seeds). Fix that worked first try: draw a crude SVG pose guide (flat rounded
  shapes, dark outline, rough shading, on the same background color the preset asks for) and img2img it with
  `--init guide.png --denoise 0.6 --steps 8` (4/4 correct). At 0.6 the result stays close to the sketch (clean,
  flatter); at 0.72 it gains volume, but realistic creases and nails creep in. Use this for any pose, gesture or
  layout-critical subject.
- 2026-11-30 [ui] Number-on-tile review: in a black-weight font, a number at ~0.48× tile width overflows on "−999",
  so auto-fit must go down to ~0.29×. Always preview the widest value. A corner badge in the top-left collides with
  a top-left gloss glint, so put badges top-right (or move the glint).
