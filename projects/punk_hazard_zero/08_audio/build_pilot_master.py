#!/opt/homebrew/bin/python3.11
"""End-to-End Post-Production Assembler for Punk Hazard 0->1 Dark 3D CG Pilot.

Builds:
  - Step 8 (08_audio/): Original dark orchestral score + custom ice/magma/taiko SFX bed
    mixed cleanly with all 8 native 1080p video clip audio tracks -> 48kHz -14 LUFS master WAV.
  - Step 9 (09_overlays/): Time-synced bilingual ZH/JA SRT + cinema ASS subtitle styling.
  - Step 10 (10_deliverables/):
      * PunkHazard_3DCG_Pilot_24fps_1080p.mp4  (Theatrical Master w/ crisp burned cinema subs, no dup soft track)
      * PunkHazard_3DCG_Pilot_Clean_NoSub.mp4  (Clean textless master w/ optional soft subtitle track)
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
import numpy as np

PROJ = Path("/Users/apple/Projects/OnePiece-3D/projects/punk_hazard_zero")
MOTION = PROJ / "07_motion"
AUDIO = PROJ / "08_audio"
OVERLAYS = PROJ / "09_overlays"
DELIV = PROJ / "10_deliverables"

SR = 48000
FPS = 24

# Exact editorial timeline (seconds)
SEGMENTS = [
    {"id": "OPEN", "kind": "card",  "file": OVERLAYS / "01_opening_title_card.png",   "dur": 3.2,  "xfade_in": 0.0,  "has_voice": False},
    {"id": "S01",  "kind": "video", "file": MOTION / "S01_sengoku_resigns.mp4",        "dur": 8.0,  "xfade_in": 0.45, "has_voice": True,  "voice_win": (0.2, 7.5)},
    {"id": "S02",  "kind": "video", "file": MOTION / "S02_warships_punk_hazard.mp4",   "dur": 6.0,  "xfade_in": 0.40, "has_voice": False},
    {"id": "S03",  "kind": "video", "file": MOTION / "S03_akainu_magma_oath.mp4",      "dur": 8.4,  "xfade_in": 0.35, "has_voice": True,  "voice_win": (0.1, 8.0)},
    {"id": "S04",  "kind": "video", "file": MOTION / "S04_kuzan_ice_age.mp4",          "dur": 9.8,  "xfade_in": 0.0,  "has_voice": True,  "voice_win": (0.1, 9.4)},
    {"id": "S05",  "kind": "video", "file": MOTION / "S05_ice_vs_magma_clash.mp4",     "dur": 5.0,  "xfade_in": 0.0,  "has_voice": True,  "voice_win": (0.1, 2.3)},
    {"id": "S06",  "kind": "video", "file": MOTION / "S06_ice_saber_vs_meigo.mp4",     "dur": 5.0,  "xfade_in": 0.0,  "has_voice": True,  "voice_win": (0.1, 2.4)},
    {"id": "S07",  "kind": "video", "file": MOTION / "S07_split_island_cataclysm.mp4", "dur": 6.0,  "xfade_in": 0.0,  "has_voice": False},
    {"id": "S08",  "kind": "video", "file": MOTION / "S08_kuzan_ice_leg_departure.mp4","dur": 10.0, "xfade_in": 0.45, "has_voice": True,  "voice_win": (0.2, 9.8)},
    {"id": "END",  "kind": "card",  "file": OVERLAYS / "02_ending_credits_card.png",   "dur": 3.6,  "xfade_in": 0.55, "has_voice": False},
]


def compute_starts() -> tuple[list[dict], float]:
    t = 0.0
    out = []
    for s in SEGMENTS:
        start = max(0.0, t - s["xfade_in"])
        end = start + s["dur"]
        out.append({**s, "start": round(start, 4), "end": round(end, 4)})
        t = end
    return out, round(t, 4)


def _lp_filter(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Fast vectorized 1-pole low-pass via FFT for smooth warm cinematic synthesis."""
    freqs = np.fft.rfftfreq(len(x), d=1.0 / SR)
    H = 1.0 / np.sqrt(1.0 + (freqs / max(cutoff_hz, 20.0)) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * H, n=len(x))


def _bp_filter(x: np.ndarray, lo_hz: float, hi_hz: float) -> np.ndarray:
    freqs = np.fft.rfftfreq(len(x), d=1.0 / SR)
    H = (1.0 / np.sqrt(1.0 + (lo_hz / np.maximum(freqs, 1.0)) ** 4)) * (
        1.0 / np.sqrt(1.0 + (freqs / hi_hz) ** 4)
    )
    return np.fft.irfft(np.fft.rfft(x) * H, n=len(x))


def _add_stereo_reverb(sig: np.ndarray, wet: float = 0.25) -> np.ndarray:
    """Lush dark hall stereo shimmer via staggered prime-ms tap delays."""
    n = len(sig)
    L = sig.copy()
    R = sig.copy()
    taps = [(0.031, 0.28, 0.14), (0.059, 0.14, 0.26), (0.097, 0.20, 0.12), (0.149, 0.10, 0.18), (0.223, 0.11, 0.09)]
    for dt, gl, gr in taps:
        d = int(dt * SR)
        if d < n:
            L[d:] += sig[:-d] * gl * wet
            R[d:] += sig[:-d] * gr * wet
    return np.stack([L, R], axis=1)


def synth_dark_score_and_sfx(timeline: list[dict], total_s: float) -> np.ndarray:
    """Compose a 100% original Hans-Zimmer-inspired D-minor dark score + ice/magma/taiko SFX bed."""
    rng = np.random.default_rng(42)
    N = int(round(total_s * SR))
    t = np.arange(N, dtype=np.float64) / SR
    by_id = {s["id"]: s for s in timeline}

    # --- 1. Dark D-Minor Sub-Bass & Low Cello/Brass Drone Bed ---
    # D1 = 36.71 Hz, D2 = 73.42 Hz, A2 = 110.00 Hz, F2 = 87.31 Hz, Bb1 = 58.27 Hz
    drone = np.zeros(N, dtype=np.float64)
    # Slow breathing cello/brass bed across entire film
    f0 = np.full(N, 73.42)
    s02_t = by_id["S02"]["start"]
    s05_t = by_id["S05"]["start"]
    s07_t = by_id["S07"]["start"]
    s08_t = by_id["S08"]["start"]
    # Harmonic progression: D -> C/Bb tension -> D/A battle climax -> Bb/D melancholic resolve
    f0[(t >= by_id["S03"]["start"]) & (t < s05_t)] = 65.41  # C2 brooding tension
    f0[(t >= s05_t) & (t < s07_t)] = 73.42                  # D2 fierce battle root
    f0[(t >= s07_t) & (t < s08_t)] = 58.27                  # Bb1 apocalyptic weight
    f0[t >= s08_t] = 73.42                                  # D2 wistful resolution
    # Smooth pitch glides
    f0 = _lp_filter(f0, 1.2)
    phase = 2.0 * np.pi * np.cumsum(f0) / SR
    # Warm bowed string harmonics + subtle detuned chorus
    phase_det = 2.0 * np.pi * np.cumsum(f0 * 1.004) / SR
    phase_5th = 2.0 * np.pi * np.cumsum(f0 * 1.500) / SR
    phase_sub = 2.0 * np.pi * np.cumsum(f0 * 0.500) / SR
    strings = (
        0.42 * np.sin(phase_sub)
        + 0.36 * np.sin(phase)
        + 0.24 * np.sin(phase_det)
        + 0.18 * np.sin(2.0 * phase)
        + 0.14 * np.sin(phase_5th)
        + 0.08 * np.sin(3.0 * phase)
    )
    strings = _lp_filter(strings, 480.0)
    # Dynamic intensity envelope per act
    env = np.ones(N, dtype=np.float64) * 0.28
    env[(t >= s02_t) & (t < by_id["S03"]["start"])] = 0.42
    env[(t >= s05_t) & (t < s08_t)] = 0.62
    env[t >= s08_t] = 0.26
    # Gentle fade in & fade out
    fi = int(1.6 * SR)
    fo = int(2.6 * SR)
    env[:fi] *= np.linspace(0.0, 1.0, fi)
    env[-fo:] *= np.linspace(1.0, 0.0, fo)
    env = _lp_filter(env, 1.5)
    drone = strings * env * 0.42

    # --- 2. Epic Brass Horn Swells (Opening, S02 Warships, S07 Cataclysm) ---
    brass = np.zeros(N, dtype=np.float64)
    for t0, dur_b, freq, amp in [
        (0.4, 2.8, 73.42, 0.26),                         # Opening Braam
        (s02_t + 0.6, 4.8, 110.0, 0.22),                 # Warships ominous brass
        (by_id["S04"]["end"] - 1.2, 2.4, 146.83, 0.30),  # Ice Age climax swell
        (s07_t + 0.3, 5.2, 116.54, 0.34),                # Split Island apocalyptic horn
    ]:
        i0 = int(t0 * SR)
        m = int(dur_b * SR)
        if i0 + m > N:
            m = max(0, N - i0)
        if m <= 0:
            continue
        tb = np.arange(m) / SR
        be = np.sin(np.pi * np.clip(tb / dur_b, 0, 1)) ** 1.3
        # Sawtooth-like brass richness low-passed
        sig = sum((1.0 / k) * np.sin(2 * np.pi * freq * k * tb) for k in range(1, 7))
        sig = _lp_filter(sig, 520.0) * be * amp
        brass[i0:i0 + m] += sig

    # --- 3. Taiko War Drums & Sub-Bass Impact Hits (Act 2 S05, S06, S07!) ---
    perc = np.zeros(N, dtype=np.float64)
    def add_taiko(ts: float, amp: float = 0.75, f_start: float = 125.0, f_end: float = 42.0):
        i0 = int(ts * SR)
        m = int(0.85 * SR)
        if i0 < 0 or i0 >= N:
            return
        m = min(m, N - i0)
        tk = np.arange(m) / SR
        f_inst = f_end + (f_start - f_end) * np.exp(-tk * 14.0)
        ph = 2 * np.pi * np.cumsum(f_inst) / SR
        body = np.sin(ph) * np.exp(-tk * 4.8)
        slap = _bp_filter(rng.standard_normal(m), 300.0, 1800.0) * np.exp(-tk * 28.0) * 0.35
        perc[i0:i0 + m] += (body + slap) * amp

    def add_sub_boom(ts: float, amp: float = 0.85):
        i0 = int(ts * SR)
        m = int(1.6 * SR)
        if i0 < 0 or i0 >= N:
            return
        m = min(m, N - i0)
        tk = np.arange(m) / SR
        f_inst = 32.0 + 55.0 * np.exp(-tk * 8.0)
        ph = 2 * np.pi * np.cumsum(f_inst) / SR
        boom = np.sin(ph) * np.exp(-tk * 2.4)
        rumble = _lp_filter(rng.standard_normal(m), 180.0) * np.exp(-tk * 3.0) * 0.45
        perc[i0:i0 + m] += (boom + rumble) * amp

    # Act 2 rhythmic war-drum drive + giant impact hits
    add_sub_boom(0.15, 0.55)
    add_sub_boom(by_id["S04"]["end"] - 1.5, 0.70)    # Ice Age freeze blast
    add_sub_boom(s05_t + 0.12, 0.90)                 # Glacier vs Great Eruption impact!
    add_sub_boom(by_id["S06"]["start"] + 0.15, 0.85) # Ice Saber vs Meigo impact!
    add_sub_boom(by_id["S06"]["start"] + 2.55, 0.92) # Push-in climax clash!
    add_sub_boom(s07_t + 0.10, 0.78)                 # Split island reveal boom!

    # Driving taiko pulse during S05 + S06 (10 seconds of relentless battle)
    beat_t = s05_t + 0.45
    step = 0
    while beat_t < s07_t - 0.3:
        add_taiko(beat_t, amp=0.58 if step % 2 == 0 else 0.38, f_start=130.0 if step % 2 == 0 else 160.0)
        beat_t += 0.42 if step % 4 != 3 else 0.28
        step += 1

    # --- 4. Melancholic Twilight Piano/Harp Notes (Act 3 S08 + Ending!) ---
    piano = np.zeros(N, dtype=np.float64)
    # D minor 9 poignant twilight motif: D4(293.66), F4(349.23), A4(440.0), E4(329.63), C4(261.63), D4(293.66)
    ep_notes = [
        (s08_t + 0.6, 293.66, 3.2, 0.18),
        (s08_t + 2.2, 349.23, 3.0, 0.15),
        (s08_t + 3.8, 440.00, 3.4, 0.14),
        (s08_t + 5.8, 329.63, 3.2, 0.15),
        (s08_t + 7.6, 261.63, 3.4, 0.14),
        (by_id["END"]["start"] + 0.2, 293.66, 3.4, 0.17),
        (by_id["END"]["start"] + 0.2, 146.83, 3.4, 0.16),
    ]
    for ts, freq, dur_n, amp in ep_notes:
        i0 = int(ts * SR)
        m = min(int(dur_n * SR), N - i0)
        if m <= 0 or i0 < 0:
            continue
        tn = np.arange(m) / SR
        ne = (1.0 - np.exp(-tn * 90.0)) * np.exp(-tn * 1.45)
        sig = (np.sin(2 * np.pi * freq * tn) + 0.35 * np.sin(4 * np.pi * freq * tn) + 0.12 * np.sin(6 * np.pi * freq * tn))
        piano[i0:i0 + m] += sig * ne * amp

    # --- 5. Elemental Foley SFX (Magma Rumble, Cryo Ice Shatter, Blizzard Wind) ---
    sfx = np.zeros(N, dtype=np.float64)
    noise = rng.standard_normal(N)
    # Low volcanic magma rumble during S03, S05, S06
    magma_bed = _bp_filter(noise, 45.0, 260.0)
    # Shimmering arctic wind during S04, S08, END
    ice_wind = _bp_filter(rng.standard_normal(N), 420.0, 2200.0)
    # High crystalline crackle/sparks during S04 freeze, S05 clash, S06 saber clash
    crackle = _bp_filter(rng.standard_normal(N), 2400.0, 7800.0)

    def window(a: float, b: float, fade: float = 0.35) -> np.ndarray:
        w = np.zeros(N, dtype=np.float64)
        i0, i1 = max(0, int(a * SR)), min(N, int(b * SR))
        if i1 <= i0:
            return w
        w[i0:i1] = 1.0
        f = min(int(fade * SR), (i1 - i0) // 2)
        if f > 0:
            w[i0:i0 + f] = np.linspace(0.0, 1.0, f)
            w[i1 - f:i1] = np.linspace(1.0, 0.0, f)
        return w

    sfx += magma_bed * (window(by_id["S03"]["start"], by_id["S03"]["end"]) * 0.22
                        + window(s05_t, by_id["S06"]["end"]) * 0.42)
    sfx += ice_wind * (window(by_id["S04"]["start"], by_id["S04"]["end"]) * 0.14
                       + window(s08_t, total_s) * 0.12)
    # Sharp crystalline glacier freeze bursts on S04 climax + S05 & S06 clashes
    for burst_t, b_dur, b_amp in [
        (by_id["S04"]["end"] - 1.6, 1.6, 0.28),
        (s05_t + 0.1, 4.6, 0.32),
        (by_id["S06"]["start"] + 0.1, 4.8, 0.36),
    ]:
        sfx += crackle * window(burst_t, burst_t + b_dur, 0.15) * b_amp

    # --- 6. Smooth Dialogue Ducking Curve (keep speech crystal-clear!) ---
    duck = np.ones(N, dtype=np.float64)
    for seg in timeline:
        if seg.get("has_voice") and seg.get("voice_win"):
            va = seg["start"] + seg["voice_win"][0]
            vb = seg["start"] + seg["voice_win"][1]
            # Duck score gently to 0.42 (-7.5dB) during dialogue, keeping battle energy high
            depth = 0.56 if seg["id"] in ("S05", "S06") else 0.38
            duck = np.minimum(duck, 1.0 - (1.0 - depth) * window(va, vb, 0.25))
    duck = _lp_filter(duck, 3.0)

    mono_music = (drone + brass + piano) * duck + perc * (0.65 + 0.35 * duck) + sfx * (0.72 + 0.28 * duck)
    stereo = _add_stereo_reverb(mono_music, wet=0.30)
    # Soft limiting
    stereo = np.tanh(stereo * 1.15) * 0.86
    return stereo


def write_wav_stereo(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def fmt_srt_time(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    hh = ms // 3600000
    mm = (ms % 3600000) // 60000
    ss = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{rem:03d}"


def build_subtitles(timeline: list[dict]) -> tuple[Path, Path]:
    by_id = {s["id"]: s for s in timeline}
    cues = [
        (by_id["S01"]["start"] + 0.35, by_id["S01"]["start"] + 7.35,
         "我决定辞去元帅之职……下一任元帅，我推荐库赞。",
         "わしは元帥を退く…。次の元帥には、クザンを推す。"),
        (by_id["S03"]["start"] + 0.25, by_id["S03"]["start"] + 4.35,
         "靠你那种天真的正义，可守不住这个大海贼时代，库赞！",
         "甘っちょろい正義で、この大海賊時代は守れんぞ、クザン！"),
        (by_id["S03"]["start"] + 4.45, by_id["S03"]["start"] + 7.95,
         "那就只能在这里分个高下了！",
         "ならば、ここで決着をつけるまでじゃ！"),
        (by_id["S04"]["start"] + 0.25, by_id["S04"]["start"] + 4.60,
         "我可没打算屈居你麾下啊，萨卡斯基。",
         "あんたの下につく気はねェんだよ、サカズキ。"),
        (by_id["S04"]["start"] + 4.70, by_id["S04"]["start"] + 9.35,
         "哎呀呀……那我可要动真格了。冰河时代！",
         "あらら…本気で行くぜ。アイスエイジ！"),
        (by_id["S05"]["start"] + 0.15, by_id["S05"]["start"] + 2.45,
         "大喷火！！把你烧成灰烬！",
         "大噴火！！焼き尽くしてやる！"),
        (by_id["S06"]["start"] + 0.15, by_id["S06"]["start"] + 2.55,
         "冥狗！！就此了结吧！",
         "冥狗！！これで終わりじゃ！"),
        (by_id["S08"]["start"] + 0.35, by_id["S08"]["start"] + 4.50,
         "唉……这下真是输给你了。",
         "ええ…こりゃ参ったなあ。"),
        (by_id["S08"]["start"] + 4.80, by_id["S08"]["start"] + 9.85,
         "……如今我也在按自己的心意活着。",
         "……俺も今、やりてェように生きてんだ。"),
    ]
    srt_path = OVERLAYS / "punk_hazard_pilot_zh_ja.srt"
    srt_lines = []
    for idx, (a, b, zh, ja) in enumerate(cues, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(a)} --> {fmt_srt_time(b)}\n{zh}\n{ja}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Cinema-grade ASS for crisp burned master (delicate bottom-safe, zero clutter)
    def fmt_ass(s: float) -> str:
        cs = int(round(max(0.0, s) * 100))
        hh = cs // 360000
        mm = (cs % 360000) // 6000
        ss = (cs % 6000) // 100
        rem = cs % 100
        return f"{hh}:{mm:02d}:{ss:02d}.{rem:02d}"

    ass_path = OVERLAYS / "punk_hazard_pilot_cinema.ass"
    ass_hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ZH,PingFang SC,40,&H00F4F7FC,&H000000FF,&H4806080E,&H7804060A,0,0,0,0,100,100,1.2,0,1,2.2,1.2,2,90,90,62,1
Style: JA,Hiragino Sans,25,&H00B8C8DC,&H000000FF,&H5006080E,&H7804060A,0,0,0,0,100,100,0.8,0,1,1.8,1.0,2,90,90,28,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for a, b, zh, ja in cues:
        ev.append(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},ZH,,0,0,0,,{{\\fad(140,140)}}{zh}")
        ev.append(f"Dialogue: 0,{fmt_ass(a)},{fmt_ass(b)},JA,,0,0,0,,{{\\fad(140,140)}}{ja}")
    ass_path.write_text(ass_hdr + "\n".join(ev) + "\n", encoding="utf-8")
    return srt_path, ass_path


def main() -> None:
    AUDIO.mkdir(parents=True, exist_ok=True)
    OVERLAYS.mkdir(parents=True, exist_ok=True)
    DELIV.mkdir(parents=True, exist_ok=True)

    timeline, total_s = compute_starts()
    print(f"TIMELINE TOTAL DURATION: {total_s:.2f}s ({len(timeline)} segments)")
    for s in timeline:
        print(f"  {s['id']:5s}  {s['start']:6.2f}s -> {s['end']:6.2f}s  ({s['dur']:4.1f}s)  xfade={s['xfade_in']:.2f}s")

    # 1. Step 8: Original dark score + SFX bed
    score_stereo = synth_dark_score_and_sfx(timeline, total_s)
    score_wav = AUDIO / "01_original_dark_score_sfx_bed_48k.wav"
    write_wav_stereo(score_wav, score_stereo)
    print("WROTE SCORE BED:", score_wav)

    # 2. Extract and align all 8 native clip audio streams on exact timeline, then mix with score & master to -14 LUFS
    native_clips = [s for s in timeline if s["kind"] == "video"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(score_wav)]
    for s in native_clips:
        cmd += ["-t", f"{s['dur']:.3f}", "-i", str(s["file"])]

    fparts = ["[0:a]volume=0.88[bed]"]
    mix_inputs = "[bed]"
    for idx, s in enumerate(native_clips, start=1):
        delay_ms = int(round(s["start"] * 1000))
        fade_out_t = max(0.0, s["dur"] - 0.14)
        # Boost character dialogue clips gently (+2.5dB) and keep Veo 3.1 environmental SFX well-balanced
        vol = "1.32" if s["has_voice"] else "0.95"
        fparts.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"afade=t=in:st=0:d=0.08,afade=t=out:st={fade_out_t:.3f}:d=0.14,"
            f"volume={vol},adelay={delay_ms}|{delay_ms}[a{idx}]"
        )
        mix_inputs += f"[a{idx}]"

    fparts.append(
        f"{mix_inputs}amix=inputs={len(native_clips) + 1}:duration=first:normalize=0,"
        f"loudnorm=I=-14.0:TP=-1.0:LRA=11.0[master]"
    )
    master_wav = AUDIO / "02_punk_hazard_pilot_master_48k.wav"
    cmd += [
        "-filter_complex", ";".join(fparts),
        "-map", "[master]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(master_wav),
    ]
    subprocess.check_call(cmd)
    print("WROTE BROADCAST AUDIO MASTER:", master_wav)

    # 3. Step 9: Bilingual Cinema Subtitles
    srt_path, ass_path = build_subtitles(timeline)
    print("WROTE SUBTITLES:", srt_path, ass_path)

    # 4. Step 10: Assemble 24fps 1920x1080 BT.709 Video (clean textless + burned cinema master)
    vcmd = ["ffmpeg", "-y", "-v", "error"]
    for s in timeline:
        if s["kind"] == "card":
            vcmd += ["-loop", "1", "-t", f"{s['dur']:.3f}", "-i", str(s["file"])]
        else:
            vcmd += ["-t", f"{s['dur']:.3f}", "-i", str(s["file"])]

    vf = []
    for i, s in enumerate(timeline):
        if s["kind"] == "card":
            # Subtle cinematic fade-in on opening card & fade-out on ending card
            extra = ""
            if s["id"] == "OPEN":
                extra = ",fade=t=in:st=0:d=0.7"
            elif s["id"] == "END":
                extra = f",fade=t=out:st={s['dur'] - 0.85:.3f}:d=0.85"
            vf.append(
                f"[{i}:v]fps={FPS},scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p{extra},setpts=PTS-STARTPTS,settb=1/{FPS}[v{i}]"
            )
        else:
            # Conform to native 24fps (no 60fps optical flow!), subtle cohesive dark film grading
            vf.append(
                f"[{i}:v]fps={FPS},scale=1920:1080:flags=lanczos,setsar=1,"
                f"eq=contrast=1.04:saturation=1.03,format=yuv420p,setpts=PTS-STARTPTS,settb=1/{FPS}[v{i}]"
            )

    # Chain segments with exact duration tracking: real xfade when xfade_in > 0, true razor-sharp hard cut (concat) when xfade_in == 0!
    cur_label = "v0"
    cur_len = timeline[0]["dur"]
    for i in range(1, len(timeline)):
        s = timeline[i]
        out_label = f"vx{i}"
        if s["xfade_in"] > 0.0:
            offset = round(cur_len - s["xfade_in"], 4)
            vf.append(f"[{cur_label}][v{i}]xfade=transition=fade:duration={s['xfade_in']:.4f}:offset={offset:.4f},settb=1/{FPS}[{out_label}]")
            cur_len = round(cur_len + s["dur"] - s["xfade_in"], 4)
        else:
            vf.append(f"[{cur_label}][v{i}]concat=n=2:v=1:a=0,settb=1/{FPS}[{out_label}]")
            cur_len = round(cur_len + s["dur"], 4)
        cur_label = out_label
    assert abs(cur_len - total_s) < 0.01, f"Duration mismatch: {cur_len} vs {total_s}"

    clean_video = DELIV / "_clean_video_24fps.mp4"
    vcmd += [
        "-filter_complex", ";".join(vf),
        "-map", f"[{cur_label}]",
        "-r", str(FPS),
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        str(clean_video),
    ]
    subprocess.check_call(vcmd)

    # Mux Clean Textless Master (with soft mov_text subtitle track ONLY)
    clean_master = DELIV / "PunkHazard_3DCG_Pilot_Clean_NoSub.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(clean_video),
        "-i", str(master_wav),
        "-i", str(srt_path),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=zho", "-metadata:s:s:0", "title=中英双语字幕",
        "-shortest", "-movflags", "+faststart",
        str(clean_master),
    ])

    # Render Theatrical Pilot Master (crisp macOS PingFang/Hiragino burned cinema subtitles via PIL + overlay, ZERO duplicate soft track!)
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    def _load_sub_font(size: int, jp: bool = False):
        cands = (
            ["/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/PingFang.ttc"]
            if jp else
            ["/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"]
        )
        for c in cands:
            if Path(c).is_file():
                try:
                    return ImageFont.truetype(c, size)
                except Exception:
                    pass
        return ImageFont.load_default()

    f_zh = _load_sub_font(38, jp=False)
    f_ja = _load_sub_font(23, jp=True)
    sub_dir = OVERLAYS / "_sub_pngs"
    sub_dir.mkdir(exist_ok=True)
    by_id = {s["id"]: s for s in timeline}
    sub_cues = [
        (by_id["S01"]["start"] + 0.35, by_id["S01"]["start"] + 7.35, "我决定辞去元帅之职……下一任元帅，我推荐库赞。", "わしは元帥を退く…。次の元帥には、クザンを推す。"),
        (by_id["S03"]["start"] + 0.25, by_id["S03"]["start"] + 4.35, "靠你那种天真的正义，可守不住这个大海贼时代，库赞！", "甘っちょろい正義で、この大海賊時代は守れんぞ、クザン！"),
        (by_id["S03"]["start"] + 4.45, by_id["S03"]["start"] + 7.95, "那就只能在这里分个高下了！", "ならば、ここで決着をつけるまでじゃ！"),
        (by_id["S04"]["start"] + 0.25, by_id["S04"]["start"] + 4.60, "我可没打算屈居你麾下啊，萨卡斯基。", "あんたの下につく気はねェんだよ、サカズキ。"),
        (by_id["S04"]["start"] + 4.70, by_id["S04"]["start"] + 9.35, "哎呀呀……那我可要动真格了。冰河时代！", "あらら…本気で行くぜ。アイスエイジ！"),
        (by_id["S05"]["start"] + 0.15, by_id["S05"]["start"] + 2.45, "大喷火！！把你烧成灰烬！", "大噴火！！焼き尽くしてやる！"),
        (by_id["S06"]["start"] + 0.15, by_id["S06"]["start"] + 2.55, "冥狗！！就此了结吧！", "冥狗！！これで終わりじゃ！"),
        (by_id["S08"]["start"] + 0.35, by_id["S08"]["start"] + 4.50, "唉……这下真是输给你了。", "ええ…こりゃ参ったなあ。"),
        (by_id["S08"]["start"] + 4.80, by_id["S08"]["start"] + 9.85, "……如今我也在按自己的心意活着。", "……俺も今、やりてェように生きてんだ。"),
    ]
    sub_pngs = []
    for ci, (a, b, zh, ja) in enumerate(sub_cues, start=1):
        img = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        shadow = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        d = ImageDraw.Draw(img)
        for text, font, y_pos, col in [(zh, f_zh, 56, (245, 248, 253, 255)), (ja, f_ja, 114, (192, 208, 228, 235))]:
            bb = d.textbbox((0, 0), text, font=font)
            tw = bb[2] - bb[0]
            x_pos = (1920 - tw) / 2
            # Soft cinema drop shadow
            for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)]:
                sd.text((x_pos + ox, y_pos + oy), text, font=font, fill=(4, 6, 12, 210))
            d.text((x_pos, y_pos), text, font=font, fill=col)
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3.5))
        comp = Image.alpha_composite(shadow, img)
        p = sub_dir / f"cue_{ci:02d}.png"
        comp.save(p, "PNG")
        sub_pngs.append((p, a, b))

    final_master = DELIV / "PunkHazard_3DCG_Pilot_24fps_1080p.mp4"
    scmd = ["ffmpeg", "-y", "-v", "error", "-i", str(clean_video), "-i", str(master_wav)]
    for p, _, _ in sub_pngs:
        scmd += ["-i", str(p)]
    ov_chain = []
    cur = "0:v"
    for idx, (_, a, b) in enumerate(sub_pngs, start=2):
        nxt = f"ov{idx}"
        ov_chain.append(f"[{cur}][{idx}:v]overlay=0:900:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]")
        cur = nxt
    scmd += [
        "-filter_complex", ";".join(ov_chain),
        "-map", f"[{cur}]", "-map", "1:a:0",
        "-r", str(FPS),
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(final_master),
    ]
    subprocess.check_call(scmd)
    for p, _, _ in sub_pngs:
        p.unlink(missing_ok=True)
    try:
        sub_dir.rmdir()
    except OSError:
        pass

    clean_video.unlink(missing_ok=True)
    # Save manifest
    (DELIV / "pilot_delivery_manifest.json").write_text(json.dumps({
        "title": "庞克哈萨德 · 青雉 vs 赤犬（0→1 暗黑 3D 电影版 · 端到端样片）",
        "fps": FPS,
        "resolution": "1920x1080",
        "color_space": "bt709",
        "audio_standard": "48kHz stereo -14 LUFS",
        "duration_s": total_s,
        "zero_reference_video": True,
        "engines": {
            "keyframes": "Nano Banana Dark 3D CG (8 locked 1080p plates)",
            "voice_acting": "MiniMax Speech 02 HD (Japanese multi-voice dramatic acting)",
            "video_character_lipsync": "Alibaba Wan 2.6 I2V 1080p (audio-driven lip-sync)",
            "video_environment_vfx": "Google Veo 3.1 Fast I2V 1080p (native atmospheric SFX)",
            "score_and_master": "Original D-minor Dark Orchestral Score + Broadcast -14 LUFS Master",
        },
        "deliverables": [str(final_master.name), str(clean_master.name)],
        "timeline": [{k: str(v) if isinstance(v, Path) else v for k, v in s.items()} for s in timeline],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DELIVERABLES READY:", final_master, clean_master)


if __name__ == "__main__":
    main()
