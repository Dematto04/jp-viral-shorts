#!/usr/bin/env python3
"""
Downloads 100% real-camera candidate clips for
"Why Polite Japan Goes Wild After 10 PM?!" into assets/nightlife_jp_clips/
using latest yt-dlp (2026+) via uv tool run.
"""
import concurrent.futures
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/nightlife_jp_clips"
OUT.mkdir(parents=True, exist_ok=True)
YTDLP_CMD = [
    "/opt/homebrew/bin/uv", "tool", "run", "--from", "yt-dlp[default]",
    "yt-dlp", "--js-runtimes", "bun:/opt/homebrew/bin/bun",
]

JOBS = [
    # 1. Parasocial Real-Camera Japanese Portrait / Office-Lady / Nightlife Anchors (Sony FX3 / α7RV 4K)
    ("zJVgkyvICJU", "*00:00:00-00:01:25", "beauty_mame_fx3_part2.mp4"),
    ("OwGTN6fFGA8", "*00:00:08-00:01:10", "portrait_mio_tokyo_station.mp4"),
    ("HMtqGSLR1TU", "*00:00:06-00:01:05", "portrait_serina_tokyo.mp4"),
    ("cXdHOr6CiZY", "*00:00:10-00:01:10", "portrait_kana_daylight.mp4"),
    ("iebUUbrloBI", "*00:01:40-00:02:45", "jp_office_lady_day.mp4"),
    ("iebUUbrloBI", "*00:07:45-00:08:50", "jp_office_lady_night.mp4"),

    # 2. Act II: 9 AM Salaryman Rush, Polite Tatemae Bowing, Corporate Boss & Office Desk Stress
    ("FbaTgNuL9RM", "*00:02:00-00:02:55", "shinagawa_morning_suits_4k.mp4"),
    ("wpXTK25WzLU", "*00:00:45-00:01:25", "jp_business_manners_suits.mp4"),
    ("G22C97XDZAA", "*00:01:05-00:02:20", "jp_meeting_etiquette_suits.mp4"),
    ("a_bI9vnJQnQ", "*00:00:00-00:02:35", "fx3_izakaya_film.mp4"),
    ("6tmjXp_AYg0", "*00:02:15-00:03:45", "paolo_salaryman_office.mp4"),
    ("YdiWTYkY1uY", "*00:02:30-00:03:55", "paolo_office_worker.mp4"),
    ("CzdWz3JXk9Q", "*00:01:10-00:02:05", "shinjuku_dusk_towers_rush.mp4"),

    # 3. Act III: 10 PM Neon Alley Izakayas, Nomikai Kanpai, Bureikou, Frosty Beer & $15 Nomihodai
    ("fnBn7cAH9E8", "*00:01:10-00:02:15", "omoide_yokocho_4k_a.mp4"),
    ("fN44FJgLVxQ", "*00:03:30-00:05:10", "omoide_inside_izakaya.mp4"),
    ("fd3z2ORXKso", "*00:00:10-00:01:15", "beauty_kirin_harekaze_making.mp4"),
    ("Okl0B6Knthk", "*00:00:05-00:01:55", "drunk_salarymen_doc.mp4"),
    ("ZvXhTgxSBf0", "*00:03:00-00:05:00", "jpbyfood_salaryman_izakaya.mp4"),
    ("5qqnTixUHgE", "*00:00:35-00:02:15", "salaryman_torikizoku_nomikai.mp4"),
    ("S90Kn0wSVts", "*00:03:40-00:05:10", "friday_salaryman_beer.mp4"),
    ("gY5Uuifg1_0", "*00:00:05-00:01:15", "izakaya_beer_foam.mp4"),

    # 4. Act IV & V: Midnight Shuden Rush, Stranded Crowd, Train & Sidewalk Suit Sleepers, Untouched Belongings & Sunrise
    ("Lqv0SG3ErHY", "*00:01:05-00:02:00", "shibuya_night_station_4k.mp4"),
    ("QVjRntetfLw", "*00:00:05-00:01:25", "shinjuku_missed_shuden.mp4"),
    ("gDpEzB0U53o", "*00:00:00-00:01:50", "nippon_inemuri_train.mp4"),
    ("zP7LIAE85ic", "*00:00:00-00:00:12", "ginza_sleeping_salaryman.mp4"),
    ("6h0oC35NaRI", "*00:00:00-00:00:20", "phone_bag_table_leave.mp4"),
    ("7oQvOayRXQ0", "*00:00:00-00:00:22", "japan_city_sunrise.mp4"),
    ("WWyYm3H2mBc", "*00:00:30-00:01:45", "kabukicho_neon_4k.mp4"),
]


def fetch(job):
    vid, section, out_name = job
    dest = OUT / out_name
    if dest.exists() and dest.stat().st_size > 200_000:
        return f"SKIP {out_name} ({dest.stat().st_size // 1024} KB)"
    cmd = [
        *YTDLP_CMD,
        f"https://www.youtube.com/watch?v={vid}",
        "-f", "bestvideo[height<=1080]/best[height<=1080]",
        "--download-sections", section,
        "--no-playlist",
        "-o", str(dest),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if dest.exists() and dest.stat().st_size > 80_000:
        return f"OK   {out_name} ({dest.stat().st_size // 1024} KB)"
    # Check if yt-dlp saved as .webm or .mkv
    for alt in OUT.glob(f"{dest.stem}.*"):
        if alt != dest and alt.stat().st_size > 80_000:
            subprocess.run(["ffmpeg", "-y", "-i", str(alt), "-c", "copy", str(dest)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            alt.unlink(missing_ok=True)
            if dest.exists() and dest.stat().st_size > 80_000:
                return f"OK   {out_name} ({dest.stat().st_size // 1024} KB remuxed)"
    err_tail = (r.stderr or r.stdout)[-200:].replace("\n", " ")
    return f"ERR  {out_name}: {err_tail}"


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(fetch, JOBS):
            print(res, flush=True)
