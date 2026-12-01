# Learnings

- 2026-12-01 [mmm] No image input in this environment (GLM): "look" at reference images with programmatic
  analysis instead. Best trick so far: ASCII-render luminance bands (min-pool per cell) with
  work/ascii_bubble_ref.py — that decoded the chat-bubble reference's comic double outline, corner
  radius and tail shape well enough to redraw it in SVG. Sample-pixel QA against intended hex tokens
  catches real defects (it caught the bubble v2 tail rendering solid navy).
- 2026-12-01 [mmm] Notion file downloads: presigned S3 URLs break in PowerShell Invoke-WebRequest
  (re-encodes %2B etc. -> InvalidToken). curl.exe passes them verbatim; put long URLs in a curl
  --config file (`url = "..."` + `output = "..."`) to avoid the Windows command-length limit. URLs
  expire in 5 min: fetch fresh and download immediately.
- 2026-12-01 [mmm] pngquant collapses a subtle dark radial/linear gradient (board bg #1A1F3A→#12152A)
  to ~3 flat colors - visible banding. Skip quantization for near-black gradient backgrounds
  (the 32 KB RGBA original is small anyway); flat UI sprites quantize fine (25-32 colors is plenty).
- 2026-12-01 [mmm] Round linecaps extend past path endpoints by stroke/2: QA "clear area" probes must
  account for the cap radius, and a stroked inner line is centered on its path, not on its edge.
- 2026-12-01 [mmm] Vision IS available via subagents: opencode-go/claude-haiku-5-5 (default pick) and
  opencode-go/gemini-4-argon both read images correctly (tested on the mock board preview). Spawn a
  vision-model subagent to review contact sheets/mockups before showing them to the user - it caught
  mock layout bugs and rim/tail defects my pixel QA can't judge aesthetically.
- 2026-12-01 [mmm] Frame rims: a single blurred stroke reads as a faint halo. A solid frame band
  needs a near-edge stroke with LOW blur (stdDev ~4) so the band holds its brightness, plus a thin
  bright edge line, plus a softer inner fade stroke for the falloff tail. Verify with a rim profile
  (sample a perpendicular line every 8px and compare against the reference's peak/falloff).
- 2026-12-01 [mmm] Hands are the hardest asset for this pipeline: DreamShaper img2img from a crude
  SVG pose guide inherits the guide's crudeness (2 rounds, 8 seeds, all rejected: "blob + capsule
  finger"); a hand-authored SVG got through 9 drafts with the vision reviewer rejecting the
  finger/thumb junction each time (V-notch vs S-curve - the wedge between the two edges converging
  to a point always reads as a V no matter the tangent math; diagnose with an alpha-boundary ASCII
  zoom). Resolution: the user sources hand images externally (matches their known preference for
  tricky illustrative assets) and we cut out / clean / fit. Budget accordingly next time: cap SVG
  hand iterations at ~3, then ask for an external source.
- 2026-12-01 [mmm] Star geometry gotcha: hand-computing 5-point star coordinates, I alternated the
  inner/outer points wrongly and shipped a skewed star twice. Always verify point symmetry about
  the vertical axis (x-coordinates must mirror around cx) before rendering.
- 2026-12-01 [mmm/logo] Recreating the style-sheet logo: the key structure (found only after 7
  vision-review rounds) is an ORGANIC BLUE BLOB PLATE behind the whole stack - equal-width word
  lines (Merge tallest but barely wider), 6px gaps, heavy indigo outline that wraps the blob.
  Diffusion-painted reference letters are narrower-per-char than any real font; reproduce with
  per-word scale-to-fit groups. Fredoka VF from google/fonts + fonttools instancer (set the name
  table manually - the instancer leaves stale names). Gradients on stroked LINE paths need
  gradientUnits=userSpaceOnUse (zero-height bbox renders dark/broken). Vision reviewers are great
  at catching what's missing but iteratively perfectionist - cap review rounds and hand to the
  owner for the final call.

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
- 2026-12-01 [mmm/logo] Splash v2 (1:1 of reference/logo-ref.png): `source/build_splash.py` converts Fredoka Bold to paths via
  fontTools, scale-to-fit per word, plate = stacked fat strokes of the same word paths (round joins merge into one blob) + bridge rect.
  resvg gotchas: gradients on stroked lines need userSpaceOnUse; blur filters need userSpaceOnUse region or they clip to a box;
  large blurs make 2048px export take >2 min (run in background).
- 2026-12-01 [mmm/logo] APPROVED WORKFLOW (splash v4): SVG build (build_splash.py) -> flat-bg PNG init -> comfy.py gen --init
  --denoise 0.5 --steps 8 --width 1344 --height 896 --transparent, seeds 21/23/24 -> pick by eye -> crop. Denoise 0.6
  misspells letters; seed 22 failed the cut-out; seed 21 gave a doubtful "e". Put depth (lit plate rim, 2-tone heavy outline)
  into the SVG first: diffusion can't invent structure. Word bend = warp glyph points with arch/tilt measured from the reference.
  Written up in knowledge/polish-pass.md.
- 2026-12-01 [mmm/bubble] Equation bubble v2 (cream bevel per style sheet): img2img at denoise 0.4 on a simple bevelled shape added almost nothing
  and left a seam at the tail join, so the SVG-built version shipped. Polish pass pays off on complex art (logos, glossy items), not simple
  shapes: for those, put the bevel/gloss/rim depth in the SVG itself. Tail merge: union of edge shapes then union of cream fills with the
  SAME userSpace gradient = no seam.
- 2026-12-01 [mmm/app-icon] Icon = SVG tiles (Fredoka digit paths + drawn op glyphs) -> img2img 0.45 -> exports. Adaptive foreground: repaint tiles-only on
  flat colour with --transparent (BiRefNet cut-out was clean on all seeds), then scale so the farthest opaque pixel is inside r=132 px of a 432 canvas
  (66 dp safe circle). When a motif's corners make the circumscribed circle large, the motif shrinks to ~55% of the canvas: expected, not a bug.
  Scaling bug to avoid: compute scale in the 432 space once; do not multiply by size/source twice.
