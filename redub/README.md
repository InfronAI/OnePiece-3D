# 《裂海》日语配音第二版

本次保留《裂海》原创人物、镜头、配乐和动作时间，重新表演 17 句日语对白与 7 次发力、呼吸声。两条音色来自本地合成试演，未使用原作声优的录音。画面含快速闪光和反色，尤其在约 9.28、34.67、41.42、62.35 秒。

## 直接播放

- [H.264 版](../out/Strait_JP_v2.mp4)与 [HEVC 版](../out/Strait_JP_v2_HEVC.mp4) 均为 75.85 秒，1902 × 1080，60 帧每秒。第一音轨是新版合成日语，第二音轨保留初版，第三音轨仅有配乐和音效。内嵌简体中文与日文字幕。
- [五句人声对照](../out/Strait_Dub_AB.mp3)与[配套字幕](../out/Strait_Dub_AB.srt)共 22.176 秒。每组先播初版，再播新版。两次使用同一组起止帧，分别调到 −18 LUFS。
- 完整工作区的放映室默认选择新版，也能切换配音与字幕。`?audio=v1&sub=zh` 打开初版及中文字幕。小型配音源包只提供本次后期所需材料。

## 离线重混

解压 `Strait-Dub-source.zip` 后先到 `Strait-Dub` 目录。使用 Python 3.11 或更新版本、NumPy、SciPy 和已加入 PATH 的 FFmpeg、FFprobe。需有 AAC、FLAC、libmp3lame 和 mov_text 编码器。无需 GPU、云端账号或模型。

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r redub/requirements.txt
.venv/bin/python redub/finish.py
.venv/bin/python redub/compare.py
.venv/bin/python redub/finish.py --check
```

`finish.py` 从本地录音合成新版人声，用现有的两份视频分别封装 H.264 和 HEVC。两份成片完成校验后才替换 `out` 下的新版文件。`--check` 仅读取成片和分轨进行复核。`compare.py` 单独生成音量匹配的对照音频。第一次生成前，源包中没有新版成片。

- `redub/session.csv` 的 `first` 含起始帧，`end` 不含结束帧。每帧 800 个采样点。`ranges` 按秒切取 24 kHz 原始录音，多个区间按顺序拼接。`rate` 调整语速和音高，`grit` 调整声带粗糙度，`db` 控制主要发声部分的电平，`pan` 为声像，`ride` 按句内相对位置调整音量。
- `redub/takes.json` 记录 13 条入选录音的来源与文件校验值。`takes/` 中六条是整段对白，七条是单次发力或呼吸。对白切点取自录音本身，画面位置与旧版 `film/voices` 的帧表一致。
- `out/Strait_JP_v2.wav` 是 48 kHz、24 位混音。`out/audio/Strait_v2_Ice.flac` 与 `Strait_v2_Fire.flac` 从第零帧开始对齐，相加可还原 `Strait_v2_Cast.flac`。母带另有依据对白起伏进行的伴奏压低和总线处理。
- `out/Strait_v2-audit.json` 给出整片解码、帧数、视频数据包散列值、音轨和字幕复核结果。可用内附的 `expected.sha256` 在源包目录执行 `shasum -a 256 -c redub/expected.sha256` 复核同一制作环境的重建结果。跨平台或不同编码器版本可能导致字节差异，优先看 `--check` 的检测结果。

静态有声画册与《裂海》属于独立作品。画册中的人物画稿、日语故事和《裂海》影片没有剪在一起。画册、分章音频与独立岛屿短片的完整源文件另见 `Punk-Hazard.zip`。
