"""Build 180.00s (10,800 frames @ 60fps) 4-Act Motion-Comic Theatrical Master Audio & Subtitles:
  - Act 1 (0.00..48.00s): Sengoku resignation -> World Gov backing Akainu -> Warships to Punk Hazard
    -> Standoff & ideological clash (8 real official Takehito Koyasu & Fumihiko Tachiki lines).
  - Act 2 (48.00..119.90s): LOCKED 71.90s core battle (100% pure mastered original reference audio).
  - Act 3 & 4 (119.90..180.00s): 'Ten Days Later' -> Split Island -> Exhausted Dialogue -> Final Meigo
    -> Kuzan's Defeat & Lost Left Leg -> Akainu Spares -> Ice Prosthesis -> Fleet Admiral -> Kuzan Departs
    (10 real official Takehito Koyasu & Fumihiko Tachiki lines).
"""
import csv
import json
import math
import re
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "manga" / "studio"))
from mix import limiter
import castbook

OUT = ROOT / "out"
MEXT = ROOT / "build" / "manga_ext"
STEMS = ROOT / "manga" / "dialogue" / "stems"
RATE = 48000
FPS = 60
TOTAL_S = 180.00
TOTAL_FRAMES = int(round(TOTAL_S * FPS))  # 10800 frames
N = int(round(TOTAL_S * RATE))            # 8,640,000 samples
ACT2_START_S = 48.00
ACT2_LEN_S = 71.90  # exact 4,314 picture frames of locked Act 2
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y"]


def gain(db_val: float) -> float:
    return 10.0 ** (db_val / 20.0)


def read_stereo(path: Path) -> np.ndarray:
    raw = sp.check_output([*FF, "-i", str(path), "-map", "0:a:0", "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2).copy()


def fade_ends(x: np.ndarray, fi: float = 0.012, fo: float = 0.045) -> np.ndarray:
    y = x.copy()
    n1 = min(len(y) // 3, int(round(fi * RATE)))
    n2 = min(len(y) // 3, int(round(fo * RATE)))
    if n1 > 0:
        w = (0.5 * (1.0 - np.cos(np.pi * np.arange(n1) / n1))).astype("f")
        y[:n1] *= w[:, None] if y.ndim == 2 else w
    if n2 > 0:
        w = (0.5 * (1.0 + np.cos(np.pi * np.arange(n2) / n2))).astype("f")
        y[-n2:] *= w[:, None] if y.ndim == 2 else w
    return y


def bandpass(x: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    sos = signal.butter(order, (lo, hi), btype="bandpass", fs=RATE, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0).astype("f")


def load_cast_line(key: str, target_db: float = -12.0) -> tuple[np.ndarray, str, str]:
    row = next(r for r in castbook.FOREIGN if r[0] == key)
    _, num, a, b, _, _, ja, zh = row
    path = castbook.RAW / f"Ann0{num}.wav"
    a0, b0 = a, b
    if num in castbook.ROOMS:
        left = max(t0 for t0 in castbook.ROOMS[num] if a >= t0)
        cand = castbook.RAW / f"room.{num}-{left}.wav"
        if cand.is_file():
            path = cand
            a0, b0 = round(a - left, 5), round(b - left, 5)
    sr, x = wavfile.read(path, mmap=True)
    assert sr == RATE
    seg = x[int(round(a0 * sr)):int(round(b0 * sr))].astype(np.float32)
    if np.abs(seg).max() > 1.5:
        seg = seg / 32768.0
    if seg.ndim == 2:
        seg = seg.mean(axis=1)
    seg = bandpass(seg, 85.0, 12800.0, order=3)
    seg = fade_ends(seg, 0.012, 0.042)
    win = int(0.04 * RATE)
    env = np.sqrt(np.convolve(seg * seg, np.ones(win) / win, mode="same") + 1e-12)
    active = env[env > env.max() * 0.20]
    ref_rms = float(np.percentile(active, 70)) if len(active) else float(env.max() + 1e-6)
    seg *= float(gain(target_db) / max(ref_rms, 1e-6))
    return seg.astype("f"), ja, zh


def place_voice(buf: np.ndarray, t_s: float, mono: np.ndarray, pan: float = 0.0, rev_db: float = -22.5):
    i0 = int(round(t_s * RATE))
    i1 = min(len(buf), i0 + len(mono))
    m = mono[:max(0, i1 - i0)]
    if len(m) == 0:
        return
    lg = math.sqrt(0.5 * (1.0 - pan))
    rg = math.sqrt(0.5 * (1.0 + pan))
    buf[i0:i1, 0] += m * lg
    buf[i0:i1, 1] += m * rg
    ref = bandpass(m, 320, 3600, order=2) * gain(rev_db)
    for d_s, g in [(0.055, 0.50), (0.118, 0.25)]:
        s0 = i0 + int(round(d_s * RATE))
        e0 = min(len(buf), s0 + len(ref))
        if e0 > s0:
            buf[s0:e0, 0] += ref[:e0 - s0] * g * rg
            buf[s0:e0, 1] += ref[:e0 - s0] * g * lg


def place_bed(buf: np.ndarray, dst_s: float, src: np.ndarray, src_s: float, dur_s: float, db_gain: float, fi: float = 0.6, fo: float = 0.8):
    a = int(round(src_s * RATE))
    length = int(round(dur_s * RATE))
    seg = src[a:a + length].copy()
    if len(seg) < length:
        seg = np.vstack((seg, np.zeros((length - len(seg), 2), "f")))
    seg = fade_ends(seg, fi, fo) * gain(db_gain)
    i0 = int(round(dst_s * RATE))
    i1 = min(len(buf), i0 + len(seg))
    buf[i0:i1] += seg[:i1 - i0]


def fmt_srt(s: float) -> str:
    ms = int(round(s * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    sec, rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{rem:03d}"


def meter(path: Path) -> dict:
    data = sp.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
        stderr=sp.PIPE, check=True,
    ).stderr.decode().split("Summary:")[-1]
    return {k: float(re.search(r"\b" + lab + r":\s+([-0-9.]+)", data)[1]) for k, lab in [("LUFS", "I"), ("LRA", "LRA"), ("dBTP", "Peak")]}


def build():
    MEXT.mkdir(parents=True, exist_ok=True)
    music = read_stereo(STEMS / "music.flac")
    fx = read_stereo(STEMS / "effects.flac")
    act2_master = read_stereo(OUT / "Strait_JP_v4.wav")
    inst_ref = read_stereo(ROOT / "build" / "retake" / "Inst.wav")

    bed = np.zeros((N, 2), "f")
    voices = np.zeros((N, 2), "f")

    # === ACT 1 (0.00..48.00s): Orchestral Tension + Stormy Voyage + Ice/Magma Awakening ===
    place_bed(bed, 0.0, music, 18.0, 48.6, db_gain=+8.5, fi=1.0, fo=0.5)
    place_bed(bed, 0.0, fx, 18.0, 48.6, db_gain=+4.5, fi=0.8, fo=0.5)
    # Explosive elemental burst into Act 2 at 46.8..48.2s!
    place_bed(bed, 46.5, inst_ref, 0.0, 2.0, db_gain=-3.0, fi=0.35, fo=0.35)

    # === ACT 2 (48.00..119.90s): 100% LOCKED PURE ORIGINAL STUDIO MASTER AUDIO ===
    place_bed(bed, ACT2_START_S, act2_master, 0.0, ACT2_LEN_S + 0.65, db_gain=0.0, fi=0.20, fo=0.90)

    # === ACT 3 (119.90..157.50s): Ten Days Later, Split Island, Climax Meigo & Defeat ===
    place_bed(bed, 119.9, music, 134.0, 38.4, db_gain=+8.5, fi=1.0, fo=1.2)
    place_bed(bed, 119.9, fx, 134.0, 38.4, db_gain=+5.0, fi=0.8, fo=1.0)
    # Real One Piece climax magma-explosion impact SFX right on m12_final_meigo -> m13_kuzan_falls_leg (142.0s)!
    place_bed(bed, 141.6, inst_ref, 40.8, 3.8, db_gain=-1.8, fi=0.06, fo=1.0)

    # === ACT 4 (157.50..180.00s): Ice Prosthesis, Fleet Admiral & Kuzan Departs ===
    place_bed(bed, 157.0, music, 208.0, 23.0, db_gain=+9.5, fi=1.4, fo=2.5)
    place_bed(bed, 157.0, fx, 208.0, 23.0, db_gain=+3.5, fi=1.0, fo=2.5)

    # === 18 REAL OFFICIAL TAKEHITO KOYASU & FUMIHIKO TACHIKI LINES ===
    dialogue_plan = [
        # Act 1 Prologue
        ("S15",   6.30,  0.14, -12.0),  # m02_gov_clash (6.0..12.5)
        ("S16",   8.80,  0.14, -11.8),  # bridges gently into m03_warships_sail
        ("K1",   20.40, -0.18, -12.0),  # m04_island_standoff (19.0..25.5)
        ("S1",   22.40,  0.18, -12.2),
        ("S6",   26.00,  0.16, -11.0),  # m05_akainu_fury (25.5..31.5)
        ("K7",   32.10, -0.16, -11.4),  # m06_kuzan_gaze (31.5..36.5)
        ("K2",   37.20, -0.16, -11.4),  # m07_kuzan_freeze (36.5..41.0)
        ("S2",   41.60,  0.16, -10.8),  # m08_akainu_erupt (41.0..44.5)
        # Act 3 Tenth-Day Climax & Defeat
        ("K10", 130.50, -0.18, -12.0),  # m11_worn_faces Left (130.0..134.0)
        ("K11", 132.55, -0.18, -12.0),
        ("S10", 134.45,  0.18, -12.0),  # m11_worn_faces Right (134.0..138.0)
        ("S11", 136.05,  0.18, -11.8),
        ("S3",  140.40,  0.14, -10.4),  # m12_final_meigo (138.0..143.5)
        ("K8",  147.20, -0.14, -11.8),  # m13_kuzan_falls_leg (143.5..150.5)
        ("S8",  152.60,  0.14, -12.0),  # m14_akainu_spares (150.5..157.5)
        ("K9",  154.30, -0.14, -11.8),
        ("S9",  155.80,  0.16, -11.4),
        # Act 4 Epilogue
        ("K15", 170.00, -0.08, -11.4),  # m16b_kuzan_walks (169.0..175.5)
    ]

    subs = [
        (0.50,   5.60, "頂上戦争後、元帥戦国は辞任し青雉（クザン）を後任に推挙した。",
                       "顶上战争落幕，海军元帅战国引咎辞任，并力荐青雉（库赞）接任新元帅。"),
        (14.70, 18.80, "相容れぬ二人は元帥の座を懸け、封鎖された無人島パンクハザードへ向かう。",
                       "理念水火不容的二人拒绝屈居彼此麾下，乘军舰奔赴废弃无人岛「庞克哈萨德」决战。"),
        (120.20, 123.20, "—— 十日十夜後 ——", "—— 十天十夜后 ——"),
        (123.80, 129.60, "十日十夜の死闘は、パンクハザードの気候と地形を永久に変えた。",
                         "持续整整十天十夜的惨烈死斗，永久改变了庞克哈萨德的气候与地貌。"),
        (143.80, 146.80, "十日目の決着——青雉は敗れ、左脚を失う。",
                         "第十日终局——青雉惨败，失去了整条左腿。"),
        (150.80, 152.40, "長年の同僚としての情から、赤犬は命までは奪わなかった。",
                         "念及多年同僚旧情，赤犬最终停手，饶了青雉一命。"),
        (158.00, 164.00, "左脚を失ったクザンは氷の義足を作り、海軍大将を辞する決意を固める。",
                         "重伤的青雉以寒冰凝结出左腿义肢，决意辞去海军大将之职。"),
        (164.80, 168.80, "サカズキは新海軍元帥に就任し、本部を新世界へと移した。",
                         "萨卡斯基就任新任海军元帅，将海军本部迁入新世界。"),
    ]

    dialogue_meta = []
    for key, t0, pan, lv in dialogue_plan:
        mono, ja, zh = load_cast_line(key, target_db=lv)
        dur = len(mono) / RATE
        place_voice(voices, t0, mono, pan=pan)
        sp_zh = "赤犬" if key.startswith("S") else "青雉"
        subs.append((t0, t0 + dur + 0.15, f"「{ja}」", f"{sp_zh}：{zh}"))
        dialogue_meta.append({"key": key, "start": round(t0, 3), "end": round(t0 + dur + 0.15, 3), "speaker": sp_zh, "ja": ja, "zh": zh})

    with (ROOT / "action" / "official-session.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("ja"):
                t0 = float(r["start_s"]) + ACT2_START_S
                t1 = float(r["end_s"]) + ACT2_START_S
                subs.append((t0, t1, r["ja"], r["zh"]))

    subs.sort(key=lambda x: x[0])

    # Gentle sidechain ducking ONLY in Act 1, 3, 4 (never touches locked Act 2!)
    v_blk = np.sqrt(np.mean(voices.reshape(-1, 400, 2) ** 2, axis=(1, 2)))
    v_env = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(v_blk, 8), 3.0)
    duck = np.interp(np.arange(N) / 400.0 - 0.5, np.arange(len(v_env)), v_env).astype("f")[:, None]
    duck = np.minimum(1.0, duck * 5.0)
    a2_i0 = int(round(ACT2_START_S * RATE))
    a2_i1 = int(round((ACT2_START_S + ACT2_LEN_S) * RATE))
    duck[a2_i0:a2_i1] = 0.0

    mix = limiter(bed * (1.0 - 0.30 * duck) + voices * 0.96, 0.78)
    mix = fade_ends(mix, 0.05, 0.25)

    wav_dst = MEXT / "MangaExt_JP.wav"
    sp.run([*FF, "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(wav_dst)],
           input=mix.astype("<f4").tobytes(), check=True)

    me_bed = bed.copy()
    me_bed[a2_i0:a2_i1] = 0.0
    place_bed(me_bed, ACT2_START_S, inst_ref, 0.0, ACT2_LEN_S + 0.65, db_gain=-0.5, fi=0.20, fo=0.90)
    me_mix = limiter(fade_ends(me_bed, 0.05, 0.25), 0.78)
    me_dst = MEXT / "MangaExt_ME.wav"
    sp.run([*FF, "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(me_dst)],
           input=me_mix.astype("<f4").tobytes(), check=True)

    ja_lines, zh_lines = [], []
    for idx, (t0, t1, ja, zh) in enumerate(subs, 1):
        span = f"{fmt_srt(t0)} --> {fmt_srt(t1)}"
        ja_lines.append(f"{idx}\n{span}\n{ja}\n")
        zh_lines.append(f"{idx}\n{span}\n{zh}\n")
    (OUT / "Strait_OP_Extended.ja.srt").write_text("\n".join(ja_lines), encoding="utf-8")
    (OUT / "Strait_OP_Extended.zh.srt").write_text("\n".join(zh_lines), encoding="utf-8")

    stats = {
        "duration_s": TOTAL_S,
        "frames_60fps": TOTAL_FRAMES,
        "extended_jp": meter(wav_dst),
        "extended_me": meter(me_dst),
        "subtitle_cues": len(subs),
        "official_dialogue_lines": len(dialogue_plan),
        "dialogue_meta": dialogue_meta,
    }
    (MEXT / "audio_stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("MANGA EXTENDED AUDIO READY:", json.dumps({k: v for k, v in stats.items() if k != "dialogue_meta"}, ensure_ascii=False))


if __name__ == "__main__":
    build()
