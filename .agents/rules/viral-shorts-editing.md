# Nexivo 26-Second `30fps` Viral Cultural Shorts Blueprint (`8.87M`-View Forensic Rule)

Apply these frame-accurate (`30.000 fps`), audio-harmonic, captioning, transition, thumbnail, and metadata engineering rules when creating high-retention `24s–28s` vertical cultural/etiquette Shorts (`1080x1920`, `30fps`). Derived from the complete `777-frame` (`33.33 ms/frame`) forensic teardown of `zAmD9OXHUcc` (*"Never Do This to Cherry Blossom Trees in Japan 🇯🇵🌸 #shorts"* by `@Nexivo-nx` — **8,867,393 views**, **207,116 likes**, **1,300 comments** on a **13,800-subscriber** channel; `642.5x` subscriber-to-view multiplier).

---

## 1. Container, Video & Audio Delivery Spec (`30.000 fps` Exact Grid)

- **Canvas & Aspect Ratio**: `1080x1920` (`9:16` vertical), square pixels (`SAR 1:1`), `bt709` color primaries/transfer/matrix, SDR (`yuv420p` TV range).
- **Frame Rate & Frame Count**: Strictly Constant Frame Rate **`30.000 fps`** (`1 frame = 33.333 ms`).
  - **Target Duration**: `720 – 840 frames` (`24.00s – 28.00s`; reference = **`777 frames` / `25.900s`** video stream inside a `25.980s` container). Short enough to achieve `>95%–115%` Average Percentage Viewed (APV) and effortless multi-loop replays, yet long enough to complete a 4-act emotional arc.
- **Encoding Bitrate**:
  - **Video**: `5.2 – 6.0 Mbps` (`H.264 High@L4.1` `-crf 17 -pix_fmt yuv420p -r 30 -fps_mode cfr` or `VP9 Profile 0`; reference = `5,735 kbps` VP9 / `5,238 kbps` MP4 merge).
  - **Audio**: Stereo (`2 channels`), `48,000 Hz` (YouTube Opus `251` target at `~132 kbps`) or `44,100 Hz` AAC-LC at `160–192 kbps`. Keep voice strictly mono (`L == R`) and background music in true stereo (`L != R`) to preserve Mid/Side separation on mobile speakers and earbuds.

---

## 2. Narrative Architecture & YouTube Heatmap Retention Engineering

- **Word Count & Speaking Cadence**:
  - **Total Words**: `78 – 86 displayed words` (reference = **`83 words`** across `25.90s`).
  - **Speaking Rate**: **`185 – 195 WPM`** (`3.10 – 3.25 words/sec`; average word hold = **`9.3 frames` / `310 ms`**).
  - **Breath-Gap Ceiling**: Hard-cut all inter-clause/inter-sentence silences to **`<= 3 frames` (`<= 100 ms`)** (exceptions up to `5–6 frames` / `167–200 ms` allowed only before major causal pivots like `"Because..."` or `"You're..."`). Narration must start by **`Frame 004` (`0.100s`)** and end **`9–12 frames` (`0.30s–0.40s`)** before the final frame.
- **The 4-Act Micro-Story Formula (Mapped to `30fps` Frames & Replay Spikes)**:
  1. **Act I — Social-Threat Hook + Keyword Double-Tap (`f001–f103`, `0.000s–3.433s`, `13 words`)**:
     - *Template*: `"People in [Place] will seriously hate you if you do this in [Place]."`
     - *Mechanics*: Trigger loss aversion (`"seriously hate you"`) while **repeating `"Japan"` twice in `3.4s`** (`f017`, `f095`) to lock ASR topic classification. Drives peak replay density (`heatmap 1.00 -> 0.61` across `0.00s–1.04s`).
  2. **Act II — Poetic Sacredness / Aesthetic Halo (`f104–f271`, `3.433s–9.033s`, `17 words`)**:
     - *Template*: `"[Subject] aren't just beautiful [objects] in [Place], they represent how [poetic truth]."`
     - *Mechanics*: Elevate an everyday sight into a sacred symbol (`mono no aware`), building moral stakes before the violation.
  3. **Act III — Caught-on-Camera Violation / Moral Outrage (`f272–f498`, `9.033s–16.600s`, `25 words`)**:
     - *Template*: `"But every year, some tourists ruin the experience by [transgression] just to get a better photo without realizing how disrespectful it can be."`
     - *Mechanics*: Pair moral indignation with literal eyewitness B-roll of the transgression. Creates retention bumps at `9.0s` and `14.0s` (`"better photo"`).
  4. **Act IV — Insider Folklore Secret + Aphoristic Moral Loop (`f499–f777`, `16.600s–25.900s`, `28 words`)**:
     - *Part A — Cultural Secret (`16.60s–22.50s`)*: Warm insider folklore (`"Because in Japanese culture, when a sakura petal naturally falls into your hand, it's considered good luck"`). Paired with reverse-motion visual magic at `19.33s`, driving a **`+31%` heatmap replay spike** (`0.0053 -> 0.0070`).
     - *Part B — Binary Moral Punchline (`22.50s–25.90s`)*: Quotable `Receive vs. Force` antithesis (`"You're supposed to receive the falling petal, not force it down"`). Converts outrage into **`2.34%` like/view ratio** and climbs retention (`0.0000 -> 0.0035`) right into the `0.00s` loop seam.

---

## 3. `30fps` Shot-by-Shot Pacing, Cadence & Visual Sourcing Rules

- **100% Real-Motion `30fps` Video Clips & TikTok-First `9:16` Sourcing (Zero Static Images)**:
  - Prioritize native vertical `9:16` (`1080x1920`) real-camera clips from TikTok via `/opt/homebrew/bin/uv tool run --from "yt-dlp[default]" yt-dlp` (clean of watermarks/center text, with `5`-option first-frame hook previews when requested) before falling back to `4K` YouTube documentary clips.
  - Never use still photos with synthetic Ken Burns zoom/pan. Every shot must exhibit genuine internal optical flow (`avg_MAE >= 2.5` on `180x320` luma/RGB diff) and smooth `30fps` temporal cadence (`<= 2` duplicate frames per shot; reject choppy `<24fps` rips).
- **11-Shot Pacing Blueprint (`777 Frames`, `ASL = 70.6 Frames / 2.355s`)**:

| Shot | `30fps` Frames | Time (`s`) | Dur. | Narrative Role & Visual Specification | Motion / Speed & Color Target |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | `f001–f103` | `0.000–3.433` | `103f` (`3.43s`) | **Human Reaction Hook**: Handheld street clip of photographer (`Canon 70-200mm`) reacting in disbelief/annoyance. | Handheld (`avg_MAE=13.1`); `RGB(86,78,78) Y=80`; `+Red Arrow f001–f030`. |
| **02** | `f104–f182` | `3.433–6.067` | `79f` (`2.63s`) | **Hyper-Saturated Wonder**: Sakura tunnel + petal-covered pink Porsche 911 as petals rain down. | `0.5x` slow-mo (`60->30fps`, `MAE=4.1`); `+35%` magenta (`RGB 153,77,110, Y=103`). |
| **03** | `f183–f271` | `6.067–9.033` | `89f` (`2.97s`) | **Poetic Back-Shot**: Centered `seifuku` schoolgirl from behind before canal bridge under white sakura. | Slow-mo (`MAE=4.6`); high-key white grade (`RGB 188,177,176, Y=180`). |
| **04** | `f272–f352` | `9.033–11.733` | `81f` (`2.70s`) | **Transgression Cut A**: Eyewitness clip over park moat railing; Tourist #1 shakes branch, Tourist #2 enters left. | `1.0x` handheld (`MAE=6.5`); natural park (`RGB 118,115,114, Y=116`). |
| **05** | `f353–f421` | `11.733–14.033` | `69f` (`2.30s`) | **Transgression Cut B**: Forward jump-cut in **same clip** to Tourist #2 shaking sakura branch on `"shaking"`. | Action-synced jump-cut (`MAE=3.9`); cuts dead walk (`Y=118`). |
| **06** | `f422–f498` | `14.033–16.600` | `77f` (`2.57s`) | **Transgression Cut C**: 2nd jump-cut in **same clip** to Tourist #2 posing under shaken petals for phone `"photo"`. | Action-synced jump-cut (`MAE=8.7` falling petals; `Y=124`). |
| **07** | `f499–f580` | `16.600–19.333` | `82f` (`2.73s`) | **Tradition Pattern-Interrupt**: Synchronized Awa Odori dancers (`kimono` + `amigasa` hats) stepping under sakura. | Kinetic footwork (`MAE=12.5`) resets gaze at `64%` mark (`Y=136`). |
| **08** | `f581–f617` | `19.333–20.567` | `37f` (`1.23s`) | **Climax Cut 1 (Reverse)**: Tight POV open female palm vs pink bokeh; **`-1.0x` reverse** levitates petal off palm. | **Reverse time-remap** (`MAE=12.9`); warm skin (`RGB 164,124,104, Y=134`). |
| **09** | `f618–f645` | `20.567–21.500` | `28f` (`0.93s`) | **Climax Cut 2 (Forward)**: Cut to **`+1.0x` forward** of same sunlit palm closing fingers on `"your hand"`. | Fastest cut (`28f=0.93s`, `MAE=9.3`); tactile closure (`Y=131`). |
| **10** | `f646–f675` | `21.500–22.500` | `30f` (`1.00s`) | **Climax Cut 3 (Reveal)**: Top-down 90° angle of same hand over tan grass opening to show pink petal on `"good luck"`. | Match-subject angle (`30f=1.00s`, `MAE=2.6`); tan grass contrast (`Y=127`). |
| **11** | `f676–f777` | `22.500–25.900` | `102f` (`3.40s`) | **Night `Yozakura` Loop Bridge**: Dark-sky magenta sakura avenue; woman in pink dress tosses petals into lens. | Foreground petals (`MAE=12.5`); dark night drop (`RGB 103,63,81, Y=77`). |

- **Strategic Comment-Bait Visual Friction (1–2 Subtle Details Only)**:
  - Including 1–2 harmless contextual Easter eggs in B-roll (`Shot 01` Parisian limestone facade; `Shot 02` `520-LOVE` blue plate) sparks viewer fact-checking (`1,300 comments`), boosting engagement while the Short loops during typing. Keep `Shots 03–11` faithful to Japan.

---

## 4. `30fps` Frame-to-Frame Transition Laws (The Caption-Locked Pre-Cut)

1. **100% Zero-Overlap Razor Hard Cuts (`0` Dissolve Frames)**:
   - Every transition (`T01`–`T10`) must be a pure 0-frame hard cut (`frame N` = 100% Shot A; `frame N+1` = 100% Shot B). Never apply cross-dissolves, fade-to-blacks, glitch plugins, or zoom-blur transitions—at `2.35s` ASL, transition presets muddy visual clarity and telegraph "ad/template" fatigue.
2. **The 100% "Caption-Locked Visual Pre-Cut" Law (Mandatory on Every Cut)**:
   - **NEVER cut the background video on the exact same `30fps` frame that the foreground caption word changes.**
   - Instead, execute every visual hard cut **`3 to 8 frames` (`100 ms – 267 ms`, median = `4 frames / 133 ms`) BEFORE** the final word of the outgoing clause finishes (or `2–3 frames` *after* a bridge word enters):
     - *Reference Verification (`10/10` Cuts)*: `T01` (`f104`, `"Japan"` holds `+4f`), `T02` (`f183`, `"Japan"` holds `+3f`), `T03` (`f272`, `"is"` holds `+8f`), `T04` (`f353`, `"experience"` holds `+4f`), `T05` (`f422`, `"photo"` enters `-3f` / holds `+7f`), `T06` (`f499`, `"be"` holds `+3f`), `T07` (`f581`, `"petal"` holds `+3f`), `T08` (`f618`, `"into"` holds `+1f`), `T09` (`f646`, `"considered"` enters `-2f` / holds `+14f`), `T10` (`f676`, `"luck"` holds `+5f`).
   - *Why It Works*: Because the viewer's fovea is locked onto the stationary word at `y = 1378` across the exact `33.33 ms` splice (`cut-1 -> cut`), the unchanging word acts as a **visual rivet** that masks the hard cut and pulls the viewer into the next scene *before* their brain registers a sentence boundary (eliminating end-of-sentence swipe-aways).
3. **Luminance & Color Contrast Stepping Across Act Boundaries**:
   - Engineer `|ΔY| >= 30` (on `0–255` luma scale) at major emotional pivots so cuts feel crisp without SFX whooshes:
     - `T01` (`Shot 01 -> 02`): `Y 69 -> 101` (`ΔY = +32.6`, neutral -> hyper-magenta)
     - `T02` (`Shot 02 -> 03`): `Y 104 -> 181` (`ΔY = +77.0`, magenta -> ethereal high-key white)
     - `T03` (`Shot 03 -> 04`): `Y 180 -> 116` (`ΔY = -63.9`, dreamy white -> grounded park reality)
     - `T10` (`Shot 10 -> 11`): `Y 127 -> 76` (`ΔY = -51.6`, warm grass daylight -> dark neon `yozakura` night)
     - `Loop Seam` (`f777 -> f001`): `Y 77 -> 80` with dramatic night-magenta (`RGB 103,63,81`) -> blue-sky street daylight (`RGB 86,78,78`) reset.
4. **75%-Mark Pacing Acceleration (`f581–f675`, `19.33s–22.50s`)**:
   - At `~70%–75%` of total duration (where viewer drop-off normally spikes), compress shot length by **`60%`**—dropping from `~80 frames` (`2.67s`) down to **`37f -> 28f -> 30f` (`1.23s -> 0.93s -> 1.00s`)** across 3 consecutive close-up cuts (`Shots 08–10`), then expand back to `102f` (`3.40s`) for the final payoff (`Shot 11`).

---

## 5. First-Second `30fps` Thumb-Stopper: Keyframed Red Arrow (`f001–f030`)

Overlay a motion-tracked **Decoy Red Pointer Arrow** for **exact `30 frames` (`0.000s – 0.967s`, vanishing at `f031 = 1.000s`)** on `Shot 01`:

- **Vector Geometry & Styling (`1080x1920` Canvas)**:
  - Total length `~235px`, shaft width `~38px`, triangular head width `~82px`.
  - Fill: Pure Vivid Red **`#FF1A1A`** (`R >= 245, G <= 25, B <= 25`).
  - Outline: Solid Pure Black **`#000000`**, `7px` outer stroke, mitered/rounded corners, zero drop shadow.
- **Exact `30fps` 4-Phase Keyframe Trajectory**:
  1. **Phase 1 — Left-Edge Slide & Scale-In (`f001–f006`, `0.000s–0.167s`, `6 frames`)**:
     - Enters from upper-left (`f001`: `tail=(232,570) -> tip=(454,638)`, `angle=+17.0°`, visible area `28%` -> `100%` by `f006`: `tail=(260,442) -> tip=(490,636)`, `angle=+40.1°`), pointing directly at the subject's mouth/cheek.
  2. **Phase 2 — Upward Cheek-Tracking Glide (`f007–f016`, `0.200s–0.500s`, `10 frames`)**:
     - Tracks smoothly upward at a locked **`+48.5° ± 0.8°`** angle as camera tilts (`f007`: `center=(344,529), tip=(488,622)` -> `f016`: `center=(305,349), tip=(438,454)`).
  3. **Phase 3 — Clockwise Cap-Orbit Arc (`f017–f026`, `0.533s–0.833s`, `10 frames`)**:
     - Orbits up and right over the subject's cap (`f017`: `center=(307,330), tip=(438,438), angle=+50.1°` -> `f026`: `center=(467,204), tip=(526,364), angle=+59.2°`), pointing directly at the cap emblem as the subject turns to face the lens.
  4. **Phase 4 — Vertical Snap + 4-Frame Alpha Dissolve (`f027–f030`, `0.867s–0.967s`, `4 frames`)**:
     - Rotates clockwise to `90°` straight down while fading `opacity` to zero:
       - `f027`: `center=(508,204), tip=(548,370), angle=+65.5°, alpha=0.95`
       - `f028`: `center=(550,206), tip=(570,374), angle=+72.3°, alpha=0.88`
       - `f029`: `center=(575,213), tip=(590,376), angle=+79.5°, alpha=0.42`
       - `f030`: `center=(595,257), tip=(596,356), angle=+90.4°, alpha=0.10`
       - `f031` (`1.000s`): **`alpha=0.00`** (completely removed for the remainder of the video).

---

## 6. Single-Word `30fps` Caption Engine (Typography, `5-Frame` Whip-Spring & 4-Color Palette)

- **Strict Single-Word Tokenization**:
  - Render **1 word per beat** (`f004` to `f777`; leave `f001–f003` blank for a clean `100 ms` visual/loop entry).
  - Keep contractions together as 1 token (`aren't`, `it's`, `you're`).
  - Strip **100% of punctuation** (no periods, commas, exclamation marks, or question marks).
  - **Casing Rule**: Force **all lowercase** on every word (`people`, `seriously`, `cherry`, `because`, `you're`) **except proper nouns/nationalities** (`Japan`, `Japanese`). Lowercase single words read faster in peripheral vision and feel native/conversational rather than shouting.
- **Exact Coordinates & Glyph Styling (`1080x1920`)**:
  - **Anchor**: Horizontally centered at **`xc = 540`**, vertical glyph center at **`yc = 1378` (`71.8%` height)** — safely below central subject faces/hands (`y = 350–1200`) and cleanly above YouTube Shorts bottom title/author chrome (`y >= 1520`).
  - **Font**: Rounded/geometric bold sans-serif (`BeVietnamPro-Bold` or `Montserrat-Bold`), font size **`78–84px`** (`cap/ascender height ~64–70px`).
  - **Outline & Shadow**: Heavy solid **`#000000` outer stroke (`11px` radius)** + tight dark drop shadow (`offset = (0, +4px)`, `blur = 4px`, `rgba(0,0,0,0.85)`). Zero background pill/box.
- **Exact `5-Frame` (`167 ms`) Left-Whip Blur + Elastic Overshoot Entrance (`30fps` Per-Word Keyframes)**:
  - Each word replaces the prior word with a 0-frame exit gap using this curve from `start_frame` (`k = 0..4`):
    - **`k = 0` (`+0 ms`)**: `x = 496` (`-44px`), `scaleX = 0.92`, `scaleY = 1.00`, horizontal blur `sigmaX = 14px`, `alpha = 0.88`.
    - **`k = 1` (`+33 ms`)**: `x = 512` (`-28px`), `scaleX = 1.03`, `scaleY = 1.00`, horizontal blur `sigmaX = 8px`, `alpha = 0.96`.
    - **`k = 2` (`+67 ms`)**: `x = 540`, `scaleX = 1.07` *(spring overshoot peak)*, `sigmaX = 1.5px`, `alpha = 1.00`.
    - **`k = 3` (`+100 ms`)**: `x = 540`, `scaleX = 1.02` *(damped settle)*, `sigmaX = 0px`, `alpha = 1.00`.
    - **`k >= 4` (`+133 ms+`)**: `x = 540`, `scaleX = 1.00`, `sigmaX = 0px`, `alpha = 1.00` *(locked static rest)*.
  - *Short-Word Rule*: If duration `<= 4 frames` (`in`, `to`, `a`, `it`), use `2 frames` (`k=0`: `x=516, sigmaX=8px` -> `k>=1`: `x=540, scaleX=1.00, sigmaX=0px`).
- **4-Color High-Luminance Metronome Palette (`Y >= 195`)**:
  1. **Laser Canary Yellow (`#F8F940`)**: Hook subjects, causal pivots, key modifiers (`people`, `blossoms`, `short`, `life`, `every`, `trees`, `realizing`, `because`, `Japanese`, `naturally`, `into`, `it's`, `you're`, `receive`).
  2. **Electric Sky Cyan (`#38F8F5`)**: Geographic anchors, modal beats, punchline nouns (`Japan`, `will`, `seriously`, `cherry`, `year`, `some`, `experience`, `photo`, `without`, `be`, `culture`, `when`, `supposed`, `petal`, `not`, `down`).
  3. **Neon Spring Green (`#62FB32`)**: Emotional verbs, taboo/value triggers (`hate`, `do`, `really`, `is`, `sakura`, `falls`, `falling`, `luck`).
  4. **Pure Crisp White (`#FFFFFF`)**: Connectors & grounding nouns (`aren't`, `just`, `beautiful`, `they`, `represent`, `temporary`, `tourists`, `ruin`, `shaking`, `better`, `your`, `hand`, `considered`, `good`, `force`).
  - *Rotation Constraint*: Switch color on **`>= 70%` of word transitions**; never hold `Yellow`, `Cyan`, or `Green` for `> 3` consecutive words.

---

## 7. Background Music (BGM), Acoustic Hook Ping & Audio Mastering Rules

- **Harmonic Key, Tempo & Instrumentation (`E Major / C# Minor`, `~82 BPM`, Drumless Ambient Pad/Piano)**:
  - Use a **drumless** (zero snare/hi-hat/kick transients) warm felt-piano + stereo synth-pad progression at **`~80–84 BPM`** (`~2.93s`/bar):
    - `0.0s–4.0s` (Hook): **`Emaj7`** (`E4 329.6Hz + B3 246.9Hz + D#4 311.1Hz + B4 493.9Hz`).
    - `4.0s–10.0s` (Beauty): **`Amaj9 / F#m11 -> Bsus4 / B`** (`A3 220Hz + C#4 277.2Hz + F#5 740Hz` -> `B2 123.5Hz + B4 493.9Hz`; `+4 dB` swell at `4.25s`).
    - `10.0s–16.6s` (Violation): **`C#m9 -> E/B`** (`C#3 138.6Hz + E4/E5 + B4 + D#5` relative-minor shift).
    - `16.6s–22.5s` (Folklore): **`Emaj7 -> Amaj7 -> B`** (`A3 220Hz + C#4 277.2Hz + E4 329.6Hz + B4 493.9Hz`).
    - `22.5s–25.9s` (Moral & Loop): **`E5 / Emaj7` tonic** (`E3 164.8Hz + B3 246.9Hz + E4 329.6Hz + B4 493.9Hz`) — matches `0.0s` pitch center for a seamless `25.90s -> 0.00s` musical loop.
- **Spectral Pocket & Ducking**:
  - **EQ Carve**: `12 dB/oct` HPF at **`110 Hz`** + LPF at **`2,400 Hz`** (`100%` of BGM sits in `120–1,000 Hz`, leaving `2.5–6.0 kHz` open for vocal clarity).
  - **Mid/Side Leveling**: Mono `Mid` voice at **`-11.5 to -16.5 dBFS` RMS**; stereo `Side` BGM at **`-37.5 to -44.5 dBFS` RMS** (**`23–30 dB` below voice**), dipping an extra **`-3 to -5 dB`** (`-44 to -47.8 dBFS`) during `19.0s–22.5s` close-ups.
- **Frame-1 Acoustic Ping (`f001–f009`, `0.00s–0.30s`)**: Place a `0.25s` **`~3,140 Hz` (`G7`) camera-AF beep / chime + street transient** at `-31 dBFS` across `f001–f003`, ducking `-10 dB` as Word 01 hits at `0.11s`. Zero whoosh SFX on cuts `T01–T10`.
- **Master Bus Loudness**: **`-11.9 LUFS`** (`-11.5 to -12.5 LUFS`), **`LRA = 2.4 LU`** (`<= 3.0 LU`), **`True Peak <= -0.1 dBFS`**.

---

## 8. Multi-Surface Thumbnail & Subliminal Frame-Picker Engineering

YouTube generates 3 Short thumbnails (`oardefault.jpg` `9:16` creator-picked, `maxresdefault.jpg` `16:9` blurred-pillarbox, and `oar2.jpg` `9:16` auto-sampled shelf variant):

1. **`10-Frame` (`0.33s`) Peak Reaction Flash + Frame-Picker Freeze (`Frame 050` / `1.633s`)**:
   - In `Shot 01` (`1.45s–1.85s`), include an **`8–10 frame` (`0.27s–0.33s`)** high-emotion gesture (`4-frame` apex `f049–f052`) synced directly over a single cyan/yellow word (**`"seriously"`**, **`"never"`**, or **`"hate"`**).
   - **Upload Action**: Scrub YouTube Mobile's Shorts Frame Picker to the **exact apex frame (`Frame 050`)** where the Red Arrow is gone (`f031+`), the expressive hand/face fills `y = 18%–65%`, and `"seriously"` sits at `y = 71.8%`. *(For strict brand-safe channels, use a shocked hand-over-mouth or `"STOP"` palm gesture.)*
2. **65%-Mark Anchor for `oar2.jpg` (`~17.0s`, `Shot 07`)**:
   - Place a vibrant traditional group shot (e.g., Awa Odori kimono dancers under sakura) at **`63%–68%` runtime (`16.6s–17.5s`)** so YouTube's secondary shelf A/B test (`oar2.jpg`, `f511 / 17.000s`) captures an iconic Japan scene.

---

## 9. Title, Description & Metadata SEO Packaging Formula

- **Title Architecture (`52 – 62 Characters`)**:
  - **Formula**: `Never Do This to [Iconic Cultural Subject] in Japan 🇯🇵[Topic Emoji] #shorts`
  - *Reference (`58 chars`)*: `Never Do This to Cherry Blossom Trees in Japan 🇯🇵🌸 #shorts`
  - *Rules*: Open with `"Never Do This..."` or `"Don't Do This..."` (imperative curiosity gap), name `"Japan"` explicitly, pair `🇯🇵` + 1 topic emoji (`🌸`, `⛩️`, `🥢`, `🚅`), and append lowercase `#shorts`.
- **5-Paragraph Description Template (`550 – 680 Characters`)**:
  1. **Entity Hook + Emoji Pair**: `[Subject], or [Japanese term], are one of the most important symbols of Japan. 🌸🇯🇵`
  2. **Meaning + Mistake Summary**: `They represent [cultural meaning]. But every year, some tourists [transgression] for photos, without realizing that this can be seen as disrespectful and can [harm].`
  3. **Folklore Secret + Positive Action**: `In Japanese culture, [insider belief/etiquette]. So instead of [bad action], simply [respectful action].`
  4. **3-Part Moral Slogan**: `Respect the [object], respect the culture, and enjoy the moment. 🌸`
  5. **SEO Keyword-Cluster Subscribe CTA**: `Subscribe for more fascinating Japan facts, Japanese culture, traditions, customs, and things tourists should know before visiting Japan.`
- **11-Tag 3-Tier Taxonomy**:
  - *Tier 1 — Algorithmic Format (3)*: `#shorts`, `#viral`, `#trending`
  - *Tier 2 — Core Destination (3)*: `#japan`, `#japanfacts`, `#japaneseculture`
  - *Tier 3 — Niche & Travel Intent (5)*: `#[japanese_term]`, `#[english_term]`, `#japantravel`, `#japanetiquette`, `#japantips`
- **Channel & Upload Metadata**: Category = `People & Blogs`, Audience = `Not Made for Kids` (`age_limit: 0`), Location = `UNITED STATES` (maximizes high-RPM English-speaking US/UK/CA/AU initial seed cohort).

---

## 10. Automated `30fps` Pre-Publish QC Gates

Before exporting final MP4, verify all 8 programmatic checks pass:
1. **Exact Stream Spec**: `1080x1920`, `30.000 fps` CFR, `720 <= total_frames <= 840`, `bt709` `yuv420p`.
2. **Zero Dead Frames**: Every shot has `avg_MAE >= 2.5` and `<= 2` consecutive duplicate frames (`diff < 0.85`).
3. **100% Caption-Locked Pre-Cuts**: Every shot cut `c` (`T01..T_N`) occurs **`>= 1 frame` (`3–6f` target)** *before* the outgoing caption word changes (`0` simultaneous video+caption frame switches).
4. **75% Pacing Burst**: At least `3` consecutive shots in the `70%–85%` timeline window have durations between `25 frames` (`0.83s`) and `38 frames` (`1.27s`).
5. **Red Arrow Exact Window**: Visible on `f001–f030` (`1.000s`), `0` arrow pixels from `f031` onward.
6. **Caption Geometry & Motion**: `1` word at a time (`f004..f_end`), `xc = 540 ± 15`, `yc = 1378 ± 12`, `5-frame` left-whip spring entrance, `4-color` rotation (`#F8F940`, `#38F8F5`, `#62FB32`, `#FFFFFF`) with `11px` black stroke.
7. **Audio Mastering**: Integrated loudness **`-11.9 ± 0.6 LUFS`**, **`LRA <= 3.0 LU`**, `Side BGM` **`23–30 dB` below `Mid Voice`**, `E-major` / tonic chord match across `end -> 0.00s`.
8. **Thumbnail Frame Export**: Export selected apex reaction frame (`~f050`) + `65%` cultural group frame (`~f511`) and verify `100%` text legibility away from UI overlays.
