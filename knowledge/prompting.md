# Prompting SDXL for game art

## Structure
`[asset type] of [subject with 2–4 concrete visual traits], [composition], [rendering style], [palette/mood], [background]`

Templates in the presets already cover asset type, composition, style and background, so `--prompt` is just the
**subject + traits**:
- Good: `a round red potion bottle with a cork, heart-shaped highlight`
- Too vague: `potion`
- Too long or conflicting: 40 adjectives. Past about 60 tokens, SDXL starts ignoring the end of the prompt.

Earlier words weigh more. Put the thing that must be right first.

## Words that work (DreamShaper XL)
| Goal | Tokens |
|---|---|
| Clean game icon | `single object, centered, bold clean outline, cel shading, simple readable shapes` |
| Glossy casual look | `glossy, candy-like, soft dimensional shading, rounded shapes, specular highlight` |
| Flat or vector look | `flat vector style, flat colors, no gradients, minimal, geometric` |
| Readable at small size | `chunky proportions, thick outline, high contrast, simple silhouette` |
| Separation for cut-out | `plain white background` (or gray/green for light objects), `isolated` |
| Orthographic UI | `front view, flat orthographic, straight on` |

## Negatives
Defaults already block text, watermarks and artifacts. Add only what you actually see going wrong
(`multiple objects`, `frame`, `perspective`, `extra fingers`, `photo`). A long kitchen-sink negative hurts more
than it helps at cfg 2.

## Consistency across a set
1. **One template per asset family** (a project preset), so only the subject changes between items.
2. **Fixed style string** in the project `presets.json` → `style`.
3. **Lock a seed** that produced the right style (`--seed S --n 1`). Change only the subject, and keep
   subjects of similar complexity.
4. **img2img from an approved asset** (`--init approved.png --denoise 0.5-0.65`) to pull new items toward the
   established look.
5. **Review as a set.** Put old approved items and new candidates on one contact sheet. Outliers become obvious.
6. If a set has to be very tight (e.g. 30+ inventory icons), suggest training a small style LoRA on 15–30 approved
   assets. That's a separate task, so ask first.

## What SDXL can't do (route elsewhere)
| Need | Why it fails | Do instead |
|---|---|---|
| Text, numbers, symbols like + × − | garbled glyphs | live text in the engine, or fonts in SVG |
| Exact geometry, symmetry, 9-slice shapes | wobbly, asymmetric | SVG (`knowledge/vector-ui.md`) |
| Exact counts ("five stars") | unreliable | generate one and duplicate it in layout |
| Exact brand colors | drifts | generate near, then recolor in post or rebuild in SVG |
| A specific pose or gesture (pointing, holding, a given angle) | text alone gives random poses | draw a crude SVG pose guide (flat shapes, outline, rough shading) → `gen --init guide.png --denoise 0.6-0.7 --steps 8` |
| The same character in many poses | identity drifts | img2img from a base pose plus manual cleanup; consider a LoRA |
| Transparency | always an opaque image | BiRefNet cut-out (`transparent: true`) |

## Prompt hygiene
- Describe the subject, not the use ("tutorial hand pointing right", not "an asset for the tutorial screen").
- Avoid names of games, studios or artists, and trademarked characters (see licensing.md).
- After a good result, copy the exact prompt and seed from `generations.jsonl` into the project notes or
  `memory/learnings.md`.
