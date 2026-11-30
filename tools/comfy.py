"""Drive the local ComfyUI server for the 2d-artist agent.

Commands
  status                         server, GPU, models, nodes, queue
  presets [--project P]          list prompt presets (tools/presets.json + projects/P/presets.json)
  gen --prompt SUBJECT ...       txt2img or img2img (--init), optional background removal
  rmbg IMAGE...                  background removal on existing images
  upscale IMAGE... --scale 2     model upscale (needs a model in models/upscale_models)

Run from the repo root with the agent venv:
  .venv\\Scripts\\python tools\\comfy.py gen --project my-game --preset icon --prompt "a gold star" --n 4

Server URL: env COMFY_URL (default http://127.0.0.1:8188, the ComfyUI Desktop app).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188").rstrip("/")
CLIENT_ID = uuid.uuid4().hex
RMBG_NODE = "BiRefNetRMBG"
NOT_RUNNING = (
    f"ComfyUI is not reachable at {URL}.\n"
    "  Tell the user: open the ComfyUI Desktop app and wait until the node canvas is visible, then retry.\n"
    "  (If ComfyUI runs on another port, set COMFY_URL, e.g. COMFY_URL=http://127.0.0.1:8000.)"
)


def die(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


# ---------------------------------------------------------------- HTTP

def request(path, data=None, headers=None, raw=False, timeout=120):
    req = urllib.request.Request(URL + path, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            die(f"HTTP {e.code} on {path}: {prompt_error(json.loads(text))}")
        except ValueError:
            die(f"HTTP {e.code} on {path}: {text[:800]}")
    except (urllib.error.URLError, ConnectionError, TimeoutError):
        die(NOT_RUNNING)
    return body if raw else json.loads(body)


def prompt_error(j: dict) -> str:
    err = j.get("error")
    lines = [err.get("message", "") if isinstance(err, dict) else str(err or "")]
    for nid, ne in (j.get("node_errors") or {}).items():
        for e in ne.get("errors", []):
            lines.append(f"node {nid} ({ne.get('class_type')}): {e.get('message')} {e.get('details', '')}".strip())
    return "\n  ".join(x for x in lines if x)


def node_options(node: str, field: str) -> list | None:
    """Combo options for a node input, or None if the node isn't installed."""
    info = request(f"/object_info/{node}")
    if node not in info:
        return None
    inputs = info[node]["input"]
    spec = inputs.get("required", {}).get(field) or inputs.get("optional", {}).get(field)
    if not spec:
        return []
    if isinstance(spec[0], list):
        return spec[0]
    return (spec[1] if len(spec) > 1 else {}).get("options", [])


def upload(path: Path) -> str:
    """Upload an image to ComfyUI's input folder (alpha flattened onto white). Returns the LoadImage name."""
    im = Image.open(path)
    im.load()
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    else:
        im = im.convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    data = buf.getvalue()
    name = f"agent_{hashlib.sha1(data).hexdigest()[:12]}.png"
    boundary = uuid.uuid4().hex
    body = b"".join([
        f'--{boundary}\r\nContent-Disposition: form-data; name="type"\r\n\r\ninput\r\n'.encode(),
        f'--{boundary}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n'.encode(),
        f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
        f"Content-Type: image/png\r\n\r\n".encode() + data + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    r = request("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    return f"{r['subfolder']}/{r['name']}" if r.get("subfolder") else r["name"]


def run(graph: dict, timeout: int = 900) -> tuple[dict, float]:
    body = json.dumps({"prompt": graph, "client_id": CLIENT_ID}).encode()
    pid = request("/prompt", body, {"Content-Type": "application/json"})["prompt_id"]
    t0 = time.time()
    while True:
        hist = request(f"/history/{pid}")
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                msgs = [m[1] for m in st.get("messages", []) if m[0] == "execution_error"]
                detail = "; ".join(f"{m.get('node_type')}: {str(m.get('exception_message', '')).strip()}" for m in msgs)
                die(f"ComfyUI run failed: {detail or json.dumps(st)[:800]}")
            if st.get("completed"):
                return hist[pid]["outputs"], time.time() - t0
        if time.time() - t0 > timeout:
            die(f"Timed out after {timeout}s waiting for prompt {pid}. Is the ComfyUI queue busy with other jobs?")
        time.sleep(1)


def fetch(img: dict) -> bytes:
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img.get("type", "output")})
    return request(f"/view?{q}", raw=True)


def harden_alpha(data: bytes, lo: int = 8, hi: int = 240) -> bytes:
    """BiRefNet's soft mask tops out near alpha 250, leaving sprite interiors ~2% see-through.
    Remap alpha so <=lo is fully clear, >=hi fully opaque, keeping the soft edge in between."""
    im = Image.open(io.BytesIO(data))
    im.load()
    if im.mode != "RGBA":
        return data
    lut = [0 if v <= lo else 255 if v >= hi else round((v - lo) * 255 / (hi - lo)) for v in range(256)]
    im.putalpha(im.getchannel("A").point(lut))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


# ---------------------------------------------------------------- presets

def load_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def project_dir(project: str | None) -> Path | None:
    if not project:
        return None
    d = ROOT / "projects" / project
    if not d.is_dir():
        die(f"Unknown project '{project}'. Existing: {', '.join(p.name for p in (ROOT / 'projects').iterdir() if p.is_dir() and not p.name.startswith('_'))}")
    return d


def resolve(a) -> dict:
    """Merge: tools/presets.json _defaults <- base preset <- project preset <- CLI flags."""
    base = load_json(ROOT / "tools" / "presets.json")
    pdir = project_dir(a.project)
    proj = load_json(pdir / "presets.json") if pdir else {}
    proj_presets = proj.get("presets", {})

    cfg = dict(base.get("_defaults", {}))
    negatives = [cfg.pop("negative", "")]
    if a.preset:
        if a.preset not in base and a.preset not in proj_presets:
            names = sorted({k for k in base if not k.startswith("_")} | set(proj_presets))
            die(f"Unknown preset '{a.preset}'. Available: {', '.join(names)}")
        chain = []
        pp = proj_presets.get(a.preset, {})
        parent = pp.get("extends", a.preset if a.preset in base else None)
        if parent:
            chain.append(base[parent])
        chain.append({k: v for k, v in pp.items() if k != "extends"})
        for layer in chain:
            layer = dict(layer)
            negatives.append(layer.pop("negative", ""))
            cfg.update(layer)
    negatives += [proj.get("negative", ""), a.negative or ""]

    style = proj.get("style", "")
    template = cfg.pop("template", "{subject}")
    prompt = template.replace("{subject}", a.prompt).replace("{style}", style)
    if style and "{style}" not in template:
        prompt += ", " + style
    cfg.pop("note", None)
    cfg["prompt"] = re.sub(r"(,\s*)+", ", ", prompt).strip(" ,")
    cfg["negative"] = ", ".join(n.strip(" ,") for n in negatives if n and n.strip(" ,"))
    for key in ("width", "height", "steps", "cfg", "sampler", "scheduler", "ckpt", "denoise", "rmbg_model"):
        v = getattr(a, key, None)
        if v is not None:
            cfg[key] = v
    if a.transparent is not None:
        cfg["transparent"] = a.transparent
    cfg.setdefault("rmbg_model", "BiRefNet-general")
    cfg.setdefault("denoise", 1.0)
    if a.init and getattr(a, "denoise", None) is None:
        cfg["denoise"] = 0.55
    return cfg


# ---------------------------------------------------------------- graphs

def rmbg_node(image_ref, model):
    return {"class_type": RMBG_NODE, "inputs": {
        "image": image_ref, "model": model, "sensitivity": 1.0, "mask_blur": 0, "mask_offset": 0,
        "invert_output": False, "refine_foreground": False, "unload_model": True,
        "background": "Alpha", "background_color": "#222222"}}


def gen_graph(c: dict, seed: int, init_name: str | None) -> dict:
    g = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": c["ckpt"]}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": c["prompt"], "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": c["negative"], "clip": ["1", 1]}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": c["steps"], "cfg": c["cfg"], "sampler_name": c["sampler"], "scheduler": c["scheduler"],
            "denoise": c["denoise"], "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "8": {"class_type": "PreviewImage", "inputs": {"images": ["6", 0]}},
    }
    if init_name:
        g["10"] = {"class_type": "LoadImage", "inputs": {"image": init_name}}
        g["11"] = {"class_type": "ImageScale", "inputs": {"image": ["10", 0], "upscale_method": "lanczos",
                                                          "width": c["width"], "height": c["height"], "crop": "center"}}
        g["4"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["11", 0], "vae": ["1", 2]}}
    else:
        g["4"] = {"class_type": "EmptyLatentImage", "inputs": {"width": c["width"], "height": c["height"], "batch_size": 1}}
    if c.get("transparent"):
        g["7"] = rmbg_node(["6", 0], c["rmbg_model"])
        g["9"] = {"class_type": "PreviewImage", "inputs": {"images": ["7", 0]}}
    return g


# ---------------------------------------------------------------- helpers

def slug(text: str, n: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:n].rstrip("-") or "image"


def out_dir(a) -> Path:
    if a.out:
        d = Path(a.out)
    else:
        base = (ROOT / "projects" / a.project / "work") if getattr(a, "project", None) else (ROOT / "work")
        d = base / dt.date.today().isoformat()
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(d: Path, entry: dict):
    with open(d / "generations.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def require_rmbg():
    if node_options(RMBG_NODE, "model") is None:
        die("Background removal node (BiRefNetRMBG from ComfyUI-RMBG) is not installed in ComfyUI.\n"
            "  Tell the user to install it - see knowledge/setup.md 'Background removal'.")


# ---------------------------------------------------------------- commands

def cmd_status(a):
    stats = request("/system_stats")
    sysinfo = stats.get("system", {})
    print(f"ComfyUI {sysinfo.get('comfyui_version', '?')} at {URL}")
    for d in stats.get("devices", []):
        print(f"  GPU: {d.get('name')}  VRAM {d.get('vram_total', 0) / 2**30:.1f} GB total, {d.get('vram_free', 0) / 2**30:.1f} GB free")
    print(f"  checkpoints:    {node_options('CheckpointLoaderSimple', 'ckpt_name')}")
    rm = node_options(RMBG_NODE, "model")
    print(f"  background rm:  {'installed' if rm is not None else 'MISSING (ComfyUI-RMBG)'}")
    print(f"  upscale models: {node_options('UpscaleModelLoader', 'model_name') or 'none (optional)'}")
    q = request("/queue")
    print(f"  queue: {len(q.get('queue_running', []))} running, {len(q.get('queue_pending', []))} pending")


def cmd_presets(a):
    base = load_json(ROOT / "tools" / "presets.json")
    pdir = project_dir(a.project)
    proj = load_json(pdir / "presets.json") if pdir else {}
    dflt = base.get("_defaults", {})
    print("Base presets (tools/presets.json):")
    for k, v in base.items():
        if not k.startswith("_"):
            size = f"{v.get('width', dflt.get('width'))}x{v.get('height', dflt.get('height'))}"
            print(f"  {k:<19} {size:<9} transparent={str(v.get('transparent', dflt.get('transparent', False))):<5}  {v.get('note', '')}")
    if proj:
        print(f"\nProject '{a.project}' style: {proj.get('style', '')}")
        for k, v in proj.get("presets", {}).items():
            print(f"  {k:<16} extends={v.get('extends', k)}  {v.get('note', '')}")


def cmd_gen(a):
    c = resolve(a)
    if a.dry_run:
        print(json.dumps(c, indent=2))
        return
    ckpts = node_options("CheckpointLoaderSimple", "ckpt_name") or []
    if c["ckpt"] not in ckpts:
        die(f"Checkpoint '{c['ckpt']}' not found in ComfyUI. Available: {ckpts}\n  See knowledge/setup.md to install it.")
    if c.get("transparent"):
        require_rmbg()
    d = out_dir(a)
    init_name = upload(Path(a.init)) if a.init else None
    name = a.name or slug(a.prompt)
    seeds = [a.seed + i for i in range(a.n)] if a.seed is not None else [random.randrange(2**31) for _ in range(a.n)]
    made = []
    for s in seeds:
        outs, secs = run(gen_graph(c, s, init_name))
        stem = f"{name}_s{s}"
        raw = d / (f"{stem}_raw.png" if c.get("transparent") else f"{stem}.png")
        raw.write_bytes(fetch(outs["8"]["images"][0]))
        main = raw
        if c.get("transparent"):
            main = d / f"{stem}.png"
            main.write_bytes(harden_alpha(fetch(outs["9"]["images"][0])))
        made.append(main)
        log(d, {"time": dt.datetime.now().isoformat(timespec="seconds"), "file": main.name, "raw": raw.name,
                "project": a.project, "preset": a.preset, "seed": s, "seconds": round(secs, 1),
                "init": a.init, **{k: c[k] for k in ("prompt", "negative", "width", "height", "steps", "cfg",
                                                      "sampler", "scheduler", "denoise", "ckpt", "transparent")}})
        print(f"{rel(main)}  (seed {s}, {secs:.0f}s)", flush=True)
    if len(made) > 1:
        files = " ".join(rel(m) for m in made)
        print(f"Review: .venv/Scripts/python tools/post.py sheet {files} --out {rel(d / f'{name}_sheet.png')} --bg dark")


def cmd_rmbg(a):
    require_rmbg()
    for p in map(Path, a.images):
        g = {"1": {"class_type": "LoadImage", "inputs": {"image": upload(p)}},
             "2": rmbg_node(["1", 0], a.model),
             "3": {"class_type": "PreviewImage", "inputs": {"images": ["2", 0]}}}
        outs, secs = run(g)
        dst = (Path(a.out) if a.out else p.parent) / f"{p.stem}_cut.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(harden_alpha(fetch(outs["3"]["images"][0])))
        print(f"{rel(dst)}  ({secs:.0f}s)")


def cmd_upscale(a):
    models = node_options("UpscaleModelLoader", "model_name") or []
    if not models:
        die("No upscale model installed in ComfyUI.\n  Tell the user - see knowledge/setup.md 'Upscaler (optional)'.\n"
            "  Fallback for modest enlargements: post.py resize (Lanczos).")
    model = a.model or next((m for m in models if "anime" in m.lower()), models[0])
    for p in map(Path, a.images):
        src = Image.open(p)
        src.load()
        g = {"1": {"class_type": "LoadImage", "inputs": {"image": upload(p)}},
             "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": model}},
             "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
             "4": {"class_type": "PreviewImage", "inputs": {"images": ["3", 0]}}}
        outs, secs = run(g)
        up = Image.open(io.BytesIO(fetch(outs["4"]["images"][0]))).convert("RGB")
        size = (round(src.width * a.scale), round(src.height * a.scale))
        up = up.resize(size, Image.LANCZOS)
        if src.mode in ("RGBA", "LA") or (src.mode == "P" and "transparency" in src.info):
            up.putalpha(src.convert("RGBA").getchannel("A").resize(size, Image.LANCZOS))
        dst = (Path(a.out) if a.out else p.parent) / f"{p.stem}_x{a.scale:g}.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        up.save(dst)
        print(f"{rel(dst)}  {size[0]}x{size[1]} via {model} ({secs:.0f}s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="server, GPU, models, queue").set_defaults(fn=cmd_status)

    p = sub.add_parser("presets", help="list presets")
    p.add_argument("--project")
    p.set_defaults(fn=cmd_presets)

    p = sub.add_parser("gen", help="generate images")
    p.add_argument("--prompt", "-p", required=True, help="the subject; inserted into the preset template")
    p.add_argument("--preset", help="preset name (see `presets`)")
    p.add_argument("--project", help="projects/<name> for style + presets + default output folder")
    p.add_argument("--negative", help="extra negative terms (appended)")
    p.add_argument("--n", type=int, default=1, help="number of images (sequential seeds)")
    p.add_argument("--seed", type=int, help="first seed (default random)")
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--steps", type=int)
    p.add_argument("--cfg", type=float)
    p.add_argument("--sampler")
    p.add_argument("--scheduler")
    p.add_argument("--ckpt")
    p.add_argument("--init", help="init image for img2img (alpha flattened onto white)")
    p.add_argument("--denoise", type=float, help="img2img strength 0-1 (default 0.55 with --init)")
    p.add_argument("--transparent", dest="transparent", action="store_true", default=None)
    p.add_argument("--opaque", dest="transparent", action="store_false")
    p.add_argument("--rmbg-model", dest="rmbg_model", help="BiRefNet-general (default), Lucida, BiRefNet_toonout, ...")
    p.add_argument("--name", help="file name stem (default: slug of prompt)")
    p.add_argument("--out", help="output folder (default projects/<project>/work/<date>)")
    p.add_argument("--dry-run", action="store_true", help="print the resolved prompt/settings, don't generate")
    p.set_defaults(fn=cmd_gen)

    p = sub.add_parser("rmbg", help="remove background from images")
    p.add_argument("images", nargs="+")
    p.add_argument("--model", default="BiRefNet-general")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_rmbg)

    p = sub.add_parser("upscale", help="upscale images with an upscale model")
    p.add_argument("images", nargs="+")
    p.add_argument("--scale", type=float, default=2.0)
    p.add_argument("--model")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_upscale)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
