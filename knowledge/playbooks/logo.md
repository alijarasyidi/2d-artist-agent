# Playbook: logos and title treatments

A logo is **symbol + wordmark**. Generate symbol ideas; never generate the wordmark text.

## Procedure
1. **Brief:** name, personality (3 adjectives), where it appears (app splash, store, social avatar), color constraints.
2. **Symbol exploration:** `gen --preset logo-mark --n 8` across 2–3 concepts. Sheet, then the user picks 1–2.
3. **Vectorize or redraw:** `post.py vectorize pick.png --out work/mark_trace.svg` for a starting point. Then rebuild it
   clean in SVG: few nodes, symmetric where intended, consistent stroke and corner language.
4. **Wordmark:** set the name in a licensed font (project font first, e.g. Fredoka for casual games) inside the SVG.
   For a game title treatment, add stroke, outline, a slight arc or a 3D lip in SVG, like the casual-game look in
   `vector-ui.md`.
5. **Lockups:** horizontal (symbol left), stacked, symbol-only. Clear space ≥ the symbol's x-height.
6. **Variants:** full color on light, full color on dark, one-color black, one-color white.
7. **Export:** SVG masters (text converted to paths if the font can't be shared) + PNG at 512/1024/2048 width.

## Notes
- Check readability at 32 px tall (social avatar, store), and in one color.
- Avoid shapes that resemble well-known marks. Search the obvious competitors before finalizing.
- AI-only marks may not be protectable. The final mark must be human-refined vector (see licensing.md);
  tell the user this for anything that will be trademarked.
