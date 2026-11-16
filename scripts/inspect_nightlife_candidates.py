#!/usr/bin/env python3
"""
Generates timestamped 4x3 contact sheets for every clip in assets/nightlife_jp_clips/
so we can visually screen 100% real-camera footage (zero AI, zero CG/TVCM, zero watermarks),
verify continuous takes (>= 3.8s) for Shot 01 / Shot 28 loop splice, and choose exact offsets & crops.
"""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CLIP_DIR = ROOT / "assets/nightlife_jp_clips"
SHEET_DIR = ROOT / "output/nightlife_jp_work/candidate_sheets"
SHEET_DIR.mkdir(parents=True, exist_ok=True)


def probe_info(p: Path) -> tuple[float, int, int]:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", str(p),
        ],
        capture_output=True, text=True,
    )
    try:
        import json
        d = json.loads(r.stdout)
        dur = float(d["format"]["duration"])
        w = int(d["streams"][0]["width"])
        h = int(d["streams"][0]["height"])
        return dur, w, h
    except Exception:
        return 0.0, 0, 0


def build_sheet(mp4: Path, out_jpg: Path, n_samples: int = 12):
    dur, w, h = probe_info(mp4)
    if dur <= 0.5:
        return
    cols = 4
    rows = math.ceil(n_samples / cols)
    tw, th = 360, 270
    sheet = Image.new("RGB", (cols * tw, rows * th + 32), (15, 17, 22))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, 0, cols * tw, 30), fill=(25, 28, 36))
    draw.text((10, 8), f"{mp4.name}  ({w}x{h}, dur={dur:.1f}s)", fill=(0, 255, 255))

    for i in range(n_samples):
        t = round(0.25 + max(0.2, dur - 0.6) * (i / max(1, n_samples - 1)), 2)
        tmp_jpg = SHEET_DIR / f"_tmp_{mp4.stem}_{i}.jpg"
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(mp4),
                "-frames:v", "1",
                "-vf", f"scale={tw-6}:{th-6}:force_original_aspect_ratio=decrease,pad={tw-6}:{th-6}:(ow-iw)/2:(oh-ih)/2:color=black",
                str(tmp_jpg),
            ],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if tmp_jpg.exists():
            im = Image.open(tmp_jpg).convert("RGB")
            gx, gy = (i % cols) * tw + 3, 32 + (i // cols) * th + 3
            sheet.paste(im, (gx, gy))
            draw.rectangle((gx, gy, gx + 155, gy + 22), fill=(0, 0, 0))
            draw.text((gx + 5, gy + 4), f"t={t:.1f}s / {dur:.0f}s", fill=(255, 230, 0))
            tmp_jpg.unlink(missing_ok=True)

    sheet.save(out_jpg, quality=88)
    print(f"Sheet: {out_jpg.name} ({w}x{h}, {dur:.1f}s)")


def main():
    clips = sorted(CLIP_DIR.glob("*.mp4"))
    for p in clips:
        if p.exists() and p.stat().st_size > 80_000:
            build_sheet(p, SHEET_DIR / f"{p.stem}.jpg", n_samples=12)


if __name__ == "__main__":
    main()
