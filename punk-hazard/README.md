# 第十日的汽笛

军舰驶离旧港时，两位大将一起朝信号兵摆了摆手。十天后，同一艘军舰回来接人。只有一个人上了船。

本作补写《ONE PIECE》里青雉与赤犬在庞克哈萨德的那场决斗。甚平讲过胜负。这篇非官方同人作品想象了十天里两人如何试探、交手，怎样把海水引进岛心，以及胜负已分时，赤犬为什么停了手。锚链、汽笛、台词与伤情细节均为创作设想。

## 从哪里开始

打开[有声画册](index.html)后，点封面「看画听音」，两人的开场对白会排在画稿旁边。想先看一次交手，可以从目录进[第九夜《隔岸》](index.html#ninth)，点彩稿后按「听本章」。画面由读者自行选择，声音播放时不会自动翻页。

**边看画稿，边听原版声优。** 放大画稿后，在「声优样音」旁点击姓名。点蓝色「子安武人」，再在 T’s Factory 原站点第 4 条「壮年」。点红色「立木文彦」，再在大沢事务所原站点「セリフ1」。首次点姓名才会联网。样音由原站播放器提供，内容与本篇对白不同。选择「返回对白」会关闭原站，再点角色台词可继续试听本篇的日语试配。若网页内嵌播放器受限，可点「打开原站」。

完整工程解压后保留文件夹的相对位置即可离线使用。预览包的 `10-TenDays_Soundbook.html` 也可以单独拷走，用浏览器打开。

| 作品 | 入口 | 建议先看或听 |
| --- | --- | --- |
| 有声画册 | [十日合订本](index.html?lang=both) · [24 页双语画册](output/pdf/TenDays.pdf) | 第 7 至 9 页是冰火两岸的由来。第 16 至 21 页，管桥先断，战场回到第一天的系船柱旁。 |
| 日语广播剧 | [十日篇播放器](ten-days.html) · [MP3](sound/TenDays.mp3) · [24 位 FLAC](sound/TenDays.flac) | 3 分 31 秒。在[第七日](ten-days.html#watch)和[离港](ten-days.html#S9)各听一次「库赞」。耳机里能听出一道墙和一片海的距离。 |
| 三维环境短片《海峡初生》 | [放映室](island.html) · [1080p MP4](world/Drift.mp4) · [岛屿前后对照](island.html#compare) | 72 秒，20 镜。第 [13 镜](island.html#13)冰火沿桥相撞，第 [17 镜](island.html#17)锚链在水下折返。片中只有环境、船舶与自然现象，无人物和对白。 |

青雉与赤犬只出现在静态图文中。日语广播剧使用独立设计的合成声线，个别词仍能听出合成感。两位原版声优没有参与本篇演出。工程和发行包不含事务所的样音文件或原剧录音，两者也未用于声音模型或混音。

- 画册含十三章、十幅彩画与十页三格漫画。「听全剧」播放连续的日语广播剧，耳机键播放本章的混音，人物旁的小三角可单听一句。下方播放条可以暂停、拖动进度或从头重听。点画面放大，再点细看，按 Esc 收起画面。点「日文对白」可显示双语。另保留 [七章初版](output/pdf/Whistle.pdf)。
- [十日篇](ten-days.html)可切换全剧、[无配乐](ten-days.html?mix=fx)和[人声](ten-days.html?mix=cast)。点字幕从那一句重听。空格播放或暂停，左右方向键跳五秒，V 在前两种混音之间切换。另有 [2 分 09 秒的七段版](radio.html)。
- [放映室](island.html)可选中日文日期字幕、关闭字幕或循环单镜。浏览器限制本地媒体时，直接用系统播放器打开 MP3 或 MP4。也可以在解压目录执行 `python3 -m http.server 8040 --bind 127.0.0.1`，通过 `http://127.0.0.1:8040/` 打开。

## 试音室

| 试听 | 内容 |
| --- | --- |
| [分角色试听](ten-days.html#roles) | [青雉 47.7 秒](sound/samples/Ice.mp3)与[赤犬 30.9 秒](sound/samples/Cinder.mp3)各有十二句，按剧情先后排列。两轨整体响度相同，去掉了配乐、拟音和空间回声。场景按钮可试听单句。 |
| [六句对比](ten-days.html#pairs) | [35.8 秒 MP3](sound/samples/Six-AB.mp3) · [双语字幕](sound/samples/Six-AB.srt)。每句先播初版，再播新版，响度匹配。两版均为合成试演。 |
| [第九夜的交手](sound/samples/Ninth-AB.mp3) | 带环境声与配乐，第 11.7 秒开始播放新版。全剧可直接定位到[青雉的出招](ten-days.html#K6)。 |
| [换班](sound/Watch.mp3) · [差了半尺](sound/Brim.mp3) | 两场独立对白，分别为 28 秒和 14 秒。一个场景在旧食堂，另一个在冰墙对面。 |
| [原版演职员与试听](ten-days.html#cast-reference) | 外部链接指向官方角色资料、事务所样音、剧集梗概和游戏角色介绍。访问这些站点需要联网。 |

## 稿件与配音

[十日篇文字稿](script/TenDays.md)与[七章初稿](script/Whistle.md)共用 `script/chapters.json` 和 `script/dialogue.json`。十日篇补写的六章、四张整页漫画和台词修订在 `script/leaves.json`。`studio/chron.py` 合并两版，保留原台词编号。

[十日篇配音表](script/TenDays.csv)含 24 句中日文台词、入点、出点与表演提示。K 代表青雉，S 代表赤犬。按时间排演时以表中行序为准，新增的 K10 至 K12 与 S10 至 S12 位于第七、八日。原 18 句另见[七段版录音表](script/Recording.csv)。入选人声及呼吸保存在 `sound/voices` 和 `sound/watch`，均为 24 kHz 单声道。设计与剪辑参数见 `script/design.json`、`script/mix.json` 和 `script/watch.json`。

| 声音文件 | 规格与内容 |
| --- | --- |
| `sound/TenDays.flac` | 48 kHz、24 位立体声，211 秒。另附中文、日文及双语 SRT 字幕，各 66 条。 |
| `sound/stems/TenDays-Cast.flac`、`TenDays-ME.flac` | 211 秒的双人声与无人声伴奏。分别做了响度控制，直接相加时音量与总混音不同。 |
| `sound/Whistle.wav` | 48 kHz、24 位立体声，129 秒。七段版有 40 条字幕。 |
| `sound/stems/Kuzan.flac`、`Sakazuki.flac`、`cast.flac` | 七段版分角色对白及人声合轨。分轨从第零秒对齐。 |
| `sound/stems/tide.flac`、`action.flac`、`score.flac`、`MusicEffects.flac` | 七段版环境声、动作拟音、配乐及无人声伴奏。 |
| `sound/stems/Crosscurrent.flac` | 十日篇新增的 42 秒短组曲。第一段写雨里追逐，第二段接海峡交锋。 |

### 在本地替换某一句

先完成下方的 Python 环境安装。将有权使用的单句录音放在本地文件夹中，按台词编号命名，如 `my-lines/K6.wav` 和 `my-lines/S11.m4a`。支持 WAV、AIFF、FLAC、M4A、MP3 和 OGG。每句只放一个文件。

```sh
.venv/bin/python studio/dub.py --long --takes my-lines --check
.venv/bin/python studio/dub.py --long --book --takes my-lines --name watch
.venv/bin/python studio/dub.py --long --omit K --name rehearse-k
```

第一条只校验时长，第二条混入指定录音并在 `recast/watch/` 导出新的 `TenDays_Soundbook.html`。单句试听、章节和全剧采用同一份新录音，未替换的单句仍保留原有试配。第三条空出青雉的全部台词和气声，供试录。省略 `--long` 可处理七段版。仅导出音频时，`--takes` 与 `--omit` 可以合用。`--book` 适用于提供单句录音的十日完整版，不能同时指定 `--omit`。超时的录音会尝试在 13% 以内保调加速，仍不合适时逐句提示。原始录音与现有母带保留。

结果写到 `recast/名称/`，含 MP3、WAV、人声分轨、三份字幕和时间报告 `takes.json`。脚本直接混入单句录音，采用原场景的声像与回声，无需模型。录音只在本地处理，个人试录不会进入发行包。

## 本地重建

在本目录执行。建议 Python 3.11，安装支持 libx264、AAC、libmp3lame 的 FFmpeg 及 FFprobe。网页只需 Python 和 FFmpeg。下方其余命令使用独立环境。

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python studio/build.py verify
```

重建命令会更新对应文件。若要保存原版，先保留下载的 ZIP。在副本里逐项执行即可。

| `.venv/bin/python studio/build.py` 后接 | 用途 |
| --- | --- |
| `pages` | 更新静态网页、文字稿和广播剧字幕 |
| `radio` | 用入选人声重做两版广播剧、独立场景、拟音、分轨、配音表和试听 |
| `pdf` | 重排 24 页与 12 页两本画册，需要下述字体 |
| `coast` | 重做环境短片的配乐文件与声效混音。更新影片中的音轨还需运行 `movie --preset fine` |
| `movie --preset draft` | 重建三张环境图，并输出 960 × 540 试片 `.work/Drift-draft.mp4` |
| `movie --preset fine` | 更新 1920 × 1080、24 fps 的 `world/Drift.mp4`，每帧采样 28 次，三个近景采样 56 次 |
| `all` | 依次生成画册、两套音频、高清影片和网页并验收 |
| `verify` | 核对页面、画册文本与图片、字幕时序和声轨，完整解码并检查 1,728 帧与 20 个章节 |

**画册**　已嵌入排版所需字形。重新排版默认使用 macOS 的宋体、黑体、Baskerville 和 BIZ UD 明朝。也可把有使用权的独立 TrueType 字体文件放在 `WHISTLE_FONT_DIR` 指定的目录。中文三种字重命名为 `Song.ttf`、`Bold.ttf`、`Black.ttf`，黑体两种字重为 `Grotesk.ttf`、`Small.ttf`，西文为 `Bask.ttf`、`It.ttf`，日文为 `JP.ttf`。自选字体后需复核换行。

**声音**　默认从随包配乐分轨和入选人声重混。保留的初版与码头试音是固定的试听素材。若要从乐谱重新演奏，可给 `radio` 或 `coast` 加 `--perform` 使用本地采样库。首次可改用 `--fetch` 下载并校验 233 个样本，约 363 MB，需 curl。缓存默认在 `.work/takes`，可用 `VSCO_DIR` 更改。安装依赖后，普通构建与验收均可离线进行。

**三维**　渲染要求支持 Metal 的 Mac 和 Xcode 命令行工具。几何、运镜、光照和着色器均在 `world`。镜头缓存按渲染源码与参数区分，重跑可复用已完成的片段。下面演示单帧出图、采样检查机位与检查已交付影片。

```sh
.venv/bin/python world/shoot.py --preset fine --still 54.6 --output .work/chain.png
.venv/bin/python world/clearance.py --fps 6
.venv/bin/python world/audit.py world/Drift.mp4
```

**单文件画册**　执行 `.venv/bin/python studio/soundbook.py`，输出至上一级 `out/TenDays_Soundbook.html`。脚本按原始像素尺寸嵌入画稿和 38 份音频，回读比对每份音频。`studio/reader_audio.py` 可从无损总混和入选人声重新导出 13 章与 24 句试听。

**打包**　运行 `.venv/bin/python studio/pocket.py` 可生成小型预览包，画册以 JPEG 嵌入原尺寸图版，另含单文件有声画册、720p 影片与主要 MP3、SRT。生成预览包需要画册字体。运行 `.venv/bin/python studio/publish.py`，验收通过后在上一级 `release` 目录生成 `Punk-Hazard.zip` 和校验文件。可用 `--output` 指定另一个 ZIP 路径。脚本按明确的文件清单打包，排除工作缓存、模型、个人试录和第三方参考片。解压后，在尚未修改的项目目录用 `shasum -a 256 -c SHA256SUMS` 检查所有文件。

## 创作与参考

- 原作背景可查 [漫画第 67 卷介绍](https://one-piece.com/comics/o67/index.html)、[动画第 570 话](https://one-piece.com/anime/570/index.html)、[青雉人物页](https://one-piece.com/character/kuzan/) 与 [赤犬人物页](https://one-piece.com/character/Sakazuki/)。图文版末页列出更多出处与补写范围。
- 十幅彩画与十页漫画由 ImageGen 绘制，构图及提示词见[彩画说明](art/README.md)与[双色漫画说明](art/inserts/README.md)。日语人声通过本地 Qwen3-TTS 设计并试录，混音与拟音代码位于 `studio`。
- [子安武人事务所](https://tsf-official.com/talent/takehito-koyasu/)有「壮年」试听。[立木文彦事务所](https://osawa-inc.co.jp/men/tachikifumihiko/)有「セリフ1」。万代南梦宫的[角色资料和短片](https://oppw4-20.bn-ent.net/movie/pv_character/)来自《海贼无双 4》，服装与决斗时期有别。
- 《回流》《侧流》和《海峡初生》分别配有 MIDI 总谱。乐器采样使用 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/)（CC0），[采样仓库](https://github.com/sgossner/VSCO-2-CE) 的版本及文件校验信息见 `studio/samples.json`。
