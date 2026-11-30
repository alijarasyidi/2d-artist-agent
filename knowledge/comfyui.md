# Generating with ComfyUI (`tools/comfy.py`)

`comfy.py` builds the ComfyUI graph itself and talks to the server's HTTP API. You never edit workflow JSON.
It downloads results into the repo (`projects/<name>/work/<date>/` by default) and appends every generation
(prompt, negative, seed, settings, time) to `generations.jsonl` in that folder, so any image can be reproduced.

## Commands
```
.venv/Scripts/python tools/comfy.py status                       # server, VRAM, models, queue
.venv/Scripts/python tools/comfy.py presets --project <name>     # what presets exist
.venv/Scripts/python tools/comfy.py gen --project <name> --preset icon --prompt "a red health potion" --n 4
.venv/Scripts/python tools/comfy.py gen ... --dry-run            # show the final prompt/settings, don't run
.venv/Scripts/python tools/comfy.py gen ... --seed 1234 --n 1    # reproduce / iterate on one seed
.venv/Scripts/python tools/comfy.py gen ... --init sketch.png --denoise 0.5   # img2img
.venv/Scripts/python tools/comfy.py rmbg path/a.png path/b.png [--model Lucida]
.venv/Scripts/python tools/comfy.py upscale art.png --scale 2   # needs an upscale model (optional)
```
- With `transparent: true`, `gen` writes `<name>_s<seed>.png` (cut-out RGBA) **and** `<name>_s<seed>_raw.png` (original).
- `--n` runs sequential seeds (`--seed` + i). One image at a time is right for 4 GB VRAM.
- Outputs are fetched over HTTP, so they don't pile up in ComfyUI's output folder. Uploaded init images go to
  ComfyUI's input folder as `agent_<hash>.png`.

## Presets
The prompt is resolved as: `tools/presets.json` `_defaults` → base preset → project preset
(`projects/<name>/presets.json`, may `extends` a base preset) → CLI flags.
- A template holds `{subject}` (your `--prompt`) and `{style}` (the project's style string).
- Negatives stack: defaults + preset + project + `--negative`.
- Add a project preset when the same kind of asset will be made more than twice. That's how consistency is enforced.

## Model settings: DreamShaper XL Lightning
| Setting | Value | Notes |
|---|---|---|
| steps | 6 (4–8) | more steps don't add quality; they overcook |
| cfg | 2.0 (1.5–2.5) | above 3 gives burnt, oversaturated results |
| sampler / scheduler | dpmpp_sde / karras | |
| resolutions | 1024², 1152×896, 896×1152, 1216×832, 832×1216, 1344×768, 768×1344 | SDXL is trained near 1 MP, so off-bucket sizes give duplicates and distortion |
| img2img denoise | 0.3 keeps the composition and refines the surface; 0.5 restyles while keeping layout; 0.7 loosely guided | with `--init`, raise steps to 8 so the effective step count stays above 4 |

## Background removal (BiRefNet)
- `BiRefNet-general`: default; works on toon and glossy items and removes ground shadows.
- `Lucida`: for glass, glow/VFX, illustration edges. Try it when general cuts too much or too little.
- `BiRefNet_toonout`: anime/cartoon characters.
- Each new model variant downloads 885 MB on first use, so ask before switching on a slow connection.
- For best cut-outs, generate on "plain white background". With white or very light objects, change the template
  background to "plain gray background" or "plain green background".
- Glass and transparent materials come out **opaque**. For see-through glass, paint the transparency in SVG or
  try `Lucida`.
- BiRefNet's mask peaks near alpha 250, not 255, so raw cut-outs are about 2% see-through inside. `comfy.py` hardens
  alpha automatically for `gen` and `rmbg` (≤8 → 0, ≥240 → 255, soft edge kept). Cut-outs made in the ComfyUI UI
  ("Game Icon Starter") don't get this step.

## Timing on this machine
About 30 s per 1024² image including background removal; the first run after a model load takes about 10 s more.
Batches of more than 3: run in the background.

## Troubleshooting
| Symptom | Fix |
|---|---|
| "ComfyUI is not reachable" | Ask the user to open the ComfyUI Desktop app (or see setup.md "Headless ComfyUI") |
| HTTP 400 with node errors | The message names the node and input. Usually a missing model name, so check `status` |
| Very slow or out-of-memory errors | Another big model is loaded, or the user is generating in the UI. Wait for the queue (`status`), keep ≤1.5 MP |
| Timed out waiting | The queue is busy with the user's own jobs. Check `status` and retry later |
| Image has a frame, multiple objects or a scene | Strengthen the template ("single object, centered"), add to `--negative` |
| Burnt or oversaturated | cfg too high or steps above 8 |
| Same composition every time | Expected with a fixed seed. Vary the seed, or change the prompt wording |

## Manual use by the user
The ComfyUI UI has the workflow **"Game Icon Starter"** (Workflows panel, key **W**). It runs the same pipeline as
`comfy.py gen --preset icon` and saves into `ComfyUI-Shared\output\game-assets\`.
