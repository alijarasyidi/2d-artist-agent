# Math Merge Match: app icon (approved 2026-12-01)

Motif: blue **7** hero tile fanned over green **+**, yellow **×** and red **−** operator tiles, on the Night Board navy.
Built in SVG (`svg/`, generator `source/build_icon.py`), then polished with ComfyUI img2img (see `knowledge/polish-pass.md`).
No rounded corners or borders are drawn; the OS applies its mask.

| File | Size | Notes |
|---|---|---|
| `icon_stack_ops_1024.png` | 1024×1024 RGB | Master (opaque). |
| `ios/AppIcon-1024.png` | 1024×1024 RGB, **no alpha** | App Store / Xcode single-size icon. |
| `play/play_store_icon_512.png` | 512×512 PNG-32 | Google Play listing (252 KB, limit 1 MB). |
| `android/adaptive/ic_launcher_foreground_432.png` | 432×432 PNG-32 | Adaptive foreground (108 dp @ xxxhdpi). Transparent; motif scaled so every opaque pixel sits inside the 66 dp (264 px) safe circle. |
| `android/adaptive/ic_launcher_background_432.png` | 432×432 RGB | Adaptive background: navy gradient + glow + sparkles (corners are masked off on most launchers). |
| `android/adaptive/ic_launcher_foreground_1024_preview.png` | 1024 | Same foreground at higher resolution, for previews or re-export. |
| `android/legacy/mipmap-*/ic_launcher.png` | 48 / 72 / 96 / 144 / 192 | mdpi → xxxhdpi square launcher icons (pre-Android 8). |
| `mask_preview.png` | — | iOS rounded square + adaptive circle + adaptive squircle at 180/120/60/40 px. |
| `concepts/`, `concepts_*.png`, `stack_ops_*.png` | — | Iteration history (4 concepts, seeds, small-size tests). Not for use. |

Verify against current store docs before release. Not included: Android 13 themed (monochrome) layer, `ic_launcher_round`,
Play feature graphic. Ask if you want them.
