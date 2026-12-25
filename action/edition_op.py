"""Assemble, encode, and audit the One Piece Admiral Edition (Aokiji vs Akainu
with official Japanese voice acting & official Japanese/Chinese subtitles).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from produce import inspect
from screening import packets
from dub import optional_subtitles, picture_duration
from remix import video_hash

OUT = ROOT / 'out'
W = ROOT / 'build' / 'v4'
CLEAN = W / 'picture.mp4'
ARCHIVE = OUT / 'Strait_OP_JP.mp4'
PORTABLE = OUT / 'Strait_OP_JP_HEVC.mp4'
POSTER = OUT / 'strait-op-poster.jpg'
RATE, STEP = 48000, 800
N = 4551 * STEP
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']

AUDIO_TRACKS = [
    ('jpn', '日语 · 原片官方原声母带（子安武人 / 立木文彦）'),
    ('zxx', '原片配乐与音效 · 无对白'),
    ('zxx', '合成管弦乐与拟音 · 备查轨'),
]
SUB_TRACKS = [
    ('zho', '简体中文'),
    ('jpn', '日本語'),
]


def sha(path):
    with path.open('rb') as h:
        return hashlib.file_digest(h, 'sha256').hexdigest()


def read_audio(path, stream='0:a:0'):
    raw = sp.check_output([*FF, '-i', str(path), '-map', stream, '-ar', str(RATE), '-ac', '2', '-f', 'f32le', '-'])
    return np.frombuffer(raw, '<f4').reshape(-1, 2)[:N]


def corr(x, y):
    x = x.astype('d').ravel()
    y = y.astype('d').ravel()
    return float((x @ y) / np.sqrt((x @ x) * (y @ y)))


def meter(path, stream='0:a:0'):
    data = sp.run(
        ['ffmpeg', '-hide_banner', '-nostdin', '-i', str(path), '-map', stream, '-af', 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'],
        stderr=sp.PIPE,
        check=True,
    ).stderr.decode().split('Summary:')[-1]
    return {
        k: float(re.search(r'\b' + label + r':\s+([-0-9.]+)', data)[1])
        for k, label in [('LUFS', 'I'), ('LRA', 'LRA'), ('dBTP', 'Peak')]
    }


def labels():
    args = []
    for kind, tracks in [('a', AUDIO_TRACKS), ('s', SUB_TRACKS)]:
        for i, (lang, title) in enumerate(tracks):
            args += [
                f'-metadata:s:{kind}:{i}', 'language=' + lang,
                f'-metadata:s:{kind}:{i}', 'handler_name=' + title,
                f'-disposition:{kind}:{i}', 'default' if (kind == 'a' and i == 0) else '0',
            ]
    return args + [
        '-metadata', 'title=庞克哈萨德 · 青雉对赤犬（官方原声配音版）',
        '-metadata', 'comment=Admiral Aokiji (Kuzan) vs Admiral Akainu (Sakazuki) with official Japanese voices. Contains rapid flashes.',
        '-video_track_timescale', '16000',
        '-movie_timescale', '7056000',
        '-movflags', '+faststart',
    ]


def mux_master(picture=CLEAN):
    assert picture.is_file(), f'Missing rendered picture {picture}'
    tmp = W / ('joined-' + ARCHIVE.name)
    vf_bsf = picture_duration() + ',h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'
    cmd = [
        *FF,
        '-i', str(picture),
        '-i', str(OUT / 'Strait_JP_v4.wav'),
        '-i', str(OUT / 'Strait_RefAudio_v4.wav'),
        '-i', str(OUT / 'audio' / 'Strait_v3_ME.flac'),
        '-i', str(OUT / 'Strait_OP.zh.srt'),
        '-i', str(OUT / 'Strait_OP.ja.srt'),
        '-map', '0:v:0',
        '-map', '1:a:0',
        '-map', '2:a:0',
        '-map', '3:a:0',
        '-map', '4:s:0',
        '-map', '5:s:0',
        '-map_metadata', '-1', '-map_chapters', '-1',
        '-c:v', 'copy',
        '-c:a:0', 'aac', '-b:a:0', '256k', '-ar', str(RATE),
        '-c:a:1', 'aac', '-b:a:1', '256k', '-ar', str(RATE),
        '-c:a:2', 'aac', '-b:a:2', '256k', '-ar', str(RATE),
        '-c:s', 'mov_text',
        '-bsf:v', vf_bsf,
        '-color_primaries:v', 'bt709', '-color_trc:v', 'bt709', '-colorspace:v', 'bt709',
        *labels(),
        str(tmp),
    ]
    sp.run(cmd, check=True)
    optional_subtitles(tmp)
    assert video_hash(tmp) == video_hash(picture) and packets(tmp, 'v') == packets(picture, 'v')
    tmp.replace(ARCHIVE)
    print(f'{ARCHIVE.name} ready ({ARCHIVE.stat().st_size:,} bytes)', flush=True)


def encode_hevc(preset='fast'):
    assert ARCHIVE.is_file()
    tmp = W / ('joined-' + PORTABLE.name)
    with tempfile.TemporaryDirectory(dir=W, prefix='x265-op-') as folder:
        bitstream = Path(folder) / 'video.mp4'
        knobs = 'pools=6:frame-threads=3:log-level=error:colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=240:min-keyint=240:scenecut=0:open-gop=0:aq-mode=3:aq-strength=0.87'
        sp.run([
            *FF, '-threads', '6', '-i', str(ARCHIVE), '-map', '0:v:0', '-an',
            '-c:v', 'libx265', '-tune', 'animation', '-preset', preset, '-crf', '18',
            '-pix_fmt', 'yuv420p',
            '-color_primaries', 'bt709', '-colorspace', 'bt709', '-color_trc', 'bt709',
            '-x265-params', knobs, '-fps_mode', 'passthrough', '-tag:v', 'hvc1',
            '-video_track_timescale', '16000', '-movie_timescale', '7056000',
            str(bitstream),
        ], check=True)
        cmd = [
            *FF,
            '-i', str(bitstream),
            '-i', str(ARCHIVE),
            '-map', '0:v:0', '-map', '1:a', '-map', '1:s',
            '-map_metadata', '-1', '-map_chapters', '-1',
            '-c', 'copy', '-tag:v', 'hvc1',
            '-bsf:v', picture_duration(),
            '-color_primaries:v', 'bt709', '-color_trc:v', 'bt709', '-colorspace:v', 'bt709',
            *labels(),
            str(tmp),
        ]
        sp.run(cmd, check=True)
        optional_subtitles(tmp)
        tmp.replace(PORTABLE)
        print(f'{PORTABLE.name} ready ({PORTABLE.stat().st_size:,} bytes)', flush=True)


def make_poster():
    # Iconic Aokiji vs Akainu waist-up ice-vs-magma face-off before towering glacier (frame 538)
    sp.run([
        *FF, '-i', str(ARCHIVE),
        '-vf', "select='eq(n,538)'",
        '-frames:v', '1', '-q:v', '2', str(POSTER),
    ], check=True)
    # Build 58-shot thumbnail board for the interactive screening room
    from produce import schedule
    shots = schedule('strait')
    choices = {'opening': 11, 'seal': 65, 'kick': 622, 'meteor': 805, 'under': 1208, 'blast': 2478,
               'beak': 3726, 'pressure': 4011, 'shadow': 4060, 'canyon': 4286}
    landmarks = [choices.get(s['scene'], (s['first'] + s['end'] - 1) // 2) for s in shots]
    filters = 'select=' + '+'.join(f'eq(n\\,{f})' for f in landmarks)
    rows = (len(shots) + 4) // 5
    sp.run([
        *FF, '-threads', '4', '-i', str(ARCHIVE),
        '-vf', filters + f',scale=352:200:flags=lanczos,tile=5x{rows}',
        '-frames:v', '1', '-q:v', '2', str(OUT / 'strait-op-board.jpg'),
    ], check=True)
    print(f'{POSTER.name} & strait-op-board.jpg updated', flush=True)


def make_comparison_sheet():
    frames = [12, 31, 542, 622, 1497, 1888, 2212, 2348, 2410, 3196, 3450, 4065]
    expr = '+'.join(f'eq(n,{f})' for f in frames)
    for tag, src in [('ref', ROOT / 'reference' / 'BV1MBmdzrEgv.mp4'), ('v4', ARCHIVE)]:
        sp.run([
            *FF, '-i', str(src),
            '-vf', f"select='{expr}',scale=480:-1,tile=4x3",
            '-frames:v', '1', '-q:v', '3', str(W / f'sheet_{tag}.jpg'),
        ], check=True)
    sp.run([
        *FF, '-i', str(W / 'sheet_ref.jpg'), '-i', str(W / 'sheet_v4.jpg'),
        '-filter_complex', 'vstack', '-q:v', '3', str(W / 'compare_ref_vs_v4.jpg'),
    ], check=True)
    print('Comparison sheet -> build/v4/compare_ref_vs_v4.jpg', flush=True)


def verify(path, hevc=False):
    s = inspect(path)
    v = s[0]
    assert [x['codec_type'] for x in s] == ['video'] + ['audio'] * 3 + ['subtitle'] * 2
    assert (v['width'], v['height'], v['time_base'], v['duration_ts']) == (1902, 1080, '1/16000', 1213600)
    assert v['codec_name'] == ('hevc' if hevc else 'h264')
    assert v['pix_fmt'] == 'yuv420p' and v['color_space'] == 'bt709' and v['color_transfer'] == 'bt709'
    assert v['r_frame_rate'] == '60/1' and v['nb_frames'] == '4551' and v['start_pts'] == 0
    pts = packets(path, 'v')
    assert [x for x, _ in pts] == [round(i * 16000 / 60) for i in range(4551)]
    # Full decode integrity check
    sp.run([*FF, '-i', str(path), '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], check=True)
    # Check picture frame luma sanity
    pix = sp.check_output([*FF, '-i', str(path), '-map', '0:v:0', '-vf', 'scale=124:70:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'])
    frames = np.frombuffer(pix, 'u1').reshape(-1, 70, 124)
    assert len(frames) == 4551
    peak = frames.max((1, 2))
    assert peak[4314:].max() <= 4
    assert not np.any(peak[0:4308] < 4)
    # Audio correlation & loudness
    a0 = read_audio(path, '0:a:0')
    ref0 = read_audio(OUT / 'Strait_JP_v4.wav')
    c0 = corr(ref0, a0)
    loud0 = meter(path, '0:a:0')
    assert c0 > 0.99 and -15.5 < loud0['LUFS'] < -13.0 and loud0['dBTP'] <= -1.0, (c0, loud0)
    return {
        'file': path.name,
        'bytes': path.stat().st_size,
        'sha256': sha(path),
        'codec': v['codec_name'],
        'resolution': f"{v['width']}x{v['height']}",
        'fps': v['r_frame_rate'],
        'frames': int(v['nb_frames']),
        'seconds': 75.85,
        'audio_tracks': [t['tags']['handler_name'] for t in s[1:4]],
        'subtitles': [t['tags']['language'] for t in s[4:6]],
        'audio_official_dub': loud0,
        'aac_correlation': round(c0, 6),
        'tail_black_max_luma': int(peak[4314:].max()),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--skip-hevc', action='store_true')
    p.add_argument('--preset', default='fast', choices=['ultrafast', 'veryfast', 'fast', 'medium'])
    opts = p.parse_args()
    mux_master()
    make_poster()
    make_comparison_sheet()
    report = {'master': verify(ARCHIVE, hevc=False)}
    if not opts.skip_hevc:
        encode_hevc(opts.preset)
        report['compact'] = verify(PORTABLE, hevc=True)
    report['audio'] = json.loads((W / 'audio_stats.json').read_text(encoding='utf-8'))
    (OUT / 'Strait_OP-audit.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    sp.run([sys.executable, str(ROOT / 'scripts' / 'produce.py'), 'catalog', '--index-only'], check=True)
    print('AUDIT PASSED:', json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
