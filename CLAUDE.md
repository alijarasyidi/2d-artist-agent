@AGENTS.md

## Claude Code specifics
- View images with the Read tool (PNG/JPG). Do it for every contact sheet and candidate before presenting it.
- Project source docs live in Notion; the links are in `projects/<name>/project.md`. Re-read them with the Notion
  tools when the brief may have changed. Ask before editing anything in Notion.
- Shell: `.venv/Scripts/python` works in both Bash and PowerShell. The tools expand `*` globs themselves.
- Generating more than 3 images takes about 30 s each. Run the batch with `run_in_background` and wait for the
  notification instead of polling.
- If you start a headless ComfyUI for testing (`knowledge/setup.md` → "Headless ComfyUI"), kill its process tree
  before ending the turn.
