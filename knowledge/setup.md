# Setup and dependencies

`tools/check_env.py` checks everything below. When an item is missing, tell the user the exact fix and wait.
Items marked **agent can fix** are local to this repo, so you may do them yourself.

## This machine (as set up on 2026-11-30)
| Thing | Value |
|---|---|
| GPU | RTX 3050 Laptop, **4 GB VRAM**, 16 GB RAM. SDXL runs through ComfyUI's dynamic VRAM offload, about 30 s per 1024² image |
| ComfyUI | Comfy Desktop app. Server on `http://127.0.0.1:8188` while the app is open |
| ComfyUI install | `C:\Users\alija\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI` |
| ComfyUI shared folders (used by the app) | `C:\Users\alija\AppData\Local\Comfy-Desktop\ComfyUI-Shared\{models,input,output}` |
| Checkpoint | `DreamShaperXL_Lightning-SFW.safetensors` (in the install's `models\checkpoints`) |
| Background removal | ComfyUI-RMBG node pack, model `BiRefNet-general` (in the install's `models\RMBG\BiRefNet`) |
| ffmpeg / pngquant | on PATH (`C:\ProgramData\chocolatey\bin\ffmpeg.exe`, `C:\Misc\pngquant\pngquant.exe`) |
| Agent Python | `.venv` (Python 3.12) with `requirements.txt`: pillow, resvg-py, vtracer |

## Required
### ComfyUI server
- **User:** open the ComfyUI Desktop app and wait for the node canvas. The agent talks to it over HTTP, so the app
  must stay open while you generate.
- Another port or machine: set `COMFY_URL`, e.g. `COMFY_URL=http://127.0.0.1:8000`.
- Not installed: ComfyUI Desktop from https://www.comfy.org/download (NVIDIA build).

### Checkpoint: DreamShaper XL Lightning
- URL: https://huggingface.co/Lykon/dreamshaper-xl-lightning/resolve/main/DreamShaperXL_Lightning-SFW.safetensors (~7 GB, openrail++).
- Put it in ComfyUI's `models\checkpoints`. In Comfy Desktop the default is `ComfyUI-Shared\models\checkpoints`.
  Press **R** in ComfyUI to refresh the model lists.
- The agent may download it only after the user agrees. It's 7 GB.

### Background removal: ComfyUI-RMBG + BiRefNet
- **User:** ComfyUI → Manager → Custom Nodes Manager → search "ComfyUI-RMBG" (by 1038lab) → Install → restart.
- Its full requirements.txt is heavy (GroundingDINO, SAM, onnxruntime). The BiRefNet node only needs `timm` and
  `opencv-python` in ComfyUI's own venv. On this machine those were installed with:
  `<install>\standalone-env\uv.exe pip install --python <install>\ComfyUI\.venv\Scripts\python.exe timm opencv-python`
  (run with `--dry-run` first to confirm torch is untouched). The pack's SAM or Segment nodes then log
  "Error loading ...". That's harmless.
- Model weights download on first use into the install's `models\RMBG\BiRefNet` (885 MB per variant).
  The node uses that exact folder, so don't move it.

### Agent venv (agent can fix)
`python -m venv .venv` then `.venv/Scripts/pip install -r requirements.txt`. Needs Python 3.10+ (system Python 3.12 is installed).

## Recommended
### pngquant
Lossy PNG compression for deliverables, typically 50–70% smaller with alpha kept.
**User:** `choco install pngquant`, or download from https://pngquant.org and add the folder to PATH. Reopen the terminal afterward.

### ffmpeg
For animatics, GIF/MP4 previews and pulling frames from gameplay captures.
**User:** `choco install ffmpeg` or `winget install Gyan.FFmpeg.Essentials`.

## Optional
### Upscaler (large marketing art)
Without it, `post.py resize` (Lanczos) covers enlargements up to ~1.5×.
Recommended model: **RealESRGAN_x4plus_anime_6B** (BSD-3, good on flat/toon art) or **RealESRGAN_x4plus** (photographic).
From https://github.com/xinntao/Real-ESRGAN/releases, put the `.pth` file into ComfyUI's `models\upscale_models` and press R.
Avoid **4x-UltraSharp**: it's CC BY-NC-SA, which rules out commercial use.

### Fonts for SVG text
Download OFL fonts (e.g. Fredoka) from Google Fonts into `projects/<name>/fonts/` and pass
`--font-dir projects/<name>/fonts` to `post.py svg`.

## Headless ComfyUI (testing or automation only)
When the Desktop app is closed and the user wants you to generate anyway, start a headless server that uses the same
folders. Run it from the install root `C:\Users\alija\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI`:

```
ComfyUI\.venv\Scripts\python.exe -s ComfyUI\main.py --port 8199 --listen 127.0.0.1 --disable-auto-launch ^
  --extra-model-paths-config "C:\Users\alija\AppData\Roaming\Comfy Desktop\instance-model-paths\inst-1796027723870.yaml" ^
  --input-directory C:\Users\alija\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input ^
  --output-directory C:\Users\alija\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output
```
Then use `COMFY_URL=http://127.0.0.1:8199`. **Kill it when done**: find the PID listening on 8199 *and* its parent
`python.exe` (the venv launcher spawns a child). Don't run it alongside the Desktop app; both would compete for 4 GB of VRAM.

## New machine checklist
1. ComfyUI Desktop + checkpoint + ComfyUI-RMBG (above). 2. Python 3.10+ → `.venv`.
3. ffmpeg, pngquant. 4. Update the "This machine" table. 5. `tools/check_env.py` shows RESULT: ready.
