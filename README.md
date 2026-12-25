# 冰与火之海

## 从 GitHub 恢复媒体

克隆后，在新克隆的仓库根目录运行以下命令。需要 GitHub CLI、tar 和 shasum，下载及解包共需约 26 GB 可用空间。也可从 [媒体发布页](https://github.com/InfronAI/OnePiece-3D/releases/tag/media-v1) 手动下载全部 tar 包和 SHA256SUMS 到同一个空目录。

```sh
(
  set -e
  media=$(mktemp -d)
  gh release download media-v1 --dir "$media"
  (cd "$media" && shasum -a 256 -c SHA256SUMS)
  for archive in "$media"/media-*.tar; do tar -xf "$archive"; done
  shasum -a 256 -c MEDIA.sha256
)
```

校验通过后可删除下载的 tar 包。原项目忽略的 build、reference、release 和 renders 目录未发布，指向这些目录的链接依赖本地文件。

[打开本地作品集](观看.html)　[离线观看包](release/Watch.zip)　[完整动画](out/Strait_JP_v3.mp4)　[有声漫画](out/HalfStep.html)

《半步》是青雉和赤犬的静态同人漫画与广播剧。《裂海》是原创角色的动作动画，使用日语合成试配。两套声音和角色各自独立。离线观看包解压后打开“观看.html”，请保留相邻的 out 和 manga 文件夹。

# 半步　庞克哈萨德的十日

[打开有声漫画](out/HalfStep.html)　[55 秒试听](out/HalfStep_Cut.mp3)　[原句版全剧](out/HalfStep_Voices.mp3)　[原句版印刷稿](manga/output/pdf/HalfStep_Cast.pdf)　[离线包](release/HalfStep.zip)　[工程包](release/HalfStep-source.zip)　[制作说明](manga/README.md)

24 页静态同人漫画，日语广播剧 3 分 56 秒。第 12 页看两人当年怎样交班，第 14 至 17 页看冰雉和红莲交锋，第 23、24 页回到现在。页面手动翻阅。默认播放的原句版用现有节目和动画的 23 句对白、指定参考片的 8 句喊招重新剪辑。演员没有为本作录音，参考片喊招的署名未核实。选择试配版可听含 20 句合成对白的另一套台词。

---

## 《裂海》动作修订版

[16 秒精剪](out/Strait_Action.mp4)　[完整 H.264](out/Strait_JP_v3.mp4)　[小体积 HEVC](out/Strait_JP_v3_HEVC.mp4)　[半速对照](out/Strait_Action_AB.mp4)　[成品包](release/Strait-Action.zip)　[源码包](release/Strait-Action-source.zip)　[制作说明](action/README.md)

**含快速闪光和反色。** 75.85 秒，1902 × 1080，60 帧每秒。两种编码都保留 48 kHz 的四条音轨和两条可选字幕。默认播放动作版日语，还可选无对白版、第二版与初版日语。对白驱动可见三维面部的开合。动作、声音和画面检查见[第三版报告](out/Strait_v3-audit.json)。

在放映室里可以看[回旋踢前后对照](index.html?frame=622&compare=prev&view=pair)、[拳面触地](index.html?frame=664&compare=prev&view=pair)、[第二次碎冰](index.html?frame=2255&compare=prev&view=pair)和[重拳转肩](index.html?frame=2429&compare=prev&view=pair)。切换版本时保留帧号。默认新版曲线来自本次重新测量，早期像素相似度报告只对应原来的影片。源码包的重建入口为 `make performance`。

---

# 裂海　初版制作资料

银发冰卫和赤袍熔卫在风暴海峡交手。海水沿两人脚下冻结，晶隼和炎兽在空中相撞。最后一拳沿海面推入冰峡。

**含快速闪光和反色。** 长片在约 9.28、34.67、41.42 和 62.35 秒有连续闪光，短片集中在第 6 秒。放映室默认暂停。

[打开分镜放映室](index.html)　[初版日语高清版](out/Strait_JP.mp4)　[中文字幕](index.html?sub=zh)　[逐帧审片记录](out/review.md)　[美术设定](film/art/README.md)　[日语配音](film/voices/README.md)

## 观看

解压后保留文件夹结构，直接用浏览器打开 `index.html`。播放时不需要服务器、模型账号或网络。浏览器不支持本地视频时可直接播放 MP4。

| 版本 | 动画成片 | 剪辑与预演 | 字幕与动作参考 |
|---|---|---|---|
| 裂海 · 日语配音 | [高清 H.264](out/Strait_JP.mp4) · [紧凑 HEVC](out/Strait_JP_HEVC.mp4) | [日语剪辑时间线](out/Strait_JP.otio) | [中文 SRT](out/Strait.zh.srt) · [日文 SRT](out/Strait.ja.srt) |
| 裂海 · 无台词 | [高清 H.264](out/Strait_anime.mp4) · [紧凑 HEVC](out/Strait_HEVC.mp4) | [三维版](out/Strait.mp4) | [952 × 540 无声版](out/Strait_motion.mp4) |
| 8 秒对冲 | [动画和三维混合版](out/Clash_8s_anime.mp4) | [全程三维](out/Clash_8s.mp4) | [960 × 540 无声版](out/Motion_8s.mp4) |

初版长片画面为 1902 × 1080、60 fps，共 4551 帧，时长 75.850 秒。前 4314 帧包含 57 个动作镜头，最后 237 帧为黑场。片尾仍有配乐和海浪余音。HEVC 版采用与参考文件相同的 16000 Hz 画面时基、每 300 帧一个关键帧和 44100 Hz 音频时基。HEVC 文件的音轨为 75.882971 秒，比画面长约 33 毫秒。高清 H.264 版保留更密的关键帧，便于逐帧查找。日语配音两版均使用相同的 44100 Hz 音轨，无台词高清版使用 48000 Hz 音轨。

短片画面为 1920 × 1080、24 fps，共 192 帧。它单独呈现分享对话中的冰晶棱枪与熔岩环。第 113 至 149 帧由本地三维渲染，枪尖与环缘在第 144 帧接触。

### 放映室操作

- 工作区默认播放第三版日语配音，字幕关闭。[第二版](index.html?audio=v2)和[初版](index.html?audio=v1)也可以单独选择。可以切换到[中文字幕](index.html?sub=zh)、[日文字幕](index.html?sub=ja)或[无台词版](index.html?audio=score)。切换时保留画面帧号。两个下载按钮跟随所选版本。差值叠加会隐藏字幕。

- 从镜头表选择段落，或在 `F` 数字框内输入帧号并按回车。时间码按“分、秒、帧”显示，从第 0 帧起算。例子有[腕甲受击](index.html?frame=549)、[反色](index.html?frame=558)、[回旋踢](index.html?frame=622)、[撞拳](index.html?frame=2455)、[十字光](index.html?frame=2496)、[黑场起点](index.html?frame=4314)和[短片接触帧](index.html?film=clash&frame=144)。
- 按 `V` 切换动画和三维版，按空格播放或暂停，按 `←` 和 `→` 单步，按 `[` 和 `]` 换镜头。`L` 循环单镜，`M` 静音，`F` 全屏，`Home` 和 `End` 到片头和最后一帧。
- 用下拉菜单选择另一个版本、动作参考或本地文件。可以拖动分隔线、并排观看或切换声音。手机窄屏的并排模式上下排列。导入的视频仅在本机读取。播放同步受解码负载影响，精确检查时请暂停单步。
- 选择对照画面后按 `D` 或点“差值叠加”。两路画面相同的区域呈黑色，有颜色的区域表示显示像素不同。可[对照两版动作](index.html?frame=622&compare=alternate&view=pair)或[检查 HEVC 压缩差异](index.html?frame=2209&compare=print&view=difference)。该模式依赖浏览器解码、缩放和色彩转换。原尺寸数值请以审片记录为准。
- 打开“逐帧对比”，在“亮度”和“相邻帧差”间切换。亮度图显示画面的平均明暗。帧差图显示连续两帧的 RGB 平均绝对变化量，运动、光效、切镜都会改变读数。放大单镜和查找帧差峰值时排除切入帧。[查看突入的帧差](index.html?frame=2209&scope=change)。
- 有完整审片记录时，点击图下方的按钮可定位本镜亮度差最大、帧差误差最大或 SSIM 最低的帧。导入新视频不会改变测量基准。素材编号右侧的小数表示两个相邻源帧之间的采样位置。加号表示画面还用了另一张底图。“3D / 底景”表示天空和海面来自素材，“3D / 取色”表示仅用素材的一角给三维场景上色。“冲击光”显示逐帧绘制的明暗形状。将鼠标移到素材编号上可以查看各层来源。

## 依据和差异

方案来自[分享对话](https://chatgpt.com/share/6b24aaa9-e2c0-83ea-a581-3ed20e5d9d61)。长片时间与光色的参考为反叛的抽卡师发布的 [B 站视频 BV1MBmdzrEgv](https://www.bilibili.com/video/BV1MBmdzrEgv/)。分镜边界结合连续画面、帧差与动作衔接人工标定。参考片的精确剪辑工程和原始分层素材不可用。

原创设定采用银色高马尾、青色面纹的冰卫，以及棕红短须、深红披风的熔卫。长片采用原创视频素材、可编辑的三维动作、局部特效、原创音乐和拟音。参考视频仅用来本地观看和测量，工程包不包含原片。输出中没有嵌入原片画面、对白、配乐或水印。日语版的 17 句台词为本片另写，两种声音均由文字设计，与原片演员和台词有区别。人物、动作、景别、特效形状、音乐和部分剪辑点与原片有差异，未达到逐像素复现。

有些画面仍会出现衣褶和手指细节变化，快速移动的边缘可能发软。三维版的服装、头发、水面和破碎物体采用程序化几何与着色，保留了可见的切面。3D 预演与动画版共用分镜和动作节奏，模型素材的姿势和相机轨迹会有偏移。

[逐帧数据](out/frame-comparison.csv) · [逐镜统计](out/shot-comparison.csv) · [画面、声音与时间戳](out/comparison.json) · [解码与交付校验](out/verification.json) · [各版光色](out/color-review.csv)

SSIM 反映画面局部结构，不能折算成还原百分比。PSNR 与 SSIM 对应原尺寸解码帧。亮度和帧间变化在 96 × 54 的面积缩小图上测量。逐帧对比覆盖所有帧，动作段汇总排除黑场。光色表采用每四帧一次的分镜采样口径。

## 剪辑和声音

| 时间线 | 主画面 | 文件 |
|---|---|---|
| 长片 58 段 | 日语配音 · 17 个中日文台词标记 | [Strait_JP.otio](out/Strait_JP.otio) |
| 长片 58 段 | 无台词动画 · 3D | [Strait_anime.otio](out/Strait_anime.otio) · [Strait.otio](out/Strait.otio) |
| 短片 5 段 | 动画 · 3D | [Clash_8s_anime.otio](out/Clash_8s_anime.otio) · [Clash_8s.otio](out/Clash_8s.otio) |

[OpenTimelineIO](https://opentimelineio.readthedocs.io/en/latest/tutorials/otio-timeline-structure.html) 时间线把相应的成片按镜头切开，包含相对路径、动作标记和一条连续的 WAV。移动时请一起保留 `out/` 里的 MP4 与 WAV。若软件要求重新连接媒体，指向同一目录。时间线可修改切点和顺序，镜头内的原始采样与合成参数保存在下方的工程文件里。

[日语混音](out/Strait_JP.wav) · [对白和发力分轨](out/audio/Strait_voice.wav) · [无台词混音](out/strait.wav) · [配乐分轨](out/audio/Strait_score.wav) · [拟音分轨](out/audio/Strait_foley.wav) · [原谱 MIDI](out/audio/Strait.mid) · [短片混音](out/clash.wav)

这些 WAV 为双声道、48 kHz、16 位 PCM。长片每个声道 3,640,800 个采样。音乐使用本地合成与系统乐器，音效包括海浪、水下闷响、冰裂、碎片和撞击。合成主轨时还会做瞬态避让、均衡、动态控制和限幅。直接相加两条分轨会有区别。

日语版在本地用 [Qwen3-TTS VoiceDesign](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit) 生成声线。17 句台词和 7 个换气、发力声按动作配入。未做口型替换。参见[配音说明、提示词与台词表](film/voices/README.md)。日语版与无台词版的视频流一一对应，封装时验证画面数据和时间戳一致。

## 工程入口

| 文件 | 修改内容 |
|---|---|
| [长片表](film/strait.csv) · [短片表](film/clash.csv) | `first` 含起点，`end` 不含终点。`scene` 为镜头索引。 |
| [长片动画剪辑](film/edit.json) · [短片动画剪辑](film/clash-edit.json) | 源片、入点、出点和变速锚点。源片从 0 开始，按 24 fps 读取。 |
| [长片帧表](out/strait-edit.csv) · [短片帧表](out/clash-edit.csv) | 逐帧列出镜头、最近原画、计算所用前后帧和相位。源帧为 `-1` 表示黑场，底图为 `-1` 表示无需第二张视频底图。`source_role` 记录素材用途，`module` 给出对应的合成模块。 |
| [取景](film/lens.json) · [运动取样](scripts/cadence.py) · [保留原画的间隔](film/holds.csv) | 缩放、焦点、速度线、切镜保护和运动补偿。 |
| [镜头配色](film/anime.csv) · [曝光](film/light-anime.csv) · [印片微调](film/trim-anime.csv) | 动画版按镜头和显示帧调节亮度、饱和度与反差。三维版读入 `palette.csv`、`light-render.csv` 和 `trim-render.csv`。 |
| [冲击光](film/impacts.csv) · [反色](engine/color.metal) · [逐帧光形](engine/finish.metal) | 格挡、翼展、对拳、枪锋四组冲击光，共 52 条。动画版在第 557 帧仍保留三维腕甲，第 558 帧开始反色。修改 `polarity` 的正负可翻转冲击光黑白。 |
| [碎片事件](film/accents.csv) · [弹道](engine/debris.hpp) · [材质](engine/spray.metal) | 水花、冰晶、碎羽和熔屑的发生时刻、位置、初速、尺寸与受力方向。 |
| [场景入口](engine/direction.hpp) · [动作编排](engine/choreography.hpp) · [短片几何](engine/clash.hpp) | 三维人物、镜头、肢体约束、碰撞路径和碎片弹道。 |
| [合成器](engine/finish.mm) · [海面与热浪](engine/storm.metal) · [冰柱与熔岩](engine/surge.metal) · [前后景](engine/hook.metal) | Metal 局部合成，包括[穿过冰洞](index.html?frame=593)、热浪、蒸汽、焦散和突入的前后景。 |
| [台词](film/voices/lines.csv) · [发力](film/voices/efforts.csv) · [声场和混音](scripts/cast.py) · [字幕和封装](scripts/dub.py) | 日语版的音色、每句时长、音量、声像和双语字幕。 |
| [旋律和配器](scripts/music.py) · [节奏](scripts/rhythm.py) · [声场](scripts/ocean.py) · [混音](scripts/mix.py) | 配乐、音效事件、声像和主输出。 |

长片共有 32 段 1080p 素材。4314 个动作帧中，2156 帧采样单张原画，2158 帧从相邻视频帧做运动补偿。单张采样也可以作为三维场景的着色参考。补帧时独立处理每一对输入，局部修改无需从片头开始推算。采样发生在加入镜头震动、动态曝光、体积效果和碎片之前。切镜、闪光和指定的手部接触会避开跨素材补帧。三维快门和叠化另由合成器控制。短片另有一段 720p 素材放大至 1080p，与精确定位的三维段衔接。

以 `["art01a", 17, 53, [[34, 33], [58, 46]]]` 为例，源帧范围是 17 到 52，镜头内的第 34、58 帧分别钉在源帧 33、46。`parts` 内每段的首个值是镜头内的累计结束位置。修改镜头长度时，同时检查变速点、特效、声音和测试。

七处镜头会单独读取另一张原画。这一层可作背景，也可以贴在动态几何体上。帧号和素材编号都从零开始。

| 镜头 | 素材分层 | 动作 |
|---|---|---|
| [海面交锋](index.html?frame=12) | `art01a` 第 0 至 16 帧，远景为同段第 75 帧 | [近景动作](engine/breaker.metal)与远处海岸分层，第一轮水花和冷雾沿交手方向散开。 |
| [突入](index.html?frame=2209) | `art09a` 第 88 帧的拳锋与衣袖，背景为第 86 帧 | 第 2208 至 2210 帧完成横移和制动。 |
| [寒拳](index.html?frame=2341) | `art28b` 第 67 帧取色，`art10a` 第 88 帧保留肩背和面孔 | 第 2338 至 2343 帧，[三维冰拳与前臂](engine/encase.hpp)掠过镜头，露出冰卫的眼睛。 |
| [炽吼](index.html?frame=3473) | `art15a` 第 72、73 帧 | 第 3473、3474 帧，[上颚和喉火](engine/gust.metal)沿不同的方向过渡。 |
| [垂降](index.html?frame=3515) | `art15a` 第 95 帧的底景，第 94 帧的炎兽头部 | 第 3515 帧叠入上个角度的喉火，镜头切到[海峡上空](engine/skydive.hpp)。 |
| [碎羽](index.html?frame=3815) | `art16a` 第 75 至 109 帧，第 75 帧也用于羽翼表面 | [冰喙和晶翼](engine/rime.hpp)分为 316 块。第 3809 帧[熔拳](engine/shatter.hpp)触喙，第 3810 帧首批碎片脱离。 |
| [遮天](index.html?frame=4060) | `art26b` 第 32 至 64 帧的奔跑动作，背景为 `art19a` 第 2 帧 | [熔拳与投影](engine/overhang.metal)从上方压进画面，随镜头下降逼近冰面。 |

两层可在帧表的 `source_frame_24` 与 `background_frame_24` 列中查到。[剪辑脚本](scripts/edit.py)按取景范围载入用到的背景。替换前景素材的编号或入点时，请同时检查分层范围。局部渲染仍使用同样的分层顺序。

### 动画版的三维动作

[镜头区间表](scripts/edit.py)中的 `STAGING` 与放映室、帧表共用。区间包含起点，不含终点。单帧和运动补偿的数量描述读取原画的方式，下表说明读到的画面怎样参与成片。

| `source_role` | 长片帧数 | 用途 |
|---|---:|---|
| `tint` | 3459 | 三维场景决定人物和动作，只从视频素材中提取局部色彩。 |
| `backdrop` | 118 | 晶壁和垂降两镜保留海天或冰崖底景，动作由三维场景生成。 |
| `overlay` | 594 | 原画与局部三维物体、投影或第二张底图分层合成。 |
| `drawing` | 117 | 原画按镜头变速，加入取景、光色和特效。 |
| `ink` | 26 | 翼缘黑白弧线 10 帧，拳锋与十字光 16 帧。 |
| `black` | 237 | 片尾黑场。 |

短片的 `geometry` 段从第 113 帧到第 149 帧，直接使用三维渲染。以下帧号均为长片动画版和日语版。三维预演的首次格挡在第 557 帧，各版的剪辑标记分别记录接触时点。

#### 破潮与空袭

- [扣臂](index.html?frame=31)时，[五根手指](engine/clasp.hpp)依次贴住前臂。第 38 帧袖面结冰。第 101 帧拉到全景后，[手掌和冰壳](engine/rupture.hpp)仍跟着同一条手臂运动。第 120 帧冰壳开始碎裂，第 127 帧松手。
- [晶壁](index.html?frame=162)中，冰卫在第 160 帧用右掌撑住冰面，[熔拳](engine/bastion.hpp)在第 162 帧抵住冰壁，第 177 帧撞碎冰壁。转到[低机位](engine/takeoff.hpp)后，第 217 帧手掌离冰，第 222 帧双脚腾空。
- [俯冲](index.html?frame=361)时，摄影机从[五支冰枪](engine/plunge.hpp)之间穿过。第 445 帧[熔卫拦枪](engine/vault.hpp)，碎冰弹上侧壁。第 492 帧踏上岩台，第 504 帧跃起。
- [接招](index.html?frame=549)的[腕甲和拳锋](engine/parry.hpp)在第 549 帧接触。第 568 帧起镜头穿过冰洞，[回旋踢](engine/turnkick.hpp)的靴跟在[第 622 帧](index.html?frame=622)扫中肩领。[熔卫](engine/landfall.hpp)的两脚分别在第 657、662 帧踩上岩面。

#### 坠海与脱困

- [第一枚火核](engine/downpour.hpp)在第 727 帧离手。第 942、949 帧冰卫[连续两步踏水](engine/shorebreak.hpp)，四枚火核依次入水。第 1112 帧[中央冰尖](engine/whitecap.hpp)穿出浪顶。
- [冰下镜头](engine/subglacial.hpp)里，两枚火核先后触冰。近处的火核在第 1215 帧击穿冰层。第 1248 帧[冰架抬起](engine/breakoff.hpp)，冰卫沿坡奔跑。第 1346 帧[三支冰枪](engine/uphill.hpp)从指尖飞出，第一支在第 1389 帧撞上熔拳。
- [破围](index.html?frame=1418)由 [138 块碎冰](engine/splinters.hpp)沿冰层厚度向外飞散。冰卫侧身让过拳锋，在第 1497 帧[接住熔拳](engine/grip.hpp)。第 1522 帧转入[反踢与冰牢](engine/counterturn.hpp)，第 1537 帧踢中腰侧，第 1577 帧冰壳封闭。
- [坠球](index.html?frame=1660)里的[冰球](engine/descent.hpp)在第 1660、1686、1695 帧触礁。冰卫在第 1682 帧落地。[炎兽破壳](engine/hatch.hpp)把球面分成 275 块，最早从第 1768 帧脱离。

#### 双生与寸击

- 第 1913 帧[晶隼离掌](engine/uplift.hpp)。第 1967 帧摄影机转到[冰台侧面](engine/gorge.hpp)追拍。第 2019 帧摄影机进入[炎兽口中](engine/snap.hpp)。喙尖在第 2062 帧越过獠牙，第 2070 帧羽翼触牙。
- [冰焰相撞](index.html?frame=2092)时，[两兽和两名守卫](engine/crossing.hpp)共用一组空间坐标。第 2134 帧冰翼开始碎裂。冰卫和熔卫分别在第 2174、2177 帧蹬离脚下的岩台。
- [突入与破冰](engine/ricochet.hpp)连接闪身、格挡和落地。第 2208 至 2210 帧用[前景拳锋](engine/hook.metal)掠过画面。第 2281 帧[冰壳从拇指开始生长](engine/encase.hpp)，第 2301 帧包住手指。第 2357 帧[冰拳离腕](engine/outrush.hpp)。
- [跟拍重拳](engine/delivery.hpp)从熔卫身后望向对岸。第 2381 帧双脚落地。镜头越过肩头，第 2428 帧可见迎击的冰拳。第 2448 帧转到[对拳近景](engine/hammerblow.hpp)，两拳先隔空接近 7 帧，从[第 2455 帧](index.html?frame=2455)起相抵 30 帧。第 2496 帧亮光收成十字。

#### 裂境与分海

- 冲击波沿[冰架裂缝](engine/breakline.hpp)向外扩散，摄影机潜入[浪管](engine/bore.hpp)。第 2726 帧熔拳触冰。第 2762 帧熔卫落到[倾斜冰坡](engine/ridgerun.hpp)上。第 2841 帧冰卫发射冰枪，第 2875 帧枪尖击中拳面。
- [凿壁](index.html?frame=3003)的[冰甲、熔拳和崖壁](engine/intercept.hpp)在同一空间。第 2969 帧熔拳击中腕甲，第 3003 帧撞上冰壁。
- [分海](index.html?frame=3196)的 179 帧使用[同一个三维场景](engine/shelf.hpp)中的摄影机、断层、岸壁、两名守卫和水花。冰面色调取自 `art29b` 的一角。熔岩和海水见[表面着色](engine/shelf.metal)。

#### 再临与终拳

- [霜羽再生](index.html?frame=3305)从冰卫的手腕开始，摄影机绕到冰台侧方。晶隼越过镜头，[三维羽片](engine/glide.hpp)在第 3382 帧碰碎冰柱。修改[手臂与起飞路径](engine/flight.hpp)、[羽翼模型](engine/spirits.hpp)和[冰雾](engine/flight.metal)可分别调整出手时机、拍翼和能见度。
- [掠浪](index.html?frame=3602)的[晶隼和五道浪脊](engine/skimming.hpp)由同一机位拍摄。水滴从浪尖抛出，翼下和颚下的水面分别反射蓝光和火光。
- [咬合](index.html?frame=3676)以 `art16a` 的颚部为基准，[295 片晶羽](engine/pinions.hpp)从翼上抛出。火羽遮住镜头后，[晶隼](engine/reentry.hpp)从下方飞入，第 3710 帧再见喙尖。
- [日轮倾覆](index.html?frame=3858)的主体每五帧变换一次姿势，[熔岩硬壳和三道浪](engine/bowspray.hpp)继续运动。第 3933 帧左侧浪峰越过画面中线。[末轮齐射](engine/salvo.hpp)的 21 支冰枪逐一与拳面求交。
- [熔拳投影](engine/overhang.metal)掠过冰卫后，摄影机在[冰峡](engine/narrows.hpp)中追上他。第 4159 帧靴底激起浪花，第 4168 帧后冰卫离开画面。两岸逐渐冻结，熔拳在第 4306 帧冲到镜头前。

#### 快门与叠化

[合成器](engine/finish.mm)为下列帧单独渲染第二个角度或时刻，在[着色器](engine/finish.metal)中按快门时间、画面位置或碎片遮挡混合。局部重渲染从切点开始时也会重建需要的前一姿势。

- 第 23 至 24、101、150、201、289 至 291、637、1067、1131、1239、1329、1417、1520 至 1521、2371、2430、2485、3635 帧有相邻姿势的短暂叠化。
- 第 430 至 519、1948 至 2018、2377 至 2403、2432 至 2446 帧在同一条动作轨迹上取两个时刻，保留快速摆动时的拖影。
- 第 3693 至 3695、4097 至 4099 帧让下一镜提前进入。火羽和飞沫从两个镜头前方掠过。

大部分三维段的运动和材质分开维护。`engine/` 里的 `.hpp` 文件定义关键姿势、物体和摄影机，`.metal` 文件控制表面、雾气和光效。最终调色使用 `film/trim-anime.csv`。[几何测试](tests/geometry.cpp)检查接触、落脚、视线遮挡、冰壳包围范围和碎块轨迹。三维人物、晶羽和墙体有明显棱面，切回原画时质感会变。

## 离线重建

完整渲染使用 Apple Silicon Mac、Metal、AudioToolbox、Xcode 命令行工具、Python 3.11、NumPy 和带 `libx264`、`libx265`、AAC、`setts`、`atempo`、`mov_text` 的 FFmpeg 与 FFprobe。长片的自适应补帧使用 [VideoToolbox 帧率转换](https://developer.apple.com/documentation/videotoolbox/vtframerateconversionconfiguration)，需要支持该处理器的系统和设备。实测系统为 macOS 26.6.1，FFmpeg 9.0.2。其他系统可直接看成片、读取时间线和数据。

准备好依赖后，以下步骤都不调用付费服务。完整重建会更新 `out/`，请先保留自己改过的成片。系统乐器音色、不同设备上的运动转换与编码器版本可能带来细小差异。

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python3.11 -m pip install -r requirements.txt
make assets
make all
```

- `make test` 检查几何、镜头、取样、音频、预算和时间线。`make verify` 解码成片与 16 段动作参考并校验源素材哈希。
- `make preview` 输出较小的 3D 预演。`make render` 重建三维版、动作参考与声音，`make anime` 重建动画版，`make print` 生成两遍压缩的 HEVC 放映版。
- `make dub` 读取已存的声音素材，以两版无台词长片为底片制作日语版和字幕。修改画面或混音后，可按 `make print`、`make dub`、`make verify`、`make report` 的次序更新成片和报告。
- `make catalog` 更新封面、分镜图、时间线、亮度与帧差曲线。`make release` 在 `release/` 生成带 SHA-256 校验清单的便携工程。完整渲染会自动更新索引和报告。
- 把 `BV1MBmdzrEgv.mp4` 放入 `reference/` 后运行 `make catalog`，放映室会启用“对照原片”。`make compare REFERENCE=/path/to/video.mp4` 接受同一规格的本地参考文件。没有参考视频时，`make report` 仍可利用保存的数值重建曲线，无法重新计算原尺寸 SSIM。
- 独立验证 OTIO 时，可选安装 `python3.11 -m pip install opentimelineio==0.18.1`，再运行 `python3.11 scripts/nle.py --validate`。

### 常用局部修改

```sh
# 只重算“回旋”的三维段
python3.11 scripts/produce.py strait --mode color --scene kick

# 输出动画镜头，写入 build 目录
python3.11 scripts/finish.py strait --only kick --output build/kick.mp4

# 无补帧预览，也可在不支持帧率转换的 Metal 设备上使用
python3.11 scripts/finish.py strait --only blast --hold --small --output build/blast.mp4

# 从交付的分轨重混，两条 H.264 画面均无损拷贝
python3.11 scripts/remix.py --pictures both --score-db -2 --foley-db 0

# 仅检查几张原画合成后的静帧
python3.11 scripts/contact.py 549 622 1537 2070 2209 2455 3003 4313 --full --out build/proof.jpg

# 有本地参考片时，可按当前成片拟合新的曝光表。生成文件保留在 build 目录
python3.11 scripts/relight.py anime --output build/relit-anime.csv
```

[16 段动作参考表](out/guides/segments.csv)中的每一行对应 `out/guides/` 下一个子目录，内有两张关键画面、无声预演和中文导演说明。将自制片段命名为段落名，例如 `renders/10-grip.mp4`，执行 `python3.11 scripts/conform.py renders --out build/revised.mp4`。默认保留动画版其余部分和整条混音。加入 `--base render` 可用三维版作为底片，`--small` 可先出 476 × 270 预览。程序不会覆盖已有的输出文件。

## 模型素材和成本

[33 段入选素材](film/takes)与[模型清单](film/takes.json)已随工程保存。三张原创设定图来自内置 ImageGen，逐张提示词见[美术目录](film/art/README.md)。通过 Infron 调用 Seedance 2.5 生成的入选片段以 24 fps 保存。生成阶段只提交原创设定和本地三维预演，原片仅留作本机参照。

[脱敏费用表](film/generation.csv)记录 41 次提交，39 次完成，2 次被拒且费用为零。累计结算 **92.608908 美元**，无待结算任务，授权总上限为 100 美元。`python3.11 scripts/infron.py ledger` 在本地读账。工程包不含密钥、上传地址、任务号和私有回执。只有手动调用可选云端工具时才需要 `requirements-cloud.txt`，普通构建从不提交生成任务。
