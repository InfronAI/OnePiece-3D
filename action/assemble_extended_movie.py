"""Assemble the complete 4-Act Theatrical Extended Edition (~2m49.5s = 10,170 frames @ 60fps, 1902x1080):
  - Act 1 (0.00..40.00s, 2400f): Prologue (8 clips e01..e08)
  - Act 2 (40.00..111.90s, 4314f): Core Battle (exact v8 4x-supersampled watermark-free master)
  - Act 3 (111.90..146.50s, 2076f): 'Ten Days Later' intertitle + 6 climax/defeat clips (e09..e13)
  - Act 4 (146.50..169.50s, 1380f): 3 epilogue clips (e14..e16) + theatrical closing card

Every new clip is:
  1. Deshuttered via Apple Silicon VideoToolbox (build/deshutter)
  2. Restored through the EXACT same Real-ESRGAN AnimeVideo-v3 4x-supersample model (SRVGGFolded on MPS GPU)
     so ink lines, cel contrast, and clarity match Act 2 seamlessly
  3. Interpolated smoothly 24fps -> 60fps via Apple Silicon VideoToolbox (build/cadence)
  4. Spliced with theatrical fades, title overlays, and muxed with 48 kHz master audio & bilingual SRT subtitles!
"""
import hashlib
import json
import os
import re
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from produce import inspect
from dub import optional_subtitles

EXT = ROOT / "build" / "ext"
CLIPS = EXT / "clips"
ENH = EXT / "enhanced60"
V8 = ROOT / "build" / "v8"
ACT2_PIC = ROOT / "build" / "v4" / "picture.mp4"
OUT = ROOT / "out"

DESHUTTER = ROOT / "build" / "deshutter"
CADENCE = ROOT / "build" / "cadence"

W, H, FPS = 1902, 1080, 60
TOTAL_FRAMES = 10170  # 169.50s @ 60fps
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y"]


class SRVGGFolded(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.ModuleList([nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)])
        for _ in range(16):
            self.body.extend([nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)])
        self.body.append(nn.Conv2d(64, 48, 3, 1, 1))

    def forward(self, x):
        B, _, H_, W_ = x.shape
        o = x
        for layer in self.body:
            o = layer(o)
        return (o.contiguous().view(B, 3, 16, H_, W_) + x.contiguous().unsqueeze(2)).clamp_(0.0, 1.0).mean(dim=2)


# Exact shot schedule (must sum cleanly to 2400 + 4314 + 2076 + 1380 = 10170 frames @ 60fps!)
ACT1_SHOTS = [
    ("e01_hq_storm",        300,  2, 118),  # 5.00s
    ("e02_akainu_justice",  360,  2, 118),  # 6.00s
    ("e03_island_standoff", 390,  2, 118),  # 6.50s
    ("e04_akainu_anger",    318,  2, 118),  # 5.30s
    ("e05_kuzan_resolve",   282,  2, 114),  # 4.70s
    ("e06_kuzan_freeze_sea",300,  2, 118),  # 5.00s
    ("e07_akainu_ignite",   240,  2, 104),  # 4.00s
    ("e08_clash_charge",    210,  2,  96),  # 3.50s  -> sum = 2400f (40.00s)
]
ACT3_INTERTITLE = 198  # 3.30s ("十 天 十 夜 后")
ACT3_SHOTS = [
    ("e09_split_island",    360,  2, 118),  # 6.00s
    ("e10a_kuzan_worn",     240,  2, 104),  # 4.00s
    ("e10b_akainu_worn",    240,  2, 104),  # 4.00s
    ("e11_final_meigo",     300,  2, 118),  # 5.00s
    ("e12_leg_severed",     360,  2, 118),  # 6.00s
    ("e13_akainu_spares",   378,  2, 118),  # 6.30s  -> 198 + 1878 = 2076f (34.60s)
]
ACT4_SHOTS = [
    ("e14_ice_leg_forms",       360,  2, 118),  # 6.00s
    ("e15_fleet_admiral_akainu",330,  2, 118),  # 5.50s
    ("e16_kuzan_departs",       420,  2, 118),  # 7.00s
]
ACT4_ENDCARD = 270  # 4.50s -> 1110 + 270 = 1380f (23.00s)

assert sum(x[1] for x in ACT1_SHOTS) == 2400
assert ACT3_INTERTITLE + sum(x[1] for x in ACT3_SHOTS) == 2076
assert sum(x[1] for x in ACT4_SHOTS) + ACT4_ENDCARD == 1380
assert 2400 + 4314 + 2076 + 1380 == TOTAL_FRAMES


def render_title_rgba(main_text: str, sub_text: str = "") -> np.ndarray:
    """Render crisp CJK theatrical title overlay using system python3.11 (which has Pillow)."""
    helper = (
        "import sys, numpy as np\n"
        "from pathlib import Path\n"
        "from PIL import Image, ImageDraw, ImageFont\n"
        "W, H, main_t, sub_t = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]\n"
        "def fnt(sz):\n"
        "    for p in ['/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/PingFang.ttc','/System/Library/Fonts/Hiragino Sans GB.ttc']:\n"
        "        if Path(p).is_file():\n"
        "            try: return ImageFont.truetype(p, sz)\n"
        "            except Exception: pass\n"
        "    return ImageFont.load_default()\n"
        "img = Image.new('RGBA', (W, H), (0, 0, 0, 0))\n"
        "d = ImageDraw.Draw(img)\n"
        "fm, fs = fnt(76), fnt(34)\n"
        "bb = d.textbbox((0, 0), main_t, font=fm)\n"
        "tw, th = bb[2]-bb[0], bb[3]-bb[1]\n"
        "mx, my = (W - tw)//2, (H - th)//2 - (28 if sub_t else 0)\n"
        "for ox, oy in ((-3,3),(3,3),(0,5)): d.text((mx+ox, my+oy), main_t, font=fm, fill=(0,0,0,215))\n"
        "d.text((mx, my), main_t, font=fm, fill=(248,248,252,255))\n"
        "if sub_t:\n"
        "    bb2 = d.textbbox((0, 0), sub_t, font=fs)\n"
        "    sw = bb2[2]-bb2[0]\n"
        "    sx, sy = (W - sw)//2, my + th + 34\n"
        "    for ox, oy in ((-2,2),(2,2)): d.text((sx+ox, sy+oy), sub_t, font=fs, fill=(0,0,0,205))\n"
        "    d.text((sx, sy), sub_t, font=fs, fill=(215,228,244,245))\n"
        "sys.stdout.buffer.write(np.array(img, dtype=np.uint8).tobytes())\n"
    )
    raw = sp.check_output(["python3.11", "-c", helper, str(W), str(H), main_text, sub_text])
    return np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 4).astype(np.float32)


def process_clip_to_60fps(shot_id: str, out_frames_60: int, a24: int, b24: int, model, device) -> Path:
    ENH.mkdir(parents=True, exist_ok=True)
    dst_mp4 = ENH / f"{shot_id}_{out_frames_60}f.mp4"
    if dst_mp4.is_file() and dst_mp4.stat().st_size > 200000:
        print(f"  [CACHE] {shot_id} -> {dst_mp4.name}", flush=True)
        return dst_mp4

    src = CLIPS / f"ext_{shot_id}.mp4"
    assert src.is_file(), f"Missing {src}"
    # Decode source 24fps clip to BGRA at 1902x1080
    raw = sp.check_output([
        *FF, "-i", str(src),
        "-vf", f"scale={W}:{H}:flags=lanczos,format=bgra",
        "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1",
    ])
    clip_bgra = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 4)
    stop = min(b24, len(clip_bgra))
    start = max(0, min(a24, stop - 2))
    sub = np.ascontiguousarray(clip_bgra[start:stop])
    in_n = len(sub)
    # Target fluid 24fps frames (at ~1.0x natural cinema cadence, capped at in_n so never over-stretched)
    n24 = max(12, min(in_n, int(round(out_frames_60 * 24 / 60))))

    # 1) Hardware VideoToolbox deshutter (removes any on-2s/on-3s holds inside Vidu 24fps)
    p_des = sp.Popen([str(DESHUTTER), str(W), str(H), str(in_n), str(n24)], stdin=sp.PIPE, stdout=sp.PIPE)
    des_raw, _ = p_des.communicate(sub.tobytes())
    if p_des.returncode != 0:
        raise RuntimeError(f"deshutter failed on {shot_id}")
    des_bgra = np.frombuffer(des_raw, dtype=np.uint8).reshape(n24, H, W, 4)

    # 2) Run EXACT same Real-ESRGAN AnimeVideo-v3 4x-supersample model on MPS GPU (matching Act 2 ink!)
    enh_bgra = np.empty_like(des_bgra)
    with torch.no_grad():
        for i in range(0, n24, 2):
            batch_rgb = des_bgra[i:i + 2, :, :, 2::-1].astype(np.float32) * (1.0 / 255.0)
            t_in = torch.from_numpy(np.ascontiguousarray(batch_rgb)).permute(0, 3, 1, 2).to(
                device=device, dtype=torch.float16, memory_format=torch.channels_last
            )
            sr = model(t_in)
            blended = (0.88 * sr.float() + 0.12 * t_in.float()).clamp_(0.0, 1.0)
            out_rgb = blended.permute(0, 2, 3, 1).mul_(255.0).round_().to(torch.uint8).cpu().numpy()
            enh_bgra[i:i + len(out_rgb), :, :, 0] = out_rgb[:, :, :, 2]
            enh_bgra[i:i + len(out_rgb), :, :, 1] = out_rgb[:, :, :, 1]
            enh_bgra[i:i + len(out_rgb), :, :, 2] = out_rgb[:, :, :, 0]
            enh_bgra[i:i + len(out_rgb), :, :, 3] = 255

    # 3) Hardware VideoToolbox optical flow 24fps -> 60fps via build/cadence
    with tempfile.TemporaryDirectory(dir=EXT, prefix=f"cad-{shot_id}-") as tmpd:
        plan_path = Path(tmpd) / "cadence.tsv"
        pos = np.linspace(0.0, n24 - 1.0, out_frames_60)
        with plan_path.open("w", encoding="ascii") as fh:
            for p_val in pos:
                lo = int(np.floor(p_val))
                ph = round(float(p_val - lo), 7)
                if lo >= n24 - 1:
                    lo = n24 - 1
                    ph = 0.0
                elif ph < 0.03:
                    ph = 0.0
                elif ph > 0.97:
                    lo = min(n24 - 1, lo + 1)
                    ph = 0.0
                fh.write(f"{lo} {ph:.7f}\n")

        tmp_mp4 = dst_mp4.with_suffix(".tmp.mp4")
        cad = sp.Popen([str(CADENCE), str(W), str(H), str(plan_path)], stdin=sp.PIPE, stdout=sp.PIPE)
        enc = sp.Popen([
            *FF, "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-framerate", str(FPS),
            "-i", "pipe:0",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
            "-c:v", "libx264", "-g", str(FPS), "-profile:v", "high", "-preset", "fast", "-crf", "14",
            str(tmp_mp4),
        ], stdin=cad.stdout)
        cad.stdout.close()
        cad.stdin.write(enh_bgra.tobytes())
        cad.stdin.close()
        if cad.wait() != 0 or enc.wait() != 0:
            raise RuntimeError(f"cadence/encode failed on {shot_id}")
        tmp_mp4.replace(dst_mp4)
    print(f"  [DONE ] {shot_id:24s} ({in_n}f -> {n24}f SR -> {out_frames_60}f @ 60fps)", flush=True)
    return dst_mp4


def stream_mp4_rgb(path: Path, max_frames: int | None = None):
    proc = sp.Popen([
        *FF, "-threads", "4", "-i", str(path), "-an",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ], stdout=sp.PIPE)
    fb = W * H * 3
    count = 0
    try:
        while max_frames is None or count < max_frames:
            raw = proc.stdout.read(fb)
            if len(raw) != fb:
                break
            yield np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3)
            count += 1
    finally:
        proc.stdout.close()
        proc.terminate()
        proc.wait()


def alpha_blend_overlay(frame_u8: np.ndarray, overlay_rgba_f32: np.ndarray, opacity: float) -> np.ndarray:
    if opacity <= 1e-4:
        return frame_u8
    a = (overlay_rgba_f32[:, :, 3:4] * (opacity / 255.0))
    out = frame_u8.astype(np.float32) * (1.0 - a) + overlay_rgba_f32[:, :, :3] * a
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def sha(path: Path) -> str:
    with path.open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def run():
    t0 = time.perf_counter()
    assert DESHUTTER.is_file() and CADENCE.is_file()
    assert ACT2_PIC.is_file() and (V8 / "realesr-animevideov3.pth").is_file()

    print("Loading Real-ESRGAN AnimeVideo-v3 on Apple Silicon MPS GPU for style unification...", flush=True)
    device = torch.device("mps")
    model = SRVGGFolded().to(device)
    model.load_state_dict(torch.load(V8 / "realesr-animevideov3.pth", map_location="cpu", weights_only=True)["params"])
    model.eval().half().to(memory_format=torch.channels_last)

    all_new = ACT1_SHOTS + ACT3_SHOTS + ACT4_SHOTS
    clip_paths = {}
    for sid, nf60, a24, b24 in all_new:
        clip_paths[sid] = process_clip_to_60fps(sid, nf60, a24, b24, model, device)
    del model
    torch.mps.empty_cache()

    print("Assembling full 10,170-frame (169.50s @ 60fps) 4-Act Theatrical Master...", flush=True)
    pic_dst = EXT / "extended_picture.mp4"
    tmp_pic = pic_dst.with_suffix(".tmp.mp4")

    ov_open = render_title_rgba("庞克哈萨德 · 十日死斗", "顶上战争后 · 元帅之争")
    ov_ten = render_title_rgba("十 天 十 夜 后", "十日十夜後 —— 決着の刻")
    ov_end = render_title_rgba("冰 与 火 之 海", "庞克哈萨德 · 十日死斗 — 完")

    enc = sp.Popen([
        *FF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "pipe:0",
        "-video_track_timescale", "16000",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-c:v", "libx264", "-g", str(FPS), "-profile:v", "high", "-threads", "6",
        "-preset", "fast", "-crf", "15",
        "-movflags", "+faststart", str(tmp_pic),
    ], stdin=sp.PIPE)

    written = 0

    def emit(frame_u8: np.ndarray):
        nonlocal written
        enc.stdin.write(np.ascontiguousarray(frame_u8).tobytes())
        written += 1

    # === ACT 1 (2400 frames) ===
    for sid, nf60, _, _ in ACT1_SHOTS:
        for i, fr in enumerate(stream_mp4_rgb(clip_paths[sid], nf60)):
            if sid == "e01_hq_storm":
                # Smooth fade-in from black (first 36 frames) + theatrical title overlay (frames 36..264)
                if i < 36:
                    fr = np.clip(fr.astype(np.float32) * (i / 36.0), 0, 255).astype(np.uint8)
                if 30 <= i <= 270:
                    op = min(1.0, (i - 30) / 24.0, (270 - i) / 24.0)
                    fr = alpha_blend_overlay(fr, ov_open, op)
            elif sid == "e08_clash_charge" and i >= nf60 - 8:
                # 8-frame explosive white-hot flash into Act 2 Frame 0!
                w_fl = ((i - (nf60 - 8)) / 8.0) ** 2 * 0.65
                fr = np.clip(fr.astype(np.float32) * (1.0 - w_fl) + 255.0 * w_fl, 0, 255).astype(np.uint8)
            emit(fr)

    # === ACT 2 (exact 4314 frames from v8 restored master!) ===
    for i, fr in enumerate(stream_mp4_rgb(ACT2_PIC, 4314)):
        if i < 6:
            w_fl = (1.0 - i / 6.0) * 0.55
            fr = np.clip(fr.astype(np.float32) * (1.0 - w_fl) + 255.0 * w_fl, 0, 255).astype(np.uint8)
        elif i >= 4314 - 24:
            # Smooth 24-frame fade to black before 'Ten Days Later' intertitle
            fr = np.clip(fr.astype(np.float32) * ((4313 - i) / 24.0), 0, 255).astype(np.uint8)
        emit(fr)

    # === ACT 3 INTERTITLE (198 frames = 3.30s) ===
    black = np.zeros((H, W, 3), dtype=np.uint8)
    for i in range(ACT3_INTERTITLE):
        op = min(1.0, max(0.0, (i - 18) / 24.0), max(0.0, (ACT3_INTERTITLE - 18 - i) / 24.0))
        emit(alpha_blend_overlay(black, ov_ten, op))

    # === ACT 3 CLIMAX & DEFEAT (1878 frames) ===
    for sid, nf60, _, _ in ACT3_SHOTS:
        for i, fr in enumerate(stream_mp4_rgb(clip_paths[sid], nf60)):
            if sid == "e09_split_island" and i < 24:
                fr = np.clip(fr.astype(np.float32) * (i / 24.0), 0, 255).astype(np.uint8)
            elif sid == "e11_final_meigo" and nf60 - 14 <= i < nf60:
                # Decisive Meigo strike impact flash right before Kuzan's left-leg fall!
                t_fl = (i - (nf60 - 14)) / 14.0
                if i in (nf60 - 6, nf60 - 5):
                    # Authentic 2-frame high-contrast B&W anime impact hit-stop flash!
                    gray = (0.299 * fr[:, :, 0] + 0.587 * fr[:, :, 1] + 0.114 * fr[:, :, 2])
                    bw = np.where(gray > 118, 255, 8).astype(np.uint8)
                    fr = np.stack([bw, bw, bw], axis=2)
                else:
                    w_fl = (t_fl ** 2) * 0.72
                    fr = np.clip(fr.astype(np.float32) * (1.0 - w_fl) + np.array([255.0, 220.0, 180.0]) * w_fl, 0, 255).astype(np.uint8)
            elif sid == "e12_leg_severed" and i < 10:
                w_fl = (1.0 - i / 10.0) * 0.65
                fr = np.clip(fr.astype(np.float32) * (1.0 - w_fl) + np.array([255.0, 210.0, 170.0]) * w_fl, 0, 255).astype(np.uint8)
            emit(fr)

    # === ACT 4 EPILOGUE (1110 frames) ===
    for sid, nf60, _, _ in ACT4_SHOTS:
        for i, fr in enumerate(stream_mp4_rgb(clip_paths[sid], nf60)):
            if sid == "e16_kuzan_departs" and i >= nf60 - 36:
                fr = np.clip(fr.astype(np.float32) * ((nf60 - 1 - i) / 36.0), 0, 255).astype(np.uint8)
            emit(fr)

    # === ACT 4 CLOSING CARD (270 frames = 4.50s) ===
    for i in range(ACT4_ENDCARD):
        op = min(1.0, max(0.0, (i - 18) / 30.0), max(0.0, (ACT4_ENDCARD - 42 - i) / 36.0))
        emit(alpha_blend_overlay(black, ov_end, op))

    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("Master extended picture encode failed")
    assert written == TOTAL_FRAMES, f"Expected {TOTAL_FRAMES}, wrote {written}"
    tmp_pic.replace(pic_dst)
    print(f"Extended picture ready: {pic_dst} ({written} frames, {pic_dst.stat().st_size:,} bytes)", flush=True)

    # === MUX MASTER H.264 + COMPACT HEVC WITH BILINGUAL SUBTITLES ===
    archive = OUT / "Strait_OP_Extended_JP.mp4"
    portable = OUT / "Strait_OP_Extended_JP_HEVC.mp4"

    meta_args = [
        "-metadata:s:a:0", "language=jpn", "-metadata:s:a:0", "handler_name=日语 · 官方原声完整剧场版（子安武人 / 立木文彦）", "-disposition:a:0", "default",
        "-metadata:s:a:1", "language=zxx", "-metadata:s:a:1", "handler_name=配乐与音效 · 无对白", "-disposition:a:1", "0",
        "-metadata:s:s:0", "language=zho", "-metadata:s:s:0", "handler_name=简体中文", "-disposition:s:0", "0",
        "-metadata:s:s:1", "language=jpn", "-metadata:s:s:1", "handler_name=日本語", "-disposition:s:1", "0",
        "-metadata", "title=庞克哈萨德 · 青雉对赤犬 十日死斗完整剧场版",
        "-metadata", "comment=4-Act Extended Theatrical Edition with official Takehito Koyasu & Fumihiko Tachiki Japanese voices.",
        "-video_track_timescale", "16000", "-movflags", "+faststart",
    ]

    tmp_arc = EXT / "tmp_Extended_JP.mp4"
    sp.run([
        *FF,
        "-i", str(pic_dst),
        "-i", str(EXT / "Extended_JP.wav"),
        "-i", str(EXT / "Extended_ME.wav"),
        "-i", str(OUT / "Strait_OP_Extended.zh.srt"),
        "-i", str(OUT / "Strait_OP_Extended.ja.srt"),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:a:0", "-map", "3:s:0", "-map", "4:s:0",
        "-map_metadata", "-1", "-map_chapters", "-1",
        "-c:v", "copy",
        "-c:a:0", "aac", "-b:a:0", "256k", "-ar", "48000",
        "-c:a:1", "aac", "-b:a:1", "256k", "-ar", "48000",
        "-c:s", "mov_text",
        "-color_primaries:v", "bt709", "-color_trc:v", "bt709", "-colorspace:v", "bt709",
        *meta_args, str(tmp_arc),
    ], check=True)
    optional_subtitles(tmp_arc)
    tmp_arc.replace(archive)
    print(f"{archive.name} ready ({archive.stat().st_size:,} bytes)", flush=True)

    # Compact HEVC edition
    tmp_hevc_vid = EXT / "tmp_ext_hevc_v.mp4"
    knobs = "pools=6:frame-threads=3:log-level=error:colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=240:min-keyint=240:scenecut=0:open-gop=0:aq-mode=3:aq-strength=0.87"
    sp.run([
        *FF, "-threads", "6", "-i", str(archive), "-map", "0:v:0", "-an",
        "-c:v", "libx265", "-tune", "animation", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709",
        "-x265-params", knobs, "-fps_mode", "passthrough", "-tag:v", "hvc1",
        "-video_track_timescale", "16000", str(tmp_hevc_vid),
    ], check=True)
    tmp_port = EXT / "tmp_Extended_HEVC.mp4"
    sp.run([
        *FF, "-i", str(tmp_hevc_vid), "-i", str(archive),
        "-map", "0:v:0", "-map", "1:a", "-map", "1:s",
        "-map_metadata", "-1", "-map_chapters", "-1",
        "-c", "copy", "-tag:v", "hvc1",
        "-color_primaries:v", "bt709", "-color_trc:v", "bt709", "-colorspace:v", "bt709",
        *meta_args, str(tmp_port),
    ], check=True)
    optional_subtitles(tmp_port)
    tmp_port.replace(portable)
    tmp_hevc_vid.unlink(missing_ok=True)
    print(f"{portable.name} ready ({portable.stat().st_size:,} bytes)", flush=True)

    # Build theatrical poster & 20-panel 4-Act overview storyboard
    sp.run([
        *FF, "-ss", "117.5", "-i", str(archive), "-frames:v", "1", "-q:v", "2",
        str(OUT / "strait-op-ext-poster.jpg"),
    ], check=True)
    # 20 landmark timestamps across all 4 acts
    marks = [2.5, 8.0, 14.5, 20.0, 25.0, 30.0, 34.5, 38.5, 48.9, 64.0, 81.0, 97.5, 113.5, 118.0, 123.0, 127.0, 132.0, 137.0, 143.0, 149.5, 155.0, 161.5, 167.0]
    sel = "+".join(f"eq(n\\,{int(round(t*60))})" for t in marks[:20])
    sp.run([
        *FF, "-threads", "4", "-i", str(archive),
        "-vf", f"select={sel},scale=384:216:flags=lanczos,tile=5x4",
        "-frames:v", "1", "-q:v", "2", str(OUT / "strait-op-ext-board.jpg"),
    ], check=True)

    # Full decode integrity & audit JSON
    sp.run([*FF, "-i", str(archive), "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True)
    sp.run([*FF, "-i", str(portable), "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True)
    s_arc = inspect(archive)
    s_prt = inspect(portable)
    report = {
        "master": {
            "file": archive.name, "bytes": archive.stat().st_size, "sha256": sha(archive),
            "codec": s_arc[0]["codec_name"], "resolution": f"{s_arc[0]['width']}x{s_arc[0]['height']}",
            "fps": s_arc[0]["r_frame_rate"], "frames": int(s_arc[0]["nb_frames"]),
            "seconds": round(int(s_arc[0]["nb_frames"]) / 60.0, 2),
        },
        "compact": {
            "file": portable.name, "bytes": portable.stat().st_size, "sha256": sha(portable),
            "codec": s_prt[0]["codec_name"], "resolution": f"{s_prt[0]['width']}x{s_prt[0]['height']}",
            "fps": s_prt[0]["r_frame_rate"], "frames": int(s_prt[0]["nb_frames"]),
            "seconds": round(int(s_prt[0]["nb_frames"]) / 60.0, 2),
        },
        "audio": json.loads((EXT / "audio_stats.json").read_text(encoding="utf-8")),
    }
    (OUT / "Strait_OP_Extended-audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"EXTENDED THEATRICAL EDITION COMPLETE in {(time.perf_counter()-t0)/60:.1f} min!", flush=True)
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    run()
