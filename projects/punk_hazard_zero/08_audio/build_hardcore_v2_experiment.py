#!/opt/homebrew/bin/python3.11
"""Build S05-S06 v2 Hardcore 15s Battle Sequence + Before-vs-After A/B Comparison + Full v2 Theatrical Master.

Uses studio/action_fx_engine.py:
  - 8 distinct extreme-perspective camera angles (0% consecutive repeat!)
  - Golden-slice trimming (1.4-2.1s peak motion per shot, stripping slow AI wind-up/tail)
  - Nonlinear Speed Ramping + 3-frame Hit-Stops (卡肉顿帧) + High-Contrast Impact Flashes (冲击帧)
  - 2-frame Whip-Pan Directional Blur Bridges (甩镜过桥)
  - 152 BPM War-Drum Rock + 20-90Hz Cinema Sub-Drops + 140ms Pre-Impact Audio Vacuums + Fixed めいごう!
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
PANELS = PROJ / "06_panels"
MOTION = PROJ / "07_motion"
AUDIO = PROJ / "08_audio"
OVERLAYS = PROJ / "09_overlays"
DELIV = PROJ / "10_deliverables"
EFF = PROJ / "04_voice" / "effort_sfx"
ANIM = PROJ / "05_animatic"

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
    """Stamp a crisp non-intrusive top-left obsidian telemetry pill onto a sequence of RGB frames."""
    font = load_cjk_font(24)
    # Pre-render RGBA badge once for speed!
    tmp = Image.new("RGBA", (1100, 68), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), badge_text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = tw + 44, th + 24
    d.rounded_rectangle([0, 0, bw, bh], radius=10, fill=(10, 13, 20, 212), outline=(*accent_rgb, 235), width=2)
    d.ellipse([14, (bh - 10) // 2, 24, (bh + 10) // 2], fill=(*accent_rgb, 255))
    d.text((32, 10), badge_text, font=font, fill=(242, 246, 252, 255))
    badge_arr = np.asarray(tmp.crop((0, 0, bw, bh)), dtype=np.float32)
    alpha = badge_arr[:, :, 3:4] / 255.0
    rgb = badge_arr[:, :, :3]

    out = frames.copy()
    x0, y0 = 36, 32
    region = out[:, y0 : y0 + bh, x0 : x0 + bw, :].astype(np.float32)
    blended = region * (1.0 - alpha[None, ...]) + rgb[None, ...] * alpha[None, ...]
    out[:, y0 : y0 + bh, x0 : x0 + bw, :] = np.clip(blended, 0, 255).astype(np.uint8)
    return out


def render_slate_frames(title: str, subtitle: str, dur_s: float = 1.4) -> np.ndarray:
    n = int(round(dur_s * FPS))
    img = Image.new("RGB", (1920, 1080), (10, 12, 18))
    d = ImageDraw.Draw(img)
    f1 = load_cjk_font(48)
    f2 = load_cjk_font(26)
    for txt, f, cy, col in [(title, f1, 490, (242, 246, 252)), (subtitle, f2, 575, (72, 213, 255))]:
        bb = d.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((1920 - tw) / 2, cy - th / 2), txt, font=f, fill=col)
    arr = np.asarray(img, dtype=np.uint8)
    seq = np.repeat(arr[None, ...], n, axis=0)
    # Quick fade in & out
    for i in range(min(5, n)):
        s = (i + 1) / 6.0
        seq[i] = (seq[i].astype(np.float32) * s).astype(np.uint8)
        seq[-1 - i] = (seq[-1 - i].astype(np.float32) * s).astype(np.uint8)
    return seq


def build_step5_action_previs() -> Path:
    """Build Step 5 beat-synced 152 BPM multi-angle fast-cut Pre-Vis Animatic (proof of 0% consecutive angle repeat)."""
    out_mp4 = ANIM / "previs_action_s05_s06_24fps.mp4"
    plan = [
        (PANELS / "S05_ice_vs_magma_clash.png", 1.5, "C01 · 广角冰火对冲蓄势"),
        (PANELS / "S05v2_C02_kuzan_fisheye_fist_start.png", 1.6, "C02 · 18mm 鱼眼冰拳蓄力"),
        (PANELS / "S05v2_C03_chest_impact_guard_start.png", 1.7, "C03 · 贴脸过肩冰拳砸胸格挡 [HIT-STOP]"),
        (PANELS / "S05v2_C04_akainu_giant_fist_start.png", 1.6, "C04 · 反向大透视赤犬熔岩巨拳破屏"),
        (PANELS / "S05v2_C05_kuzan_aerial_saber_start.png", 1.7, "C05 · 极低仰拍青雉高空冰刀劈落"),
        (PANELS / "S06_ice_saber_vs_meigo.png", 1.8, "C06 · 逆光贴脸冰刀架冥狗 [HIT-STOP]"),
        (PANELS / "S05v2_C07_kuzan_knockback_start.png", 2.0, "C07 · 冥狗碎刃与青雉倒飞砸岩 [HIT-STOP]"),
        (PANELS / "S07_split_island_cataclysm.png", 1.8, "C08 · 冰火永分岛天灾高潮"),
    ]
    all_f = []
    for p, dur, label in plan:
        im = np.asarray(Image.open(p).convert("RGB").resize((1920, 1080)), dtype=np.uint8)
        n = int(round(dur * FPS))
        seq = np.repeat(im[None, ...], n, axis=0)
        seq = stamp_badge(seq, f"STEP 5 PRE-VIS  ·  {label} ({dur:.1f}s)", (56, 189, 248))
        all_f.append(seq)
    frames = np.concatenate(all_f, axis=0)
    afx.encode_frames_to_mp4(frames, out_mp4, fps=FPS, crf=21)
    print("BUILT STEP 5 ACTION PRE-VIS:", out_mp4)
    return out_mp4


def build_hardcore_15s_sequence() -> tuple[Path, Path, float, dict]:
    """Assemble the 8-cut 15.5s Hardcore S05-S06 v2 sequence with Hit-Stops, Impact Flashes, Whip-Pans & 152 BPM Audio."""
    # Exact 8-cut golden-slice edit plan (every shot 1.4-2.1s, 0% repeated camera angles!)
    cuts_spec = [
        # C01: Wide glacier vs magma surge (kickoff)
        {"id": "C01", "file": MOTION / "S05_ice_vs_magma_clash.mp4",      "in_s": 0.4, "src_dur": 2.1, "target_f": 34, "ramp": "accelerate", "whip_out": "right"},
        # C02: 18mm Fisheye Kuzan Ice Fist plunging toward lens ("はあっ！アイスブロック！")
        {"id": "C02", "file": MOTION / "S05v2_C02_kuzan_fisheye_fist.mp4","in_s": 0.6, "src_dur": 2.4, "target_f": 38, "ramp": "burst",      "whip_out": "right",
         "voice": (EFF / "E01_kuzan_ice_block.wav", 0.05, 1.45)},
        # C03: Tight Over-Shoulder Chest Impact Guard -> HIT-STOP + B&W IMPACT FLASH!
        {"id": "C03", "file": MOTION / "S05v2_C03_chest_impact_guard.mp4","in_s": 0.5, "src_dur": 2.3, "target_f": 40, "ramp": "snap_in",
         "hit_stop_rel": 0.42, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert", "whip_out": "left"},
        # C04: Reverse Giant Foreground Molten Magma Fist ("うおおおっ！大噴火！！")
        {"id": "C04", "file": MOTION / "S05v2_C04_akainu_giant_fist.mp4", "in_s": 0.5, "src_dur": 2.3, "target_f": 38, "ramp": "burst",      "whip_out": "left",
         "voice": (EFF / "E02_akainu_dai_funka.wav", 0.05, 1.50)},
        # C05: Low-Angle Aerial Ice Saber Dive Slash ("くらえ！アイスサーベル！")
        {"id": "C05", "file": MOTION / "S05v2_C05_kuzan_aerial_saber.mp4","in_s": 0.4, "src_dur": 2.5, "target_f": 40, "ramp": "accelerate",
         "voice": (EFF / "E03_kuzan_ice_saber.wav", 0.05, 1.45)},
        # C06: Tight Backlit Ice Saber vs Meigo Clash -> HIT-STOP + B&W IMPACT FLASH + FIXED めいごう！！
        {"id": "C06", "file": MOTION / "S06_ice_saber_vs_meigo.mp4",      "in_s": 1.6, "src_dur": 2.4, "target_f": 42, "ramp": "burst",
         "hit_stop_rel": 0.46, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert",
         "voice": (EFF / "E04_akainu_meigo_fixed.wav", 0.05, 1.55)},
        # C07: Guard Shatter & Brutal Knockback into Basalt Cliff -> HIT-STOP + IMPACT FLASH!
        {"id": "C07", "file": MOTION / "S05v2_C07_kuzan_knockback.mp4",   "in_s": 0.4, "src_dur": 2.5, "target_f": 44, "ramp": "burst",
         "hit_stop_rel": 0.36, "hold_f": 3, "flash_f": 2, "flash_mode": "bw_invert", "whip_out": "right"},
        # C08: Macro Elemental Detonation (1.7s peak zoom into blinding collision!)
        {"id": "C08", "file": MOTION / "S05_ice_vs_magma_clash.mp4",      "in_s": 2.6, "src_dur": 2.2, "target_f": 38, "ramp": "burst",
         "hit_stop_rel": 0.32, "hold_f": 2, "flash_f": 1, "flash_mode": "solar_burst"},
    ]

    processed_clips: list[np.ndarray] = []
    meta_cuts: list[dict] = []
    for c in cuts_spec:
        raw_f = afx.decode_clip_frames(c["file"], in_s=c["in_s"], dur_s=c["src_dur"], fps=FPS)
        ramped = afx.apply_speed_ramp(raw_f, c["target_f"], curve=c.get("ramp", "burst"))
        hit_offset_f = None
        if "hit_stop_rel" in c:
            hit_idx = int(round(len(ramped) * c["hit_stop_rel"]))
            ramped = afx.apply_hit_stop_and_impact(
                ramped,
                impact_idx=hit_idx,
                hold_frames=c.get("hold_f", 3),
                flash_frames=c.get("flash_f", 1),
                flash_mode=c.get("flash_mode", "bw_invert"),
                shake_frames=9,
                shake_px=26,
            )
            hit_offset_f = hit_idx
        processed_clips.append(ramped)
        meta_cuts.append({**c, "n_frames": len(ramped), "hit_offset_f": hit_offset_f})

    # Splice clips with 2-frame Whip-Pan Directional Blur Bridges where specified!
    seq_chunks: list[np.ndarray] = []
    impact_times: list[float] = []
    whip_times: list[float] = []
    voice_cues: list[tuple[Path, float, float]] = []
    sub_cues_rel: list[tuple[float, float, str, str]] = []
    cur_f = 0

    for i, (clip_f, mc) in enumerate(zip(processed_clips, meta_cuts)):
        t_start = cur_f / FPS
        if mc["hit_offset_f"] is not None:
            impact_times.append((cur_f + mc["hit_offset_f"]) / FPS)
        if "voice" in mc:
            vp, rel_s, gain = mc["voice"]
            voice_cues.append((vp, t_start + rel_s, gain))
            # Track exact subtitles for v2 battle shouts!
            sub_map = {
                "C02": ("冰块！！", "はあっ！アイスブロック！"),
                "C04": ("大喷火！！", "うおおおっ！大噴火！！"),
                "C05": ("冰军刀！", "くらえ！アイスサーベル！"),
                "C06": ("冥狗！！就此了结吧！", "冥狗（めいごう）！！これで終わりじゃ！"),
            }
            if mc["id"] in sub_map:
                zh, ja = sub_map[mc["id"]]
                sub_cues_rel.append((t_start + 0.05, t_start + min(mc["n_frames"] / FPS + 0.35, 2.2), zh, ja))

        seq_chunks.append(clip_f)
        cur_f += len(clip_f)

        if mc.get("whip_out") and i + 1 < len(processed_clips):
            bridge = afx.make_whip_pan_bridge(clip_f[-1], processed_clips[i + 1][0], n_frames=2, direction=mc["whip_out"])
            whip_times.append(cur_f / FPS)
            seq_chunks.append(bridge)
            cur_f += len(bridge)

    # Also add sharp impact hit on C01 arrival and C05 downward slash
    full_frames = np.concatenate(seq_chunks, axis=0)
    total_s = len(full_frames) / FPS

    # Synthesize 152 BPM hardcore audio with 20-90Hz Sub-Drops + Pre-Impact Audio Vacuums + Fixed Voice Shouts!
    audio_stereo = afx.synth_hardcore_battle_audio(
        total_s=total_s,
        impact_times=impact_times,
        whip_times=whip_times,
        voice_cues=voice_cues,
        bpm=152.0,
    )
    battle_wav = AUDIO / "03_s05_s06_hardcore_152bpm_48k.wav"
    afx.write_broadcast_wav(audio_stereo, battle_wav)

    battle_mp4 = MOTION / "S05_S06_v2_Hardcore_15s.mp4"
    afx.encode_frames_to_mp4(full_frames, battle_mp4, audio_wav=battle_wav, fps=FPS, crf=19)
    print(f"BUILT HARDCORE 15s BATTLE: {battle_mp4} ({total_s:.2f}s, impacts={len(impact_times)}, whips={len(whip_times)})")
    return battle_mp4, battle_wav, total_s, {"sub_cues_rel": sub_cues_rel, "impact_times": impact_times, "whip_times": whip_times}


def build_ab_comparison_video(v2_mp4: Path, v2_wav: Path) -> tuple[Path, dict]:
    """Build sequential Before (v1 S05-S06 10s) vs After (v2 Hardcore 15s) A/B blind-test comparison MP4 + telemetry JSON!"""
    # Extract exact v1 S05-S06 battle window from v1 final master (34.20s -> 44.20s = 10.0s!)
    v1_master = DELIV / "PunkHazard_3DCG_Pilot_24fps_1080p.mp4"
    v1_slice_mp4 = DELIV / "_tmp_v1_s05_s06.mp4"
    v1_slice_wav = DELIV / "_tmp_v1_s05_s06.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", "34.20", "-t", "10.00", "-i", str(v1_master),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(v1_slice_mp4),
    ])
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(v1_slice_mp4), "-vn", "-ar", "48000", "-ac", "2", str(v1_slice_wav),
    ])

    # Run REAL Forensic Telemetry Measurement on BOTH v1 S05-S06 and v2 Hardcore 15s!
    m_before = afx.measure_combat_metrics(v1_slice_mp4)
    m_after = afx.measure_combat_metrics(v2_mp4)
    telemetry = {"before_v1": m_before, "after_v2_hardcore": m_after}
    (DELIV / "combat_forensic_telemetry.json").write_text(json.dumps(telemetry, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FORENSIC COMPARISON TELEMETRY:", json.dumps(telemetry, ensure_ascii=False, indent=2))

    # Build A/B comparison video with crisp real-number badges
    f_before = afx.decode_clip_frames(v1_slice_mp4, fps=FPS)
    f_before = stamp_badge(
        f_before,
        f"改造前 BEFORE (v1)  ·  MAE {m_before['motion_mae_mean']}  ·  镜长 {m_before['shot_dur_median_s']}s  ·  卡肉 {m_before['hit_stop_clusters']}  ·  冲击帧 {m_before['impact_flash_events']}",
        (251, 191, 36),
    )
    f_slate = render_slate_frames(
        "v7 硬核打击感管线改造对照",
        f"8 镜大透视快切 ({m_after['shot_dur_median_s']}s/镜)  ·  MAE {m_before['motion_mae_mean']} -> {m_after['motion_mae_mean']}  ·  卡肉 + 黑白冲击帧 + 甩镜 + 152BPM 超低音",
        dur_s=1.8,
    )
    f_after = afx.decode_clip_frames(v2_mp4, fps=FPS)
    f_after = stamp_badge(
        f_after,
        f"改造后 AFTER (v2 硬核)  ·  MAE {m_after['motion_mae_mean']}  ·  镜长 {m_after['shot_dur_median_s']}s  ·  卡肉 {m_after['hit_stop_clusters']}  ·  冲击帧 {m_after['impact_flash_events']}  ·  超低频 {m_after['sub_bass_20_90hz_pct']}%",
        (52, 211, 153),
    )

    ab_frames = np.concatenate([f_before, f_slate, f_after], axis=0)
    # Concat corresponding audio: v1_wav + 1.8s silence + v2_wav
    ab_wav = DELIV / "_tmp_ab_audio.wav"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(v1_slice_wav),
        "-f", "lavfi", "-t", "1.80", "-i", "anullsrc=r=48000:cl=stereo",
        "-i", str(v2_wav),
        "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1,loudnorm=I=-14.0:TP=-1.0:LRA=10.0[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(ab_wav),
    ])

    ab_mp4 = DELIV / "PunkHazard_AB_Compare_Before_vs_After.mp4"
    afx.encode_frames_to_mp4(ab_frames, ab_mp4, audio_wav=ab_wav, fps=FPS, crf=19)
    for tmp in (v1_slice_mp4, v1_slice_wav, ab_wav):
        tmp.unlink(missing_ok=True)
    print("BUILT A/B COMPARISON VIDEO:", ab_mp4)
    return ab_mp4, telemetry


def build_full_v2_master(v2_battle_mp4: Path, v2_dur_s: float, battle_meta: dict) -> Path:
    """Splice our brand-new 15s Hardcore Battle Sequence into the complete Punk Hazard Dark 3D CG Film (v2 Master)!"""
    # Part 1: 0.00s -> 34.20s from v1 master (Opening + S01 Sengoku + S02 Warships + S03 Akainu + S04 Kuzan Ice Age)
    # Part 2: New 15s Hardcore 8-cut S05-S06 Battle (with burned cinema subtitles for the 4 shouts!)
    # Part 3: 44.20s -> end from v1 master (S07 Split Island Cataclysm + S08 Kuzan Ice Leg Departure + Ending Credits)
    v1_master = DELIV / "PunkHazard_3DCG_Pilot_24fps_1080p.mp4"
    p1 = DELIV / "_v2_part1.mp4"
    p2 = DELIV / "_v2_part2.mp4"
    p3 = DELIV / "_v2_part3.mp4"

    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "34.20", "-i", str(v1_master),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", str(p1),
    ])
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", "44.20", "-i", str(v1_master),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", str(p3),
    ])

    # Burn crisp cinema subtitles onto Part 2 (using Hiragino Sans GB so ZERO tofu glyphs!)
    f_zh = load_cjk_font(38)
    f_ja = load_cjk_font(23)
    sub_dir = OVERLAYS / "_v2_sub_tmp"
    sub_dir.mkdir(exist_ok=True)
    sub_pngs = []
    for ci, (a, b, zh, ja) in enumerate(battle_meta["sub_cues_rel"], start=1):
        img = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        sh = Image.new("RGBA", (1920, 180), (0, 0, 0, 0))
        sd, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
        for text, font, y_pos, col in [(zh, f_zh, 56, (245, 248, 253, 255)), (ja, f_ja, 114, (192, 208, 228, 235))]:
            bb = d.textbbox((0, 0), text, font=font)
            x_pos = (1920 - (bb[2] - bb[0])) / 2
            for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)]:
                sd.text((x_pos + ox, y_pos + oy), text, font=font, fill=(4, 6, 12, 220))
            d.text((x_pos, y_pos), text, font=font, fill=col)
        comp = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=3.5)), img)
        sp = sub_dir / f"v2_cue_{ci:02d}.png"
        comp.save(sp, "PNG")
        sub_pngs.append((sp, a, b))

    scmd = ["ffmpeg", "-y", "-v", "error", "-i", str(v2_battle_mp4)]
    for sp, _, _ in sub_pngs:
        scmd += ["-i", str(sp)]
    ov_chain, cur = [], "0:v"
    for idx, (_, a, b) in enumerate(sub_pngs, start=1):
        nxt = f"ov{idx}"
        ov_chain.append(f"[{cur}][{idx}:v]overlay=0:900:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]")
        cur = nxt
    scmd += [
        "-filter_complex", ";".join(ov_chain),
        "-map", f"[{cur}]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", str(p2),
    ]
    subprocess.check_call(scmd)

    # Concat Part 1 + Part 2 (Hardcore v2 Battle!) + Part 3 into Final v2 Theatrical Master!
    v2_full = DELIV / "PunkHazard_3DCG_Pilot_v2_Hardcore_24fps.mp4"
    clist = DELIV / "_v2_concat.txt"
    clist.write_text(f"file '{p1.name}'\nfile '{p2.name}'\nfile '{p3.name}'\n", encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist),
        "-c", "copy", "-movflags", "+faststart", str(v2_full),
    ])
    for tmp in (p1, p2, p3, clist):
        tmp.unlink(missing_ok=True)
    for sp, _, _ in sub_pngs:
        sp.unlink(missing_ok=True)
    try:
        sub_dir.rmdir()
    except OSError:
        pass
    print("BUILT FULL V2 HARDCORE MASTER:", v2_full)
    return v2_full


def main():
    build_step5_action_previs()
    v2_mp4, v2_wav, v2_dur, meta = build_hardcore_15s_sequence()
    ab_mp4, _ = build_ab_comparison_video(v2_mp4, v2_wav)
    full_mp4 = build_full_v2_master(v2_mp4, v2_dur, meta)
    print("ALL V2 HARDCORE DELIVERABLES COMPLETE:", v2_mp4.name, ab_mp4.name, full_mp4.name)


if __name__ == "__main__":
    main()
