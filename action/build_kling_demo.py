#!/Users/apple/Projects/OnePiece-3D/build/retake/cast/.venv/bin/python
"""Build the 10.5s Kling O1 R2V + Kling 2.6 Motion Control Sakuga Expansion Demo
and the 20.5s Seamless A/B Verification Cut (10s Locked Act 2 -> 10.5s Kling Expansion).
"""
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path("/Users/apple/Projects/OnePiece-3D")
DEMO = ROOT / "build" / "kling_demo"
RAW = DEMO / "raw"
OUT = ROOT / "out"
LOCKED_ACT2 = ROOT / "build" / "v4" / "picture.mp4"
LOCKED_AUD = ROOT / "out" / "Strait_JP_v4.wav"
SR_WEIGHTS = ROOT / "build" / "v8" / "realesr-animevideov3.pth"

W, H, FPS = 1902, 1080, 60
DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")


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


# 6 tight peak-action sakuga cuts totaling exactly 10.50s (630 frames @ 60fps)
CUTS = [
    {"id": "S1", "file": "S1_o1_kuzan_glacier_t1.mp4",  "t0": 0.25, "t1": 2.25, "out_f": 107, "badge": "kling_o1", "label": "Kling O1 R2V · 冰刺爆裂"},
    {"id": "S4", "file": "S4_mc_akainu_charge_t1.mp4",  "t0": 0.00, "t1": 1.95, "out_f": 94,  "badge": "kling_mc", "label": "Kling 2.6 Motion Control · 熔岩飞跃"},
    {"id": "S3", "file": "S3_mc_kuzan_saber_t1.mp4",    "t0": 0.00, "t1": 1.85, "out_f": 91,  "badge": "kling_mc", "label": "Kling 2.6 Motion Control · 冰刀突进"},
    {"id": "S2", "file": "S2_o1_akainu_eruption_t1.mp4","t0": 0.30, "t1": 2.55, "out_f": 110, "badge": "kling_o1", "label": "Kling O1 R2V · 炎环冲锋"},
    {"id": "S5", "file": "S5_o1_midair_clash_t1.mp4",   "t0": 0.60, "t1": 3.10, "out_f": 123, "badge": "kling_o1", "label": "Kling O1 R2V · 冰火正面交锋", "impact_u": 0.56},
    {"id": "S6", "file": "S6_o1_sky_split_t1.mp4",      "t0": 0.20, "t1": 2.20, "out_f": 105, "badge": "kling_o1", "label": "Kling O1 R2V · 海啸火山撕天"},
]
# Sum = 107 + 94 + 91 + 110 + 123 + 105 = 630 frames = 10.50s exact!


def render_badges():
    """Pre-render crisp top-left A/B comparison badges via python3.11 + Pillow."""
    bdir = DEMO / "badges"
    bdir.mkdir(parents=True, exist_ok=True)
    specs = {
        "locked": ("定版原片 · Act 2 锁定战斗片段", (220, 228, 238)),
        "kling_o1": ("扩充试拍 · Kling Video O1 R2V（多图+视频参考）", (88, 220, 255)),
        "kling_mc": ("扩充试拍 · Kling v2.6 Motion Control（动作迁移）", (255, 118, 72)),
    }
    code = f"""
import json
from PIL import Image, ImageDraw, ImageFont
W, H = {W}, {H}
font = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 28, index=2)
specs = {json.dumps(specs, ensure_ascii=False)}
for key, (txt, col) in specs.items():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tw = d.textbbox((0, 0), txt, font=font)[2]
    x0, y0, x1, y1 = 44, 38, 44 + tw + 56, 38 + 58
    d.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=(10, 14, 20, 210), outline=(255, 255, 255, 120), width=2)
    d.rectangle((x0 + 4, y0 + 10, x0 + 12, y1 - 10), fill=(*col, 255))
    d.text((x0 + 28, y0 + 14), txt, font=font, fill=(250, 252, 255, 255))
    img.save('{bdir}/' + key + '.png')
"""
    subprocess.run(["/opt/homebrew/bin/python3.11", "-c", code], check=True)
    out = {}
    for k in specs:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(bdir / f"{k}.png"),
            "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1"
        ])
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 4).astype(np.float32) / 255.0
        out[k] = (arr[..., :3], arr[..., 3:4])
    return out


def decode_clip_frames(path: Path, t0: float, t1: float) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}",
        "-i", str(path),
        "-vf", f"scale={W}:{H}:flags=lanczos",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ])
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw[: n * W * H * 3], dtype=np.uint8).reshape(n, H, W, 3).copy()


def load_sr_model():
    m = SRVGGFolded()
    sd = torch.load(str(SR_WEIGHTS), map_location="cpu", weights_only=True)
    if "params" in sd:
        sd = sd["params"]
    m.load_state_dict(sd, strict=True)
    m.eval().to(DEVICE, dtype=torch.float16, memory_format=torch.channels_last)
    return m


def upscale_cel_frames(model: nn.Module, frames_nhwc: np.ndarray, blend: float = 0.85, cache_path: Path | None = None) -> np.ndarray:
    """Apply exact same Real-ESRGAN AnimeVideo-v3 4x-folded cel restorer as Act 2 (with optional cache)."""
    if cache_path is not None and cache_path.is_file():
        arr = np.load(cache_path)
        if arr.shape == frames_nhwc.shape:
            return arr
    out = np.empty_like(frames_nhwc)
    bs = 2
    with torch.no_grad():
        for i in range(0, len(frames_nhwc), bs):
            chunk = frames_nhwc[i : i + bs]
            x = (
                torch.from_numpy(chunk)
                .to(DEVICE, dtype=torch.float16)
                .permute(0, 3, 1, 2)
                .contiguous(memory_format=torch.channels_last)
                / 255.0
            )
            y = model(x)
            y = x * (1.0 - blend) + y * blend
            out[i : i + bs] = (y.clamp(0.0, 1.0).permute(0, 2, 3, 1) * 255.0 + 0.5).to(torch.uint8).cpu().numpy()
    if cache_path is not None:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        np.save(cache_path, out)
    return out


def build_demo_audio(demo_wav: Path, ab_wav: Path):
    """Mix high-energy official One Piece battle score + SFX + real Takehito Koyasu / Fumihiko Tachiki battle shouts."""
    sys.path.insert(0, str(ROOT / "manga" / "studio"))
    import castbook
    from scipy.io import wavfile

    SR = 48000
    N_DEMO = int(10.50 * SR)
    N_AB = int(20.50 * SR)

    def read_stereo(path: Path, start_s: float = 0.0, dur_s: float | None = None) -> np.ndarray:
        cmd = ["ffmpeg", "-v", "error"]
        if start_s > 0:
            cmd += ["-ss", f"{start_s:.4f}"]
        if dur_s is not None:
            cmd += ["-t", f"{dur_s:.4f}"]
        cmd += ["-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1"]
        raw = subprocess.check_output(cmd)
        return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

    def load_official_line(key: str) -> np.ndarray:
        row = next(r for r in castbook.FOREIGN if r[0] == key)
        _, num, a, b, _, _, _, _ = row
        path = castbook.RAW / f"Ann0{num}.wav"
        a0, b0 = a, b
        if num in castbook.ROOMS:
            left = max(t0 for t0 in castbook.ROOMS[num] if a >= t0)
            cand = castbook.RAW / f"room.{num}-{left}.wav"
            if cand.is_file():
                path = cand
                a0, b0 = round(a - left, 5), round(b - left, 5)
        sr, x = wavfile.read(path, mmap=True)
        seg = x[int(round(a0 * sr)) : int(round(b0 * sr))].astype(np.float32)
        if np.abs(seg).max() > 1.5:
            seg = seg / 32768.0
        if seg.ndim == 1:
            seg = np.stack([seg, seg], axis=-1)
        rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-8)
        seg = seg * (10 ** (-12.5 / 20.0) / rms)
        return seg

    # Climax instrumental + battle SFX from Act 2's authentic reference stems!
    bed = read_stereo(ROOT / "build/retake/Inst.wav", 48.0, 11.2)
    if len(bed) < N_DEMO:
        bed = np.pad(bed, ((0, N_DEMO - len(bed)), (0, 0)))
    bed = bed[:N_DEMO] * 0.92

    # Add crisp official voice battle shouts synced to cuts!
    for key, t_in, gain in [("K2", 0.20, 0.90), ("S2", 5.00, 1.00), ("S3", 7.15, 1.15)]:
        v = load_official_line(key)
        ef = min(int(0.015 * SR), len(v) // 4)
        if ef > 0:
            ramp = np.linspace(0.0, 1.0, ef, dtype=np.float32)[:, None]
            v[:ef] *= ramp
            v[-ef:] *= ramp[::-1]
        i0 = int(t_in * SR)
        i1 = min(N_DEMO, i0 + len(v))
        if i1 > i0:
            bed[i0:i1] *= 0.78
            bed[i0:i1] += v[: i1 - i0] * gain

    # Edge fade-in/out on standalone demo
    fi = int(0.08 * SR)
    fo = int(0.25 * SR)
    bed[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    bed[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]

    # Save raw demo wav & loudnorm to -14.8 LUFS
    raw_demo = DEMO / "demo_raw.wav"
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
         "-c:a", "pcm_s24le", str(raw_demo)], stdin=subprocess.PIPE
    )
    p.stdin.write(np.clip(bed, -0.98, 0.98).astype(np.float32).tobytes())
    p.stdin.close()
    p.wait()
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_demo),
        "-af", "loudnorm=I=-14.8:TP=-1.4:LRA=8", "-ar", str(SR), "-c:a", "pcm_s24le", str(demo_wav)
    ], check=True)

    # Build 20.50s A/B Seamless Audio: 10.00s LOCKED Act 2 audio (55.0..65.0s) crossfaded cleanly into 10.50s Demo!
    act2_a = read_stereo(LOCKED_AUD, 55.0, 10.08)
    demo_a = read_stereo(demo_wav, 0.0, 10.50)
    xf = int(0.08 * SR)
    ab = np.zeros((N_AB, 2), dtype=np.float32)
    ab[: int(10.0 * SR)] = act2_a[: int(10.0 * SR)]
    # 80ms crossfade at 10.00s boundary
    w = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
    ab[int(10.0 * SR) - xf : int(10.0 * SR)] = (
        act2_a[int(10.0 * SR) - xf : int(10.0 * SR)] * (1.0 - w) + demo_a[:xf] * w
    )
    rem = min(len(demo_a) - xf, N_AB - int(10.0 * SR))
    ab[int(10.0 * SR) : int(10.0 * SR) + rem] = demo_a[xf : xf + rem]

    p2 = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
         "-c:a", "pcm_s24le", str(ab_wav)], stdin=subprocess.PIPE
    )
    p2.stdin.write(np.clip(ab, -0.98, 0.98).astype(np.float32).tobytes())
    p2.stdin.close()
    p2.wait()


def apply_badge(frame_u8: np.ndarray, badge_tuple) -> np.ndarray:
    rgb, a = badge_tuple
    out = frame_u8.astype(np.float32) * (1.0 - a) + (rgb * 255.0) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    t0 = time.time()
    print(f"=== KLING 10.5s SAKUGA DEMO BUILDER (device={DEVICE}) ===", flush=True)
    # Build audio & badges first (fast fail!)
    demo_wav = DEMO / "demo_10s.wav"
    ab_wav = DEMO / "seamless_20s.wav"
    build_demo_audio(demo_wav, ab_wav)
    print(f"Mixed official battle audio ({time.time()-t0:.1f}s)", flush=True)
    badges = render_badges()
    sr_model = load_sr_model()

    # Decode + Real-ESRGAN AnimeVideo-v3 4x-folded cel-upscale all 6 Kling slices!
    demo_frames = []
    demo_badges = []
    for c in CUTS:
        src = RAW / c["file"]
        print(f"Processing {c['id']} ({c['label']}) [{c['t0']}..{c['t1']}s -> {c['out_f']}f @ 60fps]...", flush=True)
        unique = decode_clip_frames(src, c["t0"], c["t1"])
        restored = upscale_cel_frames(sr_model, unique, blend=0.85, cache_path=DEMO / "sr_cache" / f"{c['id']}.npy")
        n_src = len(restored)
        out_f = c["out_f"]
        impact_f = int(round(c.get("impact_u", -1.0) * out_f))

        for k in range(out_f):
            idx = min(n_src - 1, int(k * n_src / out_f))
            fr = restored[idx].copy()

            # Authentic 2-frame B&W inverted anime impact flash + subtle punch shake on S5 head-on collision!
            if impact_f >= 0:
                if k in (impact_f, impact_f + 1):
                    luma = (0.299 * fr[..., 0] + 0.587 * fr[..., 1] + 0.114 * fr[..., 2])
                    inv = (255 * (luma <= 115)).astype(np.uint8)
                    fr = np.stack([inv, inv, inv], axis=-1)
                elif impact_f + 2 <= k <= impact_f + 6:
                    w = (1.0 - (k - impact_f - 1) / 6.0) * 0.45
                    fr = np.clip(fr.astype(np.float32) * (1.0 - w) + 255.0 * w, 0, 255).astype(np.uint8)
                elif impact_f + 7 <= k <= impact_f + 16:
                    dx = int(round(12 * math.sin(k * 2.4) * (1.0 - (k - impact_f - 7) / 10.0)))
                    dy = int(round(8 * math.cos(k * 2.9) * (1.0 - (k - impact_f - 7) / 10.0)))
                    fr = np.roll(np.roll(fr, dx, axis=1), dy, axis=0)

            demo_frames.append(fr)
            demo_badges.append(c["badge"])

    print(f"Prepared {len(demo_frames)} cel-restored 60fps frames ({time.time()-t0:.1f}s)", flush=True)

    # 1) Encode clean borderless 10.50s standalone demo: out/Strait_Kling_Demo_10s.mp4
    demo_mp4 = OUT / "Strait_Kling_Demo_10s.mp4"
    enc1 = subprocess.Popen([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(demo_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", str(demo_mp4),
    ], stdin=subprocess.PIPE)
    for fr in demo_frames:
        enc1.stdin.write(fr.tobytes())
    enc1.stdin.close()
    assert enc1.wait() == 0

    # 2) Encode 20.50s Seamless A/B Verification Clip (10.00s LOCKED Act 2 -> 10.50s Kling Expansion with engine badges!)
    ab_mp4 = OUT / "Strait_Kling_Seamless_Test.mp4"
    act2_dec = subprocess.Popen([
        "ffmpeg", "-v", "error", "-ss", "55.0", "-t", "10.0",
        "-i", str(LOCKED_ACT2), "-frames:v", "600",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ], stdout=subprocess.PIPE)
    enc2 = subprocess.Popen([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(ab_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", str(ab_mp4),
    ], stdin=subprocess.PIPE)

    fbytes = W * H * 3
    for _ in range(600):
        raw = act2_dec.stdout.read(fbytes)
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3)
        enc2.stdin.write(apply_badge(arr, badges["locked"]).tobytes())
    act2_dec.stdout.close()
    act2_dec.wait()

    for fr, bkey in zip(demo_frames, demo_badges):
        enc2.stdin.write(apply_badge(fr, badges[bkey]).tobytes())
    enc2.stdin.close()
    assert enc2.wait() == 0

    # 3) Build 12-panel (4x3) A/B Comparison Board (Row 1: Locked Act 2; Row 2 & 3: All 6 new Kling cuts!)
    board_jpg = OUT / "strait-kling-demo-board.jpg"
    sample_ts = [1.5, 4.0, 7.0, 9.2, 10.8, 12.2, 13.8, 15.5, 17.2, 17.8, 18.6, 19.7]
    b_in = []
    for ts in sample_ts:
        b_in += ["-ss", f"{ts:.2f}", "-i", str(ab_mp4)]
    fc = (
        "".join(f"[{i}:v]trim=end_frame=1,setpts=PTS-STARTPTS,scale=480:270,setsar=1[v{i}];" for i in range(len(sample_ts)))
        + "".join(f"[v{i}]" for i in range(len(sample_ts)))
        + f"concat=n={len(sample_ts)}:v=1:a=0,tile=4x3"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", *b_in, "-filter_complex", fc, "-frames:v", "1", "-q:v", "2", str(board_jpg)], check=True)

    print(f"DONE KLING 10s DEMO ({time.time()-t0:.1f}s):")
    print(f"  Standalone 10.5s: {demo_mp4} ({demo_mp4.stat().st_size/1e6:.2f} MB)")
    print(f"  Seamless A/B 20.5s: {ab_mp4} ({ab_mp4.stat().st_size/1e6:.2f} MB)")
    print(f"  Board: {board_jpg}")


if __name__ == "__main__":
    main()
