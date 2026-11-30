# Playbook: marketing assets

## Principle
Marketing must represent the real game. For hybrid-casual tests, creatives that don't match the actual gameplay
destroy retention. Build creatives from real or faithful mock gameplay (approved assets) and keep generated art
to backgrounds and decoration. Titles and taglines are fonts in SVG compositing, never generated.

## Common outputs (verify current platform specs before final export)
| Output | Size | Notes |
|---|---|---|
| Google Play feature graphic | 1024×500, JPG or 24-bit PNG, **no alpha** | keep key content centered; may be overlaid by a play button |
| Store screenshots, phone portrait | e.g. 1080×1920 (Play); iOS 6.9" 1320×2868 or 1290×2796, 6.5" 1284×2778 | real gameplay plus a caption band; same series style |
| Social square / portrait / story | 1080×1080, 1080×1350, 1080×1920 | |
| Link / landscape banner | 1200×628, 1920×1080 | |
| Video ad / animatic | 1080×1920 (9:16), 1080×1080, 1920×1080; 15–30 s | first 3 s must show the hook |

## Procedure
1. **Brief:** channel, sizes, message (one idea), call to action, variants for A/B (e.g. palette A vs C).
2. **Base art:** `gen --preset marketing` or `marketing-portrait` for backgrounds or key-art scenes, or
   compose approved game assets in SVG (often better for puzzle games: big tiles, an equation, a payoff).
3. **Compose:** an SVG layout embedding PNGs (`<image href="...">` with paths relative to the SVG file) plus text in
   the project font. Render with `post.py svg --width <final width> --font-dir projects/<name>/fonts`.
4. **Enlarge** generated art: `comfy.py upscale` if an upscale model exists, otherwise generate near size and
   `resize` (≤1.5×).
5. **Motion:** render frames (SVG per frame, or Pillow), then ffmpeg (`post-processing.md`). Keep safe areas clear
   of platform UI (top ~250 px and bottom ~350 px on 9:16).
6. **QA:** text legible on a phone at 50% zoom, brand colors correct, no alpha where forbidden, file-size limits.

## Animatic (hook) structure for a puzzle game
1. 0–3 s: board with an obvious move, a finger drags it, and the equation appears.
2. 3–10 s: a chain of merges, numbers climbing toward the target.
3. 10–15 s: exact target hit, then the celebration burst and stars.
4. End card: logo + "Play now" (live text in SVG).
