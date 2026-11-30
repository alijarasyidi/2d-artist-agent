# Playbook: concept art and exploration

Goal: help the user decide quickly. Breadth first, then depth.

## Procedure
1. **Frame the question:** what's being decided (style? character design? palette? a screen layout?). Write 3–5
   distinct directions as one-line prompts that differ on the axis being decided and keep everything else the same.
2. **Breadth:** `gen --preset concept --n 4` per direction (or `icon`/`character` presets for asset-level
   concepts). Make one sheet per direction plus a combined "best of" sheet.
3. **Select:** show 3–6 options with a one-line rationale each. Ask the user to pick or combine.
4. **Depth:** refine the pick with a fixed seed + prompt tweaks, or img2img at denoise 0.35–0.5 from the pick.
   Combine elements by rough collage in Pillow/SVG, then img2img at about 0.5 to unify.
5. **Lock:** once approved, write the decision into `projects/<name>/project.md` (style string, palette,
   do/don't) and add a project preset so production stays on-style.

## Moodboards and style tiles
- A moodboard is a contact sheet of references with labels (`post.py sheet refs/*.png --bg light`). Only use
  references the user supplied or that are clearly licensed, and say which qualities to take from each.
- A style tile is one SVG page with palette swatches (hex labels), typography sample, a tile/button/panel sample,
  and one or two icons. It's often more useful than a moodboard for UI-heavy games.

## Palette exploration
Render the same SVG mock-up with alternative palettes (swap the fill values) and compare on one sheet. That's faster
and more faithful than regenerating art per palette.
