#!/opt/homebrew/bin/python3.11
"""OnePiece Studio v7 — Industrial Combat Post-FX & Forensic Telemetry Engine.

Provides reusable, frame-accurate cinema action compositing primitives and quantitative QA metrics:
  1. Speed Ramping (nonlinear anticipation 0.78x -> strike burst 1.55x -> follow-through 1.0x)
  2. Hit-Stop ("卡肉顿帧": freeze 2-4 frames at exact impact with decaying micro camera jitter)
  3. Impact Frames ("黑白/极色冲击帧": 1-2 frame extreme B&W inverted or ice/magma chromatic flash)
  4. Whip-Pan Directional Blur Bridges (2-3 frame high-velocity smear linking opposing camera angles)
  5. Decaying Camera Shake (post-impact shockwave tremor)
  6. 48kHz High-Impact Audio Engine (152 BPM war-drum rock drive + 20-90Hz cinema sub-drops +
     150-320Hz mud-scoop EQ + 140ms pre-impact Audio Vacuum "-18dB" drop!)
  7. Forensic Combat Telemetry Auditor (measures real cuts/min, median shot length, MAE motion energy,
     hit-stop clusters, impact flash events, and 20-90Hz sub-bass energy % on any MP4!).
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 24
W, H = 1920, 1080
SR = 48000


def decode_clip_frames(
    video_path: Path,
    in_s: float = 0.0,
    dur_s: float | None = None,
    width: int = W,
    height: int = H,
    fps: int = FPS,
) -> np.ndarray:
    """Decode a slice of a video into an exact (N, H, W, 3) uint8 RGB array at target fps."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{in_s:.4f}", "-i", str(video_path)]
    if dur_s is not None:
        cmd += ["-t", f"{dur_s:.4f}"]
    cmd += [
        "-vf", f"fps={fps},scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase,crop={width}:{height}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (width * height * 3)
    return np.frombuffer(raw[: n * width * height * 3], dtype=np.uint8).reshape((n, height, width, 3)).copy()


def encode_frames_to_mp4(
    frames: np.ndarray,
    out_mp4: Path,
    audio_wav: Path | None = None,
    fps: int = FPS,
    crf: int = 19,
) -> Path:
    """Stream (N, H, W, 3) uint8 RGB frames directly to H.264 High BT.709 MP4."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    _, h, w, _ = frames.shape
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
    ]
    if audio_wav is not None and audio_wav.is_file():
        cmd += ["-i", str(audio_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-shortest"]
    else:
        cmd += ["-an"]
    cmd += [
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "medium", "-crf", str(crf),
        "-maxrate", "12M", "-bufsize", "24M",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(len(frames)):
        proc.stdin.write(frames[i].tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg encode failed with rc={rc}")
    return out_mp4


def apply_speed_ramp(frames: np.ndarray, target_frames: int, curve: str = "burst") -> np.ndarray:
    """Resample frames along a nonlinear anime speed curve (slow anticipation -> explosive strike -> settle)."""
    n = len(frames)
    if n <= 1 or target_frames <= 1:
        return frames
    u = np.linspace(0.0, 1.0, target_frames)
    if curve == "burst":
        # S-curve: slow start (0.7x) -> violent middle acceleration (1.6x) -> slight settle
        s = 0.55 * u + 0.45 * (0.5 - 0.5 * np.cos(np.pi * np.clip((u - 0.15) / 0.70, 0.0, 1.0)))
        s = (s - s[0]) / max(1e-6, s[-1] - s[0])
    elif curve == "accelerate":
        s = u ** 1.38
    elif curve == "snap_in":
        s = 1.0 - (1.0 - u) ** 1.5
    else:
        s = u
    idx = np.clip(np.round(s * (n - 1)).astype(int), 0, n - 1)
    return frames[idx].copy()


def _shift_frame(frame: np.ndarray, dx: int, dy: int, zoom: float = 1.04) -> np.ndarray:
    """Fast zoom + sub-frame pixel shake with zero black edges."""
    h, w, _ = frame.shape
    if zoom > 1.001:
        cw, ch = int(w / zoom), int(h / zoom)
        x0 = (w - cw) // 2
        y0 = (h - ch) // 2
        x0 = max(0, min(w - cw, x0 + dx))
        y0 = max(0, min(h - ch, y0 + dy))
        crop = frame[y0 : y0 + ch, x0 : x0 + cw]
        return np.asarray(Image.fromarray(crop).resize((w, h), Image.Resampling.BILINEAR), dtype=np.uint8)
    return np.roll(np.roll(frame, dy, axis=0), dx, axis=1)


def make_impact_flash_frame(frame: np.ndarray, mode: str = "bw_invert") -> np.ndarray:
    """Create a 1-frame Sakuga/Cinema Impact Frame (extreme B&W ink-invert or Ice-Magma solar flash)."""
    f = frame.astype(np.float32)
    luma = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    if mode == "bw_invert":
        # Crisp high-contrast inverted ink silhouette flash (iconic anime impact frame!)
        norm = np.clip((luma - 82.0) * 3.6 + 128.0, 0, 255)
        inv = 255.0 - norm
        out = np.stack([inv * 0.96, inv * 0.98, np.clip(inv * 1.06, 0, 255)], axis=2)
        return np.clip(out, 0, 255).astype(np.uint8)
    # Chromatic ice-cyan + incandescent gold solarize burst
    bright = np.clip(f * 1.65 + 42.0, 0, 255)
    # Boost cyan highlights on left, blazing orange-white on right
    x_grad = np.linspace(0.0, 1.0, frame.shape[1], dtype=np.float32)[None, :, None]
    tint = (1.0 - x_grad) * np.array([[[0.75, 1.08, 1.25]]]) + x_grad * np.array([[[1.25, 0.96, 0.72]]])
    return np.clip(bright * tint, 0, 255).astype(np.uint8)


def apply_hit_stop_and_impact(
    frames: np.ndarray,
    impact_idx: int,
    hold_frames: int = 3,
    flash_frames: int = 1,
    flash_mode: str = "bw_invert",
    shake_frames: int = 8,
    shake_px: int = 24,
) -> np.ndarray:
    """Insert an authentic Cinema Hit-Stop (卡肉顿帧) + Impact Frame + Decaying Camera Shake."""
    n = len(frames)
    k = max(1, min(n - 2, impact_idx))
    base = frames[k]

    out_list: list[np.ndarray] = [frames[i] for i in range(k)]

    # 1. Impact flash frame(s)
    for fi in range(flash_frames):
        mode = flash_mode if fi == 0 else "solar_burst"
        out_list.append(make_impact_flash_frame(base, mode=mode))

    # 2. Hit-stop freeze frames (卡肉顿帧: pixel-locked subject with violent micro camera vibration!)
    jitters = [(14, -10), (-12, 9), (8, -6), (-6, 4)]
    for hi in range(hold_frames):
        dx, dy = jitters[hi % len(jitters)]
        out_list.append(_shift_frame(base, dx, dy, zoom=1.065))

    # 3. Post-impact decaying camera shake on subsequent live frames
    rng = np.random.default_rng(100 + k)
    for i in range(k + 1, n):
        dt = i - (k + 1)
        if dt < shake_frames:
            decay = math.exp(-dt * 0.34)
            dx = int(round(rng.uniform(-1, 1) * shake_px * decay))
            dy = int(round(rng.uniform(-1, 1) * shake_px * 0.75 * decay))
            z = 1.0 + 0.055 * decay
            out_list.append(_shift_frame(frames[i], dx, dy, zoom=z))
        else:
            out_list.append(frames[i])

    return np.stack(out_list, axis=0)


def make_whip_pan_bridge(frame_a: np.ndarray, frame_b: np.ndarray, n_frames: int = 2, direction: str = "right") -> np.ndarray:
    """Create a 2-3 frame high-velocity directional motion-smear whip-pan bridge (replicates Reference +2.9s!)."""
    h, w, _ = frame_a.shape
    sign = 1 if direction == "right" else -1
    out = []
    # Fast horizontal streak blur by rolling + averaging across wide horizontal kernel
    offsets = [-56, -42, -28, -14, 0, 14, 28, 42, 56]
    for i in range(n_frames):
        alpha = (i + 1) / (n_frames + 1)
        blend = (frame_a.astype(np.float32) * (1.0 - alpha) + frame_b.astype(np.float32) * alpha)
        shift_px = int(sign * (w * 0.14) * (1.0 if i == 0 else -1.0))
        blend = np.roll(blend, shift_px, axis=1)
        acc = np.zeros_like(blend)
        for dx in offsets:
            acc += np.roll(blend, dx * sign, axis=1)
        smear = np.clip((acc / len(offsets)) * 1.12, 0, 255).astype(np.uint8)
        out.append(smear)
    return np.stack(out, axis=0)


# ==================== DARK GOTHIC CINEMA LUT (ABYSSAL ICE & MAGMA) ====================

def _build_vignette_mask(h: int, w: int, edge_darken: float = 0.36) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    r2 = nx * nx * 0.85 + ny * ny * 1.05
    vig = 1.0 - edge_darken * np.clip((r2 - 0.25) / 1.15, 0.0, 1.0) ** 1.35
    return vig[:, :, None].astype(np.float32)


def grade_frame_dark_cinema(
    frame: np.ndarray,
    exposure_gamma: float = 1.32,
    vignette: np.ndarray | None = None,
    grain_rng: np.random.Generator | None = None,
    preserve_bright_flash: bool = True,
) -> np.ndarray:
    """Apply Hollywood DI 'Abyssal Ice & Magma' Dark Gothic Cinema LUT to a single RGB uint8 frame.

    - Leaves intentional B&W impact flash frames (mean luma > 185) sharp and bright.
    - Pulls daylight/grey skies & coats down into brooding obsidian storm shadows (bleach-bypass steel slate).
    - Selectively protects & boosts incandescent magma fire (warm orange/crimson) and cryo ice (electric cyan)
      so elemental powers glow fiercely against pitch-dark shadows — matching God Valley / Blizzard CGI look.
    """
    f = frame.astype(np.float32) / 255.0
    luma = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]

    # Do NOT darken intentional high-key impact flash frames!
    if preserve_bright_flash and float(luma.mean()) > 0.72:
        return frame

    r, g, b = f[:, :, 0], f[:, :, 1], f[:, :, 2]

    # 1. Selective elemental masks BEFORE darkening
    # Magma / fire mask: strong warm red-orange excess & glowing brightness
    magma_w = np.clip((r - b) * 2.4 - 0.22, 0.0, 1.0) * np.clip((r - 0.28) * 2.2, 0.0, 1.0)
    # Cryo ice mask: clear cool cyan-blue excess & luminous frost
    ice_w = np.clip((b - r) * 2.6 - 0.14, 0.0, 1.0) * np.clip((b - 0.30) * 2.0, 0.0, 1.0)
    elem_w = np.clip(magma_w + ice_w, 0.0, 1.0)

    # 2. Adaptive Dark Gothic exposure curve (heavier gamma darken on non-elemental sky/rocks/coats)
    eff_gamma = exposure_gamma * (1.0 - 0.42 * elem_w) + 0.92 * (0.42 * elem_w)
    dark = np.power(np.clip(f, 0.0, 1.0), eff_gamma[:, :, None])

    # 3. Deep cinema S-curve toe (crushes washed grey shadows into obsidian blacks while keeping highlight snap)
    dark = np.clip((dark - 0.025) / 0.975, 0.0, 1.0)
    # Smooth film contrast S-curve
    scurve = dark * dark * (3.0 - 2.0 * dark)
    dark = 0.62 * dark + 0.38 * scurve

    # 4. Bleach-bypass desaturated cold steel slate on ambient environment/coats
    dluma = (0.299 * dark[:, :, 0] + 0.587 * dark[:, :, 1] + 0.114 * dark[:, :, 2])[:, :, None]
    # Keep saturation low (0.64) on background/coats, rich (1.18) on magma & cryo glow
    sat = (0.66 + 0.52 * elem_w)[:, :, None]
    graded = dluma + (dark - dluma) * sat

    # 5. Gothic shadow teal-charcoal tint + elemental pop
    shadow_w = np.clip(1.0 - dluma * 2.4, 0.0, 1.0)
    # Cool steel-blue deep shadows
    graded[:, :, 0] *= 0.93 - 0.05 * shadow_w[:, :, 0]
    graded[:, :, 1] *= 0.96 - 0.02 * shadow_w[:, :, 0]
    graded[:, :, 2] *= 1.03 + 0.04 * shadow_w[:, :, 0]

    # Selective blazing magma boost & glowing cryo ice boost
    graded[:, :, 0] += magma_w * 0.16
    graded[:, :, 1] += magma_w * 0.045 + ice_w * 0.06
    graded[:, :, 2] += ice_w * 0.14 - magma_w * 0.04

    # 6. Cinema vignette
    if vignette is not None:
        graded *= vignette

    # 7. Subtle organic 35mm film grain (unifies cross-model textures)
    if grain_rng is not None:
        noise = grain_rng.normal(0.0, 0.009, size=(frame.shape[0], frame.shape[1], 1)).astype(np.float32)
        graded += noise

    return np.clip(graded * 255.0, 0.0, 255.0).astype(np.uint8)


def apply_dark_cinema_lut(
    frames: np.ndarray,
    target_midtone: float = 0.24,
    edge_darken: float = 0.38,
    seed: int = 77,
) -> np.ndarray:
    """Auto-calibrated per-shot Dark Gothic Cinema LUT.

    Measures the clip's median ambient luminance so bright daylight shots (like C02/C07) get pulled
    deeply into brooding storm darkness while already-dark shots (like S01 Sengoku) receive only a
    gentle cohesive shadow polish — guaranteeing consistent dark cinema density across every cut!
    """
    if len(frames) == 0:
        return frames
    sample_idx = np.linspace(0, len(frames) - 1, min(8, len(frames))).astype(int)
    samp = frames[sample_idx].astype(np.float32) / 255.0
    luma_med = float(np.median(0.299 * samp[..., 0] + 0.587 * samp[..., 1] + 0.114 * samp[..., 2]))
    # Compute exposure gamma needed to pull median toward dark cinema target_midtone (~0.24 = ~61/255)
    # Clamp gamma cleanly in [1.06, 1.54] so faces stay legible while bright daylight skies go brooding storm-dark!
    if luma_med > 0.08:
        raw_gamma = math.log(max(target_midtone, 0.16)) / math.log(min(max(luma_med, 0.12), 0.85))
    else:
        raw_gamma = 1.06
    gamma = float(np.clip(raw_gamma, 1.06, 1.54))

    h, w, _ = frames.shape[1], frames.shape[2], frames.shape[3]
    vig = _build_vignette_mask(h, w, edge_darken=edge_darken)
    rng = np.random.default_rng(seed)

    out = np.empty_like(frames)
    for i in range(len(frames)):
        out[i] = grade_frame_dark_cinema(frames[i], exposure_gamma=gamma, vignette=vig, grain_rng=rng)
    return out


# ==================== 48kHz HIGH-IMPACT COMBAT AUDIO ENGINE ====================

def _fft_lp(x: np.ndarray, hz: float) -> np.ndarray:
    f = np.fft.rfftfreq(len(x), d=1.0 / SR)
    return np.fft.irfft(np.fft.rfft(x) * (1.0 / np.sqrt(1.0 + (f / max(hz, 20.0)) ** 4)), n=len(x))


def _fft_bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    f = np.fft.rfftfreq(len(x), d=1.0 / SR)
    H = (1.0 / np.sqrt(1.0 + (lo / np.maximum(f, 1.0)) ** 4)) * (1.0 / np.sqrt(1.0 + (f / hi) ** 4))
    return np.fft.irfft(np.fft.rfft(x) * H, n=len(x))


def _scoop_mud_eq(x: np.ndarray) -> np.ndarray:
    """Scoop 130-340Hz muddiness (-5.5dB) and boost 35-85Hz cinema sub-bass (+4dB) + 2.5kHz presence."""
    f = np.fft.rfftfreq(len(x), d=1.0 / SR)
    X = np.fft.rfft(x)
    # Sub-bass chest punch boost (30-85Hz)
    sub = 1.0 + 0.65 * np.exp(-((f - 54.0) / 26.0) ** 2)
    # Scoop muddy 140-340Hz
    mud = 1.0 - 0.48 * np.exp(-((f - 220.0) / 95.0) ** 2)
    # Crisp ice/blade transient air
    air = 1.0 + 0.25 * np.exp(-((f - 3200.0) / 1400.0) ** 2)
    return np.fft.irfft(X * sub * mud * air, n=len(x))


def synth_hardcore_battle_audio(
    total_s: float,
    impact_times: list[float],
    whip_times: list[float],
    voice_cues: list[tuple[Path, float, float]],  # (wav_path, start_s, gain)
    bpm: float = 152.0,
) -> np.ndarray:
    """Synthesize a high-energy 152 BPM combat bed with 20-90Hz Sub-Drops, 140ms Pre-Impact Audio Vacuums,
    shattering ice/magma transient Foley, and mud-scooped cinema EQ."""
    rng = np.random.default_rng(2026)
    N = int(round(total_s * SR))
    t = np.arange(N, dtype=np.float64) / SR

    # 1. Driving 152 BPM Double-Kick + War-Taiko + Distorted Sub-Bass Rock Ostinato (D minor)
    beat_s = 60.0 / bpm  # 0.3947s per beat
    bed = np.zeros(N, dtype=np.float64)
    # Continuous gritty D1/D2 distorted bass power-riff (50-85Hz chest weight!)
    riff_notes = [36.71, 36.71, 43.65, 36.71, 48.99, 43.65, 36.71, 32.70]  # D1-D1-F1-D1-G1-F1-D1-C1
    f_bass = np.zeros(N, dtype=np.float64)
    for k in range(int(total_s / (beat_s * 2)) + 1):
        a = int(k * beat_s * 2 * SR)
        b = min(N, int((k + 1) * beat_s * 2 * SR))
        f_bass[a:b] = riff_notes[k % len(riff_notes)]
    f_bass = _fft_lp(f_bass, 18.0)
    ph = 2.0 * np.pi * np.cumsum(f_bass) / SR
    # Sub fundamental + grit harmonics
    bass = 0.72 * np.sin(ph) + 0.36 * np.tanh(2.4 * np.sin(2.0 * ph)) + 0.16 * np.tanh(3.0 * np.sin(3.0 * ph))
    # Rhythmic 16th-note pulse gate
    gate = 0.55 + 0.45 * (np.sin(2.0 * np.pi * t / (beat_s * 0.5)) > -0.2)
    bed += _fft_lp(bass * gate, 360.0) * 0.46

    # Punchy rock kick + taiko + snare on every beat
    n_beats = int(total_s / beat_s) + 1
    for b_idx in range(n_beats):
        tb0 = b_idx * beat_s
        i0 = int(tb0 * SR)
        if i0 >= N:
            break
        # Hard punchy kick (120Hz -> 38Hz in 80ms)
        m = min(int(0.28 * SR), N - i0)
        tk = np.arange(m) / SR
        kf = 38.0 + 95.0 * np.exp(-tk * 34.0)
        kick = np.sin(2.0 * np.pi * np.cumsum(kf) / SR) * np.exp(-tk * 10.5)
        bed[i0 : i0 + m] += kick * (0.68 if b_idx % 2 == 0 else 0.50)

        # Metallic war snare on off-beats
        if b_idx % 2 == 1:
            ms = min(int(0.20 * SR), N - i0)
            ts = np.arange(ms) / SR
            snare = _fft_bp(rng.standard_normal(ms), 800.0, 5200.0) * np.exp(-ts * 18.0) * 0.30
            bed[i0 : i0 + ms] += snare

    # 2. Pre-Impact Audio Vacuum ("抽真空静音" -18dB for 140ms BEFORE every major impact!)
    vacuum = np.ones(N, dtype=np.float64)
    for ts in impact_times:
        i_hit = int(ts * SR)
        i_dip = max(0, i_hit - int(0.145 * SR))
        i_ramp = max(0, i_dip - int(0.03 * SR))
        if i_dip < i_hit <= N:
            vacuum[i_ramp:i_dip] = np.minimum(vacuum[i_ramp:i_dip], np.linspace(1.0, 0.14, max(1, i_dip - i_ramp)))
            vacuum[i_dip:i_hit] = np.minimum(vacuum[i_dip:i_hit], 0.14)
    bed *= vacuum

    # 3. Massive 20-90Hz Cinema Sub-Drop + Ice Shatter + Magma Blast on EVERY impact!
    sfx = np.zeros(N, dtype=np.float64)
    for idx, ts in enumerate(impact_times):
        i0 = int(ts * SR)
        # Rising pre-impact air suction whoosh right inside the vacuum window!
        w_len = int(0.14 * SR)
        if i0 - w_len >= 0:
            tw = np.arange(w_len) / SR
            whoosh = _fft_bp(rng.standard_normal(w_len), 500.0, 3800.0) * ((tw / 0.14) ** 2.2) * 0.36
            sfx[i0 - w_len : i0] += whoosh

        # Impact frame detonation: 88Hz -> 28Hz seismic sub-drop + crisp glass/ice shatter + volcanic boom
        m = min(int(1.25 * SR), N - i0)
        if m <= 0:
            continue
        ti = np.arange(m) / SR
        f_drop = 28.0 + 78.0 * np.exp(-ti * 10.0)
        sub_drop = np.sin(2.0 * np.pi * np.cumsum(f_drop) / SR) * np.exp(-ti * 2.9) * 1.15
        crack = _fft_bp(rng.standard_normal(m), 1800.0, 9500.0) * np.exp(-ti * 19.0) * 0.72
        roar = _fft_bp(rng.standard_normal(m), 35.0, 140.0) * np.exp(-ti * 3.8) * 0.65
        sfx[i0 : i0 + m] += sub_drop + crack + roar

    # 4. Whip-Pan directional swoosh SFX
    for ts in whip_times:
        i0 = max(0, int((ts - 0.08) * SR))
        m = min(int(0.24 * SR), N - i0)
        if m > 0:
            tw = np.arange(m) / SR
            env = np.sin(np.pi * tw / (m / SR)) ** 1.4
            sfx[i0 : i0 + m] += _fft_bp(rng.standard_normal(m), 350.0, 3200.0) * env * 0.55

    # Mix score + SFX with mud-scoop + sub-bass cinema EQ
    mix_mono = _scoop_mud_eq(bed + sfx)

    # 5. Layer crisp Japanese battle shouts / effort cues cleanly on top
    voice_bus = np.zeros(N, dtype=np.float64)
    for vp, vstart, vgain in voice_cues:
        if not vp.is_file():
            continue
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(vp), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"
        ])
        vx = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
        # High-pass voice gently at 110Hz so it never muddies the 20-90Hz sub-bass!
        vx = _fft_bp(vx, 120.0, 12000.0)
        i0 = max(0, int(vstart * SR))
        m = min(len(vx), N - i0)
        if m > 0:
            voice_bus[i0 : i0 + m] += vx[:m] * vgain

    # Stereo width on music/SFX + dead-center authoritative vocals
    d_tap = int(0.023 * SR)
    L = mix_mono.copy()
    R = mix_mono.copy()
    if d_tap < N:
        L[d_tap:] += mix_mono[:-d_tap] * 0.16
        R[int(0.037 * SR) :] += mix_mono[: -int(0.037 * SR)] * 0.16
    L += voice_bus
    R += voice_bus

    stereo = np.stack([L, R], axis=1)
    # Gentle fade in/out
    fi, fo = int(0.15 * SR), int(0.35 * SR)
    stereo[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    stereo[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    stereo = np.tanh(stereo * 0.92) * 0.88
    return stereo


def write_broadcast_wav(stereo: np.ndarray, out_wav: Path) -> Path:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_wav = out_wav.with_suffix(".raw.wav")
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    # Loudnorm to exact -14.0 LUFS / -1.0 dBTP
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=9.0",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ])
    raw_wav.unlink(missing_ok=True)
    return out_wav


# ==================== FORENSIC COMBAT TELEMETRY AUDITOR ====================

def measure_combat_metrics(video_path: Path, sample_fps: int = 24) -> dict[str, Any]:
    """Measure real quantitative combat metrics on any video file (used by Studio v7 QA Gate!)."""
    w, h = 240, 135
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(video_path),
        "-vf", f"fps={sample_fps},scale={w}:{h},format=gray",
        "-f", "rawvideo", "-",
    ])
    n = len(raw) // (w * h)
    if n < 4:
        return {"error": "video too short"}
    frames = np.frombuffer(raw[: n * w * h], dtype=np.uint8).reshape((n, h, w)).astype(np.float32)
    diffs = np.mean(np.abs(frames[1:] - frames[:-1]), axis=(1, 2))
    luma = np.mean(frames, axis=(1, 2))
    dluma = np.abs(luma[1:] - luma[:-1])

    f0 = frames[:-1].reshape(n - 1, -1)
    f1 = frames[1:].reshape(n - 1, -1)
    f0c = f0 - f0.mean(axis=1, keepdims=True)
    f1c = f1 - f1.mean(axis=1, keepdims=True)
    corr = np.sum(f0c * f1c, axis=1) / (np.linalg.norm(f0c, axis=1) * np.linalg.norm(f1c, axis=1) + 1e-6)

    cut_frames = [0]
    for i in range(len(diffs)):
        if (corr[i] < 0.55 and diffs[i] > 15.0) or (corr[i] < 0.30 and diffs[i] > 10.0):
            if i + 1 - cut_frames[-1] >= 6:
                cut_frames.append(i + 1)
    cut_frames.append(n)
    shot_durs = [(cut_frames[i + 1] - cut_frames[i]) / sample_fps for i in range(len(cut_frames) - 1)]

    cut_set = set(cut_frames)
    impact_flashes = sum(
        1 for i in range(1, len(dluma) - 1)
        if dluma[i] > 22.0 and all(abs((i + 1) - c) > 1 for c in cut_set)
    )
    # Detect Hit-Stop freeze holds OR micro-jitter hold clusters (sharp diff drop flanked by action)
    hit_stops = 0
    for i in range(3, len(diffs) - 2):
        if diffs[i] < 4.5 and np.mean(diffs[i - 3 : i]) > 10.0 and np.mean(diffs[i + 1 : i + 3]) > 6.5:
            hit_stops += 1

    # Audio 20-90Hz sub-bass energy %
    sub_pct = 0.0
    try:
        araw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(video_path),
            "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-",
        ])
        ax = np.frombuffer(araw, dtype=np.float32)
        seg = SR
        n_seg = max(1, len(ax) // seg)
        psd = np.zeros(seg // 2 + 1, dtype=np.float64)
        win = np.hanning(seg)
        for k in range(n_seg):
            s = ax[k * seg : (k + 1) * seg]
            if len(s) == seg:
                psd += np.abs(np.fft.rfft(s * win)) ** 2
        freqs = np.fft.rfftfreq(seg, d=1.0 / SR)
        sub_pct = round(float(np.sum(psd[(freqs >= 20) & (freqs < 90)]) / (np.sum(psd) + 1e-12) * 100.0), 1)
    except Exception:
        pass

    dur_s = n / sample_fps
    sd = np.array(shot_durs)
    return {
        "duration_s": round(dur_s, 2),
        "total_cuts": len(shot_durs),
        "cuts_per_min": round((len(shot_durs) - 1) / max(dur_s / 60.0, 0.05), 1),
        "shot_dur_median_s": round(float(np.median(sd)), 2),
        "motion_mae_mean": round(float(np.mean(diffs)), 2),
        "motion_mae_p95": round(float(np.percentile(diffs, 95)), 2),
        "high_motion_pct": round(float(np.mean(diffs > 14.0) * 100.0), 1),
        "hit_stop_clusters": hit_stops,
        "impact_flash_events": impact_flashes,
        "sub_bass_20_90hz_pct": sub_pct,
    }
