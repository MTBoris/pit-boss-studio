# CLAUDE.md — Pit Boss Studio

Series bible, rules and pilot script: https://claude.ai/artifact/9nEZV64axJzZS3XBz6JjXD (Claude Doc).

## Rules (Boris)
- Fiction only: never "true story" in title/description. No blood, no violence, no real people, casinos or brands.
- Visual: hand-drawn noir (night blue, neon teal, amber) + free stock (~1/3) under ONE look (`scripts/look.py`).
  No static frames: camera move + depth parallax + neon flicker + rain; a cut every 4-6 s (`scripts/plan.py`).
- Characters: every drawn shot with a character uses that character's passport images (`characters/<id>/`) as references.
  Passports are approved by Boris before an episode is built.
- Stock: only licenses that allow commercial use without attribution (Pexels, Pixabay); every clip's source and license go to the episode's `build/sources.json`.
- Music: quiet noir jazz with no third-party claims; the source of every track is recorded in `music/sources.json`.
- Narrator: Walt Kessler, one voice (Azure, `config/style.json`). No Veo/video generation for now.
- If any frame looks like real footage, upload with "altered or synthetic content" = yes.
- Budget: `scripts/budget.py` refuses any paid call past the monthly cap. Never raise the cap without Boris's "да".

## Roles
Claude (claude.ai) writes scripts and checks facts; Claude Code builds and uploads unlisted; Boris checks casino details (★ in script) and publishes.

## Pipeline (per episode `episodes/NNN-slug/`)
storyboard_src.py -> storyboard.json -> narrate.py (timeline) -> plan.py (shots) -> images.py (Gemini frames) ->
stock.py (clips + licenses) -> depth.py -> render.py -> thumbnail.py -> yt_upload.py (unlisted).
