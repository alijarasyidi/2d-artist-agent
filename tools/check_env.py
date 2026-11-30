"""Check that this machine can run the 2d-artist agent. Standard library only, so it runs with any Python 3.

  python tools\\check_env.py            (or .venv\\Scripts\\python tools\\check_env.py)

Exit code 0 = all REQUIRED items OK, 1 = something required is missing.
When something is missing it prints an "ACTION NEEDED" block: relay it to the user verbatim -
the agent must not install system apps on its own.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188").rstrip("/")
CKPT = "DreamShaperXL_Lightning-SFW.safetensors"
VENV_PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

results: list[tuple[str, str, str, str]] = []  # (level, name, status, fix)


def add(level, name, ok, detail="", fix=""):
    results.append((level, name, ("OK " if ok else "MISSING ") + detail, "" if ok else fix))
    return ok


def get(path):
    with urllib.request.urlopen(URL + path, timeout=5) as r:
        return json.loads(r.read())


def combo(info, node, field):
    if node not in info:
        return None
    inputs = info[node]["input"]
    spec = inputs.get("required", {}).get(field) or inputs.get("optional", {}).get(field) or [[]]
    return spec[0] if isinstance(spec[0], list) else (spec[1] if len(spec) > 1 else {}).get("options", [])


def main():
    # --- agent python env
    if VENV_PY.exists():
        r = subprocess.run([str(VENV_PY), "-c", "import PIL, resvg_py, vtracer; print(PIL.__version__)"],
                           capture_output=True, text=True)
        add("REQUIRED", "agent venv (.venv: pillow, resvg-py, vtracer)", r.returncode == 0,
            f"Pillow {r.stdout.strip()}" if r.returncode == 0 else r.stderr.strip().splitlines()[-1:][0] if r.stderr else "",
            "AGENT CAN FIX: .venv\\Scripts\\pip install -r requirements.txt")
    else:
        add("REQUIRED", "agent venv (.venv)", False, "",
            "AGENT CAN FIX: python -m venv .venv && .venv\\Scripts\\pip install -r requirements.txt  (needs Python 3.10+)")

    # --- ComfyUI
    try:
        stats = get("/system_stats")
        dev = (stats.get("devices") or [{}])[0]
        add("REQUIRED", "ComfyUI server", True,
            f"{URL} v{stats.get('system', {}).get('comfyui_version', '?')} | {dev.get('name', '?')} "
            f"{dev.get('vram_total', 0) / 2**30:.1f} GB VRAM")
        up = True
    except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
        add("REQUIRED", "ComfyUI server", False, f"not reachable at {URL}",
            "USER: open the ComfyUI Desktop app and wait for the node canvas (then re-run this check). "
            "Not installed? Get ComfyUI Desktop from https://www.comfy.org/download")
        up = False

    if up:
        info = {}
        for node in ("CheckpointLoaderSimple", "BiRefNetRMBG", "UpscaleModelLoader"):
            try:
                info.update(get(f"/object_info/{node}"))
            except (urllib.error.URLError, OSError):
                pass
        ckpts = combo(info, "CheckpointLoaderSimple", "ckpt_name") or []
        add("REQUIRED", f"checkpoint {CKPT}", CKPT in ckpts, "",
            "USER (or agent with permission): download "
            "https://huggingface.co/Lykon/dreamshaper-xl-lightning/resolve/main/DreamShaperXL_Lightning-SFW.safetensors "
            "into ComfyUI's models\\checkpoints folder (~7 GB), then press R in ComfyUI to refresh")
        add("REQUIRED", "background removal node (ComfyUI-RMBG / BiRefNet)", "BiRefNetRMBG" in info, "",
            "USER: in ComfyUI open Manager > Custom Nodes > install 'ComfyUI-RMBG' (1038lab), restart ComfyUI. "
            "It needs the Python packages timm + opencv-python in ComfyUI's environment. "
            "See knowledge/setup.md 'Background removal'")
        ups = combo(info, "UpscaleModelLoader", "model_name") or []
        add("OPTIONAL", "upscale model", bool(ups), ", ".join(ups),
            "Only needed for large marketing art. See knowledge/setup.md 'Upscaler (optional)'")

    # --- command line tools
    ff = shutil.which("ffmpeg")
    add("RECOMMENDED", "ffmpeg (animatics, GIF/MP4 previews, video frames)", bool(ff), ff or "",
        "USER: choco install ffmpeg   (or: winget install Gyan.FFmpeg.Essentials), then reopen the terminal")
    pq = shutil.which("pngquant")
    add("RECOMMENDED", "pngquant (shrinks PNG deliverables 50-70%)", bool(pq), pq or "",
        "USER: choco install pngquant   (or download from https://pngquant.org and add the folder to PATH)")

    # --- report
    width = max(len(n) for _, n, _, _ in results)
    for level, name, status, _ in results:
        print(f"[{level:<11}] {name:<{width}}  {status}")
    todo = [(lvl, n, fix) for lvl, n, s, fix in results if fix]
    if todo:
        print("\nACTION NEEDED - tell the user:")
        for lvl, n, fix in todo:
            print(f"  - ({lvl}) {n}: {fix}")
    required_missing = any(lvl == "REQUIRED" for lvl, _, _ in todo)
    print("\nRESULT:", "blocked - fix REQUIRED items first" if required_missing else "ready")
    sys.exit(1 if required_missing else 0)


if __name__ == "__main__":
    main()
