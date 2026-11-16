#!/usr/bin/env python3
"""
Masters output/nightlife_jp_work/mastered_audio.wav (57.341s @ natural 1.0x ElevenLabs speed) with:
1. User's ElevenLabs v3 voiceover (narration_full.wav), transparently leveled & centered in Mono Mid
   while preserving natural intimacy on the [whispers] gag (27.48-29.03s)
2. Creepy Nuts — "Bling-Bang-Bang-Born" (assets/audio/bling_bang_bang_born_full.m4a, chorus @61.45s)
   with dual-band vocal-pocket EQ carve, tucked Mid bed + clean stereo Side (zero Haas adelay), and
   long-release (680ms) sidechain ducking so rap vocals never swell during breath pauses
3. Clean 14-hit SFX design (ZERO wood_bonk_pop / ZERO whip_crack_slap):
   - quick_tip.wav        : 6 crisp chimes (Tatemae, Nomikai, Bureikou, $15 Nomihodai, Shuden, Boss twist)
   - whoosh_whip_fast.wav : 5 air swishes synced to spin_swirl & whip_horiz transitions
   - kabuki_pon_chime.wav : 1 traditional Japanese accent on Act V safety climax
   - shutter.wav          : 2 framing clicks at 0.05s opener & 56.68s loop bridge
4. True LINEAR two-pass EBU R128 loudness normalization (-15.2 LUFS target, LRA 1.5-2.3 LU, TP <= -0.1 dBFS,
   +17.0 to +20.5 dB Mid/Side separation, asserting normalization_type == "linear" to prevent AGC pumping).
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "output/nightlife_jp_work"
SFX_DIR = ROOT / "assets/sfx"
BGM_PATH = ROOT / "assets/audio/bling_bang_bang_born_full.m4a"
BGM_START_SEC = 61.45

SHUTTER_SFX = SFX_DIR / "shutter.wav"
WHOOSH_FAST = SFX_DIR / "whoosh_whip_fast.wav"
QUICK_TIP   = SFX_DIR / "quick_tip.wav"
KABUKI_PON  = SFX_DIR / "kabuki_pon_chime.wav"


def run_ebur128(wav_path: Path) -> str:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(wav_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    return r.stderr


def main():
    cdata = json.loads((WORK_DIR / "clauses.json").read_text())
    dur = cdata["total_duration"]
    vo_in = WORK_DIR / "narration_full.wav"
    out_wav = WORK_DIR / "mastered_audio.wav"

    # 1. Level & compress narrator dead-center (mono Mid channel)
    # Preserves natural whisper contrast (~-19.4 LUFS, LRA ~2.1 LU, peak ceiling <= -3.1 dBFS for guaranteed linear loudnorm)
    vo_leveled = WORK_DIR / "vo_leveled.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(vo_in),
            "-af", (
                "highpass=f=80,"
                "acompressor=threshold=-24.8dB:ratio=3.35:attack=6:release=90:makeup=6.8dB,"
                "alimiter=limit=0.70:level=false,"
                "pan=stereo|c0=c0|c1=c0"
            ),
            "-ar", "48000", str(vo_leveled),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 2. Clean 14-event SFX stem synced to exact word/Kanji/transition timestamps (57.341s ElevenLabs timeline)
    kg_starts = {lbl: float(k_s) for k_s, _, lbl in cdata.get("kanji_glossaries", [])}
    sfx_events = [
        (SHUTTER_SFX, 0.05,  0.15),                                           # Hook opener framing click
        (WHOOSH_FAST, 4.83,  0.17),                                           # S02 -> S03 Spin-Swirl into Act II (9 AM Tatemae)
        (QUICK_TIP,   kg_starts.get("(建前 · Tatemae)", 9.59),   0.16),      # (建前 · Tatemae) Kanji glossary reveal
        (WHOOSH_FAST, 15.97, 0.17),                                           # S08 -> S09 Spin-Swirl into Act III (10 PM Nomikai)
        (QUICK_TIP,   kg_starts.get("(飲み会 · Nomikai)", 21.14), 0.16),      # (飲み会 · Nomikai) Kanji glossary reveal
        (QUICK_TIP,   kg_starts.get("(無礼講 · Bureikou)", 23.64), 0.16),     # (無礼講 · Bureikou) Kanji glossary reveal
        (WHOOSH_FAST, 29.89, 0.14),                                           # S14 -> S15 Whip-Horiz out of whisper into frosty beers
        (QUICK_TIP,   kg_starts.get("(飲み放題 · Nomihodai)", 31.70), 0.16),  # (飲み放題 · Nomihodai) $15 unlimited reveal
        (WHOOSH_FAST, 35.97, 0.17),                                           # S17 -> S18 Spin-Swirl into Act IV (Midnight Shuden)
        (QUICK_TIP,   kg_starts.get("(終電 · Shuden)", 37.46),   0.16),       # (終電 · Shuden) Kanji glossary reveal
        (WHOOSH_FAST, 46.53, 0.14),                                           # S21 -> S22 Whip-Horiz into boss forgiveness twist
        (QUICK_TIP,   47.30, 0.16),                                           # "bosses quietly forgive it" twist pop
        (KABUKI_PON,  50.54, 0.12),                                           # S23 -> S24 Spin-Swirl into Act V safety climax
        (SHUTTER_SFX, 56.68, 0.13),                                           # S27 -> S28 Double-Lock Loop Bridge ("That's...")
    ]

    sfx_stem = WORK_DIR / "sfx_stem.wav"
    cmd_sfx = ["ffmpeg", "-y", "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fc_parts = []
    mix_labels = ["[0:a]"]
    for idx, (path, t_s, vol) in enumerate(sfx_events, start=1):
        cmd_sfx += ["-i", str(path)]
        ms = max(0, int(round(t_s * 1000)))
        lbl = f"[s{idx}]"
        fc_parts.append(
            f"[{idx}:a]aresample=48000,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,"
            f"adelay={ms}|{ms},volume={vol*1.55:.3f}{lbl}"
        )
        mix_labels.append(lbl)

    fc_sfx = ";".join(fc_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0,atrim=0:{dur:.3f}[sfx_out]"
    cmd_sfx += ["-filter_complex", fc_sfx, "-map", "[sfx_out]", "-ar", "48000", "-ac", "2", str(sfx_stem)]
    subprocess.run(cmd_sfx, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Combine Leveled Mono Voice + Tucked Vocal-Pocket BGM (Mid tucked, clean stereo Side, 680ms sidechain release) + Clean SFX
    pre_mix = WORK_DIR / "pre_mix.wav"
    bgm_end = BGM_START_SEC + dur
    fc = (
        f"[0:a]asplit=2[vo][vo_sc];"
        f"[1:a]atrim={BGM_START_SEC:.3f}:{bgm_end:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=55,equalizer=f=1150:t=q:w=1.10:g=-4.0,equalizer=f=2250:t=q:w=1.15:g=-7.0,"
        f"volume=0.068,extrastereo=m=3.65:c=false,"
        f"afade=t=in:st=0:d=0.20,afade=t=out:st={dur-0.24:.3f}:d=0.24[bgm_raw];"
        f"[bgm_raw][vo_sc]sidechaincompress=threshold=0.048:ratio=3.0:attack=9:release=680[bgm];"
        f"[vo][bgm][2:a]amix=inputs=3:normalize=0,atrim=0:{dur:.3f}[out]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(vo_leveled),
            "-i", str(BGM_PATH),
            "-i", str(sfx_stem),
            "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(pre_mix),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 4. True LINEAR two-pass EBU R128 loudness normalization targeting -15.2 LUFS
    # Note: LRA=5.0 (>= measured_LRA) ensures FFmpeg uses strict linear gain rather than dynamic AGC pumping!
    p1 = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(pre_mix),
            "-af", "loudnorm=I=-15.25:TP=-0.3:LRA=5.0:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[\s\S]*\}", p1.stderr)
    stats = json.loads(m.group(0))
    ln_af = (
        f"loudnorm=I=-15.25:TP=-0.3:LRA=5.0:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=json,"
        f"alimiter=limit=0.95:level=false"
    )
    p2 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(pre_mix),
            "-af", ln_af,
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
        ],
        capture_output=True, text=True, check=True,
    )
    stats2 = json.loads(re.search(r"\{[\s\S]*\}", p2.stderr).group(0))
    assert stats2.get("normalization_type") == "linear", f"Expected linear loudnorm, got {stats2}"
    print(f"=== LOUDNORM PASS 2: mode={stats2['normalization_type']} | output_i={stats2['output_i']} | output_lra={stats2['output_lra']} ===")

    report = run_ebur128(out_wav)
    summary_lines = [ln for ln in report.splitlines() if any(k in ln for k in ["I:", "LRA:", "Peak:"])]
    print("=== EBU R128 MASTER AUDIT (Nightlife 1.0x + Creepy Nuts + QuickTip SFX) ===")
    for ln in summary_lines[-6:]:
        print(" ", ln.strip())

    ms = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(out_wav),
            "-af", "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0-0.5*c1,astats=metadata=1:reset=0",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    rms_lines = [ln.strip() for ln in ms.stderr.splitlines() if "RMS level dB" in ln]
    print("=== MID / SIDE SEPARATION ===")
    for ln in rms_lines[:3]:
        print(" ", ln)


if __name__ == "__main__":
    main()
