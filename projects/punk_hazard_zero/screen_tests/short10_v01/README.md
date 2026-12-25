# 松手 · 外港救援

打开 [看片页](index.html) 或直接播放 [连剪](preview.mp4)。全片从 D01-01 到 D01-10，时长 302 帧，共 12.583 秒。剪辑清单见 [manifest.json](manifest.json)。

本地预演采用原创救援者的手部与肩部。水兵、外港和腕部动作沿用项目 F01a1、F01a2、F01a3 的视觉参考，救援动作使用独立设计。内置 imagegen 绘制十张九格连续动作稿，提示词和输入路径见 [prompts.json](prompts.json)。视频按原短镜时码逐格合成，飞沫、冰片、火星单独以 24 fps 计算。声音采用项目现有的水兵日语合成试配 L01 和本地制作的环境、拟音。未提交云端视频生成，也未变更逐条审阅结果。

## 在 macOS 重建

从项目根目录执行下列命令。重建会更新本目录的输出文件，直接使用已保存的动作稿，无需云端模型。

```sh
export PYTHONPATH=.
r=projects/punk_hazard_zero/screen_tests/short10_v01
python3.11 "$r/cels.py"
python3.11 "$r/mix.py"
swiftc -O "$r/air.swift" -o "$r/work/air"
"$r/work/air" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgba -s 1280x720 -r 24 -i - -c:v qtrle -pix_fmt argb "$r/work/air.mov"
python3.11 "$r/export.py"
python3.11 "$r/publish.py"
```
