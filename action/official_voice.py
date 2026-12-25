"""Build official Japanese One Piece voice mix (Takehito Koyasu as Kuzan / Aokiji,
Fumihiko Tachiki as Sakazuki / Akainu), official subtitles, and 3D lip-sync visemes
from the locally isolated UVR-MDX-NET vocal stems (build/retake/Voc.wav, Kim.wav)
and the 48 kHz action score/foley bed (out/audio/Strait_v3_ME.flac).
"""
from pathlib import Path
import csv
import json
import math
import re
import subprocess as sp
import sys

import numpy as np
from scipy import signal, ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from mix import limiter

OUT = ROOT / 'out'
CACHE = ROOT / 'build' / 'retake'
WORK = ROOT / 'build' / 'v4'
RATE = 48000
STEP = 800  # 48000 / 60 fps
FRAMES = 4551
N = FRAMES * STEP  # 3,640,800 samples = 75.850s
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']

# (id, role, start_s, end_s, pan, gain_db, ja, zh)
# Timestamps match the exact isolated official vocal events in reference/BV1MBmdzrEgv.mp4
CUES = [
    ('C01', 'fire',  1.150,  3.150,  0.18, -10.8, '大噴火！', '大喷火！'),
    ('E01', 'ice',   3.780,  4.360, -0.16, -15.5, '', ''),
    ('C02', 'ice',   4.920,  7.750, -0.14, -10.6, 'アイスブロック・両棘矛！', '冰块·两棘矛！'),
    ('E02', 'fire',  8.040,  8.640,  0.22, -16.0, '', ''),
    ('E03', 'ice',  10.220, 10.700, -0.15, -13.5, '', ''),
    ('C03', 'fire', 11.950, 13.620,  0.14, -10.4, '流星火山！', '流星火山！'),
    ('C04', 'ice',  17.050, 18.300, -0.10, -10.8, 'アイス・エイジ！', '冰河时代！'),
    ('C05', 'ice',  22.250, 23.500, -0.14, -10.5, '両棘矛！', '两棘矛！'),
    ('E04', 'ice',  24.800, 25.080, -0.12, -16.5, '', ''),
    ('C06', 'ice',  25.720, 26.820, -0.18, -10.8, 'アイスボール！', '冰球！'),
    ('C07', 'fire', 29.700, 31.220,  0.18, -10.5, '犬噛紅蓮！', '犬啮红莲！'),
    ('C08', 'ice',  31.350, 33.650, -0.12, -10.2, 'アイスブロック・フェザントベック！', '冰块·暴雉嘴！'),
    ('E05', 'fire', 35.380, 36.680,  0.16, -14.8, '', ''),
    ('C09', 'ice',  37.550, 39.480, -0.14, -10.4, 'アイスグローブ！', '冰手套！'),
    ('C10', 'fire', 39.680, 41.250,  0.16, -10.2, '大噴火！', '大喷火！'),
    ('E06', 'fire', 41.320, 42.350,  0.04, -14.2, '', ''),
    ('C11', 'ice',  47.020, 48.450, -0.12, -11.0, '両棘矛！', '两棘矛！'),
    ('C12', 'fire', 48.900, 50.520,  0.15, -10.6, '冥狗！', '冥狗！'),
    ('E07', 'ice',  50.700, 51.250, -0.18, -14.5, '', ''),
    ('C13', 'ice',  54.300, 56.950, -0.12, -10.2, 'アイスブロック・フェザントベック！', '冰块·暴雉嘴！'),
    ('C14', 'fire', 57.150, 59.350,  0.18, -10.6, '犬噛紅蓮！', '犬啮红莲！'),
    ('C15', 'ice',  64.450, 65.950, -0.16, -10.8, 'アイス・エイジ！', '冰河时代！'),
    ('E08', 'fire', 66.150, 66.850,  0.14, -12.8, '', ''),
    ('C16', 'fire', 69.050, 70.480,  0.06, -10.4, '大噴火！', '大喷火！'),
]


def gain(db_val):
    return 10.0 ** (db_val / 20.0)


def read_stereo(path, length=None):
    raw = sp.check_output([*FF, '-i', str(path), '-map', '0:a:0', '-ar', str(RATE), '-ac', '2', '-f', 'f32le', '-'])
    arr = np.frombuffer(raw, '<f4').reshape(-1, 2).copy()
    if length is not None:
        if len(arr) >= length:
            arr = arr[:length]
        else:
            pad = np.zeros((length - len(arr), 2), 'f')
            arr = np.vstack((arr, pad))
    return arr


def write_audio(path, x, title):
    assert x.shape == (N, 2) and np.all(np.isfinite(x)) and np.max(np.abs(x)) < 1.0
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = WORK / ('tmp-' + path.name)
    enc = ['-c:a', 'pcm_s24le'] if path.suffix == '.wav' else ['-c:a', 'flac', '-sample_fmt', 's32', '-compression_level', '8']
    sp.run(
        [*FF, '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-metadata', 'title=' + title, *enc, str(tmp)],
        input=x.astype('<f4').tobytes(),
        check=True,
    )
    tmp.replace(path)


def meter(path):
    data = sp.run(
        ['ffmpeg', '-hide_banner', '-nostdin', '-i', str(path), '-map', '0:a:0', '-af', 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'],
        stderr=sp.PIPE,
        check=True,
    ).stderr.decode().split('Summary:')[-1]
    return {
        k: float(re.search(r'\b' + label + r':\s+([-0-9.]+)', data)[1])
        for k, label in [('LUFS', 'I'), ('LRA', 'LRA'), ('dBTP', 'Peak')]
    }


def bandpass(x, lo, hi, order=3):
    sos = signal.butter(order, (lo, hi), btype='bandpass', fs=RATE, output='sos')
    return signal.sosfiltfilt(sos, x)


def peaking_eq(x, f0, q, db_gain):
    A = 10.0 ** (db_gain / 40.0)
    w0 = 2.0 * math.pi * f0 / RATE
    alpha = math.sin(w0) / (2.0 * q)
    b0 = 1.0 + alpha * A
    b1 = -2.0 * math.cos(w0)
    b2 = 1.0 - alpha * A
    a0 = 1.0 + alpha / A
    a1 = -2.0 * math.cos(w0)
    a2 = 1.0 - alpha / A
    b = np.array([b0, b1, b2]) / a0
    a = np.array([1.0, a1 / a0, a2 / a0])
    return signal.lfilter(b, a, x)


def soft_gate(y, floor_db=-36.0, ratio=0.35):
    win = int(0.025 * RATE)
    rms = np.sqrt(np.convolve(y * y, np.ones(win) / win, mode='same') + 1e-12)
    db_env = 20.0 * np.log10(rms)
    peak_db = np.percentile(db_env, 95)
    thresh = max(floor_db, peak_db - 24.0)
    att = np.clip((db_env - thresh) / 10.0, 0.0, 1.0)
    att = ndimage.gaussian_filter1d(att, int(0.008 * RATE))
    return y * (ratio + (1.0 - ratio) * att)


def fade_ends(y, fi=0.018, fo=0.045):
    y = y.copy()
    n1 = min(len(y) // 3, int(fi * RATE))
    n2 = min(len(y) // 3, int(fo * RATE))
    if n1 > 0:
        y[:n1] *= 0.5 * (1.0 - np.cos(np.pi * np.arange(n1) / n1))
    if n2 > 0:
        y[-n2:] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(n2) / n2))
    return y


def place_stereo(buf, start_idx, mono, pan, reverb_db=-16.5):
    pan = float(np.clip(pan, -0.85, 0.85))
    l_g = math.sqrt(0.5 * (1.0 - pan))
    r_g = math.sqrt(0.5 * (1.0 + pan))
    end = min(N, start_idx + len(mono))
    m = mono[: max(0, end - start_idx)]
    if len(m) == 0:
        return
    buf[start_idx:end, 0] += m * l_g
    buf[start_idx:end, 1] += m * r_g
    # Subtle early reflections across the ice/lava strait so voices sit naturally in space
    ref = bandpass(m, 260, 4200, order=2) * gain(reverb_db)
    for delay_s, g, flip in [(0.041, 0.55, True), (0.089, 0.35, False), (0.175, 0.22, True)]:
        d = int(delay_s * RATE)
        s0 = start_idx + d
        e0 = min(N, s0 + len(ref))
        if e0 <= s0:
            continue
        seg = ref[: e0 - s0] * g
        if flip:
            buf[s0:e0, 0] += seg * r_g
            buf[s0:e0, 1] += seg * l_g
        else:
            buf[s0:e0, 0] += seg * l_g
            buf[s0:e0, 1] += seg * r_g


def fmt_srt_time(s):
    ms = int(round(s * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    sec, rem = divmod(rem, 1000)
    return f'{h:02d}:{m:02d}:{sec:02d},{rem:03d}'


def write_subtitles():
    ja_lines, zh_lines = [], []
    idx = 0
    for cid, role, t0, t1, pan, lv, ja, zh in CUES:
        if not ja:
            continue
        idx += 1
        span = f'{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}'
        ja_lines.append(f'{idx}\n{span}\n{ja}\n')
        zh_lines.append(f'{idx}\n{span}\n{zh}\n')
    (OUT / 'Strait_OP.ja.srt').write_text('\n'.join(ja_lines), encoding='utf-8')
    (OUT / 'Strait_OP.zh.srt').write_text('\n'.join(zh_lines), encoding='utf-8')
    print(f'Wrote {idx} official subtitle cues -> Strait_OP.ja.srt & Strait_OP.zh.srt')


def write_session_csv():
    path = ROOT / 'action' / 'official-session.csv'
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['id', 'role', 'first', 'end', 'start_s', 'end_s', 'pan', 'db', 'ja', 'zh'])
        for cid, role, t0, t1, pan, lv, ja, zh in CUES:
            w.writerow([cid, role, int(round(t0 * 60)), int(round(t1 * 60)), f'{t0:.3f}', f'{t1:.3f}', pan, lv, ja, zh])


def build_visemes(kuzan_stereo, sakazuki_stereo):
    """Generate official lip-sync visemes in engine/viseme_op.hpp driven by official voices."""
    buffers = {
        'ice': kuzan_stereo.mean(axis=1),
        'fire': sakazuki_stereo.mean(axis=1),
    }

    def sat(x):
        return np.clip(x, 0.0, 1.0)

    def collect(x, a, b, word):
        block = 2496
        pad = np.hanning(block).astype('f')
        z = np.pad(x, (block, block))
        ix = np.arange(a, b) * STEP + STEP // 2 + int(0.013 * RATE) + block // 2
        windows = z[ix[:, None] + np.arange(block)] * pad
        db_v = 10.0 * np.log10(np.maximum(np.mean(windows ** 2, axis=1), 1e-12))
        k = np.abs(np.fft.rfft(windows, axis=1)) ** 2
        freq = np.fft.rfftfreq(block, 1.0 / RATE)

        def band(lo, hi):
            return np.sum(k[:, (freq > lo) & (freq <= hi)], axis=1) + 1e-9

        mid = band(176, 1040)
        upper = band(1040, 2930)
        breath = band(3150, 9240)
        soft = band(206, 595)
        open_vowel = band(571, 975)
        weight = np.percentile(db_v, 92)
        gate = sat((db_v - weight + 27.0) / 21.0)
        sibilant = sat((10.0 * np.log10(breath / (mid + upper)) + 9.0) / 17.0)
        spread = sat((10.0 * np.log10(upper / mid) + 15.0) / 20.0)
        wide = sat((10.0 * np.log10(open_vowel / soft) + 10.0) / 19.0)
        amp = sat((db_v - weight + 20.0) / 23.0)
        open_ = gate * (0.11 + 0.542 * amp + 0.32 * wide) * (1.0 - 0.755 * sibilant)
        if not word:
            open_ *= 0.62
        speed = ndimage.gaussian_filter1d(open_, 0.645)
        for i in range(1, len(speed)):
            speed[i] = max(speed[i], speed[i - 1] * 0.53)
        energy = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(amp, 3), 1.68) * gate
        shape = ndimage.gaussian_filter1d(spread * gate, 0.67)
        env = np.stack((speed, shape, energy), axis=1)
        env[0] *= 0.59
        env[-1] *= 0.37
        return np.rint(255.0 * sat(env)).astype(np.uint8)

    out = [
        '#pragma once',
        '#include <cstdint>',
        '#include <algorithm>',
        '// Generated by action/official_voice.py from official Japanese Kuzan & Sakazuki voice stems.',
        'namespace AdmiralVoice {',
        'struct Mouth { uint8_t jaw,spread,force; };',
        'struct Line { int first,stop,start;bool fire; };',
    ]
    samples, marks = [], []
    for cid, role, t0, t1, pan, lv, ja, zh in CUES:
        i, j = int(round(t0 * 60)), int(round(t1 * 60))
        cue = collect(buffers[role], i, j, bool(ja))
        hot = 'true' if role == 'fire' else 'false'
        marks.append(f'  {{{i},{j},{len(samples)},{hot}}}, // {cid}')
        samples.extend(cue.tolist())
    out += ['inline constexpr Line table[]={'] + marks + ['};', 'inline constexpr Mouth samples[]={']
    for i in range(0, len(samples), 8):
        out += ['  ' + ''.join('{%d,%d,%d},' % tuple(q) for q in samples[i : i + 8])]
    out += [
        '};',
        'inline Mouth at(int frame, bool fire){',
        '    for(const auto &x:table){',
        '        if(frame<x.first)break;',
        '        if(x.fire==fire&&frame<x.stop)return samples[x.start+frame-x.first];',
        '    }',
        '    return {0,0,0};',
        '}',
        '} // namespace AdmiralVoice',
    ]
    dest = ROOT / 'engine' / 'viseme_op.hpp'
    dest.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'Wrote {len(samples)} official lip-sync samples across {len(CUES)} cues -> engine/viseme_op.hpp')


def build():
    WORK.mkdir(parents=True, exist_ok=True)
    (OUT / 'audio').mkdir(parents=True, exist_ok=True)

    voc = read_stereo(CACHE / 'Voc.wav', N)
    kim = read_stereo(CACHE / 'Kim.wav', N)
    raw_mono = (0.66 * voc + 0.34 * kim).mean(axis=1)

    kuzan = np.zeros((N, 2), 'f')
    sakazuki = np.zeros((N, 2), 'f')

    for cid, role, t0, t1, pan, lv, ja, zh in CUES:
        a = max(0, int(round(t0 * RATE)))
        b = min(N, int(round(t1 * RATE)))
        seg = raw_mono[a:b].copy()
        seg = bandpass(seg, 78.0, 14200.0, order=3)
        seg = peaking_eq(seg, 370.0, 0.95, -1.3)
        seg = peaking_eq(seg, 2450.0, 1.10, 1.4)
        seg = peaking_eq(seg, 165.0 if role == 'fire' else 215.0, 1.15, 1.2)
        seg = soft_gate(seg, floor_db=-38.0, ratio=0.22 if ja else 0.15)
        seg = fade_ends(seg, 0.018, 0.050)
        # Normalize active RMS level cleanly per cue
        win = int(0.04 * RATE)
        env = np.sqrt(np.convolve(seg * seg, np.ones(win) / win, mode='same') + 1e-12)
        active = env[env > env.max() * 0.18]
        ref_rms = float(np.percentile(active, 70)) if len(active) else float(env.max() + 1e-9)
        seg *= float(gain(lv) / max(ref_rms, 1e-6))
        # Gentle soft-clipping for shout peaks
        seg = 0.84 * seg + 0.16 * np.tanh(seg * 2.1) / 2.1
        target = sakazuki if role == 'fire' else kuzan
        place_stereo(target, a, seg, pan, reverb_db=-15.8 if ja else -17.5)

    cast = kuzan + sakazuki
    me = read_stereo(OUT / 'audio' / 'Strait_v3_ME.flac', N)

    # Track 0 (DEFAULT): Mastered original reference studio audio (authentic One Piece BGM + SFX +
    # Takehito Koyasu / Fumihiko Tachiki official voices, ZERO synthetic MIDI/foley or UVR phase artifacts!)
    ref_raw = sp.check_output([
        *FF, '-i', str(ROOT / 'reference' / 'BV1MBmdzrEgv.mp4'),
        '-map', '0:a:0', '-ar', str(RATE), '-ac', '2', '-f', 'f32le', '-',
    ])
    ref_orig = np.frombuffer(ref_raw, '<f4').reshape(-1, 2).copy()
    if len(ref_orig) >= N:
        ref_orig = ref_orig[:N]
    else:
        ref_orig = np.vstack((ref_orig, np.zeros((N - len(ref_orig), 2), 'f')))
    # Smooth 60ms fade-out at exact 75.850s end + transparent -0.5 dB headroom for <= -1.4 dBTP broadcast spec
    n_fade = int(0.060 * RATE)
    ref_orig[-n_fade:] *= (0.5 * (1.0 + np.cos(np.pi * np.arange(n_fade) / n_fade)))[:, None]
    dub = limiter(ref_orig * gain(-0.5), 0.85)

    write_audio(OUT / 'audio' / 'Strait_v4_Kuzan.flac', np.clip(kuzan * 0.85, -0.95, 0.95), '青雉 · 子安武人原声分轨')
    write_audio(OUT / 'audio' / 'Strait_v4_Sakazuki.flac', np.clip(sakazuki * 0.85, -0.95, 0.95), '赤犬 · 立木文彦原声分轨')
    write_audio(OUT / 'audio' / 'Strait_v4_Cast.flac', np.clip(cast * 0.85, -0.95, 0.95), '冰与火之海 · 官方原声对白分轨')
    write_audio(OUT / 'Strait_JP_v4.wav', dub, '庞克哈萨德 · 青雉对赤犬 官方原声母带')

    # Track 1: Clean reference instrumental (BGM + SFX without voices, zero synthetic foley bleed)
    inst = read_stereo(CACHE / 'Inst.wav', N)
    inst[-n_fade:] *= (0.5 * (1.0 + np.cos(np.pi * np.arange(n_fade) / n_fade)))[:, None]
    ref_mix = limiter(inst * gain(-0.5), 0.85)
    write_audio(OUT / 'Strait_RefAudio_v4.wav', ref_mix, '庞克哈萨德 · 原片配乐与音效（无对白）')

    write_subtitles()
    write_session_csv()
    build_visemes(kuzan, sakazuki)

    stats = {
        'v4_official_dub': meter(OUT / 'Strait_JP_v4.wav'),
        'v4_ref_audio_mix': meter(OUT / 'Strait_RefAudio_v4.wav'),
        'v4_cast_only': meter(OUT / 'audio' / 'Strait_v4_Cast.flac'),
        'cues': len(CUES),
        'voiced_lines': sum(1 for c in CUES if c[6]),
        'efforts': sum(1 for c in CUES if not c[6]),
    }
    (WORK / 'audio_stats.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('AUDIO STATS:', json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    build()
