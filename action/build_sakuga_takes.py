"""Assemble all 57 standalone 1:1 Bilibili-matched 1080p 24fps pure-2D One Piece sakuga shot takes
into film/takes_sakuga/s01-opening.mp4 .. s57-canyon.mp4:
  - Exact 1.00x real-time 24fps -> 60fps cinema cadence (n24 = max(2, round(length_60 * 24 / 60)))
    across ALL 57 shots (zero 2.5x hyper-skipping, zero 7fps slow-mo freeze-stretching, zero mid-shot splices).
  - Hardware Apple Silicon VideoToolbox optical-flow deshuttering (build/deshutter) to eliminate
    on-2s / on-3s stagnant holds inside 24fps clips.
  - Gentle per-shot RGB mean/std color calibration matched directly to reference/BV1MBmdzrEgv.mp4.
"""
import json
import os
from pathlib import Path
import subprocess as sp
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

SRC_TAKES = ROOT / 'film' / 'takes'
DST_TAKES = ROOT / 'film' / 'takes_sakuga'
CLIPS_V5 = ROOT / 'build' / 'v5' / 'clips'
CLIPS_V6 = ROOT / 'build' / 'v6' / 'clips'
CLIPS_V7 = ROOT / 'build' / 'v7' / 'clips'
REF_STATS = ROOT / 'build' / 'v7' / 'ref_color_stats.json'
DESHUTTER = ROOT / 'build' / 'deshutter'
HOLDS_OUT = ROOT / 'build' / 'v5' / 'holds_sakuga.csv'
W, H, FPS = 1920, 1080, 24


def decode_bgra(path: Path, vf_extra: str = '') -> np.ndarray:
    vf = f'{vf_extra + "," if vf_extra else ""}scale={W}:{H}:flags=lanczos,format=bgra'
    raw = sp.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
        '-vf', vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', 'pipe:1',
    ])
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 4)


def deshutter_segment(clip: np.ndarray, start: int, stop: int, out_count: int) -> np.ndarray:
    stop = min(stop, len(clip))
    start = max(0, min(start, stop - 1))
    sub = np.ascontiguousarray(clip[start:stop])
    in_count = len(sub)
    assert in_count >= 1 and out_count >= 1
    if in_count == 1 or out_count == 1:
        return np.repeat(sub[:1], out_count, axis=0)
    proc = sp.Popen(
        [str(DESHUTTER), str(W), str(H), str(in_count), str(out_count)],
        stdin=sp.PIPE, stdout=sp.PIPE,
    )
    raw_out, _ = proc.communicate(sub.tobytes())
    if proc.returncode != 0:
        raise RuntimeError(f'deshutter failed ({in_count} -> {out_count})')
    return np.frombuffer(raw_out, dtype=np.uint8).reshape(out_count, H, W, 4)


def calibrate_bgra_to_ref(frames_bgra: np.ndarray, ref_stat: dict | None, blend: float = 0.52) -> np.ndarray:
    """Gentle affine RGB mean/std calibration toward reference/BV1MBmdzrEgv.mp4[shot]
    so cyan/crimson balance and exposure match 1:1 without clipping or Posterization."""
    if not ref_stat:
        return frames_bgra
    out = frames_bgra.copy()
    # Subsample every 2nd frame & 4x4 pixel grid for instant stats
    sample_bgr = out[::max(1, len(out) // 16), ::4, ::4, :3].astype(np.float32)
    cur_mean_bgr = sample_bgr.mean(axis=(0, 1, 2))
    cur_std_bgr = np.maximum(sample_bgr.std(axis=(0, 1, 2)), 8.0)

    # ref_stat stores RGB -> convert to BGR order
    ref_mean_rgb = ref_stat['mean_rgb']
    ref_std_rgb = ref_stat['std_rgb']
    tgt_mean_bgr = np.array([ref_mean_rgb[2], ref_mean_rgb[1], ref_mean_rgb[0]], dtype=np.float32)
    tgt_std_bgr = np.array([ref_std_rgb[2], ref_std_rgb[1], ref_std_rgb[0]], dtype=np.float32)

    raw_gain = np.clip(tgt_std_bgr / cur_std_bgr, 0.84, 1.18)
    gain = 1.0 + blend * (raw_gain - 1.0)
    raw_shift = np.clip(tgt_mean_bgr - cur_mean_bgr * gain, -20.0, 20.0)
    shift = blend * raw_shift

    bgr = out[:, :, :, :3].astype(np.float32)
    bgr = np.clip(bgr * gain.reshape(1, 1, 1, 3) + shift.reshape(1, 1, 1, 3), 0.0, 255.0)
    out[:, :, :, :3] = np.rint(bgr).astype(np.uint8)
    return out


def encode_mp4(frames_bgra: np.ndarray, dst: Path):
    assert frames_bgra.ndim == 4 and frames_bgra.shape[1:] == (H, W, 4), frames_bgra.shape
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix('.tmp.mp4')
    proc = sp.Popen([
        'ffmpeg', '-nostdin', '-v', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-framerate', str(FPS),
        '-i', 'pipe:0',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p',
        '-g', '24', '-video_track_timescale', '24000',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-movflags', '+faststart', str(tmp),
    ], stdin=sp.PIPE)
    assert proc.stdin is not None
    proc.stdin.write(frames_bgra.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f'Failed encoding {dst}')
    tmp.replace(dst)


def resolve_clip(kind: str, name: str) -> tuple[Path, str]:
    if kind == 'orig':
        return SRC_TAKES / f'{name}.mp4', ''
    if kind == 'v5':
        return CLIPS_V5 / f'{name}.mp4', ''
    if kind == 'v6':
        return CLIPS_V6 / f'{name}.mp4', ''
    if kind == 'v6_zoom':
        # 1.72x close-up crop centered on translucent cyan Ice Ball (cx=0.545, cy=0.449) to match s22_prison 1:1
        cw, ch = int(round(W / 1.72)), int(round(H / 1.72))
        cx = max(0, min(W - cw, int(round(0.545 * W - cw / 2))))
        cy = max(0, min(H - ch, int(round(0.449 * H - ch / 2))))
        return CLIPS_V6 / f'{name}.mp4', f'crop={cw}:{ch}:{cx}:{cy}'
    if kind == 'v7':
        return CLIPS_V7 / f'{name}.mp4', ''
    raise ValueError(f'Unknown clip kind {kind}:{name}')


# Exact 1:1 Bilibili-matched 57-shot manifest:
# shot_key -> (kind, clip_name, in_start_24, in_stop_24)
SHOT_SOURCES = {
    's01-opening':   ('v7',      'v7_s01_opening',    2,  15),
    's02-seal':      ('v7',      'v7_s02_seal',       4,  39),
    's03-strike':    ('v7',      'v7_s03_strike',     4,  28),
    's04-bastion':   ('v7',      'v7_s04_bastion',    4,  28),
    's05-rise':      ('v7',      'v7_s05_rise',       4,  46),
    's06-dive':      ('v5',      'vidu_art31b_dive',  6,  36),
    's07-rain':      ('v5',      'vidu_art31b_dive', 72, 106),
    's08-dodge':     ('v7',      'v7_s08_dodge',      4,  46),
    's09-block':     ('v7',      'v7_s09_block',      4,  24),
    's10-kick':      ('v7',      'v7_s10_kick',       4,  34),
    's11-launch':    ('v7',      'v7_s11_launch',     4,  44),
    's12-meteor':    ('v7',      'v7_s12_meteor',     4,  68),
    's13-fall':      ('v7',      'v7_s13_fall',       4,  46),
    's14-splash':    ('v7',      'v7_s14_splash',     4,  40),
    's15-sink':      ('v7',      'v7_s15_sink',       4,  28),
    's16-surge':     ('orig',    'art05a',           73, 102),
    's17-under':     ('v6',      'v6_under',          8,  60),
    's18-shelf':     ('v6',      'v6_shelf',         12,  54),
    's19-lances':    ('v7',      'v7_s19_lances',     4,  40),
    's20-breach':    ('v7',      'v7_s20_breach',     4,  42),
    's21-lock':      ('v7',      'v7_s21_lock',       4,  46),
    's22-prison':    ('v6_zoom', 'v6_prison',         4,  29),
    's23-orb':       ('v7',      'v7_s23_orb',        4,  60),
    's24-beast':     ('v6',      'v6_beast',          6,  62),
    's25-summon':    ('v5',      'vidu_art08a_summon',24, 60),
    's26-bird':      ('v6',      'v6_bird',           6,  40),
    's27-maw':       ('v6',      'v6_maw',           24,  54),
    's28-collision': ('v6',      'v6_collision',      8,  60),
    's29-meet':      ('v7',      'v7_s29_meet',       3,  18),
    's30-grip':      ('v7',      'v7_s30_grip',       4,  32),
    's31-knuckle':   ('v7',      'v7_s31_knuckle',    4,  37),
    's32-visor':     ('v7',      'v7_s32_visor',      3,  14),
    's33-retreat':   ('v7',      'v7_s33_retreat',    3,  21),
    's34-charge':    ('v7',      'v7_s34_charge',     3,  22),
    's35-blast':     ('v7',      'v7_s35_blast',      4,  28),
    's36-wake':      ('v7',      'v7_s36_wake',       4,  45),
    's37-tunnel':    ('orig',    'art25b',           10,  66),
    's38-melt':      ('v7',      'v7_s38_melt',       4,  28),
    's39-run':       ('v7',      'v7_s39_run',        4,  37),
    's40-volley':    ('v7',      'v7_s40_volley',     4,  42),
    's41-evade':     ('v7',      'v7_s41_evade',      4,  37),
    's42-ram':       ('v7',      'v7_s42_ram',        4,  48),
    's43-rift':      ('v6',      'v6_rift',           8,  92),
    's44-wings':     ('v7',      'v7_s44_wings',      4,  50),
    's45-soar':      ('v6',      'v6_soar',          12,  46),
    's46-howl':      ('v7',      'v7_s46_howl',       4,  52),
    's47-hunt':      ('v7',      'v7_s47_hunt',       4,  36),
    's48-spray':     ('v7',      'v7_s48_spray',      4,  29),
    's49-bite':      ('v6',      'v6_clash',          6,  40),
    's50-beak':      ('v7',      'v7_s50_beak',       4,  27),
    's51-shatter':   ('v6',      'v6_clash',         44,  88),
    's52-giant':     ('orig',    'art22b',           12,  70),
    's53-pressure':  ('orig',    'art17a',           50,  79),
    's54-shadow':    ('v7',      'v7_s54_shadow',     4,  36),
    's55-chase':     ('v7',      'v7_s55_chase',      4,  28),
    's56-sprint':    ('v7',      'v7_s56_sprint',     4,  28),
    's57-canyon':    ('orig',    'art23b',           44,  96),
}


def build_all():
    assert DESHUTTER.is_file(), f'Missing {DESHUTTER} — run make build/deshutter'
    DST_TAKES.mkdir(parents=True, exist_ok=True)
    HOLDS_OUT.parent.mkdir(parents=True, exist_ok=True)

    os.environ['STRAIT_RETAKE'] = '5'
    from produce import schedule
    from edit import timeline, validate
    from cadence import changes, export_holds

    ref_stats = json.loads(REF_STATS.read_text()) if REF_STATS.is_file() else {}
    shots = [s for s in schedule('strait') if s['scene'] != 'black']
    assert len(shots) == 57, len(shots)

    cache: dict[str, np.ndarray] = {}
    for idx, s in enumerate(shots, 1):
        slug = s['scene']
        length_60 = s['end'] - s['first']
        n24 = max(2, round(length_60 * 24 / 60))
        shot_key = f's{idx:02d}-{slug}'
        assert shot_key in SHOT_SOURCES, f'Missing recipe for {shot_key}'
        kind, clip_name, a, b = SHOT_SOURCES[shot_key]
        p, vf_extra = resolve_clip(kind, clip_name)
        assert p.is_file(), f'Missing source clip {p} for {shot_key}'

        ckey = f'{kind}:{clip_name}:{vf_extra}'
        if ckey not in cache:
            cache.clear()
            cache[ckey] = decode_bgra(p, vf_extra)

        deshuttered = deshutter_segment(cache[ckey], a, b, n24)
        # Apply gentle color calibration toward BV1MBmdzrEgv.mp4 (lighter blend on orig plates)
        blend = 0.28 if kind == 'orig' else 0.52
        calibrated = calibrate_bgra_to_ref(deshuttered, ref_stats.get(shot_key), blend=blend)
        encode_mp4(calibrated, DST_TAKES / f'{shot_key}.mp4')
        print(f'[{idx:02d}/57] {shot_key:14s} <- {clip_name:18s}[{a:3d}:{b:3d}] -> {n24:2d}f @ 24fps ({length_60:3d}f @ 60fps)', flush=True)

    rows = timeline('strait')
    info = validate(rows, DST_TAKES)
    print(f'Validated {len(info)} standalone 1:1 shot takes across {len(rows)} timeline frames!', flush=True)

    # Export ONLY extreme full-screen flash cuts (exposure >= 36) within a shot
    # so 60fps VideoToolbox optical flow runs uninterrupted across 100% of continuous motion!
    holds = []
    for tag in sorted(info):
        metrics = changes(DST_TAKES / f'{tag}.mp4')
        for i, (delta, coarse, exposure) in enumerate(metrics, 1):
            if exposure >= 36:
                holds.append([tag, i, 'abrupt'])
    export_holds(holds, HOLDS_OUT)
    print(f'Exported {len(holds)} flash guards -> {HOLDS_OUT}', flush=True)


if __name__ == '__main__':
    build_all()
