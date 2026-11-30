"""Post-processing for game, app and marketing art (Pillow; pngquant / resvg-py / vtracer where noted).

  info      IMAGE...                          size, mode, alpha coverage, visible bbox
  trim      IMAGE... [--pad 8]                crop to visible pixels, keep a transparent margin
  fit       IMAGE... --size 512 [--margin .06] trim, then center on a square transparent canvas
  resize    IMAGE... --sizes 512,256,128      downscaled copies named <stem>_<size>.png
  flatten   IMAGE... [--bg "#ffffff"] [--jpg] remove alpha (App Store icon, feature graphics)
  tint      IMAGE --colors "#34C77B,#FFC93C" [--overlay gloss.png] [--bg "#14182B"]
                                              preview a white/gray sprite tinted like the engine does
  quantize  IMAGE... [--quality 70-95]        lossy PNG compression with pngquant (keeps alpha)
  sheet     IMAGE... --out sheet.png          contact sheet for review (checker / dark / light / color)
  svg       FILE.svg... --width 512[,1024]    render SVG to PNG (resvg)
  vectorize IMAGE --out mark.svg              raster -> SVG (vtracer) for flat logo marks

Outputs go next to the input unless --out-dir is given. Run: .venv\\Scripts\\python tools\\post.py <cmd> --help
"""
from __future__ import annotations

import argparse
import glob
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def die(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def expand(patterns: list[str]) -> list[Path]:
    """Expand globs ourselves (PowerShell/cmd don't)."""
    out = []
    for p in patterns:
        hits = sorted(glob.glob(p)) if any(ch in p for ch in "*?[") else [p]
        out += [Path(h) for h in hits]
    if not out:
        die(f"no files match {patterns}")
    missing = [str(p) for p in out if not p.exists()]
    if missing:
        die(f"not found: {missing}")
    return out


def dest(src: Path, out_dir: str | None, suffix: str, ext: str = ".png") -> Path:
    d = Path(out_dir) if out_dir else src.parent
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{src.stem}{suffix}{ext}"


def rgba(p: Path) -> Image.Image:
    im = Image.open(p)
    im.load()
    return im.convert("RGBA")


def visible_bbox(im: Image.Image, threshold: int = 8):
    return im.getchannel("A").point(lambda v: 255 if v > threshold else 0).getbbox()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


# ---------------------------------------------------------------- commands

def cmd_info(a):
    for p in expand(a.images):
        im = Image.open(p)
        line = f"{rel(p)}: {im.width}x{im.height} {im.mode} {p.stat().st_size / 1024:.0f} KB"
        if im.mode in ("RGBA", "LA") or "transparency" in im.info:
            alpha = im.convert("RGBA").getchannel("A")
            h = alpha.histogram()
            total = im.width * im.height
            line += (f" | transparent {h[0] / total:.0%}, opaque {h[255] / total:.0%}, "
                     f"semi {(total - h[0] - h[255]) / total:.1%} | visible bbox {visible_bbox(im.convert('RGBA'))}")
        else:
            line += " | no alpha"
        print(line)


def cmd_trim(a):
    for p in expand(a.images):
        im = rgba(p)
        box = visible_bbox(im)
        if not box:
            print(f"{rel(p)}: fully transparent, skipped")
            continue
        crop = im.crop(box)
        out = Image.new("RGBA", (crop.width + 2 * a.pad, crop.height + 2 * a.pad), (0, 0, 0, 0))
        out.paste(crop, (a.pad, a.pad))
        d = dest(p, a.out_dir, "_trim")
        out.save(d)
        print(f"{rel(d)}  {out.width}x{out.height}")


def cmd_fit(a):
    for p in expand(a.images):
        im = rgba(p)
        box = visible_bbox(im)
        if not box:
            print(f"{rel(p)}: fully transparent, skipped")
            continue
        crop = im.crop(box)
        inner = round(a.size * (1 - 2 * a.margin))
        scale = inner / max(crop.size)
        crop = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))), Image.LANCZOS)
        out = Image.new("RGBA", (a.size, a.size), (0, 0, 0, 0))
        out.paste(crop, ((a.size - crop.width) // 2, (a.size - crop.height) // 2))
        d = dest(p, a.out_dir, f"_fit{a.size}")
        out.save(d)
        print(f"{rel(d)}  {a.size}x{a.size} (content {crop.width}x{crop.height})")


def cmd_resize(a):
    sizes = [int(s) for s in a.sizes.split(",")]
    for p in expand(a.images):
        im = Image.open(p)
        im.load()
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
        for s in sizes:
            k = s / max(im.size)
            size = (max(1, round(im.width * k)), max(1, round(im.height * k)))
            d = dest(p, a.out_dir, f"_{s}")
            im.resize(size, Image.LANCZOS).save(d)
            print(f"{rel(d)}  {size[0]}x{size[1]}")


def cmd_flatten(a):
    color = ImageColor.getrgb(a.bg)
    for p in expand(a.images):
        im = rgba(p)
        bg = Image.new("RGB", im.size, color)
        bg.paste(im, mask=im.getchannel("A"))
        if a.jpg:
            d = dest(p, a.out_dir, "_flat", ".jpg")
            bg.save(d, quality=92, subsampling=0)
        else:
            d = dest(p, a.out_dir, "_flat")
            bg.save(d)
        print(f"{rel(d)}  {bg.width}x{bg.height} RGB")


def tint_image(im: Image.Image, color) -> Image.Image:
    """Multiply RGB by color, keep alpha - same as Unity Image.color / SpriteRenderer tint."""
    r, g, b, alpha = im.split()
    cr, cg, cb = color[:3]
    out = Image.merge("RGB", (r.point(lambda v: v * cr // 255), g.point(lambda v: v * cg // 255), b.point(lambda v: v * cb // 255)))
    out.putalpha(alpha)
    return out


def cmd_tint(a):
    src = rgba(Path(a.image))
    overlay = rgba(Path(a.overlay)) if a.overlay else None
    colors = [ImageColor.getrgb(c.strip()) for c in a.colors.split(",")]
    gap = max(16, src.width // 8)
    sheet = Image.new("RGBA", (gap + len(colors) * (src.width + gap), src.height + 2 * gap), ImageColor.getrgb(a.bg) + (255,))
    for i, c in enumerate(colors):
        t = tint_image(src, c)
        if overlay:
            t.alpha_composite(overlay.resize(t.size, Image.LANCZOS))
        sheet.alpha_composite(t, (gap + i * (src.width + gap), gap))
    d = dest(Path(a.image), a.out_dir, "_tints")
    sheet.convert("RGB").save(d)
    print(rel(d))


def cmd_quantize(a):
    exe = shutil.which("pngquant")
    if not exe:
        die("pngquant not found on PATH. Tell the user to install it (knowledge/setup.md 'pngquant').", 2)
    for p in expand(a.images):
        d = dest(p, a.out_dir, "") if a.out_dir else p
        before = p.stat().st_size
        r = subprocess.run([exe, f"--quality={a.quality}", "--speed", "1", "--strip", "--skip-if-larger",
                            "--force", "--output", str(d), str(p)], capture_output=True, text=True)
        if r.returncode == 0:
            print(f"{rel(d)}  {before / 1024:.0f} KB -> {d.stat().st_size / 1024:.0f} KB")
        elif r.returncode == 98:
            print(f"{rel(p)}  kept (quantized file would be larger)")
        elif r.returncode == 99:
            print(f"{rel(p)}  kept (can't reach quality {a.quality} - smooth gradients? try a lower min or skip)")
        else:
            print(f"{rel(p)}  pngquant failed ({r.returncode}): {r.stderr.strip()}")


def checker(w, h, c=16):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, c):
        for x in range(0, w, c):
            if (x // c + y // c) % 2:
                d.rectangle((x, y, x + c - 1, y + c - 1), fill=(205, 205, 205))
    return im


def cmd_sheet(a):
    files = expand(a.images)
    cols = a.cols or min(len(files), 4)
    rows = -(-len(files) // cols)
    label_h = 22 if a.labels else 0
    cell, pad = a.cell, 12
    W, H = cols * (cell + pad) + pad, rows * (cell + label_h + pad) + pad
    bgs = {"checker": None, "dark": (20, 24, 43), "light": (244, 239, 230)}
    base_rgb = bgs.get(a.bg, ImageColor.getrgb(a.bg) if a.bg not in bgs else None)
    sheet = Image.new("RGB", (W, H), (235, 235, 235) if a.bg == "checker" else base_rgb)
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=13)
    except TypeError:
        font = ImageFont.load_default()
    for i, p in enumerate(files):
        im = rgba(p)
        k = cell / max(im.size)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        x, y = pad + (i % cols) * (cell + pad), pad + (i // cols) * (cell + label_h + pad)
        tile = checker(cell, cell) if a.bg == "checker" else Image.new("RGB", (cell, cell), base_rgb)
        tile.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im)
        sheet.paste(tile, (x, y))
        if a.labels:
            txt = p.stem if len(p.stem) <= cell // 7 else p.stem[: cell // 7 - 1] + "~"
            fill = (30, 30, 30) if a.bg in ("checker", "light") else (230, 230, 240)
            draw.text((x + 2, y + cell + 4), f"{i + 1}. {txt}", fill=fill, font=font)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{rel(out)}  ({len(files)} images, {W}x{H})")


def cmd_svg(a):
    try:
        import resvg_py
    except ImportError:
        die("resvg-py missing. Run: .venv\\Scripts\\pip install -r requirements.txt")
    widths = [int(w) for w in a.width.split(",")]
    font_dirs = [str(Path(f)) for f in (a.font_dir or [])]
    for p in expand(a.files):
        for w in widths:
            png = resvg_py.svg_to_bytes(svg_path=str(p), width=w, font_dirs=font_dirs or None,
                                        resources_dir=str(p.resolve().parent))
            d = dest(p, a.out_dir, f"_{w}" if len(widths) > 1 or a.suffix else "")
            d.write_bytes(bytes(png))
            im = Image.open(d)
            print(f"{rel(d)}  {im.width}x{im.height}")


def cmd_vectorize(a):
    try:
        import vtracer
    except ImportError:
        die("vtracer missing. Run: .venv\\Scripts\\pip install -r requirements.txt")
    src = Path(a.image)
    out = Path(a.out) if a.out else src.with_suffix(".svg")
    cfg = vtracer.Config(clustering="color-cluster", hierarchical="stacked", mode="spline",
                         filter_speckle=a.speckle, color_precision=a.colors, layer_difference=16,
                         corner_threshold=60, length_threshold=4.0, max_iterations=10, splice_threshold=45,
                         path_precision=3, max_colors=a.max_colors)
    vtracer.convert_file(str(src), str(out), cfg)
    print(f"{rel(out)}  {out.stat().st_size / 1024:.0f} KB - inspect it, then simplify by hand if needed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, fn, help_):
        p = sub.add_parser(name, help=help_)
        p.set_defaults(fn=fn)
        return p

    p = cmd("info", cmd_info, "image stats")
    p.add_argument("images", nargs="+")

    p = cmd("trim", cmd_trim, "crop to visible pixels")
    p.add_argument("images", nargs="+")
    p.add_argument("--pad", type=int, default=8)
    p.add_argument("--out-dir")

    p = cmd("fit", cmd_fit, "trim + center on square canvas")
    p.add_argument("images", nargs="+")
    p.add_argument("--size", type=int, required=True)
    p.add_argument("--margin", type=float, default=0.06, help="fraction of size kept empty on each side")
    p.add_argument("--out-dir")

    p = cmd("resize", cmd_resize, "export downscaled copies")
    p.add_argument("images", nargs="+")
    p.add_argument("--sizes", required=True, help="comma list of longest-side sizes, e.g. 512,256,128")
    p.add_argument("--out-dir")

    p = cmd("flatten", cmd_flatten, "remove alpha")
    p.add_argument("images", nargs="+")
    p.add_argument("--bg", default="#ffffff")
    p.add_argument("--jpg", action="store_true")
    p.add_argument("--out-dir")

    p = cmd("tint", cmd_tint, "tint preview for runtime-tinted sprites")
    p.add_argument("image")
    p.add_argument("--colors", required=True)
    p.add_argument("--overlay", help="untinted overlay (gloss/highlight) composited on top")
    p.add_argument("--bg", default="#14182B")
    p.add_argument("--out-dir")

    p = cmd("quantize", cmd_quantize, "pngquant compression (in place unless --out-dir)")
    p.add_argument("images", nargs="+")
    p.add_argument("--quality", default="70-95")
    p.add_argument("--out-dir")

    p = cmd("sheet", cmd_sheet, "contact sheet for review")
    p.add_argument("images", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--cols", type=int)
    p.add_argument("--cell", type=int, default=256)
    p.add_argument("--bg", default="checker", help="checker | dark | light | #hex")
    p.add_argument("--no-labels", dest="labels", action="store_false")

    p = cmd("svg", cmd_svg, "render SVG to PNG")
    p.add_argument("files", nargs="+")
    p.add_argument("--width", required=True, help="pixel width(s), comma list")
    p.add_argument("--font-dir", action="append", help="folder with .ttf/.otf used by <text> (repeatable)")
    p.add_argument("--suffix", action="store_true", help="always add _<width> to the file name")
    p.add_argument("--out-dir")

    p = cmd("vectorize", cmd_vectorize, "raster -> SVG")
    p.add_argument("image")
    p.add_argument("--out")
    p.add_argument("--colors", type=int, default=6, help="color precision (bits), lower = fewer colors")
    p.add_argument("--speckle", type=int, default=8, help="drop specks smaller than N px")
    p.add_argument("--max-colors", dest="max_colors", type=int, help="hard cap on palette size (e.g. 4 for a flat mark)")

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
