# Post-processing and exports

## `tools/post.py` cheatsheet
| Task | Command |
|---|---|
| Inspect alpha, size, bbox | `post.py info work/x.png` |
| Remove empty margins | `post.py trim work/x.png --pad 8` |
| Uniform icon canvas | `post.py fit work/*.png --size 512 --margin 0.06 --out-dir work/fit` |
| Size ladder | `post.py resize work/fit/*.png --sizes 512,256,128 --out-dir deliverables/icons` |
| Kill alpha (App Store icon, JPG art) | `post.py flatten icon.png --bg "#14182B"` (add `--jpg` for JPEG) |
| Tint check | `post.py tint base.png --colors "#34C77B,#FFC93C,#FF5C6C" --overlay gloss.png` |
| Compress PNGs | `post.py quantize deliverables/icons/*.png` (in place) |
| Review sheet | `post.py sheet work/2026-11-30/*.png --out work/sheet.png --bg dark` |
| SVG to PNG | `post.py svg source/svg/tile.svg --width 256,512 --out-dir work/svg` |
| Raster to SVG | `post.py vectorize logo_concept.png --out logo_trace.svg` |

The tools expand `*` globs themselves, so they work in PowerShell too.

## Export conventions
- **Format:** PNG-32 (RGBA) for sprites; PNG-24 or JPG (no alpha) for store graphics that forbid alpha.
- **Padding:** keep 4–8 px of transparent margin around sprites (texture filtering and atlas bleed). `fit` and
  `trim --pad` handle this.
- **Scale:** export at 2× the reference display size. Keep a 1024 master in `work/`.
- **Naming:** `<category>_<name>[_<state>][_<size>].png`, lowercase-hyphenated, e.g. `ui_tile-base_256.png`,
  `icon_star-filled_128.png`. No spaces.
- **Compress last** (pngquant strips metadata). Keep the unquantized master if more edits may follow.

## pngquant guidance
- Default quality `70-95`. It usually cuts size 50–70% with no visible change on toon art.
- Smooth large gradients (backgrounds, glossy panels) may band. If `quantize` reports "can't reach quality",
  keep the original or use `--quality 85-100`.
- Always compare before and after on the contact sheet for gradient-heavy assets.

## ffmpeg recipes
Run in the folder with the frames. Number frames `f_0001.png`, `f_0002.png`, …

```bash
# PNG frames -> MP4 (H.264, plays everywhere; yuv420p needs even dimensions)
ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" out.mp4

# PNG frames -> high-quality GIF (palette pass)
ffmpeg -framerate 20 -i f_%04d.png -vf "fps=20,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=1[p];[b][p]paletteuse" out.gif

# Still image -> 6 s slow zoom (simple marketing motion), 1080x1920 vertical
ffmpeg -loop 1 -i keyart.png -vf "scale=2160:-1,zoompan=z='min(zoom+0.0008,1.15)':d=180:s=1080x1920:fps=30" -t 6 -c:v libx264 -pix_fmt yuv420p zoom.mp4

# Fit any video into a 1080x1920 vertical canvas with a background color
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x14182B" -c:a copy vertical.mp4

# Pull frames from a gameplay capture (1 per second) for screenshots/reference
ffmpeg -i capture.mp4 -vf fps=1 frames/cap_%04d.png

# Sprite animation strip (8 frames in a row) from frames
ffmpeg -i f_%04d.png -vf "tile=8x1" -frames:v 1 strip.png

# WebM with alpha (for web previews of transparent animations)
ffmpeg -framerate 30 -i f_%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 out.webm
```

## Hand-off note (put next to every delivery)
`deliverables/<category>/<asset>.md`, or one `README.md` per batch:
asset name, files and sizes, intended display size, 9-slice borders, tint colors, text spec (font, weight, size,
color) for live text, source file path, seed and prompt (from `generations.jsonl`) or the SVG source.
