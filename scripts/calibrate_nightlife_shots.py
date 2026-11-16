#!/usr/bin/env python3
"""
Prepares all 28 60fps 1080x1920 clips in output/nightlife_jp_work/prep_clips_60fps_v3/,
runs foreground scdet + freezedetect + Ken-Burns live-video QC across full shot+buffer spans,
and generates .05/.10 coordinate-grid calibration sheets (calib_grid_part1.jpg .. calib_grid_part4.jpg)
across p = 0.00, 0.30, 0.65, 1.00 per .agents/rules/kurose-viral-shorts-blueprint.md Section 5.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "output/nightlife_jp_work"
PREP_DIR = WORK_DIR / "prep_clips_60fps_v3"
CLIPS = ROOT / "assets/nightlife_jp_clips"

W, H, FPS = 1080, 1920, 60
DURATION = json.loads((WORK_DIR / "clauses.json").read_text())["total_duration"]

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

SHOTS_BASE = [
    ("S01_Hook_MameAutumn",        0.00,  2.24, CLIPS / "beauty_mame_fx3_part2.mp4",       6.30, "custom_crop", MAME_HOOK_CROP),
    ("S02_Hook_KabukichoNeonWild", 2.24,  4.86, CLIPS / "kabukicho_neon_4k.mp4",          14.50, "custom_crop", KABUKI_CROP),
    ("S03_Act2_9AMSuitsMarch",     4.86,  6.78, CLIPS / "shinagawa_morning_suits_4k.mp4", 22.00, "tall_card",   None),
    ("S04_Act2_PoliteBowMask",     6.78,  8.53, CLIPS / "jp_business_manners_suits.mp4",  60.20, "tall_card",   BOW_FG_CROP),
    ("S05_Act2_TatemaeOffice",     8.53, 10.74, CLIPS / "paolo_office_worker.mp4",        39.05, "tall_card",   None),
    ("S06_Act2_SeniorBossMeeting",10.74, 12.46, CLIPS / "fx3_izakaya_film.mp4",           12.60, "tall_card",   FX3_FG_CROP),
    ("S07_Act2_StallCareerDesk",  12.46, 13.98, CLIPS / "paolo_salaryman_office.mp4",     57.90, "tall_card",   None),
    ("S08_Act2_StressAllDayRush", 13.98, 16.00, CLIPS / "shinjuku_dusk_towers_rush.mp4",  33.50, "tall_card",   None),
    ("S09_Act3_10PMAlleyFlood",   16.00, 18.36, CLIPS / "omoide_yokocho_4k_a.mp4",        11.20, "custom_crop", ALLEY_CROP),
    ("S10_Act3_YakitoriLanterns", 18.36, 20.06, CLIPS / "omoide_inside_izakaya.mp4",      18.00, "custom_crop", LANTERN_CROP),
    ("S11_Act3_NomikaiKanpai",    20.06, 22.12, CLIPS / "jpbyfood_salaryman_izakaya.mp4", 85.20, "tall_card",   CLEAN_SUB_CROP),
    ("S12_Act3_BureikouLaugh",    22.12, 25.06, CLIPS / "beauty_kirin_harekaze_making.mp4",47.00,"tall_card",   KIRIN_FG_CROP),
    ("S13_Act3_EraseOfficeRank",  25.06, 27.32, CLIPS / "jpbyfood_salaryman_izakaya.mp4", 64.50, "tall_card",   CLEAN_SUB_CROP),
    ("S14_Act3_QuietInternGiggle",27.32, 29.92, CLIPS / "beauty_mame_fx3_part2.mp4",      62.28, "custom_crop", MAME_INTERN_CROP),
    ("S15_Act3_FrostyBeerPour",   29.92, 31.68, CLIPS / "izakaya_beer_foam.mp4",           1.60, "tall_card",   None),
    ("S16_Act3_15DollarNomihodai",31.68, 33.86, CLIPS / "salaryman_torikizoku_nomikai.mp4",89.80,"tall_card",   CLEAN_SUB_CROP),
    ("S17_Act3_SpeakRealMind",    33.86, 36.00, CLIPS / "fx3_izakaya_film.mp4",          125.00, "tall_card",   FX3_FG_CROP),
    ("S18_Act4_MidnightShuden",   36.00, 38.82, CLIPS / "shibuya_night_station_4k.mp4",   24.50, "tall_card",   None),
    ("S19_Act4_StrandedDowntown", 38.82, 41.64, CLIPS / "shinjuku_missed_shuden.mp4",     41.55, "tall_card",   None),
    ("S20_Act4_AsleepSuitTrain",  41.64, 44.55, CLIPS / "nippon_inemuri_train.mp4",       29.20, "tall_card",   None),
    ("S21_Act4_SidewalkSuits",    44.55, 46.56, CLIPS / "ginza_sleeping_salaryman.mp4",    1.20, "tall_card",   None),
    ("S22_Act4_BossesForgiveBow", 46.56, 48.50, CLIPS / "jp_meeting_etiquette_suits.mp4", 71.90, "tall_card",   BOSS_FG_CROP),
    ("S23_Act4_GaveEverything",   48.50, 50.56, CLIPS / "friday_salaryman_beer.mp4",      73.50, "tall_card",   CLEAN_SUB_CROP),
    ("S24_Act5_SafeTrainSleeper", 50.56, 52.18, CLIPS / "nippon_inemuri_train.mp4",       66.55, "tall_card",   None),
    ("S25_Act5_UntouchedPhone",   52.18, 53.24, CLIPS / "fx3_izakaya_film.mp4",           22.10, "tall_card",   PHONE_FG_CROP),
    ("S26_Act5_UntouchedBriefcase",53.24,55.10, CLIPS / "nippon_inemuri_train.mp4",       75.75, "tall_card",   BRIEFCASE_CROP),
    ("S27_Act5_TillSunriseDawn",  55.10, 56.68, CLIPS / "japan_city_sunrise.mp4",          6.00, "tall_card",   None),
    ("S28_Loop_MatchShot01",      56.68, DURATION, CLIPS / "beauty_mame_fx3_part2.mp4",    5.64, "custom_crop", MAME_HOOK_CROP),
]


def ken_burns_live_score(prep_mp4: Path, dur: float) -> float:
    t_a = 0.08
    t_b = min(max(0.55, dur - 0.12), 1.08)
    p1 = WORK_DIR / "_kb_chk1.png"
    p2 = WORK_DIR / "_kb_chk2.png"
    vf = "crop=1080:964:0:390,scale=160:142"
    subprocess.run(["ffmpeg", "-y", "-ss", f"{t_a:.2f}", "-i", str(prep_mp4), "-vf", vf, "-frames:v", "1", str(p1)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-ss", f"{t_b:.2f}", "-i", str(prep_mp4), "-vf", vf, "-frames:v", "1", str(p2)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not (p1.exists() and p2.exists()):
        return 0.0
    im1 = Image.open(p1).convert("L")
    im2 = Image.open(p2).convert("L")
    w, h = im1.size
    mx, my = int(w * 0.15), int(h * 0.15)
    target = im2.crop((mx, my, w - mx, h - my))
    tw_w, th_h = target.size
    best = 999.0
    for k in range(17):
        z = 0.92 + 0.01 * k
        zw, zh = max(tw_w + 12, int(round(w * z))), max(th_h + 12, int(round(h * z)))
        s1 = im1.resize((zw, zh), Image.Resampling.BILINEAR)
        cx0, cy0 = (zw - tw_w) // 2, (zh - th_h) // 2
        for dx in range(-6, 7, 2):
            for dy in range(-6, 7, 2):
                x0 = max(0, min(zw - tw_w, cx0 + dx))
                y0 = max(0, min(zh - th_h, cy0 + dy))
                cand = s1.crop((x0, y0, x0 + tw_w, y0 + th_h))
                err = ImageStat.Stat(ImageChops.difference(cand, target)).mean[0]
                if err < best:
                    best = err
    p1.unlink(missing_ok=True)
    p2.unlink(missing_ok=True)
    return best


def draw_coord_grid(im: Image.Image, label: str) -> Image.Image:
    out = im.resize((270, 480), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(out)
    gw, gh = out.size
    for k in range(1, 20):
        frac = k * 0.05
        x = int(round(gw * frac))
        y = int(round(gh * frac))
        is_major = (k % 2 == 0)
        col = (0, 255, 255) if is_major else (85, 130, 130)
        w = 2 if is_major else 1
        d.line([(x, 0), (x, gh)], fill=col, width=w)
        if 0.15 <= frac <= 0.85:
            d.line([(0, y), (gw, y)], fill=col, width=w)
        if is_major:
            d.rectangle((x + 1, 22, x + 23, 35), fill=(0, 0, 0))
            d.text((x + 2, 23), f".{k*5:02d}", fill=(255, 255, 0))
            if 0.20 <= frac <= 0.75:
                d.rectangle((2, y + 1, 24, y + 14), fill=(0, 0, 0))
                d.text((3, y + 2), f".{k*5:02d}", fill=(255, 255, 0))
    d.rectangle((0, 0, gw, 21), fill=(0, 0, 0))
    d.text((4, 4), label, fill=(255, 230, 0))
    return out


def main():
    PREP_DIR.mkdir(parents=True, exist_ok=True)
    prep_paths = []
    any_fail = False
    for idx, (sid, st, en, src, off, mode, crop_vf) in enumerate(SHOTS_BASE):
        out_mp4 = PREP_DIR / f"shot_{idx+1:02d}_{sid}.mp4"
        prep_paths.append(out_mp4)
        dur = (en - st) + (0.08 if idx == len(SHOTS_BASE) - 1 else 0.30)
        if not (out_mp4.exists() and out_mp4.stat().st_size > 20_000):
            if mode == "tall_card":
                fg_expr = crop_vf if crop_vf else "crop=ih*1.12:ih:(iw-ih*1.12)/2:0"
                vf = (
                    f"split=2[bg][fg];"
                    f"[bg]crop=iw*0.80:ih*0.76:iw*0.10:ih*0.03,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=35,eq=brightness=-0.08[bg2];"
                    f"[fg]{fg_expr},scale=1080:964[fg2];"
                    f"[bg2][fg2]overlay=(W-w)/2:390,fps={FPS},format=yuv420p"
                )
                cmd = ["ffmpeg", "-y", "-ss", f"{off:.2f}", "-i", str(src), "-t", f"{dur:.2f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out_mp4)]
            else:
                vf = f"{crop_vf},fps={FPS},format=yuv420p"
                cmd = ["ffmpeg", "-y", "-ss", f"{off:.2f}", "-i", str(src), "-t", f"{dur:.2f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out_mp4)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Verify 0 internal/buffer cuts, 0 freezes, and genuine non-Ken-Burns live video on foreground card
        chk = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(out_mp4),
             "-vf", "crop=1080:964:0:390,scdet=threshold=8.5,freezedetect=n=0.002:d=0.40", "-an", "-f", "null", "pipe:1"],
            capture_output=True, text=True,
        )
        warns = [ln.strip() for ln in chk.stderr.splitlines() if "scd.time" in ln or "freeze_start" in ln]
        kb = ken_burns_live_score(out_mp4, dur)
        kb_min = 2.6
        if warns or kb < kb_min:
            any_fail = True
            status = f"FAIL (kb={kb:.2f}, warns={warns[0][-45:] if warns else 'none'})"
        else:
            status = f"CLEAN (kb={kb:.2f})"
        print(f"[Prep v3] {idx+1:02d}/28 {sid:28s} ({dur:.2f}s) -> {status}", flush=True)

    # Render 4-column calibration sheets across p = 0.00, 0.30, 0.65, 1.00 for ALL 28 shots (7 shots per sheet)
    progs = [0.00, 0.30, 0.65, 1.00]
    for part_idx in range(4):
        subset = list(range(part_idx * 7, min(len(SHOTS_BASE), (part_idx + 1) * 7)))
        sheet = Image.new("RGB", (270 * 4, 480 * len(subset)), (12, 12, 16))
        for r_i, s_i in enumerate(subset):
            sid, st, en, *_ = SHOTS_BASE[s_i]
            sdur = max(0.05, en - st)
            p_mp4 = prep_paths[s_i]
            for c_i, p_frac in enumerate(progs):
                lt = min(sdur - 0.02, sdur * p_frac)
                tmp = WORK_DIR / f"_cal_{s_i}_{c_i}.jpg"
                subprocess.run(["ffmpeg", "-y", "-ss", f"{max(0.0, lt):.2f}", "-i", str(p_mp4), "-frames:v", "1", str(tmp)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if tmp.exists():
                    im = Image.open(tmp).convert("RGB")
                    grid_im = draw_coord_grid(im, f"S{s_i+1:02d} {sid[4:20]} p={p_frac:.2f}")
                    sheet.paste(grid_im, (c_i * 270, r_i * 480))
                    tmp.unlink(missing_ok=True)
        out_jpg = WORK_DIR / f"calib_grid_part{part_idx+1}.jpg"
        sheet.save(out_jpg, quality=90)
        print("Saved", out_jpg, flush=True)

    if any_fail:
        print("WARNING: One or more shots triggered QC warnings — inspect above!", flush=True)


if __name__ == "__main__":
    main()
