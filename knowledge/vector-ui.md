# Vector UI primitives and logos (SVG path)

Use SVG for anything that must be precise, symmetric, reusable, tintable or 9-sliced: tiles, grid slots, pills,
panels, buttons, speech bubbles, badges, progress bars, and final logos. You write the SVG by hand, then render it
with `tools/post.py svg` (resvg) at the export sizes.

## Workflow
1. Author `projects/<name>/source/svg/<asset>.svg` (keep sources; they're the editable master).
2. Render: `.venv/Scripts/python tools/post.py svg projects/<p>/source/svg/tile_base.svg --width 256,512 --out-dir projects/<p>/work/svg`
3. Preview in context: `post.py tint` for tintable parts, and `post.py sheet --bg "#14182B"` on the real background color.
4. Look at it at **actual display size** (e.g. 128 px), not just zoomed in.
5. Deliver the PNGs plus the SVG source plus the 9-slice borders in the spec note.

## Tintable sprites (one sprite, many colors)
Engines tint by **multiplying**: `out = sprite_rgb × tint`. So:
- The tintable **base** is grayscale. White means full tint color; gray means a darker shade of the tint
  (lips, bevels, inner shadows). Never use pure black, because it kills the tint.
- Highlights and gloss **can't** live in the tinted sprite, because white × green = green. Put them in a separate
  **untinted overlay** sprite (white with alpha) stacked on top.
- Colored drop shadows can live in the base (gray × tint gives a tinted shadow). Neutral shadows go in their own
  untinted layer, or use the engine's shadow component.
- Check with `post.py tint base.png --colors "#34C77B,#FFC93C,#FF5C6C" --overlay gloss.png`.

## 9-slice rules
- Corners (radius, bevel, lip) must fit entirely inside the border. Border ≥ corner radius + lip + about 4 px.
- Edges between corners must be uniform along their length, with no gradients running along the stretch axis.
  Vertical gradients are fine for horizontal stretching only.
- Write the borders in the spec note as `L/R/T/B` in pixels **at the exported size**.
- Export at 2× the reference display size (e.g. a 128 px tile at a 1080-wide reference gets a 256 px sprite) and
  keep the SVG for other sizes.

## Glossy "candy" UI recipe (casual-game look)
Layers, bottom to top, for a rounded rect of size W×H with radius r:
1. **Lip / thickness**: same shape offset +8–12% of H downward, darker (base gray ~#8C8C8C in tintable art).
2. **Body**: the shape, with a vertical gradient from light at the top to slightly darker at the bottom (#FFFFFF → #E4E4E4).
3. **Inner rim** (optional): 2–4 px inner stroke, slightly lighter at the top.
4. **Gloss** (overlay sprite): a rounded rect inset ~8% across the top ~40% of the body. White with a gradient
   from 0.6 to 0 opacity downward.
5. **Glint** (overlay): a small white ellipse or rounded dash near the top-left corner, opacity 0.8.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E2E2E2"/>
    </linearGradient>
  </defs>
  <rect x="12" y="22" width="232" height="222" rx="48" fill="#8C8C8C"/>          <!-- lip -->
  <rect x="12" y="12" width="232" height="212" rx="48" fill="url(#body)"/>      <!-- body -->
</svg>
```

## resvg notes
- Supported: shapes, paths, linear and radial gradients, opacity, clipPath, mask, `feGaussianBlur`, `feOffset`,
  `feDropShadow`, `<text>` with installed or passed fonts.
- Not supported: `foreignObject`, CSS animations, external web fonts. Pass fonts with `--font-dir`.
- Leave transparent margin for blurs and shadows inside the viewBox, or they get clipped.
- Keep coordinates on whole or half pixels at the main export size for crisp edges.

## Logos in SVG
- Wordmarks use a real font (OFL/licensed). Convert text to paths for the final master if the font can't ship.
- Build from AI concepts: trace with `post.py vectorize` for a starting point, then simplify by hand (few nodes,
  clean curves). Or redraw directly from the concept.
- Deliver variants: full color, single color (black and white), on dark, on light. Add a clear-space note.
