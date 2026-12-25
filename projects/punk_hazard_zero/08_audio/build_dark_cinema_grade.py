#!/opt/homebrew/bin/python3.11
"""Render unified Dark Gothic Cinema LUT across ALL shots (clean before subtitle burn!)
Produces:
  1. 07_motion/S05_S06_v2_DarkCinema_15s.mp4          (Dark Gothic graded 14.08s 8-cut combat!)
  2. 10_deliverables/PunkHazard_AB_Compare_Before_vs_After.mp4  (Updated A/B: v1 Bright Flat vs v2 Dark Hardcore!)
  3. 10_deliverables/PunkHazard_3DCG_Pilot_v2_DarkCinema_24fps.mp4 (Full 66.90s unified Dark Gothic Cinema Master!)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/apple/Projects/OnePiece-3D")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio import action_fx_engine as afx

PROJ = ROOT / "projects" / "punk_hazard_zero"
MOTION = PROJ / "07_motion"
AUDIO = PROJ / "08_audio"
OVERLAYS = PROJ / "09_overlays"
DELIV = PROJ / "10_deliverables"
EFF = PROJ / "04_voice" / "effort_sfx"
FPS = 24


def load_cjk_font(size: int):
    for p in ["/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"]:
        if Path(p).is_file():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def stamp_badge(frames: np.ndarray, badge_text: str, accent_rgb: tuple[int, int, int]) -> np.ndarray:
    font = load_cjk_font(24)
    tmp = Image.new("RGBA", (1200, 68), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), badge_text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = tw + 44, th + 24
    d.rounded_rectangle([0, 0, bw, bh], radius=10, fill=(8, 10, 16, 216), outline=(*accent_rgb, 235), width=2)
    d.ellipse([14, (bh - 10) // 2, 24, (bh + 10) // 2], fill=(*accent_rgb, 255))
    d.text((32, 10), badge_text, font=font, fill=(242, 246, 252, 255))
    badge_arr = np.asarray(tmp.crop((0, 0, bw, bh)), dtype=np.float32)
    alpha = badge_arr[:, :, 3:4] / 255.0
    rgb = badge_arr[:, :, :3]
    out = frames.copy()
    x0, y0 = 36, 32
    region = out[:, y0 : y0 + bh, x0 : x0 + bw, :].astype(np.float32)
    out[:, y0 : y0 + bh, x0 : x0 + bw, :] = np.clip(region * (1.0 - alpha[None, ...]) + rgb[None, ...] * alpha[None, ...], 0, 255).astype(np.uint8)
    return out


def render_slate(title: str, subtitle: str, dur_s: float = 1.8) -> np.ndarray:
    n = int(round(dur_s * FPS))
    img = Image.new("RGB", (1920, 1080), (8, 10, 15))
    d = ImageDraw.Draw(img)
    f1, f2 = load_cjk_font(46), load_cjk_font(25)
    for txt, f, cy, col in [(title, f1, 490, (242, 246, 252)), (subtitle, f2, 575, (72, 213, 255))]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((1920 - (bb[2] - bb[0])) / 2, cy - (bb[3] - bb[1]) / 2), txt, font=f, fill=col)
    arr = np.asarray(img, dtype=np.uint8)
    seq = np.repeat(arr[None, ...], n, axis=0)
    for i in range(min(5, n)):
        s = (i + 1) / 6.0
        seq[i] = (seq[i].astype(np.float32) * s).astype(np.uint8)
        seq[-1 - i] = (seq[-1 - i].astype(np.float32) * s).astype(np.uint8)
    return seq


def grade_per_shot_clean_v1(in_mp4: Path, segments_s: list[tuple[float, float, bool]], out_mp4: Path) -> None:
    """Grade clean (textless!) video per-shot so dark scenes stay crisp and bright scenes drop into obsidian darkness."""
    chunks = []
    for idx, (a, b, do_grade) in enumerate(segments_s):
        f = afx.decode_clip_frames(in_mp4, in_s=a, dur_s=b - a, fps=FPS)
        if do_grade:
            f = afx.apply_dark_cinema_lut(f, target_midtone=0.24, edge_darken=0.38, seed=100 + idx)
        chunks.append(f)
    full = np.concatenate(chunks, axis=0)
    # Extract matching audio from input and mux back
    tmp_wav = out_mp4.with_suffix(".wav")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", f"{segments_s[0][0]:.3f}",
        "-t", f"{segments_s[-1][1] - segments_s[0][0]:.3f}",
        "-i", str(in_mp4), "-vn", "-ar", "48000", "-ac", "2", str(tmp_wav),
    ])
    afx.encode_frames_to_mp4(full, out_mp4, audio_wav=tmp_wav, fps=FPS, crf=19)
    tmp_wav.unlink(missing_ok=True)


def burn_cues_on_mp4(in_mp4: Path, cues: list[tuple[float, float, str, str]], out_mp4: Path) -> None:
    f_zh, f_ja = load_cjk_font(38), load_cjk_font(23)
    sub_dir = OVERLAYS / "_dark_sub_tmp"
    sub_dir.mkdir(exist_ok=True)
    pngs = []
    for ci, (a, b, zh, ja) in enumerate(cues, start=1):
        img = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        sh = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        sd, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
        for text, font, y_pos, col in [(zh, f_zh, 56, (245, 248, 253, 255)), (ja, f_ja, 114, (192, 208, 228, 235))]:
            bb = d.textbbox((0, 0), text, font=font)
            x_pos = (1920 - (bb[2] - bb[0])) / 2
            for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)]:
                sd.text((x_pos + ox, y_pos + oy), text, font=font, fill=(4, 6, 12, 225))
            d.text((x_pos, y_pos), text, font=font, fill=col)
        comp = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=3.5)), img)
        sp = sub_dir / f"dark_cue_{ci:02d}.png"
        comp.save(sp, "PNG")
        pngs.append((sp, a, b))

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(in_mp4)]
    for sp, _, _ in pngs:
        cmd += ["-i", str(sp)]
    ov, cur = [], "0:v"
    for idx, (_, a, b) in enumerate(pngs, start=1):
        nxt = f"ov{idx}"
        ov.append(f"[{cur}][{idx}:v]overlay=0:900:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]")
        cur = nxt
    cmd += [
        "-filter_complex", ";".join(ov),
        "-map", f"[{cur}]", "-map", "0:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "medium", "-crf", "19",
        "-maxrate", "12M", "-bufsize", "24M",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ]
    subprocess.check_call(cmd)
    for sp, _, _ in pngs:
        sp.unlink(missing_ok=True)
    try:
        sub_dir.rmdir()
    except OSError:
        pass


def main():
    # 1. Re-build 14.08s Hardcore Battle with per-cut Dark Gothic Cinema LUT applied cleanly BEFORE Hit-Stop/Flash!
    cuts_spec = [
        {"id": "C01", "file": MOTION / "S05_ice_vs_magma_clash.mp4",      "in_s": 0.4, "src_dur": 2.1, "target_f": 34, "ramp": "accelerate", "whip_out": "right"},
        {"id": "C02", "file": MOTION / "S05v2_C02_kuzan_fisheye_fist.mp4","in_s": 0.6, "src_dur": 2.4, "target_f": 38, "ramp": "burst",      "whip_out": "right"},
        {"id": "C03", "file": MOTION / "S05v2_C03_chest_impact_guard.mp4","in_s": 0.5, "src_dur": 2.3, "target_f": 40, "ramp": "snap_in",
         "hit_stop_rel": 0.42, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert", "whip_out": "left"},
        {"id": "C04", "file": MOTION / "S05v2_C04_akainu_giant_fist.mp4", "in_s": 0.5, "src_dur": 2.3, "target_f": 38, "ramp": "burst",      "whip_out": "left"},
        {"id": "C05", "file": MOTION / "S05v2_C05_kuzan_aerial_saber.mp4","in_s": 0.4, "src_dur": 2.5, "target_f": 40, "ramp": "accelerate"},
        {"id": "C06", "file": MOTION / "S06_ice_saber_vs_meigo.mp4",      "in_s": 1.6, "src_dur": 2.4, "target_f": 42, "ramp": "burst",
         "hit_stop_rel": 0.46, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert"},
        {"id": "C07", "file": MOTION / "S05v2_C07_kuzan_knockback.mp4",   "in_s": 0.4, "src_dur": 2.5, "target_f": 44, "ramp": "burst",
         "hit_stop_rel": 0.36, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert", "whip_out": "right"},
        {"id": "C08", "file": MOTION / "S05_ice_vs_magma_clash.mp4",      "in_s": 2.6, "src_dur": 2.2, "target_f": 38, "ramp": "burst",
         "hit_stop_rel": 0.32, "hold_f": 2, "flash_f": 1, "flash_mode": "solar_burst"},
    ]
    processed, meta_cuts = [], []
    for ci, c in enumerate(cuts_spec):
        raw_f = afx.decode_clip_frames(c["file"], in_s=c["in_s"], dur_s=c["src_dur"], fps=FPS)
        ramped = afx.apply_speed_ramp(raw_f, c["target_f"], curve=c.get("ramp", "burst"))
        # Apply Dark Gothic Cinema LUT BEFORE impact flash so B&W flash pops at 100% blinding contrast!
        ramped = afx.apply_dark_cinema_lut(ramped, target_midtone=0.24, edge_darken=0.40, seed=300 + ci)
        if "hit_stop_rel" in c:
            hit_idx = int(round(len(ramped) * c["hit_stop_rel"]))
            ramped = afx.apply_hit_stop_and_impact(
                ramped, impact_idx=hit_idx,
                hold_frames=c.get("hold_f", 3), flash_frames=c.get("flash_f", 1),
                flash_mode=c.get("flash_mode", "bw_invert"), shake_frames=9, shake_px=26,
            )
        processed.append(ramped)
        meta_cuts.append({**c, "n_frames": len(ramped)})

    chunks, sub_battle = [], []
    cur_f = 0
    sub_map = {
        "C02": ("冰块！！", "はあっ！アイスブロック！"),
        "C04": ("大喷火！！", "うおおおっ！大噴火！！"),
        "C05": ("冰军刀！", "くらえ！アイスサーベル！"),
        "C06": ("冥狗！！就此了结吧！", "冥狗（めいごう）！！これで終わりじゃ！"),
    }
    for i, (cf, mc) in enumerate(zip(processed, meta_cuts)):
        t_start = cur_f / FPS
        if mc["id"] in sub_map:
            zh, ja = sub_map[mc["id"]]
            sub_battle.append((t_start + 0.05, t_start + min(mc["n_frames"] / FPS + 0.35, 2.2), zh, ja))
        chunks.append(cf)
        cur_f += len(cf)
        if mc.get("whip_out") and i + 1 < len(processed):
            b = afx.make_whip_pan_bridge(cf[-1], processed[i + 1][0], n_frames=2, direction=mc["whip_out"])
            chunks.append(b)
            cur_f += len(b)

    dark_battle_frames = np.concatenate(chunks, axis=0)
    battle_wav = AUDIO / "03_s05_s06_hardcore_152bpm_48k.wav"
    dark_battle_mp4 = MOTION / "S05_S06_v2_DarkCinema_15s.mp4"
    afx.encode_frames_to_mp4(dark_battle_frames, dark_battle_mp4, audio_wav=battle_wav, fps=FPS, crf=19)
    print("BUILT DARK CINEMA 14s BATTLE:", dark_battle_mp4)

    # 2. Grade Clean Textless Act 1 (0 -> 34.20s) and Act 3 (44.20s -> 62.79s) per shot, then burn crisp pure-white subtitles!
    clean_v1 = DELIV / "PunkHazard_3DCG_Pilot_Clean_NoSub.mp4"
    p1_raw = DELIV / "_dk_p1_raw.mp4"
    p1_sub = DELIV / "_dk_p1_sub.mp4"
    p2_sub = DELIV / "_dk_p2_sub.mp4"
    p3_raw = DELIV / "_dk_p3_raw.mp4"
    p3_sub = DELIV / "_dk_p3_sub.mp4"

    # Act 1 segments: OPEN card (untouched dark), S01 Sengoku, S02 Warships, S03 Akainu, S04 Kuzan
    grade_per_shot_clean_v1(clean_v1, [
        (0.00, 2.75, False),
        (2.75, 10.35, True),
        (10.35, 16.00, True),
        (16.00, 24.40, True),
        (24.40, 34.20, True),
    ], p1_raw)
    burn_cues_on_mp4(p1_raw, [
        (3.10, 10.10, "我决定辞去元帅之职……下一任元帅，我推荐库赞。", "わしは元帥を退く…。次の元帥には、クザンを推す。"),
        (16.25, 20.35, "靠你那种天真的正义，可守不住这个大海贼时代，库赞！", "甘っちょろい正義で、この大海賊時代は守れんぞ、クザン！"),
        (20.45, 23.95, "那就只能在这里分个高下了！", "ならば、ここで決着をつけるまでじゃ！"),
        (24.65, 29.00, "我可没打算屈居你麾下啊，萨卡斯基。", "あんたの下につく気はねェんだよ、サカズキ。"),
        (29.10, 33.75, "哎呀呀……那我可要动真格了。冰河时代！", "あらら…本気で行くぜ。アイスエイジ！"),
    ], p1_sub)

    burn_cues_on_mp4(dark_battle_mp4, sub_battle, p2_sub)

    # Act 3 segments (relative to clean_v1 44.20s -> 62.79s): S07 Split Island, S08 Kuzan Ice Leg, END card
    grade_per_shot_clean_v1(clean_v1, [
        (44.20, 49.75, True),
        (49.75, 59.20, True),
        (59.20, 62.79, False),
    ], p3_raw)
    burn_cues_on_mp4(p3_raw, [
        (5.90, 10.05, "唉……这下真是输给你了。", "ええ…こりゃ参ったなあ。"),
        (10.35, 15.40, "……如今我也在按自己的心意活着。", "……俺も今、やりてェように生きてんだ。"),
    ], p3_sub)

    # Splice unified Dark Gothic Cinema Master!
    dark_master = DELIV / "PunkHazard_3DCG_Pilot_v2_DarkCinema_24fps.mp4"
    clist = DELIV / "_dk_concat.txt"
    clist.write_text(f"file '{p1_sub.name}'\nfile '{p2_sub.name}'\nfile '{p3_sub.name}'\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist),
        "-c", "copy", "-movflags", "+faststart", str(dark_master),
    ])
    for tmp in (p1_raw, p1_sub, p2_sub, p3_raw, p3_sub, clist):
        tmp.unlink(missing_ok=True)
    print("BUILT FULL DARK CINEMA MASTER:", dark_master)

    # 3. Update A/B Comparison Video (v1 Bright/Flat vs v2 Dark Gothic Hardcore!) + Update Telemetry JSON
    v1_master = DELIV / "PunkHazard_3DCG_Pilot_24fps_1080p.mp4"
    v1_s_mp4, v1_s_wav = DELIV / "_dk_v1s.mp4", DELIV / "_dk_v1s.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", "34.20", "-t", "10.00", "-i", str(v1_master),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(v1_s_mp4),
    ])
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(v1_s_mp4), "-vn", "-ar", "48000", "-ac", "2", str(v1_s_wav)])

    m_before = afx.measure_combat_metrics(v1_s_mp4)
    m_after = afx.measure_combat_metrics(dark_battle_mp4)
    (DELIV / "combat_forensic_telemetry.json").write_text(
        json.dumps({"before_v1": m_before, "after_v2_hardcore": m_after}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("DARK CINEMA TELEMETRY:", json.dumps({"before_v1": m_before, "after_v2_hardcore": m_after}, indent=2))

    fb = stamp_badge(afx.decode_clip_frames(v1_s_mp4, fps=FPS),
                     f"改造前 BEFORE (v1 原色调)  ·  MAE {m_before['motion_mae_mean']}  ·  镜长 {m_before['shot_dur_median_s']}s  ·  0 冲击帧", (251, 191, 36))
    fs = render_slate("暗黑哥特电影 LUT + v7 硬核打击感改造",
                      f"压暗阴天保留冰火高光  ·  8 镜快切 ({m_after['shot_dur_median_s']}s)  ·  MAE {m_after['motion_mae_mean']}  ·  卡肉 {m_after['hit_stop_clusters']} 次  ·  冲击帧 {m_after['impact_flash_events']} 次", 1.8)
    fa = stamp_badge(dark_battle_frames,
                     f"改造后 AFTER (v2 暗黑电影版)  ·  MAE {m_after['motion_mae_mean']}  ·  镜长 {m_after['shot_dur_median_s']}s  ·  卡肉 {m_after['hit_stop_clusters']}  ·  冲击帧 {m_after['impact_flash_events']}", (56, 189, 248))

    ab_wav = DELIV / "_dk_ab.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(v1_s_wav), "-f", "lavfi", "-t", "1.80", "-i", "anullsrc=r=48000:cl=stereo", "-i", str(battle_wav),
        "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1,loudnorm=I=-14.0:TP=-1.0:LRA=10.0[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(ab_wav),
    ])
    ab_mp4 = DELIV / "PunkHazard_AB_Compare_Before_vs_After.mp4"
    afx.encode_frames_to_mp4(np.concatenate([fb, fs, fa], axis=0), ab_mp4, audio_wav=ab_wav, fps=FPS, crf=19)
    for tmp in (v1_s_mp4, v1_s_wav, ab_wav):
        tmp.unlink(missing_ok=True)
    print("UPDATED A/B DARK CINEMA COMPARISON:", ab_mp4)


if __name__ == "__main__":
    main()
