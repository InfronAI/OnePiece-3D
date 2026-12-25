#!/Users/apple/Projects/OnePiece-3D/build/retake/cast/.venv/bin/python
"""Plan B — 60fps Jump-PV Motion-Comic Extended Movie Renderer & Muxer (180.00s, 10800f, 1902x1080).

- Act 1 (0.00..48.00s, 2880f): 9 Oda B&W inked + selective cyan/crimson manga panels, 60fps MPS GPU Ken Burns,
  animated frost/embers/radial speedlines, burned-in Jump narration boxes & bilingual official-VA subtitles.
- Act 2 (48.00..119.90s, 4314f): 100% LOCKED & UNTOUCHED v8 4x animevideov3 full-color battle (`build/v4/picture.mp4`).
- Act 3 & 4 (119.90..180.00s, 3606f): Intertitle + 8 Oda selective-color manga panels (10-day split island, diagonal
  split-panel camera pan, decisive Meigo w/ 2f inverted B&W impact flash, Kuzan loses left leg, Akainu spares him,
  Ice Prosthesis, Fleet Admiral Sakazuki, Kuzan walks away on frozen sea) + Closing Card.
"""
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path("/Users/apple/Projects/OnePiece-3D")
PANELS_DIR = ROOT / "build" / "manga_ext" / "panels"
OVERLAYS_DIR = ROOT / "build" / "manga_ext" / "overlays"
WORK_DIR = ROOT / "build" / "manga_ext"
OUT_DIR = ROOT / "out"

LOCKED_ACT2_MP4 = ROOT / "build" / "v4" / "picture.mp4"
AUDIO_JP_WAV = WORK_DIR / "MangaExt_JP.wav"
AUDIO_ME_WAV = WORK_DIR / "MangaExt_ME.wav"
SRT_ZH = OUT_DIR / "Strait_OP_Extended.zh.srt"
SRT_JA = OUT_DIR / "Strait_OP_Extended.ja.srt"

PICTURE_MP4 = WORK_DIR / "MangaExt_picture.mp4"
FINAL_H264 = OUT_DIR / "Strait_OP_Extended_JP.mp4"
FINAL_HEVC = OUT_DIR / "Strait_OP_Extended_JP_HEVC.mp4"
POSTER_JPG = OUT_DIR / "strait-op-ext-poster.jpg"
BOARD_JPG = OUT_DIR / "strait-op-ext-board.jpg"
AUDIT_JSON = OUT_DIR / "Strait_OP_Extended-audit.json"

W, H = 1902, 1080
FPS = 60
TOTAL_FRAMES = 10800
PW, PH = 2400, 1350

DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 2.4


def ease_in(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u ** 2.2


def load_rgb_image(path: Path, w: int, h: int) -> torch.Tensor:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-vf", f"scale={w}:{h}:flags=lanczos",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    )
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3).copy()
    # [1, 3, H, W] in [0, 1] float32 on GPU
    t = torch.from_numpy(arr).to(DEVICE, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0) / 255.0
    return t


def load_rgba_overlay(path: Path) -> tuple[torch.Tensor, torch.Tensor]:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1"]
    )
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 4).copy()
    t = torch.from_numpy(arr).to(DEVICE, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0) / 255.0
    return t[:, :3], t[:, 3:4]


def make_base_grid():
    ys = torch.linspace(-1.0, 1.0, H, device=DEVICE, dtype=torch.float32)
    xs = torch.linspace(-1.0, 1.0, W, device=DEVICE, dtype=torch.float32)
    gy, gx = torch.meshgrid(ys, xs, indexing="ij")
    # [1, H, W, 2] where [..., 0]=x, [..., 1]=y
    return torch.stack([gx, gy], dim=-1).unsqueeze(0), gx, gy


BASE_GRID, GX, GY = make_base_grid()


def sample_panel(img: torch.Tensor, zoom: float, cx: float = 0.0, cy: float = 0.0,
                 rot_deg: float = 0.0) -> torch.Tensor:
    """Smooth bilinear sample of a 2400x1350 manga panel onto 1902x1080 with zoom, pan (cx,cy), micro-tilt."""
    inv_z = 1.0 / max(1.0, zoom)
    if abs(rot_deg) > 1e-4:
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        gx = BASE_GRID[..., 0]
        gy = BASE_GRID[..., 1] * (H / W)
        rx = gx * c - gy * s
        ry = (gx * s + gy * c) * (W / H)
        grid = torch.stack([rx * inv_z + cx, ry * inv_z + cy], dim=-1)
    else:
        grid = torch.empty_like(BASE_GRID)
        grid[..., 0] = BASE_GRID[..., 0] * inv_z + cx
        grid[..., 1] = BASE_GRID[..., 1] * inv_z + cy
    return F.grid_sample(img, grid, mode="bilinear", padding_mode="border", align_corners=False)


def build_speedline_pattern() -> torch.Tensor:
    """Precompute authentic radial manga ink speedline mask [1, 1, H, W] based on polar angle."""
    ang = torch.atan2(GY * (H / W), GX)  # [-pi, pi]
    rad = torch.sqrt(GX * GX + (GY * (H / W)) ** 2)
    # Multi-harmonic sharp radial streaks
    s = (
        torch.sin(ang * 53.0 + 0.4) * 0.45
        + torch.sin(ang * 107.0 - 1.2) * 0.35
        + torch.sin(ang * 191.0 + 2.1) * 0.25
    )
    spikes = torch.clamp((s - 0.38) * 3.8, 0.0, 1.0)
    radial_env = torch.clamp((rad - 0.46) / 0.52, 0.0, 1.0) ** 1.45
    return (spikes * radial_env).unsqueeze(0).unsqueeze(0)


SPEEDLINE_BASE = build_speedline_pattern()
RAD_MASK = torch.sqrt(GX * GX + (GY * (H / W)) ** 2).unsqueeze(0).unsqueeze(0)
VIGNETTE = (1.0 - 0.16 * torch.clamp((RAD_MASK - 0.72) / 0.65, 0.0, 1.0) ** 2)


def add_speedlines(frame: torch.Tensor, intensity: float, f_idx: int, tint: str = "black") -> torch.Tensor:
    """Add crisp animated manga focus lines at frame borders (flickering subtly at 15fps anime cadence)."""
    if intensity <= 0.005:
        return frame
    # Rotate angle index subtly every 4 frames (15fps manga ink pulse!)
    step = (f_idx // 4) % 4
    if step == 1:
        mask = torch.flip(SPEEDLINE_BASE, dims=[3])
    elif step == 2:
        mask = torch.flip(SPEEDLINE_BASE, dims=[2])
    elif step == 3:
        mask = torch.flip(SPEEDLINE_BASE, dims=[2, 3])
    else:
        mask = SPEEDLINE_BASE

    a = mask * intensity
    if tint == "black":
        return frame * (1.0 - a * 0.86)
    elif tint == "cyan":
        col = torch.tensor([0.38, 0.88, 1.0], device=DEVICE).view(1, 3, 1, 1)
        return torch.clamp(frame * (1.0 - a * 0.45) + col * (a * 0.95), 0.0, 1.0)
    else:
        col = torch.tensor([1.0, 0.36, 0.14], device=DEVICE).view(1, 3, 1, 1)
        return torch.clamp(frame * (1.0 - a * 0.45) + col * (a * 0.95), 0.0, 1.0)


# Pre-generate deterministic GPU particle seeds for crisp snow/frost & magma embers
rng = np.random.default_rng(20261221)
N_SNOW = 140
SNOW_X0 = rng.uniform(0.0, W, N_SNOW).astype(np.float32)
SNOW_Y0 = rng.uniform(0.0, H, N_SNOW).astype(np.float32)
SNOW_VX = rng.uniform(-22.0, 42.0, N_SNOW).astype(np.float32)
SNOW_VY = rng.uniform(35.0, 110.0, N_SNOW).astype(np.float32)
SNOW_R = rng.uniform(1.6, 4.2, N_SNOW).astype(np.float32)
SNOW_A = rng.uniform(0.28, 0.72, N_SNOW).astype(np.float32)

N_EMBER = 110
EMB_X0 = rng.uniform(0.0, W, N_EMBER).astype(np.float32)
EMB_Y0 = rng.uniform(0.0, H, N_EMBER).astype(np.float32)
EMB_VX = rng.uniform(-35.0, 35.0, N_EMBER).astype(np.float32)
EMB_VY = rng.uniform(-145.0, -55.0, N_EMBER).astype(np.float32)
EMB_R = rng.uniform(1.8, 4.5, N_EMBER).astype(np.float32)
EMB_A = rng.uniform(0.35, 0.88, N_EMBER).astype(np.float32)


def draw_particles_cpu(rgb_u8: np.ndarray, t: float, snow_amt: float = 0.0,
                       ember_amt: float = 0.0, x_split: str = "full"):
    """Fast vectorized numpy stamp for drifting cyan-white snow & rising crimson-gold embers."""
    if snow_amt > 0.01:
        xs = ((SNOW_X0 + SNOW_VX * t + 14.0 * np.sin(t * 1.4 + SNOW_Y0 * 0.01)) % W).astype(np.int32)
        ys = ((SNOW_Y0 + SNOW_VY * t) % H).astype(np.int32)
        if x_split == "left":
            keep = xs < int(W * 0.54)
        else:
            keep = np.ones(N_SNOW, dtype=bool)
        for i in np.nonzero(keep)[0]:
            r = int(round(SNOW_R[i]))
            x, y = int(xs[i]), int(ys[i])
            y0, y1 = max(0, y - r), min(H, y + r + 1)
            x0, x1 = max(0, x - r), min(W, x + r + 1)
            a = float(SNOW_A[i] * snow_amt)
            patch = rgb_u8[y0:y1, x0:x1].astype(np.float32)
            # Soft cyan-white snowflake tint
            patch[..., 0] = np.minimum(255.0, patch[..., 0] * (1.0 - a) + 210.0 * a)
            patch[..., 1] = np.minimum(255.0, patch[..., 1] * (1.0 - a) + 245.0 * a)
            patch[..., 2] = np.minimum(255.0, patch[..., 2] * (1.0 - a) + 255.0 * a)
            rgb_u8[y0:y1, x0:x1] = patch.astype(np.uint8)

    if ember_amt > 0.01:
        xs = ((EMB_X0 + EMB_VX * t + 20.0 * np.sin(t * 2.1 + EMB_X0 * 0.02)) % W).astype(np.int32)
        ys = ((EMB_Y0 + EMB_VY * t) % H).astype(np.int32)
        if x_split == "right":
            keep = xs > int(W * 0.46)
        else:
            keep = np.ones(N_EMBER, dtype=bool)
        for i in np.nonzero(keep)[0]:
            r = int(round(EMB_R[i]))
            x, y = int(xs[i]), int(ys[i])
            y0, y1 = max(0, y - r), min(H, y + r + 1)
            x0, x1 = max(0, x - r), min(W, x + r + 1)
            a = float(EMB_A[i] * ember_amt)
            patch = rgb_u8[y0:y1, x0:x1].astype(np.float32)
            patch[..., 0] = np.minimum(255.0, patch[..., 0] + 255.0 * a)
            patch[..., 1] = np.minimum(255.0, patch[..., 1] + 108.0 * a)
            patch[..., 2] = np.minimum(255.0, patch[..., 2] + 34.0 * a)
            rgb_u8[y0:y1, x0:x1] = patch.astype(np.uint8)


# Complete shot list covering Act 1 (0..2880) and Act 3+4 (7194..10800)
# Exact frame boundaries match build/manga_ext/MangaExt_JP.wav!
SHOTS = [
    # --- ACT 1 PROLOGUE (0.00..48.00s, frames 0..2880) ---
    {"name": "m01_sengoku_resign", "f0": 0,    "f1": 360,  "xfade": 0,  "z0": 1.00, "z1": 1.09, "cx0": 0.00,  "cx1": 0.00,  "cy0": -0.015, "cy1": 0.012, "ease": "io", "snow": 0.15, "ember": 0.12, "speed": 0.0,  "split": "full"},
    {"name": "m02_gov_clash",      "f0": 360,  "f1": 750,  "xfade": 14, "z0": 1.00, "z1": 1.12, "cx0": 0.01,  "cx1": -0.01, "cy0": 0.01,   "cy1": -0.01, "ease": "io", "snow": 0.0,  "ember": 0.55, "speed": 0.08, "split": "full"},
    {"name": "m03_warships_sail",  "f0": 750,  "f1": 1140, "xfade": 14, "z0": 1.12, "z1": 1.05, "cx0": -0.04, "cx1": 0.04,  "cy0": 0.01,   "cy1": -0.01, "ease": "io", "snow": 0.22, "ember": 0.0,  "speed": 0.0,  "split": "full"},
    {"name": "m04_island_standoff","f0": 1140, "f1": 1530, "xfade": 14, "z0": 1.01, "z1": 1.11, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.01,   "cy1": -0.01, "ease": "io", "snow": 0.45, "ember": 0.45, "speed": 0.0,  "split": "lr"},
    {"name": "m05_akainu_fury",    "f0": 1530, "f1": 1890, "xfade": 8,  "z0": 1.02, "z1": 1.15, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.01,   "cy1": -0.01, "ease": "out","snow": 0.0,  "ember": 0.85, "speed": 0.32, "split": "full", "shake": (26.0, 30.8, 0.006)},
    {"name": "m06_kuzan_gaze",     "f0": 1890, "f1": 2190, "xfade": 10, "z0": 1.00, "z1": 1.10, "cx0": -0.01, "cx1": 0.01,  "cy0": 0.00,   "cy1": 0.00,  "ease": "io", "snow": 0.65, "ember": 0.0,  "speed": 0.0,  "split": "full"},
    {"name": "m07_kuzan_freeze",   "f0": 2190, "f1": 2460, "xfade": 8,  "z0": 1.08, "z1": 1.17, "cx0": -0.04, "cx1": 0.04,  "cy0": 0.01,   "cy1": -0.01, "ease": "out","snow": 0.85, "ember": 0.0,  "speed": 0.30, "split": "full", "stint": "cyan"},
    {"name": "m08_akainu_erupt",   "f0": 2460, "f1": 2670, "xfade": 8,  "z0": 1.08, "z1": 1.19, "cx0": 0.04,  "cx1": -0.04, "cy0": 0.01,   "cy1": -0.01, "ease": "out","snow": 0.0,  "ember": 0.95, "speed": 0.36, "split": "full", "stint": "crimson", "shake": (41.4, 44.5, 0.007)},
    {"name": "m09_manga_shatter",  "f0": 2670, "f1": 2880, "xfade": 6,  "z0": 1.00, "z1": 1.25, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.00,   "cy1": 0.00,  "ease": "in", "snow": 0.80, "ember": 0.95, "speed": 0.55, "split": "lr",   "shake": (45.2, 48.0, 0.010), "shatter_end": True},

    # --- ACT 2 LOCKED BATTLE (48.00..119.90s, frames 2880..7194) handled directly from build/v4/picture.mp4 ---

    # --- ACT 3 & 4 CLIMAX, DEFEAT & EPILOGUE (119.90..180.00s, frames 7194..10800) ---
    {"name": "BLACK_INTERTITLE",   "f0": 7194, "f1": 7404, "xfade": 0},
    {"name": "m10_split_island",   "f0": 7404, "f1": 7800, "xfade": 18, "z0": 1.13, "z1": 1.00, "cx0": 0.00,  "cx1": 0.00,  "cy0": -0.01,  "cy1": 0.01,  "ease": "io", "snow": 0.65, "ember": 0.65, "speed": 0.0,  "split": "lr"},
    {"name": "m11_worn_faces",     "f0": 7800, "f1": 8280, "xfade": 12, "custom": "split_pan", "snow": 0.40, "ember": 0.40, "speed": 0.0, "split": "lr"},
    {"name": "m12_final_meigo",    "f0": 8280, "f1": 8610, "xfade": 6,  "z0": 1.02, "z1": 1.20, "cx0": -0.02, "cx1": 0.02,  "cy0": 0.00,   "cy1": 0.00,  "ease": "in", "snow": 0.25, "ember": 0.95, "speed": 0.48, "split": "full", "shake": (140.2, 143.5, 0.011), "meigo_impact": True},
    {"name": "m13_kuzan_falls_leg","f0": 8610, "f1": 9030, "xfade": 0,  "z0": 1.12, "z1": 1.01, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.01,   "cy1": -0.01, "ease": "out","snow": 0.55, "ember": 0.45, "speed": 0.0,  "split": "full", "flash_in": 12},
    {"name": "m14_akainu_spares",  "f0": 9030, "f1": 9450, "xfade": 14, "z0": 1.10, "z1": 1.02, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.035,  "cy1": -0.025,"ease": "io", "snow": 0.72, "ember": 0.15, "speed": 0.0,  "split": "full"},
    {"name": "m15_ice_prosthesis", "f0": 9450, "f1": 9870, "xfade": 14, "z0": 1.00, "z1": 1.11, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.02,   "cy1": -0.01, "ease": "io", "snow": 0.78, "ember": 0.0,  "speed": 0.0,  "split": "full"},
    {"name": "m16a_fleet_admiral", "f0": 9870, "f1": 10140,"xfade": 14, "z0": 1.00, "z1": 1.09, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.00,   "cy1": -0.01, "ease": "io", "snow": 0.0,  "ember": 0.12, "speed": 0.0,  "split": "full"},
    {"name": "m16b_kuzan_walks",   "f0": 10140,"f1": 10530,"xfade": 16, "z0": 1.00, "z1": 1.10, "cx0": 0.00,  "cx1": 0.00,  "cy0": 0.01,   "cy1": -0.01, "ease": "io", "snow": 0.75, "ember": 0.0,  "speed": 0.0,  "split": "full", "fade_out": 36},
    {"name": "BLACK_ENDCARD",      "f0": 10530,"f1": 10800,"xfade": 0},
]


def render_shot_frame(shot: dict, f_abs: int, panels: dict[str, torch.Tensor]) -> tuple[torch.Tensor, float, float, str]:
    name = shot["name"]
    if name.startswith("BLACK_"):
        return torch.zeros((1, 3, H, W), device=DEVICE, dtype=torch.float32), 0.0, 0.0, "full"

    u = (f_abs - shot["f0"]) / max(1, (shot["f1"] - shot["f0"] - 1))
    t = f_abs / FPS

    if shot.get("custom") == "split_pan":
        # Smooth cinema camera framing LEFT (Kuzan, 130..134s) -> pan across diagonal gutter -> RIGHT (Akainu, 134..138s)
        if u < 0.45:
            p = ease_in_out(u / 0.45)
            zoom = 1.22 + 0.07 * p
            cx = -0.135 + 0.015 * p
            cy = -0.02 + 0.02 * p
        elif u < 0.58:
            p = ease_in_out((u - 0.45) / 0.13)
            zoom = 1.29 - 0.03 * math.sin(p * math.pi)
            cx = -0.12 + 0.24 * p
            cy = 0.00
        else:
            p = ease_in_out((u - 0.58) / 0.42)
            zoom = 1.29 - 0.07 * p
            cx = 0.12 + 0.015 * p
            cy = 0.00 - 0.015 * p
        rot = 0.0
    else:
        ef = shot.get("ease", "io")
        e = ease_in_out(u) if ef == "io" else (ease_out(u) if ef == "out" else ease_in(u))
        zoom = shot["z0"] + (shot["z1"] - shot["z0"]) * e
        cx = shot["cx0"] + (shot["cx1"] - shot["cx0"]) * e
        cy = shot["cy0"] + (shot["cy1"] - shot["cy0"]) * e
        rot = 0.0

    # Micro-shake on shouts & impact moments
    if "shake" in shot:
        ts, te, amp = shot["shake"]
        if ts <= t <= te:
            env = math.sin(math.pi * (t - ts) / max(0.05, te - ts)) ** 0.5
            cx += amp * env * math.sin(f_abs * 1.9 + 0.3)
            cy += amp * env * math.cos(f_abs * 2.3 + 1.1)

    frame = sample_panel(panels[name], zoom=zoom, cx=cx, cy=cy, rot_deg=rot)
    frame = frame * VIGNETTE

    # Dynamic manga radial speedlines
    sp = shot.get("speed", 0.0)
    if sp > 0.0:
        sp_dyn = sp * (0.55 + 0.45 * u)
        frame = add_speedlines(frame, sp_dyn, f_abs, tint=shot.get("stint", "black"))

    # Act 1 climax: panel shatter white-hot burst right into full-color Act 2!
    if shot.get("shatter_end"):
        rem = shot["f1"] - f_abs
        if rem <= 18:
            w = ((18 - rem) / 18.0) ** 1.8
            frame = frame * (1.0 - w) + w

    # Act 3 climax: decisive Meigo inverted B&W impact frames + blinding crimson-white flash
    if shot.get("meigo_impact"):
        rem = shot["f1"] - f_abs
        if rem in (12, 11):
            # Authentic anime 2-frame inverted high-contrast black-and-white impact frame!
            luma = 0.299 * frame[:, 0:1] + 0.587 * frame[:, 1:2] + 0.114 * frame[:, 2:3]
            inv = (1.0 - (luma > 0.42).float()).repeat(1, 3, 1, 1)
            frame = inv
        elif rem <= 10:
            w = ((11 - rem) / 10.0) ** 1.3
            flash = torch.tensor([1.0, 0.88, 0.80], device=DEVICE).view(1, 3, 1, 1)
            frame = frame * (1.0 - w) + flash * w

    # Flash-in from Meigo climax on m13_kuzan_falls_leg
    fi_n = shot.get("flash_in", 0)
    if fi_n > 0:
        df = f_abs - shot["f0"]
        if df < fi_n:
            w = (1.0 - df / fi_n) ** 1.6
            frame = frame * (1.0 - w) + w

    # Fade-in at opening (frame 0..24)
    if shot["f0"] == 0 and f_abs < 24:
        frame = frame * (f_abs / 24.0)

    # Fade-out at end of m16b_kuzan_walks
    fo_n = shot.get("fade_out", 0)
    if fo_n > 0:
        rem = shot["f1"] - f_abs
        if rem < fo_n:
            frame = frame * max(0.0, rem / fo_n)

    return torch.clamp(frame, 0.0, 1.0), shot.get("snow", 0.0), shot.get("ember", 0.0), shot.get("split", "full")


def main():
    t_start = time.time()
    print(f"=== PLAN B 60FPS JUMP-PV RENDERER (device={DEVICE}) ===", flush=True)

    # 1. Freshly generate all RGBA Jump-PV overlays via python3.11 + Pillow
    subprocess.run(["/opt/homebrew/bin/python3.11", str(ROOT / "action" / "render_manga_overlays.py")], check=True)
    ov_manifest = json.loads((OVERLAYS_DIR / "manifest.json").read_text(encoding="utf-8"))

    # Pre-load all 17 manga panels onto GPU
    panel_names = sorted({s["name"] for s in SHOTS if not s["name"].startswith("BLACK_")})
    panels = {}
    for pname in panel_names:
        p = PANELS_DIR / f"{pname}.png"
        if not p.is_file():
            raise FileNotFoundError(f"Missing manga panel: {p}")
        panels[pname] = load_rgb_image(p, PW, PH)
    print(f"Loaded {len(panels)} 2400x1350 Oda manga panels to {DEVICE} ({time.time()-t_start:.1f}s)", flush=True)

    # Pre-load RGBA overlays onto GPU
    overlays = []
    for item in ov_manifest:
        rgb, a = load_rgba_overlay(Path(item["path"]))
        overlays.append({
            "id": item["id"],
            "rgb": rgb,
            "a": a,
            "f0": int(round(item["start"] * FPS)),
            "f1": int(round(item["end"] * FPS)),
            "fi": max(1, int(round(item["fi"] * FPS))),
            "fo": max(1, int(round(item["fo"] * FPS))),
        })
    print(f"Loaded {len(overlays)} RGBA overlays to {DEVICE} ({time.time()-t_start:.1f}s)", flush=True)

    # Build fast frame -> shot lookup
    shot_at = [None] * TOTAL_FRAMES
    prev_shot_at = [None] * TOTAL_FRAMES
    prev_s = None
    for s in SHOTS:
        for f in range(s["f0"], s["f1"]):
            shot_at[f] = s
            prev_shot_at[f] = prev_s
        prev_s = s

    # Launch ffmpeg encoder for 1902x1080 60fps H.264 High picture master
    enc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "warning",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-level", "4.2",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart",
            str(PICTURE_MP4),
        ],
        stdin=subprocess.PIPE,
    )

    # Decoder pipe for LOCKED Act 2 (`build/v4/picture.mp4`, exact frames 0..4314!)
    act2_dec = None
    act2_fbytes = W * H * 3
    act2_count = 0

    try:
        with torch.no_grad():
            for f in range(TOTAL_FRAMES):
                t = f / FPS

                # --- ACT 2: 100% LOCKED FULL-COLOR BATTLE (frames 2880..7193, exact 4314 frames) ---
                if 2880 <= f < 7194:
                    if act2_dec is None:
                        act2_dec = subprocess.Popen(
                            [
                                "ffmpeg", "-v", "error", "-i", str(LOCKED_ACT2_MP4),
                                "-frames:v", "4314",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
                            ],
                            stdout=subprocess.PIPE,
                        )
                    raw = act2_dec.stdout.read(act2_fbytes)
                    if len(raw) != act2_fbytes:
                        raise RuntimeError(f"Short read from locked Act 2 at local frame {act2_count}")
                    # Only touch first 8 frames (white flash dissolve from m09 shatter) & last 24 frames (fade to black)
                    if act2_count < 8:
                        w = (1.0 - act2_count / 8.0) ** 1.6
                        arr = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
                        arr = arr * (1.0 - w) + 255.0 * w
                        enc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
                    elif act2_count >= 4314 - 24:
                        rem = 4314 - 1 - act2_count
                        w = max(0.0, rem / 24.0)
                        arr = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) * w
                        enc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
                    else:
                        # BIT-EXACT UNTOUCHED LOCKED BATTLE FRAME!
                        enc.stdin.write(raw)
                    act2_count += 1
                    if f % 1000 == 0:
                        print(f"  [Act 2 LOCKED] frame {f}/{TOTAL_FRAMES} ({time.time()-t_start:.1f}s)", flush=True)
                    continue

                if act2_dec is not None:
                    act2_dec.stdout.close()
                    act2_dec.wait()
                    act2_dec = None

                # --- ACT 1 & ACT 3+4: JUMP-PV MOTION-COMIC GPU ENGINE ---
                s = shot_at[f]
                frame, snow_a, emb_a, split_mode = render_shot_frame(s, f, panels)

                # Smooth crossfade from previous manga panel
                xf = s.get("xfade", 0)
                ps = prev_shot_at[f]
                if xf > 0 and ps is not None and (f - s["f0"]) < xf and ps["f1"] == s["f0"]:
                    alpha = (f - s["f0"]) / float(xf)
                    pframe, _, _, _ = render_shot_frame(ps, ps["f1"] - 1, panels)
                    frame = pframe * (1.0 - alpha) + frame * alpha

                # Subtle zoom-in on intertitle / endcard text
                title_zoom = 1.0
                if s["name"].startswith("BLACK_"):
                    u_card = (f - s["f0"]) / max(1, s["f1"] - s["f0"])
                    title_zoom = 1.0 + 0.045 * u_card

                # Composite active RGBA overlays (narration boxes, chapter stamps, bilingual subtitles, title cards)
                for ov in overlays:
                    if ov["f0"] <= f <= ov["f1"]:
                        a_env = 1.0
                        if f - ov["f0"] < ov["fi"]:
                            a_env = min(a_env, (f - ov["f0"]) / float(ov["fi"]))
                        if ov["f1"] - f < ov["fo"]:
                            a_env = min(a_env, (ov["f1"] - f) / float(ov["fo"]))
                        if a_env > 0.005:
                            ov_rgb = ov["rgb"]
                            ov_a = ov["a"] * a_env
                            if ov["id"].startswith("title_") and title_zoom > 1.0001:
                                ov_rgb = sample_panel(ov_rgb, zoom=title_zoom)
                                ov_a = sample_panel(ov_a, zoom=title_zoom)
                            frame = frame * (1.0 - ov_a) + ov_rgb * ov_a

                rgb_u8 = (torch.clamp(frame[0], 0.0, 1.0).permute(1, 2, 0) * 255.0 + 0.5).to(torch.uint8).cpu().numpy()

                # Vectorized 60fps falling snow & rising magma embers
                if snow_a > 0.01 or emb_a > 0.01:
                    if split_mode == "lr":
                        draw_particles_cpu(rgb_u8, t, snow_amt=snow_a, ember_amt=0.0, x_split="left")
                        draw_particles_cpu(rgb_u8, t, snow_amt=0.0, ember_amt=emb_a, x_split="right")
                    else:
                        draw_particles_cpu(rgb_u8, t, snow_amt=snow_a, ember_amt=emb_a, x_split="full")

                enc.stdin.write(rgb_u8.tobytes())

                if f % 600 == 0 or f == TOTAL_FRAMES - 1:
                    print(f"  [Motion-Comic] frame {f+1}/{TOTAL_FRAMES} ({(f+1)/(time.time()-t_start):.1f} fps)", flush=True)
    finally:
        if enc.stdin:
            enc.stdin.close()
        rc = enc.wait()
        if rc != 0:
            raise RuntimeError(f"H.264 encode failed rc={rc}")

    print(f"Picture master ready ({time.time()-t_start:.1f}s) -> {PICTURE_MP4}", flush=True)

    # 2. Mux H.264 Master with 2 audio tracks + Act-2-only soft subtitle tracks (ZERO overlap with burned-in Act 1/3/4!)
    zh_act2 = WORK_DIR / "Strait_OP_Extended_act2only.zh.srt"
    ja_act2 = WORK_DIR / "Strait_OP_Extended_act2only.ja.srt"
    if not zh_act2.is_file():
        zh_act2 = SRT_ZH
    if not ja_act2.is_file():
        ja_act2 = SRT_JA
    print("Muxing H.264 master ->", FINAL_H264, flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(PICTURE_MP4),
        "-i", str(AUDIO_JP_WAV),
        "-i", str(AUDIO_ME_WAV),
        "-i", str(zh_act2),
        "-i", str(ja_act2),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:a:0", "-map", "3:s:0", "-map", "4:s:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-c:s", "mov_text",
        "-metadata:s:a:0", "language=jpn", "-metadata:s:a:0", "title=Official Japanese Voices + Master Score",
        "-metadata:s:a:1", "language=und", "-metadata:s:a:1", "title=Music & Effects (M&E)",
        "-metadata:s:s:0", "language=chi", "-metadata:s:s:0", "title=第二幕招式字幕（简体中文·可选）",
        "-metadata:s:s:1", "language=jpn", "-metadata:s:s:1", "title=第二幕技名字幕（日本語·任意）",
        "-disposition:a:0", "default", "-disposition:a:1", "0",
        "-disposition:s:0", "0", "-disposition:s:1", "0",
        "-metadata", "title=冰与火之海：庞克哈萨德十日死斗（Jump动态漫画完整剧场版）",
        "-movflags", "+faststart",
        str(FINAL_H264),
    ], check=True)

    # 3. Encode compact HEVC edition
    print("Encoding HEVC edition ->", FINAL_HEVC, flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(FINAL_H264),
        "-map", "0:v:0", "-map", "0:a:0", "-map", "0:a:1", "-map", "0:s:0", "-map", "0:s:1",
        "-c:v", "libx265", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-tag:v", "hvc1",
        "-x265-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:log-level=error",
        "-c:a", "copy", "-c:s", "copy",
        "-movflags", "+faststart",
        str(FINAL_HEVC),
    ], check=True)

    # 4. Generate Poster + 20-Panel Storyboard Contact Sheet + Audit JSON
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", "46.8", "-i", str(FINAL_H264),
        "-frames:v", "1", "-q:v", "2", str(POSTER_JPG),
    ], check=True)

    board_times = [
        2.5, 9.5, 16.5, 21.2, 28.5,
        34.0, 38.8, 42.5, 46.8, 60.0,
        85.0, 112.0, 121.6, 126.5, 132.0,
        136.2, 141.0, 147.8, 154.0, 172.0,
    ]
    b_in = []
    for ts in board_times:
        b_in += ["-ss", f"{ts:.2f}", "-i", str(FINAL_H264)]
    fc = (
        "".join(f"[{i}:v]trim=end_frame=1,setpts=PTS-STARTPTS,scale=384:216,setsar=1[v{i}];" for i in range(len(board_times)))
        + "".join(f"[v{i}]" for i in range(len(board_times)))
        + f"concat=n={len(board_times)}:v=1:a=0,tile=5x4"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", *b_in, "-filter_complex", fc, "-frames:v", "1", "-q:v", "2", str(BOARD_JPG)], check=True)

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(FINAL_H264)
    ]).decode("utf-8"))
    audio_stats = json.loads((WORK_DIR / "audio_stats.json").read_text(encoding="utf-8"))
    audit = {
        "edition": "Plan B — Jump-PV Motion-Comic Extended Movie + Locked Act 2 Battle",
        "h264_path": str(FINAL_H264),
        "h264_mb": round(FINAL_H264.stat().st_size / 1e6, 2),
        "hevc_path": str(FINAL_HEVC),
        "hevc_mb": round(FINAL_HEVC.stat().st_size / 1e6, 2),
        "duration_s": round(float(probe["format"]["duration"]), 3),
        "frames_rendered": TOTAL_FRAMES,
        "act2_locked_frames": act2_count,
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "streams": [
            {"type": s["codec_type"], "codec": s["codec_name"], "lang": s.get("tags", {}).get("language", "")}
            for s in probe["streams"]
        ],
        "audio_loudness": audio_stats["extended_jp"],
        "official_dialogue_lines": audio_stats["official_dialogue_lines"],
        "subtitle_cues": audio_stats["subtitle_cues"],
        "render_elapsed_s": round(time.time() - t_start, 1),
    }
    AUDIT_JSON.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE PLAN B EXTENDED MOVIE:", json.dumps(audit, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
