"""Render the local full-reference measurements as a short Chinese screening note."""
import csv
from pathlib import Path

from produce import OUT


def frame_link(n):
    return f'[{n}](../index.html?frame={n})'


def write(results):
    source=results['reference']
    original=results['anime']
    with (OUT/'shot-comparison.csv').open(encoding='utf-8') as stream:
        shots=[s for s in csv.DictReader(stream) if s['scene']!='black']
    with (OUT/'frame-comparison.csv').open(encoding='utf-8') as stream:
        frames=list(csv.DictReader(stream))
    text=['# 《裂海》逐帧审片记录','',
          '**含快速闪光与反色。** 点击帧号可在本地放映室暂停查看。完整工程包内可导入自己的对照文件。','',
          f"长片共有 {len(shots)} 个动作镜头和 {original['black_tail_frames']} 帧黑场。"
          f"按显示顺序对照了 {len(frames)} 帧，以下画面统计仅计入前 {original['action_frames']} 帧。",
          f"高清动画有 {original['equal_action_frames']} 帧的解码画面与原片完全相同。"
          '人物、服饰、环境、动作、乐曲和拟音均为本项目另行创作。','',
          '## 画面对照','',
          '| 版本 | 平均亮度差 ↓ | 亮度差第 95 百分位 ↓ | 帧间变化误差 ↓ | 结构相似度 SSIM ↑ | PSNR ↑ |',
          '|---|---:|---:|---:|---:|---:|']
    titles={'anime':'高清动画','render':'三维预演','hevc':'HEVC 放映版'}
    for key,title in titles.items():
        if key not in results:continue
        row=results[key]
        text.append(f"| [{title}]({row['file']}) | {row['frame_mean_y_mae']:.3f} | {row['frame_mean_y_p95']:.3f} | "
                    f"{row['consecutive_change_mae']:.3f} | {row['action_ssim_yuv']:.5f} | {row['action_psnr_yuv_db']:.2f} dB |")
    text+=['',
        '亮度指画面平均明暗，范围为 0 到 255。把每一帧按面积缩小到 96 × 54 后，按 BT.709 权重计算 RGB 亮度。帧间变化误差比较相邻两帧的 RGB 平均绝对变化量。两者都不能判定人物和动作相同。','',
        'SSIM 和 PSNR 在 1902 × 1080、8 位 YUV 4:2:0 原尺寸下计算。SSIM 对纹理和局部对比度很敏感，不能直接换算为复现百分比。PSNR 根据合并均方误差计算。','',
        '## 优先复查的画面','',
        '下表按动画版的镜头平均 SSIM 从低到高排列。帧号从零起算。','',
        '| 镜头 | 帧范围 | 平均 SSIM | 结构差异最大帧 | 亮度差最大帧 |','|---|---:|---:|---:|---:|']
    for s in sorted(shots,key=lambda x:float(x['anime_ssim']))[:8]:
        a,b=int(s['first']),int(s['end'])
        n=min(range(a,b),key=lambda k:float(frames[k]['anime_ssim_yuv']))
        text.append(f"| {s['title']} | {a}–{b-1} | {float(s['anime_ssim']):.4f} | {frame_link(n)} | "
                    f"{frame_link(s['anime_peak_error_frame'])} |")
    text+=['','## 镜头内的节奏差异','',
           '逐镜比较相邻两帧的变化量，排除每个镜头的切入帧。下表列出平均误差最大的六个镜头。'
           '单击帧号查看该镜头的帧差曲线。闪光、烟雾和摄影机运动也会改变曲线，帧差不能直接代表人物速度。','',
           '| 镜头 | 镜内平均误差 | 最大误差帧 | 该帧原片变化量 | 该帧动画变化量 |',
           '|---|---:|---:|---:|---:|']
    for s in sorted(shots,key=lambda r:-float(r['anime_within_shot_change_mae']))[:6]:
        n=int(s['anime_peak_change_error_frame'])
        text.append(f"| {s['title']} | {s['anime_within_shot_change_mae']} | "
                    f"[{n}](../index.html?frame={n}&scope=change) | "
                    f"{float(frames[n]['reference_change']):.2f} | {float(frames[n]['anime_change']):.2f} |")
    text+=['','## 时间与声音','',
           '| 版本 | 画面时长 | 显示时间最大偏差 | 综合响度 | 真峰值 | 每秒电平平均差 |',
           '|---|---:|---:|---:|---:|---:|',
           f"| 原片 | {source['video_seconds']:.3f} 秒 | — | {source['integrated_lufs']:.1f} LUFS | {source['true_peak_dbtp']:.1f} dBTP | — |"]
    for key,title in titles.items():
        if key not in results:continue
        row=results[key]
        text.append(f"| {title} | {row['video_seconds']:.3f} 秒 | {row['max_abs_display_time_error_ms']:.5f} ms | "
                    f"{row['integrated_lufs']:.1f} LUFS | {row['true_peak_dbtp']:.1f} dBTP | {row['audio_level_mae_db']:.2f} dB |")
    for name,row in results.get('japanese',{}).items():
        label='日语 HEVC' if 'HEVC' in name else '日语高清'
        text.append(f"| [{label}]({name}) | {row['video_seconds']:.3f} 秒 | {row['max_abs_display_time_error_ms']:.5f} ms | "
                    f"{row['integrated_lufs']:.1f} LUFS | {row['true_peak_dbtp']:.1f} dBTP | {row['audio_level_mae_db']:.2f} dB |")
    if results.get('japanese'):
        text+=['','日语版复制对应版本的压缩视频流，已核对画面数据和时间戳。'
               '两位角色使用新写的日语台词和本地合成声线。选看[中文字幕](../index.html?frame=1903&sub=zh)或[日文字幕](../index.html?frame=1903&sub=ja)。']
    text+=['','每秒电平按前 75 个完整的一秒窗口计算。声音解码为 12 kHz 双声道，比较每秒的均方根电平。原片仅参与本地测量，所有输出使用原创音轨。']
    if 'hevc' in results:
        h=results['hevc']
        quality=results['compression_vs_anime']
        if h['identical_aac_timestamps'] and h['identical_keyframe_positions'] and not h['max_abs_display_time_error_ms']:
            text+=['',f"HEVC 放映版与原片的 {h['video_pts_count']} 个画面显示时间、{len(h['keyframes'])} 个关键帧位置和 "
                      f"{h['audio_packets']} 个 AAC 音频包时间戳全部一致。音轨长 {h['audio_duration']:.6f} 秒。"]
        text+=['',f"单独比较压缩前后的动画，动作段 SSIM 为 {quality['action_ssim_yuv']:.5f}，"
                  f"PSNR 为 {quality['action_psnr_yuv_db']:.2f} dB。这里的基准是本工程的高清动画。"]
    text+=['','[逐帧明细](frame-comparison.csv) · [逐镜汇总](shot-comparison.csv) · [测量结果](comparison.json) · [工程说明](../README.md)','']
    (OUT/'review.md').write_text('\n'.join(text),encoding='utf-8')
