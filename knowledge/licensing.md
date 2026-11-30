# Licensing (commercial-safe defaults)

Projects ship commercially. Use only what's below, or check a new item's license before using it.

| Item | License | OK for commercial output? |
|---|---|---|
| DreamShaper XL Lightning (SDXL fine-tune) | CreativeML OpenRAIL++-M | Yes. Follow its use restrictions (no illegal or harmful content) |
| BiRefNet weights (background removal) | MIT (ZhengPeng7/BiRefNet) | Yes |
| ComfyUI, ComfyUI-RMBG | GPL-3.0 (tools) | Yes. Tool licenses don't apply to the images they produce |
| RealESRGAN x4plus / anime_6B (optional upscaler) | BSD-3 | Yes |
| resvg, vtracer, Pillow, pngquant, ffmpeg | permissive / GPL tools | Yes, for processing |
| Google Fonts such as Fredoka, Nunito, Baloo 2 | SIL OFL | Yes. Can be embedded; don't sell the font itself |

## Avoid
- **RMBG-2.0 (BRIA)**: CC BY-NC 4.0, non-commercial.
- **4x-UltraSharp** and other CC BY-NC upscalers.
- Civitai models or LoRAs without an explicit commercial-use permission. Check each model page's license.
- Fonts from "free font" sites without a clear license.

## Content rules
- Don't reproduce or imitate existing games' characters, logos, UI or trademarks, even when a GDD names a game
  as a reference. References describe qualities (approachability, polish), not looks to copy.
- Don't use artist names or studio names in prompts.
- AI-generated images may not be copyrightable in some jurisdictions. For **logos and trademarks**, the final
  mark should be human-refined vector work, which makes it ownable. Flag this to the user for brand assets.
- Keep `generations.jsonl` (provenance: model, prompt, seed) with the project.
