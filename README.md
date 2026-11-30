# 2D Artist Agent

An AI coding-agent setup (Claude Code, or any agent that reads `AGENTS.md`) that works as a **2D artist**.
It turns briefs into finished, engine-ready art: game assets, app icons, logos, marketing assets and concept art.
Everything runs locally on your own machine.

## What it can make
- **Game assets:** item and reward icons, UI pieces (tiles, buttons, panels, bubbles), tutorial hands,
  characters, backgrounds, small VFX sprites
- **App and store icons:** master art plus platform exports
- **Logos:** symbol exploration, then a clean vector master with a real-font wordmark
- **Marketing:** key art, store graphics, social sizes, animatics or video previews
- **Concept art:** exploration grids, moodboards, style tiles

## How it works
The agent chooses one of two production paths per asset, then finishes and checks the result before showing it:

| Path | Used for | Engine |
|---|---|---|
| Image generation | organic or illustrative art | [ComfyUI](https://www.comfy.org/) + SDXL (DreamShaper XL Lightning) + BiRefNet background removal |
| Hand-written SVG | precise, reusable, tintable or 9-sliced UI; final logos | resvg |

Then post-processing (trim, fit, size ladders, tint previews, contact sheets) runs through Pillow, **pngquant**
and **ffmpeg**. Text is never painted into images; it stays live text in the engine, or real fonts in SVG.

Every generation is logged (prompt, seed, settings), so any image can be reproduced.

## Requirements
- Windows PC with an NVIDIA GPU. 4 GB VRAM is enough; it was built and tested on an RTX 3050 Laptop.
- [ComfyUI Desktop](https://www.comfy.org/download) with:
  - checkpoint `DreamShaperXL_Lightning-SFW.safetensors`
  - the ComfyUI-RMBG custom node (BiRefNet)
- Python 3.10+
- Recommended: `ffmpeg`, `pngquant`. Optional: a RealESRGAN upscale model.

`tools/check_env.py` checks all of this and prints exactly what's missing and how to install it.
Full details are in [`knowledge/setup.md`](knowledge/setup.md).

## Quick start
```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python tools/check_env.py     # open ComfyUI Desktop first
```
Then open the repo in Claude Code (or another agent that reads `AGENTS.md`) and describe what you need,
e.g. *"Make a set of 6 reward icons for my game: coin, gem, star, chest, key, lightning."*

The tools also work by hand:
```bash
.venv/Scripts/python tools/comfy.py gen --preset icon --prompt "a stack of gold coins" --n 4
.venv/Scripts/python tools/post.py sheet "work/*/*.png" --out sheet.png --bg dark
```

## Repo layout
```
AGENTS.md        the agent definition: role, workflow, rules, knowledge index
CLAUDE.md        Claude Code entry point (imports AGENTS.md)
knowledge/       how-to docs + playbooks per task type (game assets, app icon, logo, marketing, concept)
projects/        one folder per game or product (brief, art direction, presets, references); start from _template/
memory/          what the agent learns over time: user preferences and technique notes
tools/           check_env.py · comfy.py (ComfyUI driver) · post.py (finishing) · presets.json
```

## Adding a project
Copy `projects/_template/` to `projects/<your-game>/` and fill in `project.md` (art direction, palette, rules) and
`presets.json` (style string plus prompt presets). The agent reads it before making anything for that project.
Generated files go to `projects/<name>/work/` (git-ignored); approved files go to `projects/<name>/deliverables/`.

## Licensing notes
Defaults are chosen to be safe for commercial output (OpenRAIL++ checkpoint, MIT BiRefNet, OFL fonts).
See [`knowledge/licensing.md`](knowledge/licensing.md) for what to avoid.
