# Polish pass: SVG structure + ComfyUI img2img surface

Flat vector looks "vector". Diffusion output looks painted (bevels, inner glow, rim light, subsurface colour) but
can't hold exact shapes or spelling. The default workflow combines them: **vector locks structure, img2img adds paint.**
Approved by the user on Math Merge Match's splash logo (2026-12-01).

## When to use
Default for any non-tintable art that should look finished and "painted": logos and title treatments, key art,
icons with a glossy look, badges, decorative UI, characters built from shapes, marketing art.

Skip it for: translucent / additive VFX (glows, sparkles, ghost tiles: diffusion flattens alpha, so build depth in SVG with alpha-only shading), tintable or 9-sliced UI primitives (they need a white base + separate gloss, and a repaint breaks
tinting), text specs, and anything that must be geometrically exact (grids, slots).

## Procedure
1. **Build the structure in SVG.** Exact silhouettes, spelling (text as paths from a licensed font), layout, colour
   blocking. Put the depth in the SVG as well: a lit rim, a darker inner band, thick outlines. Diffusion only
   polishes what the init gives it; a flat plate stays flat.
2. **Render the init PNG on a flat background** (plain colour close to the final backdrop), ~1344×896 or another
   ~1.2 MP bucket. Render each deliverable layer separately (logo / background) so they can stay separate.
3. **Repaint:** `comfy.py gen --init init.png --denoise 0.5 --steps 8 --seed N --width 1344 --height 896 -p "<look words>"`.
   Add `--transparent` when the result is a cut-out (BiRefNet).
   - Denoise 0.5 is the sweet spot: polish without shape drift. 0.6 breaks letters ("Merge" came out "Morge").
   - 0.3 is too timid; it mostly just smooths.
   - Run 3 seeds. Pick by looking: spelling intact, outlines kept, cut-out edges clean. Reject any seed where the plate
     blends into the background and the cut-out fails.
4. **Finish:** crop to bbox + padding, QA with `review.md`, deliver to `deliverables/`.

## Prompt words that worked
"glossy casual mobile game title logo, 3D candy bubble letters, polished inner bevel, soft glow, rim light, glossy
highlights, thick outlines, plain royal blue background, high quality game UI art". Name the words only to steer;
never rely on the model to spell them.

## Limits
- Output is ~1.2 MP. For bigger deliverables, plan an upscaler or deliver at that size.
- Seeds vary: a bad "e" can appear in one seed and not another, so always compare several.
- Keep the SVG generator script under `projects/<name>/source/` so geometry tweaks (arch, spacing, outline weight)
  can be re-run and re-repainted.
- Text warping: bend words by warping glyph path points (see `projects/math-merge-match/source/build_splash.py`,
  `word_path(arch=, tilt=)`); measure arch and tilt from the reference by sampling word baselines.
