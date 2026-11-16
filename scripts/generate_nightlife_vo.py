#!/usr/bin/env python3
"""
Generates the natural 1.0x documentary voiceover for
"Why Polite Japan Goes Wild After 10 PM?!" using Brian Neural TTS
with clause-level expressive prosody matching output/ELEVENLABS_SCRIPT_NIGHTLIFE_JP.md:
- 0.12s leading preroll + 0.06s trailing loop tail (per kurose-viral-shorts-blueprint.md)
- Intimate hushed delivery on Clause 6a ("That quiet intern from earlier?") + comedic beat
- Zero atempo speed-warping; natural inter-clause breath pauses landing in ~54.5s sweet spot
- Emits assets/audio/elevenlabs_nightlife_vo.mp3, output/nightlife_jp_work/narration_full.wav,
  output/nightlife_jp_work/narration_16k.wav, and output/nightlife_jp_work/tts_word_boundaries.json.
"""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "output/nightlife_jp_work"
AUDIO_DIR = ROOT / "assets/audio"
VOICE = "en-US-BrianMultilingualNeural"

# Note: phonetic spelling hints only where TTS needs exact Japanese Romaji clarity,
# while ground-truth display/alignment tokens stay 100% faithful to script.
SEGMENTS = [
    {
        "id": "c01_hook",
        "tts_text": "Why Japan is SO polite by day — yet goes WILD after ten PM?!",
        "rate": "+11%",
        "pitch": "+2Hz",
        "volume": "+0%",
        "pause_after": 0.42,
    },
    {
        "id": "c02_act2a",
        "tts_text": "From nine AM, Japanese workers hide their real feelings behind a strict polite mask called tah-teh-mah-eh.",
        "rate": "+8%",
        "pitch": "-1Hz",
        "volume": "+0%",
        "pause_after": 0.40,
    },
    {
        "id": "c03_act2b",
        "tts_text": "One wrong word to a senior boss can stall your career — so stress builds up ALL day.",
        "rate": "+7%",
        "pitch": "-2Hz",
        "volume": "+0%",
        "pause_after": 0.44,
    },
    {
        "id": "c04_act3a",
        "tts_text": "Then ten PM hits — and coworkers flood neon alley bars for after-work drinking parties called noh-mee-kai.",
        "rate": "+10%",
        "pitch": "+2Hz",
        "volume": "+0%",
        "pause_after": 0.40,
    },
    {
        "id": "c05_act3b",
        "tts_text": "Inside, an unspoken rule called boo-ray-koh temporarily erases office rank.",
        "rate": "+8%",
        "pitch": "+0Hz",
        "volume": "+0%",
        "pause_after": 0.42,
    },
    {
        "id": "c06a_whisper",
        "tts_text": "That quiet intern from earlier?",
        "rate": "+2%",
        "pitch": "-2Hz",
        "volume": "-22%",
        "whisper_fx": True,
        "pause_after": 0.36,  # Comedic pause before full-voice reveal!
    },
    {
        "id": "c06b_reveal",
        "tts_text": "After frosty beers and fifteen-dollar unlimited noh-mee-hoh-dai menus, everyone finally speaks their REAL mind.",
        "rate": "+9%",
        "pitch": "+1Hz",
        "volume": "+0%",
        "pause_after": 0.44,
    },
    {
        "id": "c07_act4a",
        "tts_text": "Miss the midnight last train, called shoo-den, and thousands get stranded downtown until FIVE AM.",
        "rate": "+8%",
        "pitch": "+0Hz",
        "volume": "+0%",
        "pause_after": 0.42,
    },
    {
        "id": "c08_act4b",
        "tts_text": "Exhausted businessmen even fall asleep in tailored suits right on Tokyo sidewalks — yet bosses quietly forgive it as proof they gave EVERYTHING for clients.",
        "rate": "+9%",
        "pitch": "+1Hz",
        "volume": "+0%",
        "pause_after": 0.44,
    },
    {
        "id": "c09_act5",
        "tts_text": "Crazier still, Japan is SO safe, their phone and briefcase sit untouched beside them till sunrise.",
        "rate": "+7%",
        "pitch": "+0Hz",
        "volume": "+0%",
        "pause_after": 0.42,
    },
    {
        "id": "c10_loop",
        "tts_text": "That's—",
        "rate": "+6%",
        "pitch": "+3Hz",
        "volume": "+0%",
        "pause_after": 0.06,  # Trailing loop tail per blueprint (0.06s)
    },
]


def probe_dur(p: Path) -> float:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(p),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


async def synth_segment(seg: dict, raw_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(
        seg["tts_text"],
        VOICE,
        rate=seg["rate"],
        pitch=seg["pitch"],
        volume=seg["volume"],
        boundary="WordBoundary",
    )
    boundaries = []
    with open(raw_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                t0 = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                boundaries.append({
                    "text": chunk["text"],
                    "start": round(t0, 4),
                    "end": round(t0 + max(0.04, dur), 4),
                })
    return boundaries


async def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    seg_dir = WORK_DIR / "tts_segments"
    seg_dir.mkdir(parents=True, exist_ok=True)

    seg_records = []
    for idx, seg in enumerate(SEGMENTS):
        raw_mp3 = seg_dir / f"{idx:02d}_{seg['id']}_raw.mp3"
        trim_wav = seg_dir / f"{idx:02d}_{seg['id']}_trim.wav"
        wbounds = await synth_segment(seg, raw_mp3)

        # Measure leading silence trimmed by Measuring raw duration vs front-trimmed duration
        raw_dur = probe_dur(raw_mp3)
        front_wav = seg_dir / f"{idx:02d}_{seg['id']}_front.wav"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_mp3),
                "-af", "silenceremove=start_periods=1:start_duration=0.005:start_threshold=-50dB",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(front_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        front_dur = probe_dur(front_wav)
        lead_trimmed = max(0.0, raw_dur - front_dur)

        extra_af = ",highpass=f=130,lowpass=f=6800,volume=0.68" if seg.get("whisper_fx") else ""
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(front_wav),
                "-af", f"areverse,silenceremove=start_periods=1:start_duration=0.005:start_threshold=-50dB,areverse{extra_af}",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(trim_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        trim_dur = probe_dur(trim_wav)

        # Shift word boundaries by lead_trimmed
        adj_bounds = []
        for wb in wbounds:
            s = max(0.0, wb["start"] - lead_trimmed)
            e = min(trim_dur, max(s + 0.04, wb["end"] - lead_trimmed))
            adj_bounds.append({"text": wb["text"], "rel_start": round(s, 4), "rel_end": round(e, 4)})

        seg_records.append({
            "seg": seg,
            "wav": trim_wav,
            "dur": trim_dur,
            "bounds": adj_bounds,
        })
        print(f"  [{seg['id']:14s}] speech={trim_dur:5.2f}s | words={len(adj_bounds)}")

    # Check total speech + pauses; scale ONLY inter-clause pauses slightly if needed to hit ~54.6s sweet spot!
    preroll = 0.12
    tail = SEGMENTS[-1]["pause_after"]  # 0.06s
    speech_sum = sum(r["dur"] for r in seg_records)
    inter_pauses_base = [r["seg"]["pause_after"] for r in seg_records[:-1]]
    raw_total = preroll + speech_sum + sum(inter_pauses_base) + tail
    print(f"\nRaw natural 1.0x total = {raw_total:.3f}s (speech={speech_sum:.3f}s)")

    target_min, target_max, target_sweet = 53.6, 57.2, 54.8
    if raw_total < target_min or raw_total > target_max:
        needed_pause_sum = max(2.2, min(7.2, target_sweet - preroll - speech_sum - tail))
        scale_p = needed_pause_sum / sum(inter_pauses_base)
        inter_pauses = [round(p * scale_p, 3) for p in inter_pauses_base]
    else:
        inter_pauses = inter_pauses_base

    # Assemble narration_full.wav (48kHz mono) + global word boundary map
    inputs = ["-f", "lavfi", "-t", f"{preroll:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
    concat_labels = ["[0:a]"]
    in_idx = 1
    cursor_t = preroll
    global_tts_words = []

    for i, rec in enumerate(seg_records):
        inputs += ["-i", str(rec["wav"])]
        concat_labels.append(f"[{in_idx}:a]")
        in_idx += 1

        for wb in rec["bounds"]:
            global_tts_words.append({
                "seg_id": rec["seg"]["id"],
                "text": wb["text"],
                "start": round(cursor_t + wb["rel_start"], 3),
                "end": round(cursor_t + wb["rel_end"], 3),
            })
        cursor_t += rec["dur"]

        p_dur = inter_pauses[i] if i < len(inter_pauses) else tail
        inputs += ["-f", "lavfi", "-t", f"{p_dur:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
        concat_labels.append(f"[{in_idx}:a]")
        in_idx += 1
        cursor_t += p_dur

    narration_full = WORK_DIR / "narration_full.wav"
    narration_16k = WORK_DIR / "narration_16k.wav"
    vo_mp3 = AUDIO_DIR / "elevenlabs_nightlife_vo.mp3"

    fc = f"{''.join(concat_labels)}concat=n={len(concat_labels)}:v=0:a=1[out]"
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(narration_full)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(narration_full), "-ar", "16000", "-ac", "1", str(narration_16k)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(narration_full), "-c:a", "libmp3lame", "-q:a", "2", str(vo_mp3)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    final_dur = probe_dur(narration_full)
    (WORK_DIR / "tts_word_boundaries.json").write_text(json.dumps({
        "voice": VOICE,
        "total_duration": round(final_dur, 3),
        "words": global_tts_words,
    }, indent=2))
    print(f"Saved {vo_mp3} & {narration_full} ({final_dur:.3f}s, {len(global_tts_words)} TTS word boundaries)")


if __name__ == "__main__":
    asyncio.run(main())
