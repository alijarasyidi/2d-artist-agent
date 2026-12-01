# Math Merge Match

**Sources of truth:** [Math Merge Match GDD](https://app.notion.com/p/42667f22f9548028bb16c95dc677e46c) and
[Math Merge Match — Asset list](https://app.notion.com/p/42767f22f9548106b7aac66e0e8d9fe4). Snapshot date: 2026-12-01.

## The product in three lines
Hybrid-casual arithmetic merge puzzle for portrait mobile (Unity, 5×5 board, prototype stage).
Drag a numbered block onto any other block; the dragged block's operation (add / multiply / subtract) resolves
`dragged [op] destination`, the result stays in the destination cell and inherits the dragged block's color.
Broad casual-puzzle audience; comprehension and readability are the priority.

## Art direction
Reference: `reference/Math_Merge_Match_UI_Asset_Sheet.png` (approved 2026-11-29 as working visual direction).
- Overall style: Bright, friendly, polished toony 2D; abstract, no world or narrative.
- Shapes / line / shading: Rounded-square forms, soft dimensional shading, glossy highlights, clear silhouettes.
- Backgrounds: Deep navy/indigo "Night Board"; calm, uncluttered center; subtle depth/vignette only.
- UI language: Reusable tintable primitives, 9-sliced; states via engine tweens; gloss as separate untinted overlay.
- Do / don't: Do keep numbers/operation symbols as engine text except static baked icons the user asks for.
  Don't bake changing numbers, equations or UI copy into art. Don't rely on color alone for operation identity.
- Note: the style sheet's logo, mascot and decorative examples are illustrative only, not approved MVP assets.

## Palette tokens
| Token | Hex | Use |
|---|---|---|
| board | #14182B | Night board base surface (palette A, working pick) |
| add | #34C77B | Addition tile tint |
| mul | #FFC93C | Multiplication tile tint (lightest op color) |
| sub | #FF5C6C | Subtraction tile tint (darkest op color) |
| tile-text | #14182B | Number / symbol color on tiles |
| target | #8B93FF | Target pill tint |
| cell | ~#4D4F9E | Grid cell indigo (style-sheet cells match the board frame family; inset gradient #3E4092→#575AAE) |

Lightness order yellow > green > red keeps ops distinguishable for color-blind players; +, ×, − symbols are the second signal.

## Typography
Fredoka SemiBold/Bold (OFL, free) for tile numbers and UI; Nunito ExtraBold optional for small text;
Baloo 2 ExtraBold as a chunky alternative. Numbers/symbols are TMP text — no baked text in art assets.
(No font files in this repo yet; only relevant if a static graphic ever needs real text, e.g. a logo.)

## Production rules
- Text is data, not artwork: numbers, targets, equations, labels = engine text specs, never baked.
- Tintable sprites: grayscale/white base (multiply tint) + separate white-alpha gloss overlay. No pure black.
- 9-slice borders written in the hand-off note as L/R/T/B px at the exported size; border ≥ corner radius + lip + 4 px.
- Export 2× display size, PNG-32, straight alpha, 4–8 px transparent padding; keep SVG masters in `source/svg/`.
- Raw output in `work/`, approved assets in `deliverables/<category>/`; never overwrite a deliverable without asking.
- Definition of done: approved asset in required format/size in the agreed folder + preview sheet + short spec note.

## Open questions
1. Operation marker: delivered as baked icons (user's choice) — confirm final badge shape/color after preview.
2. Equation bubble tail: baked into the 1024 sprite vs separate tail sprite the engine places (9-slice purity).

## Presets
`presets.json`: toony style string; no ComfyUI presets needed yet (current scope is all SVG/precision UI art).
