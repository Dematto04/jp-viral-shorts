#!/usr/bin/env python3
"""
Transcribes output/nightlife_jp_work/narration_16k.wav with /opt/homebrew/bin/whisper-cli
(ggml-large-v3-turbo.bin) and aligns all 147 ground-truth script tokens into:
- output/nightlife_jp_work/clauses.json (with exact Kanji glossary cue windows)
- output/nightlife_jp_work/words.json (2-color Canary Yellow / Pure White + 45px whisper shrink)
- output/Why_Polite_Japan_Goes_Wild_Short.srt
"""
from __future__ import annotations

import argparse
import json
import math
import re
import struct
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = ROOT / "output/nightlife_jp_work"
DEFAULT_VO_MP3 = ROOT / "assets/audio/elevenlabs_nightlife_vo.mp3"
WHISPER_CLI = "/opt/homebrew/bin/whisper-cli"
WHISPER_MODEL = ROOT / "tools-whisper/models/ggml-large-v3-turbo.bin"
SRT_OUT = ROOT / "output/Why_Polite_Japan_Goes_Wild_Short.srt"

PUNCT_STRIP = ".,!?;:\"“”…"

CONNECTOR_WHITE = {
    "WHY", "IS", "BY", "YET", "AFTER", "FROM", "THEIR", "BEHIND", "A", "AN",
    "CALLED", "TO", "CAN", "YOUR", "SO", "THEN", "AND", "FOR", "INSIDE",
    "THAT", "THE", "GET", "UNTIL", "EVEN", "IN", "ON", "IT", "AS", "THEY",
    "STILL", "BESIDE", "THEM", "TILL", "THAT'S...",
}

CLAUSES_SPEC = [
    ("c01_hook",  13, "Why Japan is SO polite by day — yet goes WILD after 10 PM?!"),
    ("c02_act2a", 16, "From 9 AM, Japanese workers hide their real feelings behind a strict polite mask called tatemae."),
    ("c03_act2b", 17, "One wrong word to a senior boss can stall your career — so stress builds up ALL day."),
    ("c04_act3a", 16, "Then 10 PM hits — and coworkers flood neon alley bars for after-work drinking parties called nomikai."),
    ("c05_act3b", 10, "Inside, an unspoken rule called bureikou temporarily erases office rank."),
    ("c06_act3c", 19, "That quiet intern from earlier? After frosty beers and $15 unlimited nomihodai menus, everyone finally speaks their REAL mind."),
    ("c07_act4a", 15, "Miss the midnight last train, called shuden, and thousands get stranded downtown until 5 AM."),
    ("c08_act4b", 24, "Exhausted businessmen even fall asleep in tailored suits right on Tokyo sidewalks — yet bosses quietly forgive it as proof they gave EVERYTHING for clients."),
    ("c09_act5",  16, "Crazier still, Japan is SO safe, their phone and briefcase sit untouched beside them till sunrise."),
    ("c10_loop",   1, "That's..."),
]


def format_srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    hh = ms // 3_600_000
    ms %= 3_600_000
    mm = ms // 60_000
    ms %= 60_000
    ss = ms // 1000
    ms %= 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def extract_script_tokens() -> list[dict]:
    tokens = []
    for cid, expected_cnt, ctext in CLAUSES_SPEC:
        raw_parts = ctext.split()
        cleaned = []
        pause_next = False
        for rw in raw_parts:
            if rw == "—":
                pause_next = True
                continue
            has_trailing_pause = rw.endswith((",", ";", ":", "?", "!"))
            # Strip punctuation except keep ?!/$ where intentionally styled below
            base = rw.strip(PUNCT_STRIP).upper()
            if cid == "c01_hook" and base == "PM":
                disp = "PM?!"
            elif cid == "c06_act3c" and base == "EARLIER":
                disp = "EARLIER?"
            elif cid == "c10_loop":
                disp = "THAT'S..."
            else:
                disp = base
            cleaned.append((disp, pause_next))
            pause_next = has_trailing_pause
        assert len(cleaned) == expected_cnt, f"{cid}: expected {expected_cnt}, got {len(cleaned)}: {cleaned}"
        for idx_in_c, (disp, pb) in enumerate(cleaned):
            tokens.append({
                "clause": cid,
                "idx_in_clause": idx_in_c,
                "display": disp,
                "pause_before": pb,
            })
    return tokens


class WaveformProfiler:
    def __init__(self, wav_path: Path):
        with wave.open(str(wav_path), "rb") as wf:
            self.sr = wf.getframerate()
            self.n = wf.getnframes()
            self.samples = struct.unpack(f"<{self.n}h", wf.readframes(self.n))
        self.dur = self.n / self.sr

    def rms_db(self, t0: float, t1: float) -> float:
        i0 = max(0, int(round(t0 * self.sr)))
        i1 = min(self.n, int(round(t1 * self.sr)))
        if i1 <= i0:
            return -99.0
        mean_sq = sum(x * x for x in self.samples[i0:i1]) / (i1 - i0)
        return 10.0 * math.log10(max(1e-12, mean_sq / (32768.0 ** 2)))

    def trim_leading_silence(self, t_start: float, t_limit: float, silence_db: float = -50.0, onset_db: float = -45.0) -> float:
        if self.rms_db(t_start, t_start + 0.025) >= silence_db:
            return t_start
        t = t_start
        while t + 0.020 < t_limit:
            if self.rms_db(t, t + 0.025) >= onset_db:
                return round(max(t_start, t - 0.010), 3)
            t += 0.010
        return t_start

    def active_speech_end(self, t_from: float, t_max: float, thresh_db: float = -43.0) -> float:
        last_t = t_from
        t = t_from
        while t + 0.020 <= t_max + 1e-6:
            if self.rms_db(t, t + 0.025) >= thresh_db:
                last_t = t + 0.025
            t += 0.010
        return round(min(t_max, last_t), 3)

    def has_true_pause(self, t0: float, t1: float, min_sil_dur: float = 0.12, sil_db: float = -42.0) -> bool:
        if t1 - t0 < min_sil_dur:
            return False
        run = 0.0
        t = t0
        step = 0.015
        while t + step <= t1 + 1e-6:
            if self.rms_db(t, t + step) < sil_db:
                run += step
                if run >= min_sil_dur:
                    return True
            else:
                run = 0.0
            t += step
        return False

    def deepest_valley(self, t0: float, t1: float, win: float = 0.030) -> float:
        if t1 - t0 <= win:
            return round(0.5 * (t0 + t1), 3)
        best_t = 0.5 * (t0 + t1)
        best_db = 99.0
        t = t0
        while t + win <= t1 + 1e-6:
            db = self.rms_db(t, t + win)
            if db < best_db:
                best_db = db
                best_t = t + 0.5 * win
            t += 0.010
        return round(best_t, 3)

    def find_silence_span(self, t0: float, t1: float, min_dur: float = 0.10, sil_db: float = -44.0) -> tuple[float, float] | None:
        step = 0.010
        win = 0.025
        best = None
        cur_s = None
        t = t0
        while t + win <= t1 + 1e-6:
            if self.rms_db(t, t + win) < sil_db:
                if cur_s is None:
                    cur_s = t
                cur_e = t + win
                if cur_e - cur_s >= min_dur:
                    if best is None or (cur_e - cur_s) > (best[1] - best[0]):
                        best = (round(cur_s, 3), round(cur_e, 3))
            else:
                cur_s = None
            t += step
        return best


def parse_whisper_words(wjson_path: Path, profiler: WaveformProfiler | None = None) -> list[dict]:
    wdata = json.loads(wjson_path.read_text())
    merged = []
    pending_space = False
    for seg in wdata.get("transcription", []):
        for tok in seg.get("tokens", []):
            txt = tok.get("text", "")
            if txt.startswith("[") and txt.endswith("]"):
                continue
            t0 = tok["offsets"]["from"] / 1000.0
            t1 = tok["offsets"]["to"] / 1000.0
            has_lead_space = txt.startswith(" ")
            clean = txt.strip().strip(PUNCT_STRIP + "—-")
            if not clean:
                if merged and not has_lead_space and any(c in txt for c in ".?!,"):
                    if 0.0 < (t1 - merged[-1]["end"]) <= 0.65:
                        if "," in txt and profiler is not None:
                            sp_e = profiler.active_speech_end(merged[-1]["start"], t1, thresh_db=-40.0)
                            if sp_e > merged[-1]["end"] + 0.02:
                                merged[-1]["end"] = round(sp_e, 3)
                        elif "," not in txt:
                            merged[-1]["end"] = round(t1, 3)
                if has_lead_space:
                    pending_space = True
                continue
            if has_lead_space or pending_space or not merged:
                merged.append({
                    "text": clean,
                    "start": round(t0, 3),
                    "end": round(max(t0 + 0.04, t1), 3),
                })
                pending_space = False
            else:
                merged[-1]["text"] = (merged[-1]["text"] + clean).strip(PUNCT_STRIP)
                merged[-1]["end"] = round(max(merged[-1]["end"], t1), 3)
    return merged


def merge_tts_words_to_147(tts_words: list[dict], script_tokens: list[dict]) -> list[dict]:
    """
    Maps exact TTS WordBoundary events (which split hyphenated tokens like
    'tah-teh-mah-eh', 'after-work', 'fifteen-dollar') onto the 147 ground-truth tokens.
    """
    # Group by clause id (merging c06a_whisper + c06b_reveal -> c06_act3c)
    by_clause: dict[str, list[dict]] = {}
    for tw in tts_words:
        cid = "c06_act3c" if tw["seg_id"] in ("c06a_whisper", "c06b_reveal") else tw["seg_id"]
        by_clause.setdefault(cid, []).append(tw)

    MULTI_SPAN = {
        "TATEMAE": 4,       # tah - teh - mah - eh
        "AFTER-WORK": 2,    # after - work
        "NOMIKAI": 3,       # noh - mee - kai
        "BUREIKOU": 3,      # boo - ray - koh
        "$15": 2,           # fifteen - dollar
        "NOMIHODAI": 4,     # noh - mee - hoh - dai
        "SHUDEN": 2,        # shoo - den
    }

    aligned = []
    cursor = 0
    for cid, cnt, _ in CLAUSES_SPEC:
        stoks = script_tokens[cursor : cursor + cnt]
        cursor += cnt
        tws = by_clause.get(cid, [])
        if len(tws) == len(stoks):
            for st, tw in zip(stoks, tws):
                aligned.append({
                    **st,
                    "start": round(tw["start"], 3),
                    "end": round(tw["end"], 3),
                })
            continue
        t_ptr = 0
        for st in stoks:
            disp = st["display"]
            span = MULTI_SPAN.get(disp, 1)
            # Check if TTS actually split this token or kept it single
            chunk = tws[t_ptr : min(len(tws), t_ptr + span)]
            if not chunk:
                prev_e = aligned[-1]["end"] if aligned else 0.12
                aligned.append({**st, "start": prev_e, "end": round(prev_e + 0.18, 3)})
                continue
            # Verify remaining tokens can still be satisfied
            rem_script = len(stoks) - (st["idx_in_clause"] + 1)
            while len(chunk) > 1 and (len(tws) - (t_ptr + len(chunk))) < rem_script:
                chunk = chunk[:-1]
            t_ptr += len(chunk)
            aligned.append({
                **st,
                "start": round(chunk[0]["start"], 3),
                "end": round(chunk[-1]["end"], 3),
            })
    return aligned


def refine_with_whisper(base_147: list[dict], whisper_words: list[dict]) -> list[dict]:
    """
    Refines each token's acoustic onset/offset using Whisper word timestamps
    whenever a matching Whisper token falls within ±0.22s of the acoustic window.
    """
    norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
    SYNONYMS = {
        "9": {"9", "NINE"},
        "10": {"10", "TEN"},
        "5": {"5", "FIVE"},
        "15": {"15", "FIFTEEN", "FIFTEENDOLLAR"},
        "PM": {"PM"},
        "THATS": {"THATS", "THAT"},
    }
    refined = []
    for tok in base_147:
        key = norm(tok["display"])
        accept = SYNONYMS.get(key, {key})
        best = None
        best_dist = 0.22
        for ww in whisper_words:
            wkey = norm(ww["text"])
            dist = abs(ww["start"] - tok["start"])
            if dist <= best_dist and (wkey in accept or (len(key) >= 4 and (wkey.startswith(key[:4]) or key.startswith(wkey[:4])))):
                best = ww
                best_dist = dist
        if best is not None:
            # Blend Whisper acoustic onset with exact synthesis boundary
            s = round(0.5 * tok["start"] + 0.5 * best["start"], 3)
            e = round(max(s + 0.06, 0.5 * tok["end"] + 0.5 * best["end"]), 3)
            refined.append({**tok, "start": s, "end": e, "whisper_matched": True})
        else:
            refined.append({**tok, "whisper_matched": False})
    return refined


def align_whisper_dp_to_147(whisper_words: list[dict], script_tokens: list[dict], total_dur: float) -> list[dict]:
    """
    Monotonic Needleman-Wunsch alignment from raw Whisper word timestamps onto all 147
    ground-truth script tokens (used when importing an external ElevenLabs MP3/WAV
    without synthetic TTS WordBoundary events).
    """
    norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
    SYNONYMS = {
        "9": {"9", "NINE"},
        "10": {"10", "TEN"},
        "5": {"5", "FIVE"},
        "15": {"15", "FIFTEEN", "FIFTEENDOLLAR"},
        "PM": {"PM"},
        "THATS": {"THATS", "THAT"},
        "TATEMAE": {"TATEMAE", "TAHTEHMAHEH", "TATEMAI", "TATAMAE"},
        "NOMIKAI": {"NOMIKAI", "NOHMEEKAI"},
        "BUREIKOU": {"BUREIKOU", "BOORAYKOH", "BUREIKO"},
        "NOMIHODAI": {"NOMIHODAI", "NOHMEEHOHDAI"},
        "SHUDEN": {"SHUDEN", "SHOODEN"},
        "AFTERWORK": {"AFTERWORK", "AFTER"},
    }

    def sim_score(s_tok: dict, w_tok: dict) -> float:
        sk = norm(s_tok["display"])
        wk = norm(w_tok["text"])
        if not sk or not wk:
            return -1.0
        accept = SYNONYMS.get(sk, {sk})
        if wk in accept or sk == wk:
            return 4.0
        if len(sk) >= 4 and len(wk) >= 4 and (wk.startswith(sk[:4]) or sk.startswith(wk[:4])):
            return 2.5
        if sk in wk or wk in sk:
            return 1.5
        return -1.5

    n, m = len(script_tokens), len(whisper_words)
    gap_s, gap_w = -0.9, -0.7
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    bt = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = i * gap_s
        bt[i][0] = 1
    for j in range(1, m + 1):
        dp[0][j] = j * gap_w
        bt[0][j] = 2

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sc_match = dp[i - 1][j - 1] + sim_score(script_tokens[i - 1], whisper_words[j - 1])
            sc_del_s = dp[i - 1][j] + gap_s
            sc_del_w = dp[i][j - 1] + gap_w
            if sc_match >= sc_del_s and sc_match >= sc_del_w:
                dp[i][j] = sc_match
                bt[i][j] = 0
            elif sc_del_s >= sc_del_w:
                dp[i][j] = sc_del_s
                bt[i][j] = 1
            else:
                dp[i][j] = sc_del_w
                bt[i][j] = 2

    mapped: list[dict | None] = [None] * n
    i, j = n, m
    while i > 0 or j > 0:
        move = bt[i][j]
        if i > 0 and j > 0 and move == 0:
            if sim_score(script_tokens[i - 1], whisper_words[j - 1]) > 0:
                mapped[i - 1] = whisper_words[j - 1]
            i -= 1
            j -= 1
        elif i > 0 and (j == 0 or move == 1):
            i -= 1
        else:
            j -= 1

    # Interpolate any unmatched script tokens (e.g. split hyphenated tokens) monotonically
    aligned = []
    for idx, st in enumerate(script_tokens):
        mw = mapped[idx]
        if mw is not None:
            aligned.append({
                **st,
                "start": round(mw["start"], 3),
                "end": round(mw["end"], 3),
                "whisper_matched": True,
            })
        else:
            prev_e = aligned[-1]["end"] if aligned else 0.12
            nxt_s = total_dur - 0.08
            gap_cnt = 1
            for k in range(idx + 1, n):
                if mapped[k] is not None:
                    nxt_s = mapped[k]["start"]
                    break
                gap_cnt += 1
            step = max(0.06, (nxt_s - prev_e) / max(1, gap_cnt))
            s = round(prev_e, 3)
            e = round(min(total_dur - 0.02, s + step), 3)
            aligned.append({**st, "start": s, "end": e, "whisper_matched": False})
    return aligned


def import_external_vo_to_wav(vo_path: Path) -> None:
    """
    Trims only leading/trailing digital silence and pads 0.12s preroll + 0.06s loop tail
    per kurose-viral-shorts-blueprint.md Section 1 (preserving 100% natural 1.0x speed).
    """
    trimmed = WORK_DIR / "_ext_vo_trimmed.wav"
    narration_full = WORK_DIR / "narration_full.wav"
    narration_16k = WORK_DIR / "narration_16k.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(vo_path),
            "-af", (
                "silenceremove=start_periods=1:start_duration=0.008:start_threshold=-48dB,"
                "areverse,silenceremove=start_periods=1:start_duration=0.008:start_threshold=-48dB,areverse"
            ),
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(trimmed),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-t", "0.12", "-i", "anullsrc=r=48000:cl=mono",
            "-i", str(trimmed),
            "-f", "lavfi", "-t", "0.06", "-i", "anullsrc=r=48000:cl=mono",
            "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(narration_full),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(narration_full), "-ar", "16000", "-ac", "1", str(narration_16k)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    trimmed.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser(description="Align Nightlife JP voiceover with Whisper large-v3-turbo.")
    ap.add_argument("--vo", type=Path, default=None, help="Optional external ElevenLabs MP3/WAV to import & align.")
    args = ap.parse_args()

    narration_full = WORK_DIR / "narration_full.wav"
    tts_bpath = WORK_DIR / "tts_word_boundaries.json"
    use_external = False
    if args.vo is not None:
        import_external_vo_to_wav(args.vo)
        use_external = True
    elif DEFAULT_VO_MP3.exists() and (not narration_full.exists() or DEFAULT_VO_MP3.stat().st_mtime > narration_full.stat().st_mtime + 1.0):
        print(f"[Auto-Import] Detected newer {DEFAULT_VO_MP3} — importing into {narration_full}...")
        import_external_vo_to_wav(DEFAULT_VO_MP3)
        use_external = True

    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(narration_full)],
        capture_output=True, text=True, check=True,
    )
    total_dur = round(float(r.stdout.strip()), 3)

    wjson = WORK_DIR / "whisper_nightlife.json"
    subprocess.run(
        [
            WHISPER_CLI,
            "-m", str(WHISPER_MODEL),
            "-f", str(WORK_DIR / "narration_16k.wav"),
            "-ojf",
            "-of", str(WORK_DIR / "whisper_nightlife"),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    profiler = WaveformProfiler(narration_full)
    whisper_words = parse_whisper_words(wjson, profiler)
    script_tokens = extract_script_tokens()

    if not use_external and tts_bpath.exists():
        tts_data = json.loads(tts_bpath.read_text())
        base_147 = merge_tts_words_to_147(tts_data["words"], script_tokens)
        aligned_147 = refine_with_whisper(base_147, whisper_words)
    else:
        aligned_147 = align_whisper_dp_to_147(whisper_words, script_tokens, total_dur)
    matched_cnt = sum(1 for x in aligned_147 if x["whisper_matched"])
    print(f"Whisper tokens={len(whisper_words)} | Matched/refined={matched_cnt}/{len(aligned_147)} ground-truth tokens")

    clause_meta = []
    final_words = []
    srt_blocks = []
    cursor = 0

    for c_idx, (cid, cnt, ctext) in enumerate(CLAUSES_SPEC):
        cw = [dict(w) for w in aligned_147[cursor : cursor + cnt]]
        cursor += cnt

        raw_nxt_start = aligned_147[cursor]["start"] if cursor < len(aligned_147) else total_dur
        if cursor < len(aligned_147):
            nxt_limit = min(total_dur, raw_nxt_start + 0.65)
            nxt_clause_start = profiler.trim_leading_silence(raw_nxt_start, nxt_limit)
        else:
            nxt_clause_start = total_dur

        # 1. Trim leading digital silence on clause onset and proportionally remap initial phrase
        sub_end_idx = len(cw) - 1
        for k_i, w_k in enumerate(cw):
            if cid == "c06_act3c" and w_k["display"] == "EARLIER?":
                sub_end_idx = k_i
                break
        old_s0 = cw[0]["start"]
        sub_anchor_end = cw[sub_end_idx]["end"]
        real_s0 = profiler.trim_leading_silence(old_s0, sub_anchor_end)
        if real_s0 > old_s0 + 0.035 and sub_anchor_end > real_s0 + 0.08:
            old_span = max(1e-6, sub_anchor_end - old_s0)
            new_span = sub_anchor_end - real_s0
            for k_i in range(sub_end_idx + 1):
                cw[k_i]["start"] = round(real_s0 + (cw[k_i]["start"] - old_s0) * (new_span / old_span), 3)
                cw[k_i]["end"] = round(real_s0 + (cw[k_i]["end"] - old_s0) * (new_span / old_span), 3)

        # 2. Refine clause end against actual speech energy (without bleeding into next clause)
        max_c_end = round(total_dur - 0.02, 3) if cid == "c10_loop" else round(max(cw[-1]["end"], nxt_clause_start - 0.06), 3)
        speech_end = profiler.active_speech_end(cw[-1]["start"], min(max_c_end, cw[-1]["end"] + 0.45))
        c_end = round(total_dur - 0.02, 3) if cid == "c10_loop" else round(max(cw[-1]["end"], speech_end), 3)
        cw[-1]["end"] = c_end

        # 2b. Resolve intra-clause punctuation pauses (comma / em-dash) and silent word leads
        for i in range(1, len(cw)):
            if cid == "c06_act3c" and cw[i - 1]["display"] == "EARLIER?":
                whisper_end = profiler.active_speech_end(cw[i - 1]["start"], min(cw[i]["start"] - 0.08, cw[i - 1]["end"] + 0.25))
                cw[i - 1]["end"] = round(max(cw[i - 1]["end"], whisper_end), 3)
                cw[i]["start"] = profiler.trim_leading_silence(max(cw[i - 1]["end"] + 0.35, cw[i]["start"] - 0.15), cw[i]["end"] + 0.25)
                continue

            cur_rms = profiler.rms_db(cw[i]["start"], cw[i]["end"])
            if cw[i].get("pause_before"):
                search_lo = max(cw[i - 1]["start"] + 0.10, cw[i]["start"] - 0.18)
                # Only search across cw[i] into cw[i+1] if cw[i] itself was placed inside silence (<-36dB)
                if cur_rms < -36.0:
                    nxt_lim = (cw[i + 1]["end"] - 0.08) if i + 1 < len(cw) else cw[i]["end"]
                    search_hi = min(nxt_lim, cw[i]["end"] + 0.30)
                else:
                    search_hi = min(cw[i]["end"] - 0.04, cw[i]["start"] + 0.10)
                if search_hi > search_lo + 0.10:
                    sil = profiler.find_silence_span(search_lo, search_hi, min_dur=0.09, sil_db=-44.0)
                    if sil is not None:
                        sil_s, sil_e = sil
                        cw[i - 1]["end"] = round(max(cw[i - 1]["start"] + 0.09, sil_s), 3)
                        cw[i]["start"] = round(max(cw[i - 1]["end"] + 0.04, sil_e - 0.01), 3)
                        if cw[i]["end"] < cw[i]["start"] + 0.11 and i + 1 < len(cw):
                            hi_v = min(cw[i + 1]["end"] - 0.10, max(cw[i + 1]["start"], cw[i]["start"] + 0.34))
                            lo_v = min(hi_v - 0.03, cw[i]["start"] + 0.11)
                            if hi_v > lo_v:
                                sp = profiler.deepest_valley(lo_v, hi_v)
                                cw[i]["end"] = sp
                                cw[i + 1]["start"] = max(cw[i + 1]["start"], sp)
                        continue

            lead_trimmed = profiler.trim_leading_silence(
                cw[i]["start"], min(cw[-1]["end"], cw[i]["end"] + 0.28), silence_db=-48.0, onset_db=-43.0
            )
            if lead_trimmed > cw[i]["start"] + 0.06:
                prev_sp_end = profiler.active_speech_end(cw[i - 1]["start"], lead_trimmed - 0.02, thresh_db=-42.0)
                if lead_trimmed - prev_sp_end >= 0.11:
                    cw[i - 1]["end"] = round(max(cw[i - 1]["start"] + 0.09, prev_sp_end), 3)
                else:
                    cw[i - 1]["end"] = lead_trimmed
                cw[i]["start"] = lead_trimmed
                if cw[i]["end"] < cw[i]["start"] + 0.12:
                    if i + 1 < len(cw):
                        hi_v = min(cw[i + 1]["end"] - 0.12, max(cw[i + 1]["start"] + 0.12, cw[i]["start"] + 0.34))
                        lo_v = min(hi_v - 0.02, cw[i]["start"] + 0.11)
                        if hi_v > lo_v:
                            sp = profiler.deepest_valley(lo_v, hi_v)
                            cw[i]["end"] = sp
                            cw[i + 1]["start"] = sp
                    else:
                        cw[i]["end"] = max(cw[i]["end"], round(cw[i]["start"] + 0.12, 3))

        # 3. Resolve intra-clause word boundaries & gaps using acoustic silence vs valley detection
        for i in range(len(cw) - 1):
            if cid == "c06_act3c" and cw[i]["display"] == "EARLIER?":
                continue
            if cw[i + 1]["start"] <= cw[i]["start"] + 0.03:
                cw[i + 1]["start"] = round(cw[i]["start"] + 0.06, 3)
            if cw[i]["end"] < cw[i]["start"] + 0.03:
                cw[i]["end"] = round(min(cw[i + 1]["start"], cw[i]["start"] + 0.06), 3)
            gap = cw[i + 1]["start"] - cw[i]["end"]
            if gap <= 0.0:
                cw[i]["end"] = round(cw[i + 1]["start"], 3)
            elif gap <= 0.24 and not profiler.has_true_pause(cw[i]["end"], cw[i + 1]["start"], min_sil_dur=0.10, sil_db=-45.0):
                cw[i]["end"] = round(cw[i + 1]["start"], 3)
            elif not profiler.has_true_pause(cw[i]["end"], cw[i + 1]["start"], min_sil_dur=0.12, sil_db=-43.0):
                # Continuous speech across Whisper syllable-offset gap: split at deepest consonant RMS valley
                v_lo = min(cw[i + 1]["start"] - 0.04, max(cw[i]["end"], cw[i]["start"] + (0.15 if len(cw[i]["display"]) >= 4 else 0.08)))
                split_t = profiler.deepest_valley(v_lo, cw[i + 1]["start"])
                cw[i]["end"] = split_t
                cw[i + 1]["start"] = split_t
            else:
                # Genuine rhetorical pause inside clause (e.g., em-dash): end word cleanly at speech drop
                phrase_end = profiler.active_speech_end(cw[i]["start"], min(cw[i + 1]["start"] - 0.03, cw[i]["end"] + 0.22))
                cw[i]["end"] = round(max(cw[i]["end"], phrase_end), 3)

        # 4. Enforce >= 0.086s (>= 5 frames @ 60fps) legibility floor across every contiguous run
        min_word_dur = 0.086
        run_s = 0
        while run_s < len(cw):
            run_e = run_s
            while run_e + 1 < len(cw) and abs(cw[run_e + 1]["start"] - cw[run_e]["end"]) <= 0.003:
                run_e += 1
            run_cnt = run_e - run_s + 1
            t_a = cw[run_s]["start"]
            t_b = cw[run_e]["end"]
            span = t_b - t_a
            req_span = run_cnt * min_word_dur
            if span < req_span:
                extra = req_span - span
                max_b = nxt_clause_start - 0.02 if run_e == len(cw) - 1 else cw[run_e + 1]["start"] - 0.02
                grow_r = max(0.0, min(extra, max_b - t_b))
                t_b += grow_r
                span = t_b - t_a
            durs = [max(0.01, cw[k]["end"] - cw[k]["start"]) for k in range(run_s, run_e + 1)]
            if any(d < min_word_dur for d in durs) and span >= req_span - 1e-6:
                surplus = sum(max(0.0, d - min_word_dur) for d in durs)
                avail = max(0.0, span - req_span)
                scale = (avail / surplus) if surplus > 1e-6 else 0.0
                cur_t = t_a
                for offset_k, k in enumerate(range(run_s, run_e + 1)):
                    cw[k]["start"] = round(cur_t, 3)
                    new_d = min_word_dur + scale * max(0.0, durs[offset_k] - min_word_dur)
                    cur_t = t_b if k == run_e else (cur_t + new_d)
                    cw[k]["end"] = round(cur_t, 3)
                    cur_t = cw[k]["end"]
            run_s = run_e + 1

        c_start = round(cw[0]["start"], 3)
        c_end = round(cw[-1]["end"], 3)
        clause_meta.append({
            "id": cid,
            "text": ctext,
            "start": c_start,
            "end": c_end,
            "duration": round(c_end - c_start, 3),
            "pause_after": round(max(0.0, nxt_clause_start - c_end), 3),
        })

        WHISPER_SET = {"THAT", "QUIET", "INTERN", "FROM", "EARLIER?"}
        row_preview = []
        for idx_c, w in enumerate(cw):
            disp = w["display"]
            is_shrunk = (cid == "c06_act3c" and idx_c < 5 and disp in WHISPER_SET)
            is_yellow = disp not in CONNECTOR_WHITE
            item = {
                "text": disp,
                "start": round(w["start"], 3),
                "end": round(w["end"], 3),
                "yellow": is_yellow,
                "shrink": is_shrunk,
                "clause": cid,
            }
            final_words.append(item)
            row_preview.append(f"{disp}@{item['start']:.2f}")

        print(f"  {cid:10s} [{c_start:5.2f}s -> {c_end:5.2f}s | pause {clause_meta[-1]['pause_after']:.2f}s]: " + " | ".join(row_preview))
        srt_blocks.append(f"{c_idx + 1}\n{format_srt_ts(c_start)} --> {format_srt_ts(c_end)}\n{ctext}\n")

    # Build exact Kanji glossary cue windows synced to spoken cultural terms
    kanji_map = {
        "TATEMAE": "(建前 · Tatemae)",
        "NOMIKAI": "(飲み会 · Nomikai)",
        "BUREIKOU": "(無礼講 · Bureikou)",
        "NOMIHODAI": "(飲み放題 · Nomihodai)",
        "SHUDEN": "(終電 · Shuden)",
    }
    kanji_glossaries = []
    for idx_w, w in enumerate(final_words):
        if w["text"] in kanji_map:
            k_start = round(max(0.15, final_words[idx_w - 1]["start"] if idx_w > 0 and final_words[idx_w - 1]["text"] in {"CALLED", "UNLIMITED"} else w["start"] - 0.15), 3)
            k_end = round(min(total_dur - 0.20, w["end"] + 0.28), 3)
            kanji_glossaries.append([k_start, k_end, kanji_map[w["text"]]])

    speech_span = clause_meta[-1]["end"] - clause_meta[0]["start"]
    wpm = round((len(final_words) / speech_span) * 60.0, 1)
    hook_wpm = round((13 / clause_meta[0]["duration"]) * 60.0, 1)

    (WORK_DIR / "clauses.json").write_text(json.dumps({
        "total_duration": total_dur,
        "word_count": len(final_words),
        "wpm": wpm,
        "hook_wpm": hook_wpm,
        "kanji_glossaries": kanji_glossaries,
        "clauses": clause_meta,
    }, indent=2, ensure_ascii=False))
    (WORK_DIR / "words.json").write_text(json.dumps(final_words, indent=2, ensure_ascii=False))
    SRT_OUT.write_text("\n".join(srt_blocks))

    yellow_cnt = sum(1 for w in final_words if w["yellow"])
    pct = 100.0 * yellow_cnt / len(final_words)
    print(f"\nSaved {len(final_words)} words | Duration={total_dur:.3f}s | WPM={wpm} | Yellow={yellow_cnt}/{len(final_words)} ({pct:.1f}%)")
    for kg in kanji_glossaries:
        print(f"  Kanji Glossary: {kg[0]:5.2f}s -> {kg[1]:5.2f}s  {kg[2]}")


if __name__ == "__main__":
    main()
