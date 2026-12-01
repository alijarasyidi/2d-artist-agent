# Math Merge Match: art asset tracker

Mirrors the Notion asset list (P0 art + UI scope). Status synced after each delivery.

| # | Asset | Pri | Path | Deliverables | Status |
|---|---|---|---|---|---|
| 1 | Board (1024×1024) | P0 | SVG | `deliverables/ui/board_1024.png` (framed panel, transparent corners) + `board_bg_1024.png` (screen surface) + svg | **Delivered** (per `reference/board-ref.png`, revised after vision review) |
| 2 | Grid slot (512×512) | P0 | SVG | `grid_slot_512.png` + `grid_slot_highlight_512.png` + svg | **Delivered** (V1 inset) |
| 3 | Number tile (512×512) | P0 | SVG | `tile_base_512.png` + `tile_gloss_512.png` + svg | **Delivered** (white tintable + gloss overlay) |
| 4 | Operation markers ×3 (512×512) | P0 | SVG | `op_add/op_mul/op_sub_512.png` + svg | **Delivered** (transparent bg, navy glyph — user picked over badge style) |
| 5 | Target HUD (512×512) | P0 | SVG | `target_pill_base/gloss/check_512.png` + svg | **Delivered** (check overlay centered; Unity positions it) |
| 6 | Equation bubble (1024×1024, neutral white) | P0 | SVG | `equation_bubble_1024.png` + 9-slice body + tail sprite + svg | **Delivered, approved 2026-12-01:** `equation_bubble_v2_1024.png` + `equation_bubble_v2_body_1024.png` 9-slice (cream bevel per style sheet; old comic V4 in `archived/`) |
| 7 | Star icons | P0 | SVG | `star_filled/star_empty_512.png` + svg | **Delivered** (gold + lavender-grey, verified symmetric geometry) |
| 8 | Win / fail panels, buttons, level header | P0 | SVG | `panel_base_512.png`, `ribbon_win/fail_1024.png`, `button_base/gloss_512.png` + svg; level header = text spec | **Delivered** (tintable cream panel, ribbon headers, tintable buttons) |
| 9 | Tutorial gesture cue | P0 | External | `tutorial_hand_512.png` | **Awaiting user-supplied image** (user sources the hand externally; I'll cut out, clean, fit + QA). Fallback: my v9 vector draft in `source/svg/tutorial_hand.svg` |
| 9b | VFX sprites (merge pop / target burst / star sparkle) | P0 | SVG | `sparkle/dash/glow` pngs + svg | **Delivered** (white tintable) |
| 10 | Splash logo + background | Later | SVG + ComfyUI polish | `splash_logo_v4.png` (transparent) + `splash_bg_base.png` + decor sprites `decor_glow/decor_sparkle/decor_tile.png` + svg | **Delivered, approved 2026-12-01** (1:1 of `reference/logo-ref.png`, arched words, SVG + img2img polish; older versions in `deliverables/ui/archived/`) |
| 11 | App icon | P1 | SVG + ComfyUI polish | `deliverables/app-icon/`: master 1024, `ios/` (no alpha), `play/` 512, `android/adaptive/` fg+bg 432, `android/legacy/` mipmaps, `mask_preview.png`, README | **Delivered, approved 2026-12-01** ("Stack" with +/×/− operator tiles behind a hero 7) |

Hand-off spec: `deliverables/ui/README.md`. Review previews: `work/mock_board_preview.png`, `work/sheet_*.png`.
Text spec (not artwork): tile numbers (TMP Fredoka), equation text in bubble, target values, level label, button copy.
