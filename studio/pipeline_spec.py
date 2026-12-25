"""Declarative specification for OnePiece Studio Industrial Production Pipeline.

Defines the 7 independent, auditable, discardable, and redoable production stages,
their upstream DAG dependencies, real workspace artifacts, executable commands,
and per-item registries (reference bible, 17 Jump manga panels, 30 overlays,
18 official VA lines, and quarantined AI sakuga lab takes).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PY_SYS = "/opt/homebrew/bin/python3.11"
PY_GPU = str(ROOT / "build" / "retake" / "cast" / ".venv" / "bin" / "python")


STAGES: list[dict[str, Any]] = [
    {
        "id": "bible_assets",
        "order": 1,
        "code": "STG-01",
        "name": "资产与画风基准库",
        "en_name": "Character Bible & Style Anchors",
        "cluster": "资产基准",
        "depends_on": [],
        "default_locked": False,
        "summary": "锁定青雉、赤犬、庞克哈萨德核心设定图与 23 句真实官方声优原声库，建立全片唯一画风与音色基准。",
        "guide": {
            "beginner_goal": "就像开拍前定妆：先把正片里最清晰的角色和场景帧抽出来当“唯一标准”，后面 17 张漫画和所有扩展画面都要对齐它们。",
            "how_to": [
                "点击下方 6 张参考基准图逐一放大确认：青雉眼罩、赤犬军帽与胸花、冰火峡谷色调是否清晰一致。",
                "若发现某张参考图偏糊或角度不好，点击灯箱内「退回重做」或「丢弃至回收站」。",
                "全部确认无误后，点击右下角「✓ 通过本步，进入第 2 步」继续。",
            ],
            "pitfall": "切忌用不同画风的网图拼凑参考，只要基准不统一，后面所有画面都会五花八门。",
        },
        "qa_criteria": [
            "6 张核心角色与场景参考图全部在线且 >= 1280px",
            "官方声优素材库（子安武人 / 立木文彦）可完整索引",
            "所有参考锚点均已人工确认风格一致性",
        ],
        "actions": [
            {"id": "audit", "label": "运行资产审计", "kind": "audit"},
        ],
        "artifacts": [
            "build/ext/refs/ref_both_538.jpg",
            "build/ext/refs/ref_kuzan_2348.jpg",
            "build/ext/refs/ref_akainu_2388.jpg",
            "build/ext/refs/ref_island_3150.jpg",
            "build/kling_demo/refs/kf_kuzan_saber.jpg",
            "build/kling_demo/refs/kf_akainu_meigo.jpg",
        ],
        "script": None,
        "discardable": False,
    },
    {
        "id": "core_restore",
        "order": 2,
        "code": "STG-02",
        "name": "第二幕正片无痕精修（定版锁定）",
        "en_name": "Act 2 Core Battle Restoration (LOCKED)",
        "cluster": "核心正片",
        "depends_on": ["bible_assets"],
        "default_locked": True,
        "summary": "OLS 数学反演无痕去双水印 + Real-ESRGAN AnimeVideo-v3 4× 赛璐璐超分 + 广播级原声母带封装（75.85 秒 / 4,551 帧）。",
        "guide": {
            "beginner_goal": "这是全片最核心的 75.85 秒定版战斗母片——无痕去了双水印、做完 4× 超分并保全原版热血音效，目前已加锁保护。",
            "how_to": [
                "直接在下方播放 75.85 秒精修母带，核验画面右上角/左下角无水印残留、打击节奏与音效完整。",
                "因为本步已定版加锁（🔒），你无需重跑；直接点击「进入第 3 步：审看 17 张扩展原画」即可。",
            ],
            "pitfall": "绝不要随意解锁覆盖已定版的核心战斗片段，所有新扩展都应围绕它前后拼接。",
        },
        "qa_criteria": [
            "1902×1080 @ 60fps，精确 4,551 帧，BT.709 色彩标签完整",
            "57 镜原生结构相似度 >= 0.995，黑场尾帧最大亮度 == 0",
            "官方原声母带响度达标，AAC 相关系数 >= 0.999",
        ],
        "actions": [
            {"id": "audit", "label": "复查正片指标", "kind": "audit"},
            {"id": "run", "label": "重封装正片母带", "kind": "run", "requires_unlock": True},
        ],
        "artifacts": [
            "build/v4/picture.mp4",
            "out/Strait_JP_v4.wav",
            "out/Strait_OP_JP.mp4",
            "out/Strait_OP_JP_HEVC.mp4",
            "out/Strait_OP-audit.json",
        ],
        "script": [PY_SYS, "action/edition_op.py"],
        "discardable": False,
    },
    {
        "id": "manga_panels",
        "order": 3,
        "code": "STG-03",
        "name": "尾田风 Jump 漫画原画池（17 镜）",
        "en_name": "Oda Jump-Manga Selective-Color Panels",
        "cluster": "分镜原画",
        "depends_on": ["bible_assets"],
        "default_locked": False,
        "summary": "17 张 2400×1350 尾田黑白 G 笔网点 + 冰蓝/熔红精选点色原画，支持逐张放大复查、标记返工、丢弃至回收站与恢复。",
        "guide": {
            "beginner_goal": "用 17 张纯正尾田黑白精选点色漫画补齐“战前元帅之争→乘舰赴岛”与“十日断腿→寒冰义肢”完整剧情。",
            "how_to": [
                "按幕筛选（Act 1 序章 / Act 3 终局 / Act 4 尾声），点击任意一张原画打开全尺寸审片灯箱。",
                "重点看 3 处：人物神态是否像原著、青雉断腿与冰义肢是不是左腿、赤犬大衣「正義」字样是否端正。",
                "看中问题可直接写批注并点「退回重做」或「丢弃入回收站」（可随时恢复），满意就进入第 4 步。",
            ],
            "pitfall": "不要只扫缩略图——点开全尺寸灯箱才能看清文字乱码和肢体细节。",
        },
        "qa_criteria": [
            "全部 17 张原画尺寸精确为 2400×1350 PNG 且无损坏",
            "角色神态、左腿断肢/冰义肢解剖位置及「正義」大衣字样无误",
            "零未审核或待返工（needs_redo）镜头残留",
        ],
        "actions": [
            {"id": "audit", "label": "审计 17 张原画", "kind": "audit"},
            {"id": "rebuild_sheet", "label": "刷新 17 格总览图", "kind": "run"},
        ],
        "artifacts": [
            "build/manga_ext/audit/manga_panels_17.jpg",
        ],
        "script": [
            PY_SYS,
            "-c",
            (
                "import subprocess; from pathlib import Path; "
                "d=Path('build/manga_ext/panels'); "
                "ps=sorted(d.glob('m*.png')); "
                "assert len(ps)>0, 'No panels found'; "
                "args=[]; [args.extend(['-i', str(p)]) for p in ps]; "
                "n=len(ps); "
                "fc=''.join(f'[{i}:v]scale=384:216,setsar=1[v{i}];' for i in range(n))"
                "+''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,tile=5x4'; "
                "subprocess.run(['ffmpeg','-y','-v','error',*args,'-filter_complex',fc,'-frames:v','1','-q:v','2','build/manga_ext/audit/manga_panels_17.jpg'], check=True); "
                "print(f'Rebuilt contact sheet for {n} panels')"
            ),
        ],
        "discardable": True,
    },
    {
        "id": "overlay_script",
        "order": 4,
        "code": "STG-04",
        "name": "旁白框、标题卡与双语字幕排版",
        "en_name": "Jump Overlays & Anti-Overlap Subtitles",
        "cluster": "排版字幕",
        "depends_on": ["manga_panels", "audio_master"],
        "default_locked": False,
        "summary": "生成 30 套 1902×1080 RGBA Jump 旁白框、章节卡与中日双语对白条；内置孤立标点检查与头尾软字幕零重叠门禁。",
        "guide": {
            "beginner_goal": "把剧情旁白框和双语字幕做成清晰透明层烧进头尾画面，确保关掉播放器字幕也能看懂全片，同时零重影。",
            "how_to": [
                "切换上方筛选按钮（旁白框 / 双语字幕 / 章节卡），在棋盘格背景上检查每条文字断行是否工整。",
                "点击「QA 质检门禁」标签可查看自动避头尾检查与头尾软字幕 0 重影实测结果。",
                "如改过文案，只需点「独立重做」2 秒即可刷新全部 30 张图层，无需重渲染整部电影。",
            ],
            "pitfall": "最常见翻车点是“画面已有硬字幕，又封了一层全片软字幕”导致重影——本步门禁已彻底锁死该问题。",
        },
        "qa_criteria": [
            "30 张 RGBA 图层全部就绪且分辨率为 1902×1080",
            "中文避头尾排版校验通过（零行首孤立标点）",
            "软字幕仅包含第二幕 16 条招式词条，头尾 0 重影",
        ],
        "actions": [
            {"id": "audit", "label": "运行排版与防重影审计", "kind": "audit"},
            {"id": "run", "label": "重新生成 30 套字幕图层", "kind": "run"},
        ],
        "artifacts": [
            "build/manga_ext/overlays/manifest.json",
            "build/manga_ext/Strait_OP_Extended_act2only.zh.srt",
            "build/manga_ext/Strait_OP_Extended_act2only.ja.srt",
        ],
        "script": [PY_SYS, "action/render_manga_overlays.py"],
        "discardable": True,
    },
    {
        "id": "audio_master",
        "order": 5,
        "code": "STG-05",
        "name": "广播级 180 秒四幕母带混音",
        "en_name": "Broadcast 180s 4-Act Audio Mastering",
        "cluster": "音频母带",
        "depends_on": ["bible_assets", "core_restore"],
        "default_locked": False,
        "summary": "融合 18 句真实官方声优原声 + 100% 锁定中段 71.9 秒原片母带 + 冰火技能音效，输出 -14.8 LUFS 双音轨母带。",
        "guide": {
            "beginner_goal": "先听声音再看片：核验 18 句真实官方声优台词（子安武人/立木文彦）、配乐情绪与 71.9 秒中段原片音轨是否无缝衔接。",
            "how_to": [
                "点击下方试听「180s 官方原声主混音」，拉动进度条重点听 00:46–00:50（序幕切入正片）与 02:00（十日终局转场）。",
                "对照下方 18 句官方原声时间轴，核对每句台词的中日文案与出现秒数。",
            ],
            "pitfall": "不要在还没调好音频响度时就急着出终片——-14.8 LUFS 是 B 站/YouTube 最舒服的听感甜点。",
        },
        "qa_criteria": [
            "精确 180.00 秒 @ 48 kHz 24-bit 立体声",
            "综合响度在 [-16.0, -13.5] LUFS 且真峰值 <= -1.0 dBTP",
            "18 句官方声优对白时间码与 audio_stats.json 完全一致",
        ],
        "actions": [
            {"id": "audit", "label": "检测响度与音轨", "kind": "audit"},
            {"id": "run", "label": "重新混音 180s 母带", "kind": "run"},
        ],
        "artifacts": [
            "build/manga_ext/MangaExt_JP.wav",
            "build/manga_ext/MangaExt_ME.wav",
            "build/manga_ext/audio_stats.json",
            "out/Strait_OP_Extended.zh.srt",
            "out/Strait_OP_Extended.ja.srt",
        ],
        "script": [PY_GPU, "action/build_manga_ext_audio.py"],
        "discardable": True,
    },
    {
        "id": "motion_lab",
        "order": 6,
        "code": "STG-06",
        "name": "AI 扩充打斗实验沙箱（隔离区）",
        "en_name": "AI Sakuga Expansion Sandbox (Quarantine)",
        "cluster": "实验沙箱",
        "depends_on": ["bible_assets"],
        "default_locked": False,
        "summary": "集中管理 Kling O1 R2V / Motion Control / Seedance 2.5 等抽卡实验镜头；严格隔离，未获人工晋级绝不污染正片母带。",
        "guide": {
            "beginner_goal": "这里是“AI 试拍隔离实验室”：凡是用 AI 视频模型扩充打斗，必须先在这里花 $2–$5 小样和原片并排盲测，不达标直接淘汰止损！",
            "how_to": [
                "播放下方「20.5s 无缝盲测对比片」（前 10s 定版原片 → 后 10.5s 可灵试拍），直观对比清晰度与打击感。",
                "点击任意单镜卡片可单独播放、记下淘汰意见或丢弃归档——本区全部素材默认与主线物理隔离。",
                "新手提醒：若要大段 AI 生成完整剧情片，参考《神之谷》经验，建议在「从零创作」里选暗黑 3D CG 24fps 路线。",
            ],
            "pitfall": "千万别把清晰度低半个档次的 AI 镜头硬塞进高燃手绘正片，那样只会拉低全片质感。",
        },
        "qa_criteria": [
            "仅作为 A/B 盲测对比区，默认禁止自动并入定版主线",
            "每个实验镜头独立记录引擎型号、单镜花费与淘汰/晋级意见",
            "支持一键废弃低质试拍素材或重新合成 20.5 秒 A/B 对比片",
        ],
        "actions": [
            {"id": "audit", "label": "审计沙箱素材与花费", "kind": "audit"},
            {"id": "run", "label": "重编 20.5s A/B 对比片", "kind": "run"},
        ],
        "artifacts": [
            "out/Strait_Kling_Demo_10s.mp4",
            "out/Strait_Kling_Seamless_Test.mp4",
            "out/strait-kling-demo-board.jpg",
        ],
        "script": [PY_GPU, "action/build_kling_demo.py"],
        "discardable": True,
    },
    {
        "id": "final_master",
        "order": 7,
        "code": "STG-07",
        "name": "60fps 全片合成封装与出厂终审",
        "en_name": "60fps Final Compositor & Delivery QA",
        "cluster": "终审交付",
        "depends_on": ["core_restore", "manga_panels", "overlay_script", "audio_master"],
        "default_locked": False,
        "summary": "Apple Silicon MPS 60fps 运镜/粒子/集中线/反色冲击帧合成，封装无重影 H.264 + HEVC 剧场版，并执行全量回归测试。",
        "guide": {
            "beginner_goal": "最后一步：像电影导演一样在终审影院里按章节快跳抽查全片，确认 6 项出厂 QA 全部绿灯后即可定版交付！",
            "how_to": [
                "使用视频下方的 7 个章节快跳键，依次抽查「开场战国辞任 → 00:45 破框入战 → 第二幕激战 → 02:22 冥狗断腿 → 02:38 寒冰义肢」。",
                "切到「QA 质检门禁」确认 H.264 与 HEVC 双编码均为 10,800 帧且软字幕 0 重影。",
                "全部满意后在「导演复查与重做」点「✓ 审核通过并定版」，即可下载母带发布！",
            ],
            "pitfall": "交付前务必抽查至少 1 处转场和 1 处字幕节点，确认无重影与爆音。",
        },
        "qa_criteria": [
            "H.264 与 HEVC 均为精确 180.000s / 10,800 帧 / 1902×1080 @ 60fps",
            "内封软字幕首条 >= 48.0s 且末条 <= 119.9s（头尾零重影）",
            "工程几何校验 + 全套单元测试（tests/）100% 通过",
        ],
        "actions": [
            {"id": "audit", "label": "运行出厂全量终审", "kind": "audit"},
            {"id": "run_tests", "label": "运行工程回归测试", "kind": "run_tests"},
            {"id": "run", "label": "全量重渲染并封装剧场版", "kind": "run"},
        ],
        "artifacts": [
            "out/Strait_OP_Extended_JP.mp4",
            "out/Strait_OP_Extended_JP_HEVC.mp4",
            "out/strait-op-ext-board.jpg",
            "out/strait-op-ext-poster.jpg",
            "out/Strait_OP_Extended-audit.json",
        ],
        "script": [PY_GPU, "action/render_manga_extended.py"],
        "discardable": True,
    },
]

STAGE_BY_ID: dict[str, dict[str, Any]] = {s["id"]: s for s in STAGES}


# Detailed registry of all 17 Jump-Manga panels (Act 1 + Act 3/4)
MANGA_PANEL_SPECS: list[dict[str, Any]] = [
    {"id": "m01_sengoku_resign", "act": "Act 1", "time": "00:00.0 - 00:06.0", "title": "战国辞任·力荐青雉", "file": "build/manga_ext/panels/m01_sengoku_resign.png", "camera": "慢推 1.00→1.09 + 序章标题卡 + 底部旁白框"},
    {"id": "m02_gov_clash",      "act": "Act 1", "time": "00:06.0 - 00:12.5", "title": "政府强推·赤犬怒言", "file": "build/manga_ext/panels/m02_gov_clash.png",      "camera": "推进特写 1.00→1.12 + 火星粒子 + S15/S16 原声"},
    {"id": "m03_warships_sail",  "act": "Act 1", "time": "00:12.5 - 00:19.0", "title": "两舰启航·奔赴庞岛", "file": "build/manga_ext/panels/m03_warships_sail.png",  "camera": "宽幅左→右横移 + 海浪薄雾 + 赴岛旁白框"},
    {"id": "m04_island_standoff","act": "Act 1", "time": "00:19.0 - 00:25.5", "title": "废弃海岸·冰火对峙", "file": "build/manga_ext/panels/m04_island_standoff.png","camera": "中景慢推 + 左雪右火双域粒子 + K1/S1 原声"},
    {"id": "m05_akainu_fury",    "act": "Act 1", "time": "00:25.5 - 00:31.5", "title": "赤犬暴怒·熔岩爆发", "file": "build/manga_ext/panels/m05_akainu_fury.png",    "camera": "急推 + 15fps 漫画集中线 + 震屏 + S6 原声"},
    {"id": "m06_kuzan_gaze",     "act": "Act 1", "time": "00:31.5 - 00:36.5", "title": "青雉冷眸·寒气吐息", "file": "build/manga_ext/panels/m06_kuzan_gaze.png",     "camera": "冷峻慢推 1.00→1.10 + 冰晶飘雪 + K7 原声"},
    {"id": "m07_kuzan_freeze",   "act": "Act 1", "time": "00:36.5 - 00:41.0", "title": "冰河突袭·冻海起手", "file": "build/manga_ext/panels/m07_kuzan_freeze.png",   "camera": "低机位横追 + 冰蓝集中线 + K2 原声"},
    {"id": "m08_akainu_erupt",   "act": "Act 1", "time": "00:41.0 - 00:44.5", "title": "赤犬踏岩·巨拳蓄力", "file": "build/manga_ext/panels/m08_akainu_erupt.png",   "camera": "反向急推 + 熔红集中线 + 震屏 + S2 原声"},
    {"id": "m09_manga_shatter",  "act": "Act 1", "time": "00:44.5 - 00:48.0", "title": "冰火破框·燃入彩色正片", "file": "build/manga_ext/panels/m09_manga_shatter.png","camera": "加速冲镜 1.00→1.25 + 18 帧破框白闪衔接 Act 2"},
    {"id": "m10_split_island",   "act": "Act 3", "time": "02:03.4 - 02:10.0", "title": "十日裂岛·冰火奇观", "file": "build/manga_ext/panels/m10_split_island.png",   "camera": "高空拉远 1.13→1.00 + 左雪右焰粒子 + 旁白框"},
    {"id": "m11_worn_faces",     "act": "Act 3", "time": "02:10.0 - 02:18.0", "title": "斜分镜·战损喘息对话", "file": "build/manga_ext/panels/m11_worn_faces.png",     "camera": "智能跨框横移：先锁左侧青雉(K10/K11)→滑移右侧赤犬(S10/S11)"},
    {"id": "m12_final_meigo",    "act": "Act 3", "time": "02:18.0 - 02:23.5", "title": "决胜冥狗·反色冲击", "file": "build/manga_ext/panels/m12_final_meigo.png",    "camera": "高压冲镜 + S3 怒吼 + 2 帧黑白反色冲击帧 + 熔红爆闪"},
    {"id": "m13_kuzan_falls_leg","act": "Act 3", "time": "02:23.5 - 02:30.5", "title": "青雉惨败·失去左腿", "file": "build/manga_ext/panels/m13_kuzan_falls_leg.png","camera": "闪白切入 + 慢拉远 + 残烬飘雪 + 旁白 + K8 原声"},
    {"id": "m14_akainu_spares",  "act": "Act 3", "time": "02:30.5 - 02:37.5", "title": "正義大衣·赤犬收手", "file": "build/manga_ext/panels/m14_akainu_spares.png",  "camera": "由下而上慢摇 + 飘雪 + S8/K9/S9 告别对白"},
    {"id": "m15_ice_prosthesis", "act": "Act 4", "time": "02:37.5 - 02:44.5", "title": "寒冰义肢·辞去大将", "file": "build/manga_ext/panels/m15_ice_prosthesis.png", "camera": "特写慢推寒冰左腿 + 霜晶飘雪 + 旁白框"},
    {"id": "m16a_fleet_admiral", "act": "Act 4", "time": "02:44.5 - 02:49.0", "title": "萨卡斯基·就任新元帅", "file": "build/manga_ext/panels/m16a_fleet_admiral.png", "camera": "新海军本部办公室沉稳慢推 + 旁白框"},
    {"id": "m16b_kuzan_walks",   "act": "Act 4", "time": "02:49.0 - 02:55.5", "title": "踏冰独行·按心意而活", "file": "build/manga_ext/panels/m16b_kuzan_walks.png",   "camera": "宽幅追踪慢推 + 飘雪 + K15 原声 + 36 帧淡黑收尾"},
]


AI_LAB_TAKES: list[dict[str, Any]] = [
    {"id": "S1_o1_kuzan_glacier_t1", "engine": "Kling Video O1 R2V", "res": "1920×1080", "cost_usd": 1.00, "file": "build/kling_demo/raw/S1_o1_kuzan_glacier_t1.mp4", "strip": "build/kling_demo/audit/strip_S1_o1_kuzan_glacier_t1.jpg", "title": "青雉冰刺爆裂", "default_status": "rejected", "default_note": "画面结构较稳但奔跑与爆发打击感偏软，未达原片剧场版水准。"},
    {"id": "S2_o1_akainu_eruption_t1","engine": "Kling Video O1 R2V", "res": "1920×1080", "cost_usd": 1.00, "file": "build/kling_demo/raw/S2_o1_akainu_eruption_t1.mp4", "strip": "build/kling_demo/audit/strip_S2_o1_akainu_eruption_t1.jpg", "title": "赤犬炎环冲锋", "default_status": "rejected", "default_note": "火环构图尚可，高速奔跑清晰度与打击压迫力仍弱于原片。"},
    {"id": "S3_mc_kuzan_saber_t1",   "engine": "Kling 2.6 Motion Control", "res": "1280×720", "cost_usd": 0.35, "file": "build/kling_demo/raw/S3_mc_kuzan_saber_t1.mp4", "strip": "build/kling_demo/audit/strip_S3_mc_kuzan_saber_t1.jpg", "title": "青雉冰刀飞跃", "default_status": "rejected", "default_note": "720p 高速旋转线条发糊残影明显，已淘汰。"},
    {"id": "S4_mc_akainu_charge_t1", "engine": "Kling 2.6 Motion Control", "res": "1280×720", "cost_usd": 0.35, "file": "build/kling_demo/raw/S4_mc_akainu_charge_t1.mp4", "strip": "build/kling_demo/audit/strip_S4_mc_akainu_charge_t1.jpg", "title": "赤犬熔岩飞跃", "default_status": "rejected", "default_note": "720p 线条锐度断崖下跌，已淘汰。"},
    {"id": "S5_o1_midair_clash_t1",  "engine": "Kling Video O1 R2V", "res": "1920×1080", "cost_usd": 1.00, "file": "build/kling_demo/raw/S5_o1_midair_clash_t1.mp4", "strip": "build/kling_demo/audit/strip_S5_o1_midair_clash_t1.jpg", "title": "冰火正面交锋", "default_status": "rejected", "default_note": "中远景对撞缺乏近景卡肉打击感，暂不晋级主线。"},
    {"id": "S6_o1_sky_split_t1",     "engine": "Kling Video O1 R2V", "res": "1920×1080", "cost_usd": 1.00, "file": "build/kling_demo/raw/S6_o1_sky_split_t1.mp4", "strip": "build/kling_demo/audit/strip_S6_o1_sky_split_t1.jpg", "title": "海啸火山撕天", "default_status": "rejected", "default_note": "纯环境大远景，仅留作沙箱对照样本。"},
]


BIBLE_REFS: list[dict[str, Any]] = [
    {"id": "ref_both_538",     "title": "正片第 538 帧 · 双大将近景基准", "role": "主画风锁", "file": "build/ext/refs/ref_both_538.jpg"},
    {"id": "ref_kuzan_2348",   "title": "正片第 2348 帧 · 青雉面部眼罩基准", "role": "青雉脸锁", "file": "build/ext/refs/ref_kuzan_2348.jpg"},
    {"id": "ref_akainu_2388",  "title": "正片第 2388 帧 · 赤犬大衣背面基准", "role": "赤犬背影", "file": "build/ext/refs/ref_akainu_2388.jpg"},
    {"id": "ref_island_3150",  "title": "正片第 3150 帧 · 冰火峡谷色调基准", "role": "场景色调", "file": "build/ext/refs/ref_island_3150.jpg"},
    {"id": "kf_kuzan_saber",   "title": "东映赛璐璐全身立绘 · 青雉冰军刀", "role": "全身基准", "file": "build/kling_demo/refs/kf_kuzan_saber.jpg"},
    {"id": "kf_akainu_meigo",  "title": "东映赛璐璐全身立绘 · 赤犬冥狗拳", "role": "全身基准", "file": "build/kling_demo/refs/kf_akainu_meigo.jpg"},
]


def load_overlay_manifest() -> list[dict[str, Any]]:
    p = ROOT / "build" / "manga_ext" / "overlays" / "manifest.json"
    if not p.is_file():
        return []
    raw = json.loads(p.read_text(encoding="utf-8"))
    out = []
    for item in raw:
        rel = str(Path(item["path"]).resolve().relative_to(ROOT))
        out.append({
            "id": item["id"],
            "file": rel,
            "start": item["start"],
            "end": item["end"],
            "kind": "title" if item["id"].startswith(("title_", "stamp_")) else ("narration" if item["id"].startswith("narr_") else "dialogue"),
        })
    return out


def load_dialogue_meta() -> list[dict[str, Any]]:
    p = ROOT / "build" / "manga_ext" / "audio_stats.json"
    if not p.is_file():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("dialogue_meta", [])
