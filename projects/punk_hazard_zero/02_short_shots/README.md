# 庞克哈萨德 · 短镜拆解 V06-02

[外港救援 V02 · 30 秒精修与左右对照](http://127.0.0.1:8787/media/projects/punk_hazard_zero/screen_tests/short21_v02/index.html)　[本次补拍记录](../screen_tests/short21_v02/README.md)

[开场 30 秒 · 21 镜连看](http://127.0.0.1:8787/media/projects/punk_hazard_zero/screen_tests/short21_v01/index.html)　[项目内试剪记录](../screen_tests/short21_v01/README.md)

[从第一条开始审阅](http://127.0.0.1:8787/?project=punk_hazard_zero&step=short_shots&clip=D01-01&profile=seedance)　[刀背撞颌](http://127.0.0.1:8787/?project=punk_hazard_zero&step=short_shots&clip=D05-07&profile=seedance)　[首尾衔接示例](http://127.0.0.1:8787/?project=punk_hazard_zero&step=short_shots&clip=D14-08&profile=kling)

## 外港救援 · 前十镜

[看人物分镜](continuity_v02/index.html#D01-05)　[第五镜的六套审阅稿](http://127.0.0.1:8787/?project=punk_hazard_zero&step=short_shots&clip=D01-05&profile=seedance)　[静态图来源与提示词](continuity_v02/prompts.json)　[旧版试剪](../screen_tests/short10_v01/index.html)

本次修订 D01-01 到 D01-10，保留原剧本和原分镜编号。开场 302 帧，D01-11 仍从零起算的第 302 帧开始。第五镜 72 帧，另备悬手起幅与触水落点。第六镜继续保留库赞，冰脊引向船边水兵。第七至十镜由萨卡斯基用黑皮手套握绳、挡回抽并解结。水兵右腕受缚、左手撑栏。

本版有 7 张新静态图，另沿用 4 张已确认的剧情分镜。单图方案第五镜采用悬手图，首尾图方案加上触水图。多参考方案另附本镜人物图。图像工具未提供底层模型编号，记录为 null。原始输入图路径相对项目根目录，输出图路径相对 continuity_v02。旧试剪仍引用 versions/V06-01 的拆解。

## 审阅

先看中间的入画、动作和落点，点左右相邻镜头核对方向、视线与动作。下方可展开原文和美术参考。右侧切换模型后可修改各自的提示词，写好批注，选「保存草稿」「待改」或「通过并下一条」。保存时采用当前模型。每条保留其他模型的修改，交接只取已通过的选择。离开前请保存修改。

五分钟成片有 16 场，225 个剪辑位置，每段取用 1–3 秒，共 7,200 帧。六套模型共提供 1,350 份备选提示词。303 张图库分镜中有 160 张与当前剧本逐段对应，另有 29 张历史分镜可作对照，114 张原文或时码已变化的旧图留在原库。每个动作的来龙去脉以剧本为准。

## 衔接

- 切镜时核对上镜落点与下镜入画，允许换机位。
- 23 处连续动作要取上一镜选片在剪辑出点之前的最后一帧。此类输入显示「待提帧」。模型多生成的尾部留量要先裁掉。
- 3 处共用衔接分镜。可灵、万相和 H3 模板传入首尾图，Seedance 和 HappyHorse 用参考图提示收势，Veo 模板靠首图和文字控制。
- 跨镜台词共用同一台词编号，后期保持一条连续声轨。时码以十分之一秒标记，剪辑使用 24 fps 的绝对帧界。清单中的 in_frame 从零开始，out_frame 不含该帧。

## 制作文件

direction.tsv 按时间排列原始动作、镜位与声音。continuity_v02/acting.py 覆盖前十镜的剪辑时码和表演，保留原稿索引。prepare.py 同步输出阅片页使用的 shots.js。行首等号表示接上一镜的剪辑末帧，加号表示承接同一张分镜。plan.json 存储离线计划。单条审阅进度保存在项目状态的 short_shots 步骤中。

在项目根目录执行 `python3.11 projects/punk_hazard_zero/02_short_shots/verify.py` 可离线核对时码、对白和输入图。修改拆解后执行同目录的 prepare.py 重建计划。计划内容变化后，新版需要重新审阅。旧版记录会在新版首次保存时归档。

逐条通过后点「确认拆解，交给试拍」，可在镜头试拍里下载已审清单。清单保留项目内图片路径、待提帧依赖和模板占位符。交接不会上传素材或提交生成任务。
