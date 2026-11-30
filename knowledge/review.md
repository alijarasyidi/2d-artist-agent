# Review and QA (before showing or delivering)

Open the image (or a contact sheet) and check it yourself first. Show the user only candidates that pass.

## Candidate review (exploration)
- [ ] Reads as the subject in under a second; the silhouette is distinct.
- [ ] Matches the project's art direction (`project.md` + `reference/`). Put an approved asset or the style
      reference on the same sheet to compare.
- [ ] No text, letters or fake glyphs anywhere (look closely; SDXL sneaks them in).
- [ ] Single subject, centered, nothing cropped (unless intended).
- [ ] No anatomy errors (fingers, hands), no melted details, no duplicate parts.
- [ ] Not derivative of a known IP or character.

## Asset QA (delivery)
- [ ] **Size check:** view it at actual display size (`post.py resize --sizes 128` on a dark and a light sheet).
      Still readable?
- [ ] **Alpha:** `post.py info` shows a sensible coverage. Edges are clean on both dark and light backgrounds
      (no white halo from the original background, no gray fringe). Check a `--bg dark` sheet *and* a `--bg light` one.
- [ ] **Leftovers:** no stray specks or background remnants away from the subject.
- [ ] **Margins:** consistent transparent padding across a set (use `fit`).
- [ ] **Tint/9-slice** (UI primitives): tint preview looks right in all colors; corners survive stretching.
- [ ] **Color:** works on the actual game background color; keeps contrast with text drawn on top.
- [ ] **Accessibility:** if color carries meaning, it isn't the only cue, and lightness differs (check grayscale).
- [ ] **Specs:** exact pixel size, format, alpha or no alpha as the destination requires (store icons!).
- [ ] **Compression:** quantized where appropriate, with no visible banding.
- [ ] **Naming and location:** `deliverables/<category>/`, naming convention, hand-off note written.

## Presenting options
- One contact sheet with numbered tiles (`post.py sheet ... --bg dark` or `checker`), 2–4 picks, one line each:
  what's good, what you'd change.
- Say what you'd do next ("refine #2 with a thicker outline at seed 1234"), then let the user choose.
- Be honest about defects you saw ("#3 has a sixth finger; I'd fix it before delivery").
