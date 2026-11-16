#!/usr/bin/env python3
"""
60fps Production Renderer — "Why Polite Japan Goes Wild After 10 PM?!" (57.341s @ natural 1.0x ElevenLabs v3 cadence)

Implements .agents/rules/kurose-viral-shorts-blueprint.md end-to-end:
1. 1080x1920 @ 60fps (3,440 frames), word-locked via Whisper large-v3-turbo + acoustic RMS refinement
   (147 words, >=5-frame legibility floor, 5 Kanji glossaries rendered across full [k_start, k_end] spans).
2. Zero @kurose or third-party watermarks anywhere; zero unmasked burned-in source subtitles.
3. 100% Real-World 4K/1080p Tokyo Camera Footage across all 28 shots (zero AI/CG, zero static Ken-Burns photos,
   zero internal scene cuts):
   - S01 (0.00-2.24s) & S28 (56.68-57.34s seamless same-take loop): Sony FX3 + 35mm f/1.4 GM 4K autumn portrait
     of @mame919tetote in a modest cream knit sweater (beauty_mame_fx3_part2.mp4 @ 6.30s & 5.64s).
   - S02-S27: Real Kabukicho neon, Shinagawa 9 AM salaryman rush, formal 45° ojigi suit bow, Tokyo office pressure,
     Shinjuku escalators, Omoide Yokocho izakaya alleys, real nomikai kanpai & oshaku sake pour, shy sweater-sleeve
     intern giggle, frosty draft beer pour, clean Torikizoku nomihodai touch-panel, Yamanote midnight shuden,
     suited train & Ginza sidewalk sleepers, smiling senior boss forgiveness, untouched smartphone & briefcase
     beside sleeping Tokyo train commuter, and Tokyo dawn.
4. Frame 0-5 (0.00-0.10s) burned-in Thumbnail Hook ("Innocent / Or Wild?! 💀" + Apple Color Emoji 💀 sticker).
5. 4-mode 3x3 mirror-tile transitions (spin_swirl, whip_horiz, push_vert, zoom_punch) + .05-grid-calibrated
   Red Arrows & Circles with zero facial occlusion.
"""
from __future__ import annotations

from pathlib import Path
from functools import lru_cache
import json
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "output/nightlife_jp_work"
PREP_DIR = WORK_DIR / "prep_clips_60fps_v3"
OUT_DIR = ROOT / "output"
CLIPS = ROOT / "assets/nightlife_jp_clips"

FONT_EN_BLACK = ROOT / "assets/fonts/ArchivoBlack-Regular.ttf"
FONT_JP_BOLD = ROOT / "assets/fonts/ZenKakuGothicNew-Bold.ttf"

W, H, FPS = 1080, 1920, 60
CLAUSES_META = json.loads((WORK_DIR / "clauses.json").read_text())
DURATION = CLAUSES_META["total_duration"]
TOTAL_FRAMES = int(round(DURATION * FPS))
WORDS = json.loads((WORK_DIR / "words.json").read_text())
KANJI_GLOSSARIES = [tuple(x) for x in CLAUSES_META["kanji_glossaries"]]

MAME_HOOK_CROP   = "crop=iw*0.44:ih*0.86:iw*0.18:ih*0.04,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
MAME_INTERN_CROP = "crop=iw*0.46:ih*0.86:iw*0.26:ih*0.06,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
KABUKI_CROP      = "crop=iw*0.56:ih*0.94:iw*0.22:ih*0.03,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
ALLEY_CROP       = "crop=iw*0.56:ih*0.94:iw*0.22:ih*0.03,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
LANTERN_CROP     = "crop=iw*0.56:ih*0.94:iw*0.24:ih*0.03,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"

BOW_FG_CROP      = "crop=iw*0.76:ih*0.84:iw*0.12:ih*0.02"
FX3_FG_CROP      = "crop=iw*0.74:ih*0.74:iw*0.13:ih*0.13"
KIRIN_FG_CROP    = "crop=iw*0.72:ih*0.80:iw*0.10:ih*0.10"
CLEAN_SUB_CROP   = "crop=iw*0.80:ih*0.76:iw*0.10:ih*0.02"
BOSS_FG_CROP     = "crop=iw*0.64:ih*0.84:iw*0.34:ih*0.04"
PHONE_FG_CROP    = "crop=iw*0.54:ih*0.72:iw*0.04:ih*0.14"
BRIEFCASE_CROP   = "crop=iw*0.72:ih*0.80:iw*0.18:ih*0.10"

TRANS_HALF_DUR = {
    "spin_swirl": 0.17,   # 20 frames @60fps
    "whip_horiz": 0.15,   # 18 frames @60fps
    "push_vert":  0.10,   # 12 frames @60fps
    "zoom_punch": 0.085,  # 10 frames @60fps
}

# ==============================================================================
# 28-SHOT REAL-FOOTAGE 60FPS TIMELINE (57.341s — Whisper + Waveform Word-Locked)
# ==============================================================================
SHOTS = [
    # --- ACT I: HOOK (0.00 - 4.86s) ---
    {
        "id": "S01_Hook_MameAutumn",
        "start": 0.00, "end": 2.24,
        "src": CLIPS / "beauty_mame_fx3_part2.mp4", "offset": 6.30,
        "mode": "custom_crop", "crop_vf": MAME_HOOK_CROP,
        "zoom": (1.00, 1.05),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [
                (0.00, 0.22, 0.23), (0.045, 0.22, 0.23), (0.18, 0.28, 0.225),
                (0.35, 0.33, 0.22), (0.60, 0.37, 0.22), (0.85, 0.395, 0.22), (1.00, 0.40, 0.22),
            ],
            "angle": 28,
            "from_thumb_scale": True,
        },
    },
    {
        "id": "S02_Hook_KabukichoNeonWild",
        "start": 2.24, "end": 4.86,
        "src": CLIPS / "kabukicho_neon_4k.mp4", "offset": 14.50,
        "mode": "custom_crop", "crop_vf": KABUKI_CROP,
        "zoom": (1.02, 1.09),
        "trans_out": "spin_swirl",  # 360° Spin-Swirl into Act II (9 AM Tatemae)!
    },

    # --- ACT II: DAYTIME TATEMAE PRESSURE COOKER (4.86 - 16.00s) ---
    {
        "id": "S03_Act2_9AMSuitsMarch",
        "start": 4.86, "end": 6.78,
        "src": CLIPS / "shinagawa_morning_suits_4k.mp4", "offset": 22.00,
        "mode": "tall_card", "zoom": (1.00, 1.06),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [(0.00, 0.50, 0.44), (1.00, 0.50, 0.44)],
            "angle": 90,
        },
    },
    {
        "id": "S04_Act2_PoliteBowMask",
        "start": 6.78, "end": 8.53,
        "src": CLIPS / "jp_business_manners_suits.mp4", "offset": 60.20,
        "mode": "tall_card", "crop_vf": BOW_FG_CROP,
        "zoom": (1.02, 1.07),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.40, 0.33), (0.18, 0.41, 0.345), (0.35, 0.41, 0.36),
                (0.60, 0.40, 0.385), (0.85, 0.39, 0.40), (1.00, 0.39, 0.40),
            ],
            "angle": 155,
        },
    },
    {
        "id": "S05_Act2_TatemaeOffice",
        "start": 8.53, "end": 10.74,
        "src": CLIPS / "paolo_office_worker.mp4", "offset": 39.05,
        "mode": "tall_card", "zoom": (1.01, 1.07),
        "trans_out": "zoom_punch",
    },
    {
        "id": "S06_Act2_SeniorBossMeeting",
        "start": 10.74, "end": 12.46,
        "src": CLIPS / "fx3_izakaya_film.mp4", "offset": 12.60,
        "mode": "tall_card", "crop_vf": FX3_FG_CROP,
        "zoom": (1.02, 1.08),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.60, 0.36), (0.30, 0.625, 0.36), (0.60, 0.65, 0.36),
                (0.88, 0.67, 0.36), (1.00, 0.675, 0.36),
            ],
            "angle": 25,
        },
    },
    {
        "id": "S07_Act2_StallCareerDesk",
        "start": 12.46, "end": 13.98,
        "src": CLIPS / "paolo_salaryman_office.mp4", "offset": 57.90,
        "mode": "tall_card", "zoom": (1.02, 1.08),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [(0.00, 0.35, 0.28), (0.30, 0.355, 0.28), (0.65, 0.37, 0.275), (1.00, 0.355, 0.275)],
            "angle": 22,
        },
    },
    {
        "id": "S08_Act2_StressAllDayRush",
        "start": 13.98, "end": 16.00,
        "src": CLIPS / "shinjuku_dusk_towers_rush.mp4", "offset": 33.50,
        "mode": "tall_card", "zoom": (1.02, 1.09),
        "trans_out": "spin_swirl",  # 360° Spin-Swirl into Act III (10 PM Nomikai)!
        "arrow": {
            "kfs": [(0.00, 0.45, 0.415), (0.30, 0.45, 0.40), (0.60, 0.455, 0.385), (1.00, 0.46, 0.365)],
            "angle": 90,
        },
        "emote": {
            "kind": "anger_vein",
            "kfs": [(0.00, 0.88, 0.27), (1.00, 0.88, 0.27)],
        },
    },

    # --- ACT III: 10 PM NOMIKAI & BUREIKOU RELEASE VALVE (16.00 - 36.00s) ---
    {
        "id": "S09_Act3_10PMAlleyFlood",
        "start": 16.00, "end": 18.36,
        "src": CLIPS / "omoide_yokocho_4k_a.mp4", "offset": 11.20,
        "mode": "custom_crop", "crop_vf": ALLEY_CROP,
        "zoom": (1.01, 1.07),
        "trans_out": "zoom_punch",
    },
    {
        "id": "S10_Act3_YakitoriLanterns",
        "start": 18.36, "end": 20.06,
        "src": CLIPS / "omoide_inside_izakaya.mp4", "offset": 18.00,
        "mode": "custom_crop", "crop_vf": LANTERN_CROP,
        "zoom": (1.02, 1.08),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.80, 0.34), (0.15, 0.73, 0.35), (0.30, 0.65, 0.365),
                (0.45, 0.58, 0.38), (0.65, 0.51, 0.39), (0.85, 0.48, 0.395), (1.00, 0.48, 0.395),
            ],
            "angle": 25,
        },
    },
    {
        "id": "S11_Act3_NomikaiKanpai",
        "start": 20.06, "end": 22.12,
        "src": CLIPS / "jpbyfood_salaryman_izakaya.mp4", "offset": 85.20,
        "mode": "tall_card", "crop_vf": CLEAN_SUB_CROP,
        "zoom": (1.02, 1.09),
        "trans_out": "zoom_punch",
        "red_circle": {
            "kfs": [
                (0.00, 0.575, 0.495), (0.30, 0.58, 0.495), (0.45, 0.585, 0.492),
                (0.60, 0.59, 0.488), (0.75, 0.58, 0.468), (0.88, 0.56, 0.448), (1.00, 0.55, 0.435),
            ],
            "rx": 0.098, "ry": 0.040,
        },
        "arrow": {
            "kfs": [
                (0.00, 0.47, 0.468), (0.30, 0.475, 0.468), (0.45, 0.48, 0.465),
                (0.60, 0.485, 0.46), (0.75, 0.475, 0.44), (0.88, 0.455, 0.42), (1.00, 0.445, 0.408),
            ],
            "angle": 28,
        },
    },
    {
        "id": "S12_Act3_BureikouLaugh",
        "start": 22.12, "end": 25.06,
        "src": CLIPS / "beauty_kirin_harekaze_making.mp4", "offset": 47.00,
        "mode": "tall_card", "crop_vf": KIRIN_FG_CROP,
        "zoom": (1.01, 1.07),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.37, 0.475), (0.15, 0.38, 0.445), (0.30, 0.40, 0.415),
                (0.45, 0.40, 0.415), (0.60, 0.395, 0.425), (0.75, 0.385, 0.435), (1.00, 0.38, 0.445),
            ],
            "angle": 145,
        },
    },
    {
        "id": "S13_Act3_EraseOfficeRank",
        "start": 25.06, "end": 27.32,
        "src": CLIPS / "jpbyfood_salaryman_izakaya.mp4", "offset": 64.50,
        "mode": "tall_card", "crop_vf": CLEAN_SUB_CROP,
        "zoom": (1.01, 1.06),
        "trans_out": "zoom_punch",
    },
    {
        "id": "S14_Act3_QuietInternGiggle",
        "start": 27.32, "end": 29.92,
        "src": CLIPS / "beauty_mame_fx3_part2.mp4", "offset": 62.28,
        "mode": "custom_crop", "crop_vf": MAME_INTERN_CROP,
        "zoom": (1.00, 1.05),
        "trans_out": "whip_horiz",  # Fast Whip-Pan out of whispered intern into frosty beers!
        "arrow": {
            "kfs": [(0.00, 0.70, 0.32), (0.30, 0.70, 0.32), (0.65, 0.70, 0.32), (1.00, 0.71, 0.32)],
            "angle": 155,
        },
    },
    {
        "id": "S15_Act3_FrostyBeerPour",
        "start": 29.92, "end": 31.68,
        "src": CLIPS / "izakaya_beer_foam.mp4", "offset": 1.60,
        "mode": "tall_card", "zoom": (1.02, 1.09),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [
                (0.00, 0.31, 0.31), (0.15, 0.34, 0.31), (0.35, 0.37, 0.31),
                (0.55, 0.365, 0.31), (0.75, 0.34, 0.31), (1.00, 0.33, 0.31),
            ],
            "angle": 22,
        },
    },
    {
        "id": "S16_Act3_15DollarNomihodai",
        "start": 31.68, "end": 33.86,
        "src": CLIPS / "salaryman_torikizoku_nomikai.mp4", "offset": 89.80,
        "mode": "tall_card", "crop_vf": CLEAN_SUB_CROP,
        "blur_bar": (0.672, 0.708),
        "zoom": (1.02, 1.08),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.50, 0.42), (0.30, 0.525, 0.42), (0.55, 0.535, 0.42),
                (0.80, 0.515, 0.42), (1.00, 0.50, 0.42),
            ],
            "angle": 25,
        },
    },
    {
        "id": "S17_Act3_SpeakRealMind",
        "start": 33.86, "end": 36.00,
        "src": CLIPS / "fx3_izakaya_film.mp4", "offset": 125.00,
        "mode": "tall_card", "crop_vf": FX3_FG_CROP,
        "zoom": (1.01, 1.07),
        "trans_out": "spin_swirl",  # 360° Spin-Swirl into Act IV (Midnight Shuden)!
    },

    # --- ACT IV: MIDNIGHT SHUDEN CLIFF & SUITED SLEEPERS (36.00 - 50.56s) ---
    {
        "id": "S18_Act4_MidnightShuden",
        "start": 36.00, "end": 38.82,
        "src": CLIPS / "shibuya_night_station_4k.mp4", "offset": 24.50,
        "mode": "tall_card", "zoom": (1.01, 1.07),
        "trans_out": "zoom_punch",
        "arrow": {
            "delay_s": 1.44,
            "kfs": [
                (0.50, 0.945, 0.36), (0.60, 0.915, 0.36), (0.70, 0.890, 0.36),
                (0.80, 0.868, 0.36), (0.90, 0.850, 0.36), (1.00, 0.835, 0.36),
            ],
            "angle": 20,
        },
    },
    {
        "id": "S19_Act4_StrandedDowntown",
        "start": 38.82, "end": 41.64,
        "src": CLIPS / "shinjuku_missed_shuden.mp4", "offset": 41.55,
        "mode": "tall_card", "zoom": (1.02, 1.08),
        "trans_out": "push_vert",
    },
    {
        "id": "S20_Act4_AsleepSuitTrain",
        "start": 41.64, "end": 44.55,
        "src": CLIPS / "nippon_inemuri_train.mp4", "offset": 29.20,
        "mode": "tall_card", "zoom": (1.02, 1.08),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [(0.00, 0.64, 0.33), (0.30, 0.668, 0.33), (0.65, 0.65, 0.33), (1.00, 0.645, 0.33)],
            "angle": 20,
        },
    },
    {
        "id": "S21_Act4_SidewalkSuits",
        "start": 44.55, "end": 46.56,
        "src": CLIPS / "ginza_sleeping_salaryman.mp4", "offset": 1.20,
        "mode": "tall_card", "zoom": (1.02, 1.08),
        "trans_out": "whip_horiz",  # Whip-Pan into Boss Forgiveness Twist!
        "arrow": {
            "kfs": [
                (0.00, 0.90, 0.34), (0.18, 0.765, 0.34), (0.30, 0.615, 0.345),
                (0.45, 0.555, 0.345), (0.67, 0.495, 0.35), (0.79, 0.365, 0.36),
                (0.90, 0.225, 0.37), (1.00, 0.12, 0.38),
            ],
            "angle": 140,
        },
        "emote": {
            "kind": "shout_bang",
            "kfs": [
                (0.00, 0.52, 0.25), (0.15, 0.38, 0.25), (0.30, 0.21, 0.25),
                (0.45, 0.16, 0.25), (0.75, 0.15, 0.25), (1.00, 0.15, 0.25),
            ],
        },
    },
    {
        "id": "S22_Act4_BossesForgiveBow",
        "start": 46.56, "end": 48.50,
        "src": CLIPS / "jp_meeting_etiquette_suits.mp4", "offset": 71.90,
        "mode": "tall_card", "crop_vf": BOSS_FG_CROP,
        "zoom": (1.01, 1.07),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [(0.00, 0.30, 0.33), (0.35, 0.30, 0.33), (0.70, 0.29, 0.33), (1.00, 0.29, 0.33)],
            "angle": 155,
        },
    },
    {
        "id": "S23_Act4_GaveEverything",
        "start": 48.50, "end": 50.56,
        "src": CLIPS / "friday_salaryman_beer.mp4", "offset": 73.50,
        "mode": "tall_card", "crop_vf": CLEAN_SUB_CROP,
        "zoom": (1.02, 1.08),
        "trans_out": "spin_swirl",  # 360° Spin-Swirl into Act V High-Trust Climax!
    },

    # --- ACT V: HIGH-TRUST SAFETY CLIMAX MONTAGE (50.56 - 56.68s) ---
    {
        "id": "S24_Act5_SafeTrainSleeper",
        "start": 50.56, "end": 52.18,
        "src": CLIPS / "nippon_inemuri_train.mp4", "offset": 66.55,
        "mode": "tall_card", "zoom": (1.02, 1.09),
        "trans_out": "zoom_punch",
        "arrow": {
            "kfs": [
                (0.00, 0.76, 0.275), (0.30, 0.77, 0.275), (0.65, 0.775, 0.275),
                (1.00, 0.78, 0.275),
            ],
            "angle": 150,
        },
    },
    {
        "id": "S25_Act5_UntouchedPhone",
        "start": 52.18, "end": 53.24,
        "src": CLIPS / "fx3_izakaya_film.mp4", "offset": 22.10,
        "mode": "tall_card", "crop_vf": PHONE_FG_CROP,
        "zoom": (1.02, 1.08),
        "trans_out": "push_vert",
        "arrow": {
            "kfs": [
                (0.00, 0.33, 0.42), (0.15, 0.36, 0.42), (0.30, 0.40, 0.42),
                (0.45, 0.43, 0.42), (0.75, 0.43, 0.42), (1.00, 0.435, 0.42),
            ],
            "angle": 20,
        },
    },
    {
        "id": "S26_Act5_UntouchedBriefcase",
        "start": 53.24, "end": 55.10,
        "src": CLIPS / "nippon_inemuri_train.mp4", "offset": 75.75,
        "mode": "tall_card", "crop_vf": BRIEFCASE_CROP,
        "zoom": (1.02, 1.08),
        "trans_out": "zoom_punch",
        "red_circle": {
            "kfs": [
                (0.00, 0.21, 0.325), (0.18, 0.23, 0.325), (0.35, 0.23, 0.325),
                (0.65, 0.215, 0.325), (0.85, 0.205, 0.325), (1.00, 0.20, 0.325),
            ],
            "rx": 0.065, "ry": 0.068,
        },
        "arrow": {
            "kfs": [
                (0.00, 0.14, 0.285), (0.18, 0.16, 0.285), (0.35, 0.16, 0.285),
                (0.65, 0.145, 0.285), (0.85, 0.135, 0.285), (1.00, 0.13, 0.285),
            ],
            "angle": 32,
        },
    },
    {
        "id": "S27_Act5_TillSunriseDawn",
        "start": 55.10, "end": 56.68,
        "src": CLIPS / "japan_city_sunrise.mp4", "offset": 6.00,
        "mode": "tall_card", "zoom": (1.02, 1.08),
        "trans_out": "zoom_punch",
    },

    # --- DOUBLE-LOCK INFINITE LOOP BRIDGE (56.68 - 57.341s -> Seamless Same-Take into S01 @6.30s!) ---
    {
        "id": "S28_Loop_MatchShot01",
        "start": 56.68, "end": DURATION,
        "src": CLIPS / "beauty_mame_fx3_part2.mp4", "offset": 5.64,
        "mode": "custom_crop", "crop_vf": MAME_HOOK_CROP,
        "zoom": (1.00, 1.00),
        "arrow": {
            "kfs": [(0.00, 0.205, 0.235), (0.40, 0.215, 0.232), (0.82, 0.22, 0.23), (1.00, 0.22, 0.23)],
            "angle": 28,
            "to_thumb_scale": True,
        },
    },
]


@lru_cache(None)
def get_font(path_str: str, size: int):
    return ImageFont.truetype(path_str, max(14, int(size)))


def eval_kfs(kfs: list, prog: float, cur_z: float) -> tuple[int, int]:
    prog = max(0.0, min(1.0, prog))
    if len(kfs) == 1 or prog <= kfs[0][0]:
        ux, uy = kfs[0][1], kfs[0][2]
    elif prog >= kfs[-1][0]:
        ux, uy = kfs[-1][1], kfs[-1][2]
    else:
        ux, uy = kfs[-1][1], kfs[-1][2]
        for i in range(len(kfs) - 1):
            f0, x0, y0 = kfs[i]
            f1, x1, y1 = kfs[i + 1]
            if f0 <= prog <= f1:
                alpha = (prog - f0) / max(1e-6, f1 - f0)
                ux = x0 + (x1 - x0) * alpha
                uy = y0 + (y1 - y0) * alpha
                break
    sx = int(round(W * (0.5 + (ux - 0.5) * cur_z)))
    sy = int(round(H * (0.5 + (uy - 0.5) * cur_z)))
    return sx, sy


def prepare_60fps_clips():
    PREP_DIR.mkdir(parents=True, exist_ok=True)
    for idx, s in enumerate(SHOTS):
        out_mp4 = PREP_DIR / f"shot_{idx+1:02d}_{s['id']}.mp4"
        s["prep_path"] = out_mp4
        if out_mp4.exists() and out_mp4.stat().st_size > 20_000:
            continue
        dur = (s["end"] - s["start"]) + (0.08 if idx == len(SHOTS) - 1 else 0.30)
        if s["mode"] == "tall_card":
            fg_expr = s.get("crop_vf") or "crop=ih*1.12:ih:(iw-ih*1.12)/2:0"
            vf = (
                f"split=2[bg][fg];"
                f"[bg]crop=iw*0.80:ih*0.76:iw*0.10:ih*0.03,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=35,eq=brightness=-0.08[bg2];"
                f"[fg]{fg_expr},scale=1080:964[fg2];"
                f"[bg2][fg2]overlay=(W-w)/2:390,fps={FPS},format=yuv420p"
            )
            cmd = [
                "ffmpeg", "-y", "-ss", f"{s['offset']:.2f}", "-i", str(s["src"]),
                "-t", f"{dur:.2f}", "-vf", vf,
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out_mp4),
            ]
        elif s["mode"] == "custom_crop":
            vf = f"{s['crop_vf']},fps={FPS},format=yuv420p"
            cmd = [
                "ffmpeg", "-y", "-ss", f"{s['offset']:.2f}", "-i", str(s["src"]),
                "-t", f"{dur:.2f}", "-vf", vf,
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out_mp4),
            ]
        else:
            vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS},format=yuv420p"
            cmd = [
                "ffmpeg", "-y", "-ss", f"{s['offset']:.2f}", "-i", str(s["src"]),
                "-t", f"{dur:.2f}", "-vf", vf,
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out_mp4),
            ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[Prep 60fps v3] {idx+1:02d}/{len(SHOTS)}: {s['id']} ({dur:.2f}s)")


# ==============================================================================
# 4-MODE MOTION-TILE TRANSITION ENGINE
# ==============================================================================
def build_mirror_tile_3x3(small_rgb: Image.Image) -> Image.Image:
    sw, sh = small_rgb.size
    flip_x = small_rgb.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    flip_y = small_rgb.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    flip_xy = flip_x.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    tile = Image.new("RGB", (sw * 3, sh * 3))
    rows = [
        (flip_xy, flip_y, flip_xy),
        (flip_x,  small_rgb, flip_x),
        (flip_xy, flip_y, flip_xy),
    ]
    for r_i, row in enumerate(rows):
        for c_i, im in enumerate(row):
            tile.paste(im, (c_i * sw, r_i * sh))
    return tile


def blend_images(imgs: list[Image.Image]) -> Image.Image:
    acc = imgs[0]
    for k in range(1, len(imgs)):
        acc = Image.blend(acc, imgs[k], 1.0 / (k + 1))
    return acc


def apply_spin_swirl(rgb_img: Image.Image, u: float) -> Image.Image:
    hw, hh = 540, 960
    small = rgb_img.resize((hw, hh), Image.Resampling.BILINEAR)
    tile = build_mirror_tile_3x3(small)
    cx, cy = hw * 1.5, hh * 1.5

    if u < 0.5:
        p = max(0.0, min(1.0, u * 2.0))
        ease = p ** 2.2
        scale = 1.0 - 0.30 * ease
        base_deg = -150.0 * ease
        blur_span = 26.0 * (p ** 1.4)
    else:
        q = max(0.0, min(1.0, (1.0 - u) * 2.0))
        ease = q ** 2.2
        scale = 1.0 - 0.30 * ease
        base_deg = +150.0 * ease
        blur_span = 26.0 * (q ** 1.4)

    crop_w = int(round(hw / max(0.45, scale)))
    crop_h = int(round(hh / max(0.45, scale)))
    x0 = int(round(cx - crop_w / 2.0))
    y0 = int(round(cy - crop_h / 2.0))

    samples = []
    for tap in (-1.0, -0.5, 0.0, 0.5, 1.0):
        ang = base_deg + tap * blur_span
        rot = tile.rotate(ang, resample=Image.Resampling.BILINEAR, center=(cx, cy))
        sub = rot.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((hw, hh), Image.Resampling.BILINEAR)
        samples.append(sub)
    return blend_images(samples).resize((W, H), Image.Resampling.BILINEAR)


def apply_whip_horiz(rgb_img: Image.Image, u: float) -> Image.Image:
    hw, hh = 540, 960
    small = rgb_img.resize((hw, hh), Image.Resampling.BILINEAR)
    tile = build_mirror_tile_3x3(small)
    cx, cy = hw * 1.5, hh * 1.5

    if u < 0.5:
        p = max(0.0, min(1.0, u * 2.0))
        scale = 1.0 - 0.44 * math.sin(math.pi * 0.5 * p)
        dx = hw * 1.18 * (p ** 2.5)
        streak = hw * 0.24 * (p ** 1.5)
    else:
        q = max(0.0, min(1.0, (1.0 - u) * 2.0))
        scale = 1.0 - 0.44 * math.sin(math.pi * 0.5 * q)
        dx = -hw * 1.18 * (q ** 2.5)
        streak = hw * 0.24 * (q ** 1.5)

    crop_w = int(round(hw / max(0.45, scale)))
    crop_h = int(round(hh / max(0.45, scale)))

    samples = []
    for tap in (-1.0, -0.66, -0.33, 0.0, 0.33, 0.66, 1.0):
        cur_cx = cx + dx + tap * streak
        x0 = max(0, min(tile.width - crop_w, int(round(cur_cx - crop_w / 2.0))))
        y0 = max(0, min(tile.height - crop_h, int(round(cy - crop_h / 2.0))))
        sub = tile.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((hw, hh), Image.Resampling.BILINEAR)
        samples.append(sub)
    return blend_images(samples).resize((W, H), Image.Resampling.BILINEAR)


def apply_push_vert(out_rgb: Image.Image, in_rgb: Image.Image, u: float) -> Image.Image:
    hw, hh = 540, 960
    s_out = out_rgb.resize((hw, hh), Image.Resampling.BILINEAR)
    s_in = in_rgb.resize((hw, hh), Image.Resampling.BILINEAR)

    tall = Image.new("RGB", (hw, hh * 4))
    tall.paste(s_out.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, 0))
    tall.paste(s_out, (0, hh))
    tall.paste(s_in, (0, hh * 2))
    tall.paste(s_in.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, hh * 3))

    ease = u * u * (3.0 - 2.0 * u)
    base_y = hh + ease * hh
    streak = hh * 0.08 * math.sin(math.pi * max(0.0, min(1.0, u)))

    samples = []
    for tap in (-1.0, -0.5, 0.0, 0.5, 1.0):
        y0 = max(0, min(hh * 3, int(round(base_y + tap * streak))))
        samples.append(tall.crop((0, y0, hw, y0 + hh)))
    return blend_images(samples).resize((W, H), Image.Resampling.BILINEAR)


def apply_zoom_punch(rgb_img: Image.Image, u: float) -> Image.Image:
    hw, hh = 540, 960
    small = rgb_img.resize((hw, hh), Image.Resampling.BILINEAR)
    tile = build_mirror_tile_3x3(small)
    cx, cy = hw * 1.5, hh * 1.5

    if u < 0.5:
        p = max(0.0, min(1.0, u * 2.0))
        base_scale = 1.0 + 0.42 * (p ** 2.2)
        span = 0.10 * p
    else:
        q = max(0.0, min(1.0, (1.0 - u) * 2.0))
        base_scale = 1.0 - 0.28 * (q ** 2.2)
        span = 0.08 * q

    samples = []
    for tap in (-1.0, -0.33, 0.33, 1.0):
        sc = max(0.50, base_scale + tap * span)
        cw = int(round(hw / sc))
        ch = int(round(hh / sc))
        x0 = int(round(cx - cw / 2.0))
        y0 = int(round(cy - ch / 2.0))
        samples.append(tile.crop((x0, y0, x0 + cw, y0 + ch)).resize((hw, hh), Image.Resampling.BILINEAR))
    return blend_images(samples).resize((W, H), Image.Resampling.BILINEAR)


# ==============================================================================
# FOREGROUND HUD, ARROWS, EMOTES & CAPTIONS (ZERO WATERMARK!)
# ==============================================================================
def draw_arrow_tip_at(canvas: Image.Image, tx: int, ty: int, angle_deg: float, t: float = 0.0, scale: float = 1.0, osc_amp: float = 1.0):
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    px, py = -uy, ux
    gap = (6.0 + 4.5 * (0.5 + 0.5 * osc_amp * math.sin(t * 13.0))) * scale

    d_tip = gap
    d_neck = gap + 64.0 * scale
    d_tail = gap + 142.0 * scale
    w_head = 46.0 * scale
    w_shaft = 19.0 * scale

    def pt(d_back: float, w_perp: float) -> tuple[float, float]:
        return (tx - d_back * ux + w_perp * px, ty - d_back * uy + w_perp * py)

    pts = [
        pt(d_tip, 0.0),
        pt(d_neck, -w_head),
        pt(d_neck, -w_shaft),
        pt(d_tail, -w_shaft),
        pt(d_tail, +w_shaft),
        pt(d_neck, +w_shaft),
        pt(d_neck, +w_head),
    ]

    draw = ImageDraw.Draw(canvas)
    shadow_pts = [(x + 5, y + 6) for x, y in pts]
    draw.polygon(shadow_pts, fill=(0, 0, 0, 185))
    draw.polygon(pts, fill=(255, 18, 18, 255), outline=(255, 255, 255, 255), width=max(4, int(round(8 * scale))))


def draw_emote(canvas: Image.Image, emote_cfg: dict, prog: float, cur_z: float, t: float, local_t: float):
    if local_t < emote_cfg.get("delay_s", 0.0):
        return
    d = ImageDraw.Draw(canvas)
    kind = emote_cfg["kind"]
    cx, cy = eval_kfs(emote_cfg["kfs"], prog, cur_z)
    pulse = 1.0 + 0.08 * math.sin(t * 16.0)
    if kind == "anger_vein":
        r = int(round(38 * pulse))
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            p1 = (cx + dx * r, cy + dy * 10)
            p2 = (cx + dx * 10, cy + dy * 10)
            p3 = (cx + dx * 10, cy + dy * r)
            d.line([p1, p2, p3], fill=(255, 255, 255, 255), width=14, joint="curve")
            d.line([p1, p2, p3], fill=(255, 22, 22, 255), width=8, joint="curve")
    elif kind == "shout_bang":
        bw, bh = int(round(85 * pulse)), int(round(52 * pulse))
        d.rounded_rectangle((cx - bw, cy - bh, cx + bw, cy + bh), radius=26, fill=(255, 255, 255, 245), outline=(0, 0, 0, 255), width=6)
        f = get_font(str(FONT_EN_BLACK), int(round(64 * pulse)))
        d.text((cx, cy), "!!!", font=f, fill=(255, 20, 20, 255), anchor="mm")


@lru_cache(None)
def get_skull_sticker(size_px: int = 108) -> Image.Image:
    emoji_font = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
    raw = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    rd = ImageDraw.Draw(raw)
    rd.text((24, 24), "💀", font=emoji_font, embedded_color=True)
    bbox = raw.getbbox() or (24, 24, 184, 184)
    glyph = raw.crop(bbox).resize((size_px, size_px), Image.Resampling.LANCZOS)

    pad = 18
    out = Image.new("RGBA", (size_px + pad * 2, size_px + pad * 2), (0, 0, 0, 0))
    alpha = glyph.split()[3]
    stroke_mask = alpha.filter(ImageFilter.MaxFilter(17))
    shadow_mask = stroke_mask.filter(ImageFilter.GaussianBlur(radius=4))

    shadow_img = Image.new("RGBA", glyph.size, (0, 0, 0, 220))
    stroke_img = Image.new("RGBA", glyph.size, (0, 0, 0, 255))
    out.paste(shadow_img, (pad + 6, pad + 8), shadow_mask)
    out.paste(stroke_img, (pad, pad), stroke_mask)
    out.paste(glyph, (pad, pad), glyph)
    return out


def draw_thumbnail_banner(canvas: Image.Image):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    f1 = get_font(str(FONT_EN_BLACK), 94)

    # Line 1: Pure White setup ("Innocent")
    t1 = "Innocent"
    y1 = 1305
    d.text((W // 2 + 6, y1 + 8), t1, font=f1, fill=(0, 0, 0, 235), anchor="mm", stroke_width=18, stroke_fill=(0, 0, 0, 235))
    d.text((W // 2, y1), t1, font=f1, fill=(255, 255, 255, 255), anchor="mm", stroke_width=15, stroke_fill=(0, 0, 0, 255))

    # Line 2: Coral Red ("Or") + Canary Yellow ("Wild?!") + Apple Color Emoji 💀
    # Position via stroked/sticker visual bounding boxes so outlines never collide and composite centers at W/2.
    t2_a = "Or"
    t2_b = "Wild?!"
    y2 = 1440
    f2_px = 112
    skull_px = 108
    skull = get_skull_sticker(skull_px)
    sk_bb = skull.getbbox() or (0, 0, skull.width, skull.height)
    ws_vis = sk_bb[2] - sk_bb[0]
    gap_ab = 22
    gap_bs = 20

    f2 = get_font(str(FONT_EN_BLACK), f2_px)
    while f2_px > 82:
        f2 = get_font(str(FONT_EN_BLACK), f2_px)
        bb_a = d.textbbox((0, y2), t2_a, font=f2, anchor="lm", stroke_width=16)
        bb_b = d.textbbox((0, y2), t2_b, font=f2, anchor="lm", stroke_width=16)
        if (bb_a[2] - bb_a[0]) + gap_ab + (bb_b[2] - bb_b[0]) + gap_bs + ws_vis <= 960:
            break
        f2_px -= 4

    bb_a = d.textbbox((0, y2), t2_a, font=f2, anchor="lm", stroke_width=16)
    bb_b = d.textbbox((0, y2), t2_b, font=f2, anchor="lm", stroke_width=16)
    wa_vis = bb_a[2] - bb_a[0]
    wb_vis = bb_b[2] - bb_b[0]
    total_vis_w = wa_vis + gap_ab + wb_vis + gap_bs + ws_vis
    vis_x0 = (W - total_vis_w) / 2.0

    # Draw "Or"
    xa = vis_x0 - bb_a[0]
    d.text((xa + 6, y2 + 8), t2_a, font=f2, fill=(0, 0, 0, 235), anchor="lm", stroke_width=20, stroke_fill=(0, 0, 0, 235))
    d.text((xa, y2), t2_a, font=f2, fill=(255, 77, 77, 255), anchor="lm", stroke_width=16, stroke_fill=(0, 0, 0, 255))

    # Draw "Wild?!"
    xb = vis_x0 + wa_vis + gap_ab - bb_b[0]
    d.text((xb + 6, y2 + 8), t2_b, font=f2, fill=(0, 0, 0, 235), anchor="lm", stroke_width=20, stroke_fill=(0, 0, 0, 235))
    d.text((xb, y2), t2_b, font=f2, fill=(255, 230, 0, 255), anchor="lm", stroke_width=16, stroke_fill=(0, 0, 0, 255))

    # Composite 💀 sticker optically centered against stroked Line 2
    sx = int(round(vis_x0 + wa_vis + gap_ab + wb_vis + gap_bs - sk_bb[0]))
    sy = int(round((bb_b[1] + bb_b[3]) / 2.0 - (sk_bb[1] + sk_bb[3]) / 2.0))
    overlay.alpha_composite(skull, (sx, sy))

    canvas.alpha_composite(overlay)
    draw_arrow_tip_at(canvas, int(round(W * 0.22)), int(round(H * 0.23)), 28, t=0.0, scale=1.18)


def render_caption(canvas: Image.Image, t: float):
    d = None
    cx, cy = W // 2, 1155

    active_w = None
    for w in WORDS:
        if w["start"] <= t < w["end"]:
            active_w = w
            break

    if active_w is not None:
        local_dt = max(0.0, t - active_w["start"])
        if local_dt < 0.017:
            scale = 0.82
        elif local_dt < 0.034:
            scale = 1.05
        else:
            scale = 1.00

        base_px = 45 if active_w["shrink"] else 90
        font_px = int(round(base_px * scale))
        font = get_font(str(FONT_EN_BLACK), font_px)

        d = ImageDraw.Draw(canvas)
        txt = active_w["text"]
        while font_px > 42 and d.textlength(txt, font=font) > 950:
            font_px -= 3
            font = get_font(str(FONT_EN_BLACK), font_px)

        fill_col = (255, 230, 0, 255) if active_w["yellow"] else (255, 255, 255, 255)
        d.text((cx + 6, cy + 7), txt, font=font, fill=(0, 0, 0, 225), anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0, 225))
        d.text((cx, cy), txt, font=font, fill=fill_col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0, 255))

    for k_start, k_end, k_txt in KANJI_GLOSSARIES:
        if k_start <= t <= k_end:
            if d is None:
                d = ImageDraw.Draw(canvas)
            kf = get_font(str(FONT_JP_BOLD), 50)
            d.text((cx + 4, 1252 + 4), k_txt, font=kf, fill=(0, 0, 0, 215), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0, 215))
            d.text((cx, 1252), k_txt, font=kf, fill=(255, 255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, 255))
            break


@lru_cache(None)
def get_feathered_blur_mask(by0: int, by1: int) -> Image.Image:
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle((0, by0, W, by1), fill=255)
    return mask.filter(ImageFilter.GaussianBlur(radius=20))


def prepare_broll_rgb(base_rgb: Image.Image, shot: dict, local_t: float) -> tuple[Image.Image, float, float]:
    dur = max(0.001, shot["end"] - shot["start"])
    prog = max(0.0, min(1.0, local_t / dur))
    z0, z1 = shot.get("zoom", (1.0, 1.04))
    cur_z = z0 + (z1 - z0) * prog

    if "blur_bar" in shot:
        by0_frac, by1_frac = shot["blur_bar"]
        by0, by1 = int(H * by0_frac), int(H * by1_frac)
        pad = 64
        ry0, ry1 = max(0, by0 - pad), min(H, by1 + pad)
        band = base_rgb.crop((0, ry0, W, ry1)).filter(ImageFilter.GaussianBlur(radius=36))
        dark = Image.new("RGB", band.size, (20, 22, 28))
        band = Image.blend(band, dark, 0.48)
        full_blur = base_rgb.copy()
        full_blur.paste(band, (0, ry0))
        mask = get_feathered_blur_mask(by0, by1)
        base_rgb = Image.composite(full_blur, base_rgb, mask)

    if abs(cur_z - 1.0) > 0.003:
        zw, zh = int(round(W * cur_z)), int(round(H * cur_z))
        scaled = base_rgb.resize((zw, zh), Image.Resampling.BILINEAR)
        x0 = (zw - W) // 2
        y0 = (zh - H) // 2
        base_rgb = scaled.crop((x0, y0, x0 + W, y0 + H))

    return base_rgb, prog, cur_z


def overlay_hud(broll_rgb: Image.Image, shot: dict, t: float, local_t: float, prog: float, cur_z: float, is_thumb: bool = False, in_transition: bool = False) -> Image.Image:
    canvas = broll_rgb.convert("RGBA")

    if is_thumb:
        draw_thumbnail_banner(canvas)
        return canvas

    if not in_transition:
        if "red_circle" in shot:
            rc = shot["red_circle"]
            cx, cy = eval_kfs(rc["kfs"], prog, cur_z)
            rx = int(round(rc["rx"] * W * cur_z))
            ry = int(round(rc["ry"] * H * cur_z))
            d = ImageDraw.Draw(canvas)
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(255, 255, 255, 255), width=14)
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(255, 20, 20, 255), width=8)

        if "arrow" in shot:
            arr = shot["arrow"]
            delay_s = arr.get("delay_s", 0.0)
            if local_t >= delay_s:
                age = local_t - delay_s
                t_arr = t
                osc_amp = 1.0
                if arr.get("from_thumb_scale"):
                    u_sc = min(1.0, max(0.0, (local_t - 0.10) / 0.15))
                    smooth = u_sc * u_sc * (3.0 - 2.0 * u_sc)
                    pop_sc = 1.18 - 0.18 * smooth
                    t_arr = max(0.0, t - 0.10)
                    osc_amp = smooth
                elif arr.get("to_thumb_scale") and prog >= 0.82:
                    u_sc = min(1.0, max(0.0, (prog - 0.82) / 0.18))
                    smooth = u_sc * u_sc * (3.0 - 2.0 * u_sc)
                    pop_sc = 1.00 + 0.18 * smooth
                    osc_amp = 1.0 - smooth
                else:
                    pop_sc = 0.80 + 0.25 * min(1.0, age / 0.06) if age < 0.06 else (1.05 - 0.05 * min(1.0, (age - 0.06) / 0.05))
                tx, ty = eval_kfs(arr["kfs"], prog, cur_z)
                draw_arrow_tip_at(canvas, tx, ty, arr["angle"], t=t_arr, scale=pop_sc, osc_amp=osc_amp)

        if "emote" in shot:
            draw_emote(canvas, shot["emote"], prog, cur_z, t, local_t)

    render_caption(canvas, t)
    return canvas


class ShotClipReader:
    def __init__(self, prep_path: Path):
        self.prep_path = prep_path
        self.proc = subprocess.Popen(
            ["ffmpeg", "-i", str(prep_path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        self.frames = {}
        self.next_idx = 0
        self.closed = False
        self.last_img = Image.new("RGB", (W, H), (14, 16, 22))

    def get_frame(self, local_f_idx: int) -> Image.Image:
        local_f_idx = max(0, local_f_idx)
        while not self.closed and self.next_idx <= local_f_idx:
            raw = self.proc.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                self.close()
                break
            im = Image.frombytes("RGB", (W, H), raw)
            self.frames[self.next_idx] = im
            self.last_img = im
            old_k = self.next_idx - 24
            if old_k in self.frames:
                del self.frames[old_k]
            self.next_idx += 1
        return self.frames.get(local_f_idx, self.last_img)

    def close(self):
        if not self.closed:
            self.closed = True
            if self.proc.stdout:
                self.proc.stdout.close()
            self.proc.wait()


def render_video_and_assets():
    prepare_60fps_clips()
    audio_wav = WORK_DIR / "mastered_audio.wav"

    final_mp4 = OUT_DIR / "Why_Polite_Japan_Goes_Wild_Short.mp4"
    thumb_jpg = OUT_DIR / "Why_Polite_Japan_Goes_Wild_Short_Thumb.jpg"
    contact_jpg = OUT_DIR / "Why_Polite_Japan_Goes_Wild_Short_Contact_Sheet.jpg"
    track_audit_jpg = OUT_DIR / "Why_Polite_Japan_Goes_Wild_Short_Arrow_Tracking_Audit.jpg"
    trans_audit_jpg = OUT_DIR / "Why_Polite_Japan_Goes_Wild_Short_Transitions_Audit.jpg"

    writer = subprocess.Popen(
        [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "-",
            "-i", str(audio_wav),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(final_mp4),
        ],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    active_readers: dict[int, ShotClipReader] = {}

    def fetch_shot_broll(idx: int, t_global: float) -> tuple[Image.Image, float, float]:
        if idx not in active_readers:
            active_readers[idx] = ShotClipReader(SHOTS[idx]["prep_path"])
        sh = SHOTS[idx]
        loc_t = max(0.0, t_global - sh["start"])
        loc_f = int(round(loc_t * FPS))
        raw_im = active_readers[idx].get_frame(loc_f)
        return prepare_broll_rgb(raw_im, sh, loc_t)

    shot_mid_samples = {}
    shot_track_strips = {i: {} for i in range(len(SHOTS)) if ("arrow" in SHOTS[i] or "emote" in SHOTS[i] or "red_circle" in SHOTS[i])}

    audit_boundaries = [
        (0,  "Zoom-Punch (S01->S02 @2.24s)"),
        (1,  "Spin-Swirl (S02->S03 @4.86s)"),
        (3,  "Vert-Push  (S04->S05 @8.53s)"),
        (7,  "Spin-Swirl (S08->S09 @16.00s)"),
        (13, "Whip-Horiz (S14->S15 @29.92s)"),
        (16, "Spin-Swirl (S17->S18 @36.00s)"),
        (20, "Whip-Horiz (S21->S22 @46.56s)"),
        (22, "Spin-Swirl (S23->S24 @50.56s)"),
    ]
    trans_audit_samples = {b_i: [] for b_i, _ in audit_boundaries}

    for f_idx in range(TOTAL_FRAMES):
        t = f_idx / FPS
        s_idx = len(SHOTS) - 1
        for i, s in enumerate(SHOTS):
            if s["start"] <= t < s["end"]:
                s_idx = i
                break

        for old_i in list(active_readers.keys()):
            if old_i < s_idx - 1:
                active_readers[old_i].close()
                del active_readers[old_i]

        shot = SHOTS[s_idx]
        loc_t = max(0.0, t - shot["start"])
        broll_cur, prog, cur_z = fetch_shot_broll(s_idx, t)

        in_trans = False
        out_kind = shot.get("trans_out")
        if out_kind and s_idx + 1 < len(SHOTS):
            hd = TRANS_HALF_DUR[out_kind]
            t_cut = shot["end"]
            if t >= t_cut - hd:
                in_trans = True
                u = 0.5 * (t - (t_cut - hd)) / hd
                if out_kind == "spin_swirl":
                    broll_cur = apply_spin_swirl(broll_cur, u)
                elif out_kind == "whip_horiz":
                    broll_cur = apply_whip_horiz(broll_cur, u)
                elif out_kind == "zoom_punch":
                    broll_cur = apply_zoom_punch(broll_cur, u)
                elif out_kind == "push_vert":
                    in_broll, _, _ = fetch_shot_broll(s_idx + 1, t)
                    broll_cur = apply_push_vert(broll_cur, in_broll, u)

        if not in_trans and s_idx > 0:
            prev_kind = SHOTS[s_idx - 1].get("trans_out")
            if prev_kind:
                hd = TRANS_HALF_DUR[prev_kind]
                t_cut = shot["start"]
                if t <= t_cut + hd:
                    in_trans = True
                    u = 0.5 + 0.5 * (t - t_cut) / hd
                    if prev_kind == "spin_swirl":
                        broll_cur = apply_spin_swirl(broll_cur, u)
                    elif prev_kind == "whip_horiz":
                        broll_cur = apply_whip_horiz(broll_cur, u)
                    elif prev_kind == "zoom_punch":
                        broll_cur = apply_zoom_punch(broll_cur, u)
                    elif prev_kind == "push_vert":
                        out_broll, _, _ = fetch_shot_broll(s_idx - 1, t)
                        broll_cur = apply_push_vert(out_broll, broll_cur, u)

        comp = overlay_hud(broll_cur, shot, t, loc_t, prog, cur_z, is_thumb=(f_idx < 6), in_transition=in_trans).convert("RGB")

        if f_idx == 0:
            comp.save(thumb_jpg, quality=95)
        if s_idx not in shot_mid_samples and prog >= 0.52 and not in_trans:
            shot_mid_samples[s_idx] = (t, comp.copy())

        if s_idx in shot_track_strips and not in_trans and t >= 0.11:
            arr_delay = shot.get("arrow", {}).get("delay_s", 0.0)
            if arr_delay > 0.0:
                sh_dur = max(0.01, shot["end"] - shot["start"])
                p0 = min(0.75, arr_delay / sh_dur + 0.03)
                audit_ps = [round(p0 + (0.88 - p0) * (k / 3.0), 3) for k in range(4)]
            else:
                audit_ps = [0.16, 0.42, 0.66, 0.86]
            for b_idx, target_p in enumerate(audit_ps):
                if b_idx not in shot_track_strips[s_idx] and prog >= target_p:
                    shot_track_strips[s_idx][b_idx] = (t, comp.copy())

        for b_i, _ in audit_boundaries:
            t_c = SHOTS[b_i]["end"]
            hd = TRANS_HALF_DUR[SHOTS[b_i]["trans_out"]]
            if (t_c - hd - 0.03) <= t <= (t_c + hd + 0.03) and (f_idx % 2 == 0) and len(trans_audit_samples[b_i]) < 10:
                trans_audit_samples[b_i].append((t, f_idx, comp.copy()))

        writer.stdin.write(comp.tobytes())
        if f_idx % 600 == 0 or f_idx == TOTAL_FRAMES - 1:
            print(f"[Render 60fps v3] Frame {f_idx+1}/{TOTAL_FRAMES} ({t:.2f}s / {DURATION:.2f}s)", flush=True)

    for rd in active_readers.values():
        rd.close()
    writer.stdin.close()
    writer.wait()

    # 1. Save 28-Shot Contact Sheet
    cols = 4
    rows = math.ceil(len(SHOTS) / cols)
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 14, 18))
    sd = ImageDraw.Draw(sheet)
    for idx in range(len(SHOTS)):
        if idx not in shot_mid_samples:
            continue
        st_t, img = shot_mid_samples[idx]
        tile = img.resize((tw - 6, th - 6), Image.Resampling.LANCZOS)
        gx, gy = (idx % cols) * tw + 3, (idx // cols) * th + 3
        sheet.paste(tile, (gx, gy))
        sd.rectangle((gx, gy, gx + 235, gy + 28), fill=(0, 0, 0))
        tr_lbl = SHOTS[idx].get("trans_out", "loop")
        sd.text((gx + 6, gy + 6), f"S{idx+1:02d} @{st_t:.1f}s -> {tr_lbl}", fill=(255, 230, 0))
    sheet.save(contact_jpg, quality=92)

    # 2. Save 4-Point Arrow Tracking Audit
    tracked_ids = sorted(shot_track_strips.keys())
    audit = Image.new("RGB", (4 * tw, len(tracked_ids) * th), (12, 14, 18))
    ad = ImageDraw.Draw(audit)
    for r_i, s_idx in enumerate(tracked_ids):
        for c_i in range(4):
            if c_i not in shot_track_strips[s_idx]:
                continue
            st_t, img = shot_track_strips[s_idx][c_i]
            tile = img.resize((tw - 4, th - 4), Image.Resampling.LANCZOS)
            gx, gy = c_i * tw + 2, r_i * th + 2
            audit.paste(tile, (gx, gy))
            ad.rectangle((gx, gy, gx + 195, gy + 26), fill=(0, 0, 0))
            ad.text((gx + 5, gy + 5), f"S{s_idx+1:02d} #{c_i+1} @{st_t:.2f}s", fill=(0, 255, 255))
    audit.save(track_audit_jpg, quality=90)

    # 3. Save Frame-by-Frame Inter-Source Transition Proof Sheet
    t_cols = 10
    tw2, th2 = 180, 320
    tr_sheet = Image.new("RGB", (t_cols * tw2, len(audit_boundaries) * th2), (12, 14, 18))
    td = ImageDraw.Draw(tr_sheet)
    for r_i, (b_i, label) in enumerate(audit_boundaries):
        samps = trans_audit_samples[b_i]
        for c_i, (st_t, fn, img) in enumerate(samps[:t_cols]):
            tile = img.resize((tw2 - 2, th2 - 2), Image.Resampling.LANCZOS)
            gx, gy = c_i * tw2 + 1, r_i * th2 + 1
            tr_sheet.paste(tile, (gx, gy))
            td.rectangle((gx, gy, gx + 176, gy + 36), fill=(0, 0, 0))
            td.text((gx + 4, gy + 3), f"{label[:22]}", fill=(255, 110, 110))
            td.text((gx + 4, gy + 19), f"f{fn:04d} ({st_t:.2f}s)", fill=(255, 235, 0))
    tr_sheet.save(trans_audit_jpg, quality=92)

    print(
        f"[Complete] Video: {final_mp4} | Thumb: {thumb_jpg} | "
        f"Contact: {contact_jpg} | Tracking Audit: {track_audit_jpg} | Transitions Audit: {trans_audit_jpg}"
    )


if __name__ == "__main__":
    render_video_and_assets()
