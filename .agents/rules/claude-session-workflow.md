# Claude Code Session Workflow — VO to Finished 60fps Short

How to work with the user when they hand over an ElevenLabs voiceover and say "make the video". This file covers *working order and user checkpoints*. Visual and audio specs stay in [kurose-viral-shorts-blueprint.md](kurose-viral-shorts-blueprint.md). Reference build: the `marriage_west` scripts (`align_marriage_vo.py`, `plan_marriage_west.py`, `master_marriage_west_audio.py`, `build_marriage_west_short.py`, `qc_marriage_west_short.sh`).

## 1. Read the VO first, then pick the blueprint
- Copy the mp3 to `assets/audio/elevenlabs_<slug>_vo.mp3`, transcribe it with `whisper-cli` (`ggml-large-v3-turbo`), and choose the blueprint by length (`48–60s` → 60fps, `24–28s` → 30fps).
- Before sourcing, answer any analysis the user asks for (e.g. the woman/man/object split and the beauty standard) as a short proposed plan.

## 2. Hook gate: show frames only, the user picks
- Show **frames, not previews**: one comparison sheet with 8 options (`output/<slug>_hook_options/Hook_Options_Comparison_vN.jpg`). Each round goes in its own folder, and rejected rounds move to `roundN_rejected/`.
- Attractiveness matters more than matching the topic literally. Bridal/couple vlogs and mid-tier creators were rejected. Pull from ranked idol/model accounts (ranking.net TikTok idol and model lists) and keep offering new rounds until the user picks one.
- After the pick, confirm the take has no cuts (frame strip at 2 fps), then lock it in `output/<slug>_work/shot01_lock.json`.

## 3. Sourcing hygiene
- **Zero reuse:** collect every 19-digit TikTok ID found in `assets/`, `output/` and `scripts/`, and skip any match.
- **TikTok rate limits:** list profiles **one at a time** with `sleep 8`. Parallel bursts got the IP blocked (403 / "Access Denied") for about an hour. Don't use `--impersonate`, which counts as working around the block. If blocked, run one background check every 5 minutes.
- TikTok search pages show a CAPTCHA. Never solve it. Use profile listings, web search for handles, or `ytsearch` instead.
- **Screening:** use 10-frame timeline sheets per clip. Reject clips with burned-in captions or stickers, AR face filters, tilted framing, groups, or a man as the main subject.
- **YouTube fallback** (couples, salarymen, objects): download only 60s sections with `--download-sections`, then check for:
  - in-shot dissolves (pick `ss` inside a single take),
  - letterbox bars (raise `crop_zoom`),
  - burned-in subtitles (crop them out, or use `tall_card` + `blur_bar` for two-shots).
- When a line implies subtext (e.g. "business partners" = the husband out with a hostess), source the subtext and put the ironic phrase in quotes as **one** caption.

## 4. Build pipeline (per-project copies, never edit another project's files)
1. `align_<slug>_vo.py`: ground-truth clauses with type `W` / `C` (couple) / `M` / `X`, Kanji glossaries, white-word list.
2. `plan_<slug>.py` → `clauses_build.json`, `words_build.json`, `shot_plan.json`. Merge the S01 hook clauses into one window. Split off the last `0.65s` as a same-take loop bridge (S01 `ss = 0.65`). Split clauses wherever a punchline needs its own shot, and merge phrase captions there too.
3. `master_<slug>_audio.py`: SFX on that project's transitions and Kanji words, with the auto-loop to `-15.2 LUFS` and M/S `+18.5 dB`.
4. `build_<slug>_short.py --calibrate`: check the mid-frame contact preview before the full render. Wrap `gfx.get_caption_sprite` so multi-word captions shrink to ≤1010px.
5. Full render in the background, then QC, then **read** the arrow audit, contact sheet, transitions audit and frame 0. Arrow tips go on the hairline (never eyes, nose or mouth), arrows on ≥55% of shots, the thumbnail arrow on the hair.

## 5. Collaboration rules
- Before writing into a shared folder, check for files you didn't create (another session may be building the same video). If you find any, stop, ask the user, then move your work to separate folders (`assets/<slug>_clips/`, `output/<slug>_work/`).
- Tell the user about anything that carries risk: commercial BGM (Content ID), YouTube-sourced shots, imperfect fits.
- Reply in the user's language (they mix Vietnamese and English). Don't commit unless asked.
