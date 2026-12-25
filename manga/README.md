# 《半步》　庞克哈萨德的十日

[整本有声阅读](../out/HalfStep.html)　[55 秒试听](../out/HalfStep_Cut.mp3)　[完整版广播剧](../out/HalfStep_Voices.mp3)　[原句版印刷稿](output/pdf/HalfStep_Cast.pdf)　[台词来源](dialogue/HalfStep_Cast.csv)

军舰离港时，船上给两个人留了位置。十天后，船回来了。

这是一个关于「谁先退半步」的非官方同人故事。24 页正文使用新绘的静态画稿，故事与分镜均为创作。人物附页用了官网角色图。广播剧时长 3 分 56 秒，画面由读者手动翻阅。演员未为本篇录音。

## 阅读

在浏览器打开 `out/HalfStep.html`，四条音轨和图稿都已内置。工程内的 `manga/index.html` 使用相对路径，解压后需保留相邻的 `out` 文件夹。阅读本身无需联网。点击「人物」和「录音」里的来源链接会访问原站。

分格从右往左看。方向键翻页，J 切换日语竖排，D 隐藏对白，点击画稿可放大。「听本页」只播当页。下方总播放键可听完整广播剧。听完一页不会自动翻到下一页。打开原句版和试配版时会换用对应的对白、气泡和单句试听。

| 正文页 | 入点 | 故事里的细节 |
| --- | --- | --- |
| [02 半步](index.html#p02) | 00′14.80″ | 对手的脚跟才抬起，库赞已经摸到了锚链。 |
| [12 换班](index.html#p12) | 01′31.70″ | 舱壁两边，没人开口说交班。 |
| [14 至 17](index.html#p14) | 02′13.70″ | 注意食指的方向、铆钉和脚下的桥。 |
| [18 至 22](index.html#p18) | 02′31.82″ | 铁链绷紧，两人各有一次松手的机会。 |
| [23 空椅子](index.html#p23) | 03′30.38″ | 萨卡斯基敲了两下桌子。 |
| [24 第二声](index.html#p24) | 03′40.18″ | 海的另一头，第二声响起之前。 |

## 录音与图稿

原句版用现有演出片段重新编排对白。两期节目共 17 句，四段动画共 6 句，另有两处短促的气声。参考片中取出 8 句喊招。前后语境经过改写，无法独立确认参考片的配音署名。没有克隆声音或让演员说出一段新合成的台词。全剧的对白原文、译文、来源和两边的时间码列在 [HalfStep_Cast.csv](dialogue/HalfStep_Cast.csv)。

- [官网库赞与子安武人](https://one-piece.com/character/kuzan/)　[官网萨卡斯基与立木文彦](https://one-piece.com/character/Sakazuki/)
- [三大将深夜电台，2020 年播出片段](https://www.bilibili.com/video/BV1m54y1y7ty/)　[2021 年播出片段](https://www.youtube.com/watch?v=soQGo8PP5ek)
- [库赞与卡普](https://www.youtube.com/watch?v=t_tbfihy0uM)　[赤犬对海兵的训话](https://www.youtube.com/watch?v=Mo5EgfzaPaM)　[青雉与斯摩格](https://www.youtube.com/watch?v=f7oY7xvB5XM)　[库赞与黑胡子一行](https://www.youtube.com/watch?v=1-nleJh-lDs)
- [指定的冰火对战参考短片](https://www.bilibili.com/video/BV1MBmdzrEgv/)
- [VSCO 2 Community Edition 乐器采样](https://versilian-studios.com/vsco-community/) 用于配器。[第二声 MIDI](dialogue/SecondKnock.mid) 是尾章 27 秒的原创配乐。采样来源和散列值见 `punk-hazard/studio/samples.json`。
- [UVR 模型仓库](https://github.com/TRvlvr/model_repo/releases/tag/all_public_uvr_models) 提供分离背景音乐用的模型。工程不含模型、整段源节目、参考视频、临时分离音频或密钥。

彩色封面与 24 页正文均为 AI 辅助新绘，详见 `art` 和 `notes`。`art/cast` 仅供静态人物附页。气泡和字排在独立图层。`studio/balloons.py` 和 `studio/vertical.py` 分别存放横排字框与日语竖排，原句版差分在 `studio/radiotext.py`。两版印刷稿的封面、目录和附录合计四页，正文页码比文件页码小 2。

## 版本与音轨

| 文件名中的标记 | 内容 |
| --- | --- |
| Cast、Voices | 原句版。Cast 有 MP3、24 位 FLAC 和同名印刷稿。Voices 增加封面与章节，音频帧与 Cast MP3 相同。 |
| Cut、Port、Tenth、Then | 原句版的 55.08 秒预告、20.36 秒开场、49.76 秒决胜、58.20 秒今昔对照。 |
| JP、Album | 试配版，20 句合成对白与 8 句参考片喊招。印刷稿为 [HalfStep.pdf](output/pdf/HalfStep.pdf)。 |
| Field、Action、Ninth | 只保留喊招、配乐与拟音的 236 秒全剧、64.52 秒八招、18.50 秒第九夜。 |
| Watch、After | 试配版换班片段和无对白的尾章配乐与拟音。 |

`dialogue` 下的 `.both.srt` 为中日双语，`.zh.srt` 和 `.ja.srt` 为单语。Cast、JP 全剧字幕还包含无对白处的情节描述，节选字幕只收对白。2 个版本的 `.pages.txt` 和 `.lines.txt` 可作为标签轨导入音频编辑器，单位是秒。`levels.json` 记录各成品实测响度与真峰值。

## 在本地重新混音

以下命令均在项目顶层运行。浏览和听音频无需安装软件。处理音频使用 Python 3.11、FFmpeg 和 ffprobe，FFmpeg 需要支持 libmp3lame 与 FLAC。使用前可建立独立虚拟环境。

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r manga/requirements.txt
python manga/studio/remaster.py
python manga/studio/remaster.py --voice 1.2 --effects -1.5 --music -2 --out out/dialogue-up
```

`manga/dialogue/stems` 下四条立体声分轨都是 48 kHz、24 位、236 秒。从同一零点对齐。选择 `recorded.flac` 原句人声或 `dialogue.flac` 试配人声其中一条，同时启用 `effects.flac` 和 `music.flac`。两条人声都含八句喊招，切勿叠放。`--track dialogue` 可切到试配人声，`--track none` 会去掉全部人声和喊招。推子单位 dB。默认写入 `manga/remix`。三条分轨的和还会经过滤波、增益与峰值限制。

```sh
python manga/studio/reading.py
python manga/studio/radiotext.py
python manga/studio/labels.py
python manga/studio/album.py
python manga/studio/bind.py
python manga/studio/verify.py
```

以上步骤可离线生成两套脚本、字幕、标签、章节 MP3 和两种阅读器，最后检查 19 个音频文件、每一句印刷文字、所有内嵌图片、目录和双语字幕。报告写入 `manga/QA.json`。可选的阅读器交互测试使用 Node 和 jsdom 31，执行 `node manga/studio/reader-test.cjs`。测试模拟播放事件，实际音频由 FFmpeg 独立解码核对。

重新排印中文印刷稿可分别运行 `python manga/studio/volume.py` 与 `python manga/studio/castprint.py`。本机用 macOS 宋体、黑体、Baskerville 和 BIZ UD 明朝。其他环境可将 `HALFSTEP_FONTS` 指向含 S、SB、SX、H、HB、B、I、J 八个 .ttf 文件的目录。替换字体后应重查行宽、字形和分页。阅读成品不需要系统安装这些字体。

如要研究最初的分离和声场处理，`isolate.py`、`clean.py`、`voices.py`、`after.py`、`drama.py`、`stage.py` 记录了制作过程。这一步依赖未打包的原始录音、参考片和本地 ONNX 模型。成品重混、阅读器装订和印刷均从已收录的材料出发，不需要重新分离。
