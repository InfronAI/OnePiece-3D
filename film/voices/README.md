# 《裂海》日语配音

[放映室 · 中文字幕](../../index.html?sub=zh)　[日语高清版](../../out/Strait_JP.mp4)　[日语 HEVC 版](../../out/Strait_JP_HEVC.mp4)　[日语剪辑时间线](../../out/Strait_JP.otio)

冰卫和熔卫各有一条连贯试音。对白使用本片新写的日语台词，包括召唤晶隼和炎狼的喊声。录音中有 17 句入选，另有 7 处短促发力或换气。画面未做口型替换。角色发声按镜头中的动作时刻安排，部分喊声出现在场外和远景。

## 制作输入

使用 [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) 的 [MLX 四位量化版](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit)，通过 `mlx-audio 0.6.12` 在本机运行。输入为文字和音色说明，没有输入演员录音、参考片音频或声纹。配音阶段未向模型服务提交付费任务。

[录音清单](input.json)记录模型版本、完整提示词、随机种子、采样设置和各文件的 SHA-256。两段发力录音仅保留所用区间和前面的素材。工程直接读取已选定的 24 kHz 单声道 PCM 文件。无需安装语音模型。

| 声部 | 台词原始录音 | 发力原始录音 |
|---|---|---|
| 冰卫 | [ice.wav](ice.wav) | [ice-effort.wav](ice-effort.wav) |
| 熔卫 | [fire.wav](fire.wav) | [fire-effort.wav](fire-effort.wav) |

## 按帧编辑

[台词表](lines.csv)控制声音和字幕，[发力表](efforts.csv)只控制声音。`first` 是本句第一个画面帧，`end` 是下一段的起点，均从零起算，按 60 fps 读取。`in_out_s` 以秒指定源素材区间，空格可连接几段，便于在重音之间调整呼吸。`pitch` 控制音高倍率，`level_db` 指有声段的电平，`pan` 指左右声像，负值偏左。`ja` 和 `zh` 是日文、简体中文字幕。[电平表](levels.csv)控制日语版的整段增益。

[混音程序](../../scripts/cast.py)先调音高，再对齐节奏，随后加入峡谷反射。说话时，音乐和音效在中央声场的中频略微降低。最后由[封装程序](../../scripts/dub.py)复制原有画面，加入 44.1 kHz 双声道 AAC 和中日两条可关闭的软字幕。

[日语版混音](../../out/Strait_JP.wav)和[对白及呼吸分轨](../../out/audio/Strait_voice.wav)均为 48 kHz 双声道。每声道 3,640,800 个采样。外置字幕可用[中文 SRT](../../out/Strait.zh.srt)和[日文 SRT](../../out/Strait.ja.srt)。

## 试听和导出

在工程根目录执行以下命令。第一条将人物声降低 1.5 dB，另把换气、发力声降低 3 dB，结果写入单独目录。第二条读取台词表重新制作正式版本，并更新播放器和剪辑时间线。

```sh
python3.11 scripts/dub.py --destination build/quiet --voice-db -1.5 --effort-db -3
make dub
make verify
make report
```

如果只想看无台词版，[在放映室切换](../../index.html?audio=score)或直接打开 [Strait_anime.mp4](../../out/Strait_anime.mp4)。
