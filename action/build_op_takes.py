"""Assemble film/takes_op/ by replacing only the 7 character-bearing 2D segments
with our custom One Piece Admiral Aokiji & Akainu anime plates (1920x1080 @ 24fps),
while symlinking all untouched creature/tint/background takes from film/takes/.
"""
from pathlib import Path
import json
import math
import subprocess as sp
import sys

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC_TAKES = ROOT / 'film' / 'takes'
DST_TAKES = ROOT / 'film' / 'takes_op'
BRAIN = Path('/Users/apple/.gemini/antigravity-cli/brain/e76c2358-e256-428f-ad24-21f4744d058a')
PLATES_DIR = ROOT / 'build' / 'v4' / 'plates'
W, H = 1920, 1080
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']

PLATE_SOURCES = {
    'art01a_clash': BRAIN / 'op_art01a_clash_v2_1797731158923.jpg',
    'art01a_shore': BRAIN / 'op_art01a_shore_1797731168838.jpg',
    'art03a_parry': BRAIN / 'op_art03a_parry_1797731124504.jpg',
    'art08a_summon': BRAIN / 'op_art08a_summon_1797731167999.jpg',
    'art09a_bg': BRAIN / 'op_art09a_bg_clean_1797731181320.jpg',
    'art09a_punch': BRAIN / 'op_art09a_punch_1797731153656.jpg',
    'art10a_face': BRAIN / 'op_art10a_face_1797731135612.jpg',
    'art10a_thrust': BRAIN / 'op_art10a_thrust_v3_1797731172173.jpg',
    'art15a_charge': BRAIN / 'op_art15a_charge_1797731149088.jpg',
    'art15a_vortex': BRAIN / 'op_art15a_vortex_1797731158007.jpg',
    'art26b_runner': BRAIN / 'op_art26b_runner_v2_1797731202539.jpg',
}


def load_rgb(path):
    raw = sp.check_output([
        *FF, '-i', str(path),
        '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
        '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-',
    ])
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)


def read_video_frames(path):
    probe = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,nb_frames,r_frame_rate', '-of', 'json', str(path),
    ]))['streams'][0]
    n = int(probe['nb_frames'])
    raw = sp.check_output([*FF, '-i', str(path), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    arr = np.frombuffer(raw, np.uint8).reshape(n, H, W, 3).copy()
    return arr


def write_video_frames(path, frames):
    tmp = path.with_suffix('.tmp.mp4')
    cmd = [
        *FF, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', '24', '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
        '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-an',
        str(tmp),
    ]
    sp.run(cmd, input=frames.astype(np.uint8).tobytes(), check=True)
    tmp.replace(path)


def warp(img, scale=1.0, dx=0.0, dy=0.0, cx=0.5, cy=0.5):
    """Subpixel bilinear zoom & pan around (cx, cy) in normalized coordinates."""
    if abs(scale - 1.0) < 1e-4 and abs(dx) < 1e-4 and abs(dy) < 1e-4:
        return img
    ys = (np.arange(H, dtype=np.float32) - cy * H) / scale + (cy - dy) * H
    xs = (np.arange(W, dtype=np.float32) - cx * W) / scale + (cx - dx) * W
    ys = np.clip(ys, 0, H - 1.001)
    xs = np.clip(xs, 0, W - 1.001)
    y0 = np.floor(ys).astype(np.int32)
    x0 = np.floor(xs).astype(np.int32)
    wy = (ys - y0)[:, None, None]
    wx = (xs - x0)[None, :, None]
    a = img[y0][:, x0]
    b = img[y0][:, x0 + 1]
    c = img[y0 + 1][:, x0]
    d = img[y0 + 1][:, x0 + 1]
    return (a * (1 - wx) + b * wx) * (1 - wy) + (c * (1 - wx) + d * wx) * wy


def save_png(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    sp.run(
        [*FF, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-', '-frames:v', '1', str(path)],
        input=np.clip(img, 0, 255).astype(np.uint8).tobytes(),
        check=True,
    )


def build():
    DST_TAKES.mkdir(parents=True, exist_ok=True)
    PLATES_DIR.mkdir(parents=True, exist_ok=True)

    # Load and archive exact 1920x1080 PNG copies of our 11 plates
    plates = {}
    for key, src in PLATE_SOURCES.items():
        assert src.is_file(), f'Missing plate {src}'
        img = load_rgb(src)
        save_png(img, PLATES_DIR / f'op_{key}.png')
        plates[key] = img

    # Symlink all untouched takes
    modified = {'art01a', 'art03a', 'art08a', 'art09a', 'art10a', 'art15a', 'art26b'}
    for mp4 in sorted(SRC_TAKES.glob('*.mp4')):
        if mp4.stem in modified:
            continue
        dst = DST_TAKES / mp4.name
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(mp4.resolve())

    # 1. art01a: frames 0..16 clash + frame 75 shore backdrop
    arr = read_video_frames(SRC_TAKES / 'art01a.mp4')
    for i in range(0, 17):
        u = i / 16.0
        tremor = 0.0025 * math.sin(i * 2.4)
        arr[i] = np.clip(warp(plates['art01a_clash'], scale=1.0 + 0.045 * u, dx=tremor, dy=0.003 * u, cx=0.49, cy=0.42), 0, 255)
    arr[75] = np.clip(plates['art01a_shore'], 0, 255)
    write_video_frames(DST_TAKES / 'art01a.mp4', arr)
    print('Built takes_op/art01a.mp4')

    # 2. art03a: frames 47..53 parry face-off
    arr = read_video_frames(SRC_TAKES / 'art03a.mp4')
    for i in range(47, 54):
        u = (i - 47) / 6.0
        # Slight approach motion as Aokiji & Akainu square off before clash
        arr[i] = np.clip(warp(plates['art03a_parry'], scale=1.0 + 0.032 * u, dx=-0.010 * (1.0 - u), dy=0.0, cx=0.52, cy=0.45), 0, 255)
    write_video_frames(DST_TAKES / 'art03a.mp4', arr)
    print('Built takes_op/art03a.mp4')

    # 3. art08a: frames 51..77 Aokiji summoning Pheasant Beak
    arr = read_video_frames(SRC_TAKES / 'art08a.mp4')
    for i in range(51, 78):
        u = (i - 51) / 26.0
        pulse = 1.0 + 0.035 * math.sin(u * math.pi * 3.0)
        frame = warp(plates['art08a_summon'], scale=1.0 + 0.055 * u, dx=0.006 * u, dy=-0.004 * u, cx=0.56, cy=0.42)
        arr[i] = np.clip(frame * pulse, 0, 255)
    write_video_frames(DST_TAKES / 'art08a.mp4', arr)
    print('Built takes_op/art08a.mp4')

    # 4. art09a: frames 82..87 Aokiji dodge BG + frames 88..97 Akainu horizontal punch
    arr = read_video_frames(SRC_TAKES / 'art09a.mp4')
    for i in range(82, 88):
        u = (i - 82) / 5.0
        arr[i] = np.clip(warp(plates['art09a_bg'], scale=1.0 + 0.025 * u, cx=0.35, cy=0.42), 0, 255)
    for i in range(88, min(len(arr), 98)):
        u = (i - 88) / 8.0
        lunge = 0.035 * (1.0 - min(1.0, u * 2.2))
        arr[i] = np.clip(warp(plates['art09a_punch'], scale=1.02 + 0.045 * u, dx=lunge, cx=0.45, cy=0.44), 0, 255)
    write_video_frames(DST_TAKES / 'art09a.mp4', arr)
    print('Built takes_op/art09a.mp4')

    # 5. art10a: frames 88..93 Aokiji face close-up + frames 94..97 Ice Glove thrust
    arr = read_video_frames(SRC_TAKES / 'art10a.mp4')
    for i in range(88, 94):
        u = (i - 88) / 5.0
        arr[i] = np.clip(warp(plates['art10a_face'], scale=1.0 + 0.065 * u, dx=-0.008 * u, cy=0.42), 0, 255)
    for i in range(94, min(len(arr), 98)):
        u = (i - 94) / 3.0
        arr[i] = np.clip(warp(plates['art10a_thrust'], scale=1.0 + 0.075 * u, dx=0.012 * u, cx=0.42, cy=0.48), 0, 255)
    write_video_frames(DST_TAKES / 'art10a.mp4', arr)
    print('Built takes_op/art10a.mp4')

    # 6. art15a: frames 53..59 Akainu charge, 60..64 blend -> vortex, 65..71 vortex zoom
    arr = read_video_frames(SRC_TAKES / 'art15a.mp4')
    for i in range(53, 60):
        u = (i - 53) / 6.0
        arr[i] = np.clip(warp(plates['art15a_charge'], scale=1.0 + 0.04 * u, cx=0.55, cy=0.48), 0, 255)
    for i in range(60, 65):
        u = (i - 59) / 6.0
        a = warp(plates['art15a_charge'], scale=1.04 + 0.03 * u, cx=0.52, cy=0.48)
        b = warp(plates['art15a_vortex'], scale=1.0 + 0.02 * u, cx=0.45, cy=0.48)
        arr[i] = np.clip((1.0 - u) * a + u * b, 0, 255)
    for i in range(65, 72):
        u = (i - 65) / 6.0
        arr[i] = np.clip(warp(plates['art15a_vortex'], scale=1.02 + 0.09 * u, dx=0.015 * u, cx=0.38, cy=0.46), 0, 255)
    write_video_frames(DST_TAKES / 'art15a.mp4', arr)
    print('Built takes_op/art15a.mp4')

    # 7. art26b: frames 32..65 Aokiji running under giant magma fist
    arr = read_video_frames(SRC_TAKES / 'art26b.mp4')
    for i in range(32, min(len(arr), 66)):
        u = (i - 32) / 32.0
        bob = 0.005 * abs(math.sin(i * 1.15))
        arr[i] = np.clip(warp(plates['art26b_runner'], scale=0.95 + 0.14 * u, dy=-bob, cx=0.50, cy=0.72), 0, 255)
    write_video_frames(DST_TAKES / 'art26b.mp4', arr)
    print('Built takes_op/art26b.mp4')

    print('ALL film/takes_op/ READY!')


if __name__ == '__main__':
    build()
