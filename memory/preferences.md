# User preferences

- 2026-11-30 [all] Work is commercial (hybrid-casual mobile games). Commercial-safe models, fonts and tools only.
- 2026-11-30 [all] Primary tool is the local ComfyUI setup. Use ffmpeg and pngquant where they help. When the
  machine lacks something, tell the user what to install rather than working around it silently.
- 2026-11-30 [all] For tricky illustrative assets (e.g. a tutorial hand), the user may source an existing image and
  have it edited rather than generate from scratch. Offer img2img / cleanup on a supplied image as an option.
- 2026-12-01 [mmm] Prefers operation markers as transparent-background glyph icons (no badge chip), matching
  the tile-text navy. Prefers the equation bubble in a flat comic style per their own supplied reference
  (chat-bubble-ref.webp: white fill, chunky double dark outline, thin tail) over glossy/shadowed variants.
  Wants to see preview images in the OpenCode desktop app rather than just file paths.
- 2026-12-01 [mmm] Does NOT want generated HTML review pages - prefers opening the actual asset files to
  judge quality directly. Do not build review.html-style docs; hand over file paths (and optionally
  open individual images in the app browser) instead.
- 2026-12-01 [mmm/opencode] Inline images RENDER in the user's OpenCode desktop chat: embed previews with
  markdown ![label](relative/path.png). Use this to show contact sheets and mockups directly in replies.
- 2026-12-01 [mmm/opencode] Visual review flow: the main session model (GLM) has no image input, so
  spawn a subagent on a vision-capable model to review images. DEFAULT = opencode-go/claude-haiku-5-5
  (user-approved 2026-12-01; tentatively changeable - gemini-4-argon also verified working). Give the
  subagent absolute paths and ask for honest, defect-specific answers.
- 2026-12-01 [all] STANDING RULE: polish finished art via SVG structure + ComfyUI img2img pass (denoise ~0.5, 3 seeds)
  for most images, because plain vector looked "less polished" than a diffusion-painted reference. Exceptions: tintable /
  9-sliced UI primitives and exact geometry. Details in knowledge/polish-pass.md. Approved on the MMM splash logo v4.
- 2026-12-01 [mmm] Wants deliverables folders kept tidy: superseded versions go to `deliverables/<category>/archived/`.
  Wants logo and background delivered as separate layers; decor layer transparent.
- 2026-12-01 [mmm] When matching a reference 1:1, measure it (text arch/tilt, gaps between words) rather than eyeballing.
