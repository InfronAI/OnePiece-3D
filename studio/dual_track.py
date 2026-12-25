"""Dual-Track Industrial Blueprint Registry & Interactive Track A (0->1) Project Workspace."""
from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECTS_DIR = ROOT / "projects"
STANDARDS_SRC = ROOT / "pipeline" / "standards.json"
PRESETS_FILE = ROOT / "pipeline" / "style_presets.json"


def load_style_presets() -> list[dict[str, Any]]:
    if PRESETS_FILE.is_file():
        return json.loads(PRESETS_FILE.read_text(encoding="utf-8")).get("presets", [])
    return []


def get_style_preset(preset_id: str) -> dict[str, Any] | None:
    for p in load_style_presets():
        if p["id"] == preset_id or p["name"] == preset_id:
            return p
    return None


LEGACY_STAGES: list[dict[str, Any]] = [
    {
        "step_no": 1, "code": "A-01", "id": "project_charter", "dir": "01_charter",
        "name": "美术参考与立项", "en_name": "Art Direction & Project Charter",
        "beginner_goal": "核对画布上已确认的参考图，确定故事、视觉风格和工艺要求。",
        "how_to": [
            "在画布选中多张图片，点击「确认美术参考」。",
            "在画布弹窗内选主图并确认，在阶段详情放大查看。",
            "核对创作总述。已确认的美术图只用于画风参考。",
        ],
        "pitfall": "风格不同的图片可以并排比较，记得说明每张图只参考哪些细节。",
        "checklist": ["换一个角度，仍能凭轮廓、服装和姿态认出每个角色", "场地的距离、遮挡和落脚处能支撑关键动作", "开场、冲突和结尾的光色变化符合人物情绪", "Prompt 写清了需要保留的细节和要避免的画面"],
        "inputs": ["题材创意", "美术参考图", "目标时长与预算上限"],
        "outputs": ["01_charter/art_direction.json", "01_charter/charter.json", "standards.json"],
        "tools": "美术参考板与规格编辑器",
        "qa_gate": "核对参考图与画风确认状态、帧率、分辨率和预算。",
        "review_rule": "确认画风后可锁定，修改参考图或画面要求后需重新确认。",
    },
    {
        "step_no": 2, "code": "A-02", "id": "script_beats", "dir": "02_script",
        "name": "剧本创作", "en_name": "Screenplay & Beat Sheet",
        "beginner_goal": "连贯阅读和修改剧本，确认人物动机、场间衔接和全片节奏。",
        "how_to": [
            "点击「剧本创作」打开全文，点击场次目录或节奏条跳转。",
            "滚动正文核对每场的动作、台词和时长。需要比较画风时点「查看美学建议」。",
            "保存草稿可继续修改。确认剧本后同步到逐镜制作版，进入「关键分镜」创作剧情画面。",
        ],
        "pitfall": "新手最容易一上来直接开打，忘了交代前因后果，导致观众看不懂人物为什么拼命。",
        "checklist": ["人物为什么出手、选择付出什么代价，观众看得懂", "每次反击都能从前一场找到原因，关键停顿留够时间", "读出台词，删去动作已经说清的内容", "最后一个画面回应了开场"],
        "inputs": ["故事大纲", "原著设定考据"],
        "outputs": ["02_script/script_timeline.json", "02_script/script_beats.json", "02_script/dialogue_script.csv"],
        "tools": "逐镜剧本编辑器与分幕大纲",
        "qa_gate": "分幕完整、旁白单行 <= 32 字防排版溢出、起承转合无剧情断层。",
        "review_rule": "逐幕审读；不顺段落单幕重写，不影响下游资产。",
    },
    # Keep existing manifest codes and on-disk directories stable when inserting a step.
    {
        "step_no": 3, "code": "A-02B", "id": "key_storyboard", "dir": "02_storyboard",
        "name": "关键分镜", "en_name": "Key Storyboards",
        "beginner_goal": "从剧本里选出关键瞬间，对照原文检查动作、视线与转场，再决定哪些画面值得试拍。",
        "how_to": [
            "按场次浏览候选画面，点「剧本原文」回看上下文。",
            "点「制作分镜」修改画面描述与风格参考，或从资产库关联已有的剧情图。",
            "点「查看短镜拆解」核对本场的动作与画面衔接。",
        ],
        "pitfall": "同一场可以有多张候选。留白场次可以不配图，美术图只用来统一造型、光线和笔触。",
        "checklist": ["每张图都能在剧本中找到对应的动作或台词", "相邻镜头的视线、运动方向和人物位置能接上", "关键动作和情绪转折一眼能读懂", "画风与已确认的美术参考一致"],
        "inputs": ["剧本制作版", "已确认的美术参考"],
        "outputs": ["剧情分镜候选", "图片对应的剧本场次与原文"],
        "tools": "分镜与剧本对照、图片生成、画布和项目资产库",
        "qa_gate": "检查关键分镜与剧本场次的关联和图片可用性。",
        "review_rule": "按剧情挑选试拍画面，保留其他候选。",
    },
    {
        "step_no": 4, "code": "A-02C", "id": "short_shots", "dir": "02_short_shots",
        "name": "短镜拆解", "en_name": "Short Shot Planning",
        "beginner_goal": "每条只推进一个动作，检查起幅、落点与下一条能否接上。",
        "how_to": ["按原剧本的时码对照分镜。", "切换模型修改提示词，标记通过或待改。", "全部通过后交给镜头试拍，交接不扣费。"],
        "pitfall": "成片取用长度和模型请求时长可能不同。连续机位应取上一条剪辑出点的最后一帧。",
        "checklist": ["主线时码无空档", "每条都有剧本与分镜依据", "动作、对白与衔接均已逐条审阅"],
        "inputs": ["已确认的剧本", "剧情关键分镜", "美术参考"],
        "outputs": ["02_short_shots/plan.json", "短镜逐条审阅记录"],
        "tools": "短镜审阅与多模型提示词对照",
        "qa_gate": "检查剧本与分镜版本、时间线覆盖及每条审阅状态。",
        "review_rule": "全部短镜通过后才可交接。修改或退回后需重新确认。",
    },
    {
        "step_no": 5, "code": "A-03", "id": "character_bible", "dir": "03_bible",
        "name": "镜头试拍与角色设定", "en_name": "Shot Tests & Character Bible",
        "beginner_goal": "选一段剧本和对应的首帧，比较试拍版本，检查人物造型和镜头衔接。",
        "how_to": [
            "选择为这个镜头创作的剧情关键帧作为首帧，按需加尾帧。已确认的美术参考图仅供比较画风。",
            "在本地试剪或选择云端生成。每次只调整一个因素，便于并排比较。选用的版本会进入分镜预演区。",
            "在短镜拆解中逐条审阅，确认后查看试拍清单。",
        ],
        "pitfall": "不建角色设定库就直接出分镜/视频，必然导致“每个镜头脸都不一样”。",
        "checklist": ["完成核心主角面部与服装设定图（>=1280px）", "统一场景色调与光影基准", "全员核验无错位徽章与乱码文字"],
        "inputs": ["剧本镜头", "首帧与可选尾帧", "出场角色与场景清单"],
        "outputs": ["screen_tests/takes.json", "03_bible/turnarounds/*", "03_bible/palette_guide.json"],
        "tools": "首尾帧试拍、版本对照与角色设定库",
        "qa_gate": "全部设定图 >= 1280px、线宽/阴影/色值锁定、零文字水印、100% 人工签核。",
        "review_rule": "签核后强制硬锁（LOCKED）；不合格单图丢弃入回收站重绘。",
    },
    {
        "step_no": 6, "code": "A-04", "id": "voice_premix", "dir": "04_voice",
        "name": "声优与先导音轨（先锁声）", "en_name": "Voice Cast & Scratch Track First",
        "beginner_goal": "工业动画铁律「先有声音再画画」：先把每句台词的时间长度定死，画面再去严丝合缝贴合声音。",
        "how_to": [
            "整理本片所需台词音频（官方原声切片 / 授权录音，或采用 Seedance 原生音画同步直出日语对白）。",
            "记录每句台词精确的起止秒数（如 06.30s–08.80s），拼出临时先导人声轨。",
            "确保所有采样率统一为 48 kHz，避免后期音画漂移。",
        ],
        "pitfall": "如果先做好固定长度的画面再去硬塞配音，不是台词念不完，就是人物闭嘴了声音还在响。",
        "checklist": ["确定配音路线（官方切片 / 录音 / 原生音画同步）", "锁定每句台词精确秒数", "试听无破音、无明显杂音"],
        "inputs": ["dialogue_script.csv", "官方/授权声优库"],
        "outputs": ["04_voice/dialogue_meta.json", "04_voice/scratch_voice.wav"],
        "tools": "Castbook 索引 / 48kHz 音频切分",
        "qa_gate": "先锁声后切画：每句具备精确毫秒起止时间码，48kHz 无削波（<= -1.0 dBTP）。",
        "review_rule": "逐句试听；情绪不对单句替换重切。",
    },
    {
        "step_no": 7, "code": "A-05", "id": "animatic_layout", "dir": "05_animatic",
        "name": "分镜表与动态预演（Animatic）", "en_name": "Shot List & Animatic Pre-Vis",
        "beginner_goal": "先花 10% 成本画“镜头计划表”并做动态草图预演，确认节奏够爽再花钱精绘或生成视频。",
        "how_to": [
            "在下方镜头表编辑器里按顺序规划每个镜头：起止秒数、景别（远景/中景/特写）、运镜方向与对应台词。",
            "高燃战斗镜建议控制在 1.5–2.5 秒一镜，情绪对话镜控制在 4–7 秒一镜。",
            "用草图配先导音轨试看一遍，确认剧情连贯无跳跃。",
        ],
        "pitfall": "跳过分镜预演直接批量出高清图/视频，一旦发现节奏不对，前面算力费全打水漂。",
        "checklist": ["填写完整镜头表（shot_list.csv）", "核对镜头总时长与先导音轨一致", "确认关键转场无生硬跳跃"],
        "inputs": ["剧本节拍表", "先导音轨"],
        "outputs": ["05_animatic/shot_list.csv", "05_animatic/animatic_preview.mp4"],
        "tools": "镜头表编辑器 + FFmpeg 粗剪",
        "qa_gate": "镜头总时长与先导音轨误差 <= 0.05s；100% 覆盖台词与关键转场。",
        "review_rule": "核心省钱门禁：先审节奏再投入精绘。",
    },
    {
        "step_no": 8, "code": "A-06", "id": "keyframe_production", "dir": "06_panels",
        "name": "高精原画 / 关键帧批产", "en_name": "2400x1350 Panels & Keyframes",
        "beginner_goal": "照着锁定的角色圣经和分镜表，批量产出 2400×1350 高精原画，并逐张放大质检。",
        "how_to": [
            "生成 16:9 高清原画（建议 2400×1350，给后续 60fps 镜头推拉预留 25% 清晰余量）。",
            "在工作台逐张点击放大复查：重点查手指数量、左右腿解剖位置、标志服装字样（如「正義」）、画面有无乱码文字。",
            "不合格的单张直接点「退回重画」或「丢弃入回收站」，绝不带病流到下一步。",
        ],
        "pitfall": "看缩略图觉得还行就直接合成，放大到 1080p 才发现人物多了一根手指或断错腿。",
        "checklist": ["全量原画精确 2400×1350 且无损坏", "逐张灯箱检查面部与肢体解剖", "清零所有待返工镜头"],
        "inputs": ["锁定画风圣经", "shot_list.csv"],
        "outputs": ["06_panels/*.png", "06_panels/contact_sheet.jpg"],
        "tools": "并发画师管线 + 全尺寸审片灯箱",
        "qa_gate": "全部精确 2400×1350 PNG、>= 500 KB、角色解剖/徽章/文字零穿帮。",
        "review_rule": "逐镜独立标记「通过 / 退回重画 / 丢弃归档」。",
    },
    {
        "step_no": 9, "code": "A-07", "id": "motion_and_sandbox", "dir": "07_motion",
        "name": "动态演绎 / AI 动作隔离沙箱", "en_name": "60fps Motion Engine & AI Sandbox",
        "beginner_goal": "让画面真正“活起来”——动态漫加运镜粒子和反色冲击帧；AI 视频先在沙箱盲测达标才放行。",
        "how_to": [
            "动态漫路线：给每张原画配置推拉摇移、雪花/火星粒子、15fps 漫画集中线与决胜 2 帧黑白反色冲击帧。",
            "AI 视频路线（Seedance 2.0/2.5 / updream / 可灵）：坚持「一镜一动」、先花 $2–$5 跑 1~2 镜盲测，与基准图并排比对清晰度和打击感。",
            "未达标的 AI 试拍一律留在沙箱淘汰，绝不硬塞进正片拉低整片上限。",
        ],
        "pitfall": "盲目一次性花几十美元批量生成 AI 视频，结果清晰度或打击感不达标，整批作废。",
        "checklist": ["确认每镜运镜方向与情绪匹配", "高潮撞击点加入顿帧/反色冲击帧", "AI 片段均已通过沙箱盲测"],
        "inputs": ["通过审核的原画", "运镜/动作规划"],
        "outputs": ["07_motion/scenes/*.mp4", "07_motion/sandbox_ab.mp4"],
        "tools": "MPS GPU 60fps 运镜粒子引擎 / 隔离 AI 视频沙箱",
        "qa_gate": "动态漫 60fps 运镜粒子同步；AI 片段强制沙箱盲测通过才准晋级。",
        "review_rule": "严禁低质 AI 试拍自动并入主线，淘汰切片入隔离区或回收站。",
    },
    {
        "step_no": 10, "code": "A-08", "id": "audio_mastering", "dir": "08_audio",
        "name": "广播级多轨混音与响度母带", "en_name": "Broadcast Multi-Track Mastering",
        "beginner_goal": "声音决定一半的电影感：把人声、热血配乐和技能爆发音效混出层次，响度统一不炸耳。",
        "how_to": [
            "分三轨精混：对白轨（清晰居中）、技能/爆炸 SFX 轨（增强打击感）、热血 BGM 轨（人声出现时自动压低 2–3 dB）。",
            "按流媒体广播标准归一化到 -14.8 LUFS、真峰值 <= -1.0 dBTP。",
            "顺手导出一条「无对白纯伴奏音效轨（M&E）」，方便以后二次配音或换语种。",
        ],
        "pitfall": "直接用劣质 MIDI 配乐或人声没做闪避，会导致台词被背景音乐淹没、缺乏技能冲击力。",
        "checklist": ["试听人声清晰不被 BGM 盖住", "关键技能/重拳均有精准同步音效", "响度落入 [-16.0, -13.5] LUFS"],
        "inputs": ["精修人声", "热血 BGM", "技能爆发 SFX"],
        "outputs": ["08_audio/Master_JP.wav", "08_audio/Master_ME.wav", "08_audio/audio_stats.json"],
        "tools": "48kHz 24-bit 混音台 + EBU R128 响度归一化",
        "qa_gate": "综合响度 [-16.0, -13.5] LUFS、真峰值 <= -1.0 dBTP、M&E 伴奏轨完整。",
        "review_rule": "工作台内试听主混与 M&E，局部不满意 10 秒重混。",
    },
    {
        "step_no": 11, "code": "A-09", "id": "typography_subtitles", "dir": "09_overlays",
        "name": "旁白排版与防重影字幕", "en_name": "Jump Typography & Anti-Overlap Subs",
        "beginner_goal": "给片子装上剧场版级别的中文旁白框与双语字幕，并自动排查孤立标点与双字幕重影。",
        "how_to": [
            "把旁白框放在左上角或顶部安全区，把双语对白条放在底部居中，两者互不遮挡。",
            "检查每一行断行：绝不允许行首单独孤零零掉一个句号「。」或把人名腰斩。",
            "凡是画面内已经直烧硬字幕的段落，内封软字幕轨里必须剔除该段词条，彻底杜绝双字幕重影。",
        ],
        "pitfall": "画面烧了硬字幕又封了全片默认软字幕，播放器打开瞬间文字叠在一起没法看。",
        "checklist": ["检查所有旁白框无行首孤立标点", "白底漫画与黑底场景下字幕均清晰可读", "硬字幕区间软字幕冲突数为 0"],
        "inputs": ["旁白脚本", "dialogue_meta.json"],
        "outputs": ["09_overlays/*.png", "09_overlays/subtitles_safe.srt"],
        "tools": "Pillow RGBA 渲染 + Kinsoku 校验器",
        "qa_gate": "全部 1902×1080 RGBA、行首零孤立标点、烧录区间软字幕冲突 == 0。",
        "review_rule": "棋盘格逐张预览；改错字后 2 秒重渲独立图层。",
    },
    {
        "step_no": 12, "code": "A-10", "id": "final_delivery_qa", "dir": "10_deliverables",
        "name": "全片终混、封装与出厂验收", "en_name": "Final Composite & Delivery Sign-Off",
        "beginner_goal": "把画面、母带音频和字幕封装成 H.264 高清母带与 HEVC 分享版，做完最后抽检即可发布！",
        "how_to": [
            "一键执行全片合成与双编码封装：H.264 高码率收藏母带 + HEVC 小体积上传版。",
            "在工作台终审播放器里按章节快跳抽查：开头、转场、高潮、字幕、片尾黑屏各看 5 秒。",
            "确认自动化 QA 门禁全部绿灯 PASS，点击「定版归档」，完成你的首部工业级同人作品！",
        ],
        "pitfall": "未做全片分章抽检就直接发布，容易漏掉转场闪帧或尾部音画不同步。",
        "checklist": ["H.264 与 HEVC 双编码均可正常拖拽播放", "全片音画同步、无字幕重影、无水印残留", "生成海报与 20 格分镜总览图归档"],
        "inputs": ["全部上游已签核产物"],
        "outputs": ["10_deliverables/Master_H264.mp4", "10_deliverables/Master_HEVC.mp4", "poster.jpg", "board_20.jpg"],
        "tools": "GPU 合成 + libx264/x265 BT.709 + 全仓回归测试",
        "qa_gate": "精确总帧数、BT.709 色彩、双编码软字幕零冲突、自动化测试 100% PASS。",
        "review_rule": "终审播放器分章快跳抽检 → 导演签核锁定发布。",
    },
]


# Keep the old folder identities for archived takes, canvas tags and provenance.
# Only this ordered list drives navigation, advancement and completion.
def _stage(no, sid, folder, name, english, goal, instructions, inputs, outputs):
    return dict(step_no=no, code=f"A-{no:02d}", id=sid, dir=folder, name=name, en_name=english,
                beginner_goal=goal, how_to=instructions, checklist=instructions, inputs=inputs,
                outputs=outputs, tools=name, qa_gate=instructions[-1], review_rule=goal, pitfall="")


TRACK_A_FROM_SCRATCH = [
    dict(LEGACY_STAGES[0], name="美术参考", inputs=["画布素材", "创作总述"], tools="无限画布",
         qa_gate="确认画布所选美术参考可用。", review_rule="在画布更新选图，阶段内查看。"),
    dict(LEGACY_STAGES[1], tools="剧本编辑器", outputs=["02_script/screenplay.json"],
         how_to=["按场写出动作、环境、对白和场间衔接。", "确认全文后进入剧情分段。"],
         qa_gate="检查场次正文和时长。", review_rule="确认后以完整正文规划段落。"),
    _stage(3, "segments", "03_segments", "剧情分段", "Story sequences",
           "把相连的场次整理成可独立试拍的叙事段落。",
           ["在动作或情绪转折处切段。", "写清承接、落点和角色变化。", "覆盖全片，每段 3–45 秒。"],
           ["已确认剧本", "美术参考"], ["03_segments/plan.json"]),
    _stage(4, "segment_trials", "04_segment_trials", "段落试拍", "Sequence takes",
           "用可灵 4.5 Preview 一次生成一段，比较候选，选定入剪版本。",
           ["核对首帧和可选尾帧。", "检查人物、动作和对白。", "每段选用一版。"],
           ["剧情分段", "首帧"], ["段落样片"]),
    _stage(5, "edit", "05_edit", "剪辑精修", "Edit",
           "按剧本顺序连看样片，修剪接点，核对声画。",
           ["检查相邻段落的动作和声音。", "确定每段的入点与出点。", "确认剪辑清单。"],
           ["入选样片"], ["05_edit/cut.json"]),
    _stage(6, "final_delivery_qa", "10_deliverables", "成片", "Delivery",
           "核对最新剪辑的成片并定版。",
           ["完整播放核对节奏、声音和字幕。", "确认交付文件。"],
           ["确认版剪辑"], ["定版视频"]),
]
ACTIVE_IDS = tuple(s["id"] for s in TRACK_A_FROM_SCRATCH)
ARCHIVE_STAGES = [s for s in LEGACY_STAGES if s["id"] not in ACTIVE_IDS]


def resume_step(steps):
    return next((sid for sid in ACTIVE_IDS if steps[sid]["status"] != "approved"), ACTIVE_IDS[-1])


TRACK_B_REFERENCE_EXPAND: list[dict[str, Any]] = [
    {"code": "B-01", "id": "reference_forensics", "live_stage": "core_restore", "name": "参考母片取证与切镜逆向", "en_name": "Reference Forensics & Shot Reverse-Engineering", "focus": "ffprobe 规格测绘 + 帧间差分取证（识别 60fps 有效帧率与 57 镜 / 1.26s 剪辑节拍）+ 双水印掩膜定位。", "qa_gate": "生成完整切镜表 out/strait-edit.csv 与精确水印掩膜。"},
    {"code": "B-02", "id": "core_restoration_lock", "live_stage": "core_restore", "name": "原片无痕去水印与 4× 赛璐璐超分（定版锁定）", "en_name": "Watermark Inverse-Alpha & 4x AnimeVideo-v3 Lock", "focus": "OLS 数学反演 + 暗线保护无痕去双水印 + Real-ESRGAN AnimeVideo-v3 4× 折叠超分 + 尾帧纯黑校准。", "qa_gate": "1902×1080 @ 60fps / 4,551 帧 / bt709 / StructCorr=0.999；通过即默认硬锁。"},
    {"code": "B-03", "id": "reference_audio_salvage", "live_stage": "core_restore", "name": "原片广播级音频保全与响度校准", "en_name": "Original Studio Audio Salvage & Mastering", "focus": "完整保全参考片原生高燃配乐、真实技能爆发音效与声优爆吼，禁用劣质 MIDI 替代。", "qa_gate": "aac_correlation >= 0.999，校准至 -14.8 LUFS / -1.3 dBTP。"},
    {"code": "B-04", "id": "anchor_extraction", "live_stage": "bible_assets", "name": "定版原片帧锚点抽取与画风圣经", "en_name": "Locked-Master Style Anchor Extraction", "focus": "直接从无痕精修后的定版正片抽取 6 张人物/场景锚点与官方声优库。", "qa_gate": "6 张核心锚点 >= 1280px 且 100% 签核。"},
    {"code": "B-05", "id": "expansion_architecture", "live_stage": "manga_panels", "name": "扩展四幕叙事与破框转场设计", "en_name": "4-Act Narrative Expansion & Panel-Shatter Bridge", "focus": "用尾田黑白精选点色 Jump 动态漫画包裹全彩定版正片，第 48 秒「冰火破框白闪」燃入正片。", "qa_gate": "四幕时间轴锁死：Act 1 (0–48s) → Act 2 锁定 (48–119.9s) → Act 3/4 (119.9–180s)。"},
    {"code": "B-06", "id": "expansion_panels", "live_stage": "manga_panels", "name": "17 镜尾田风 Jump 原画批产与灯箱复查", "en_name": "17 Selective-Color Jump Panels & Lightbox QA", "focus": "完整补齐战国辞任、乘舰赴岛、十日裂岛、斜分镜对话、冥狗断左腿、正義大衣收手、寒冰左腿义肢与踏冰独行。", "qa_gate": "17/17 精确 2400×1350 PNG >= 500KB；逐张灯箱清零返工项。"},
    {"code": "B-07", "id": "extended_audio_master", "live_stage": "audio_master", "name": "180s 四幕广播级母带音频桥接", "en_name": "180s 4-Act Broadcast Audio Bridge", "focus": "18 句真实官方声优对白（子安武人/立木文彦）+ 锁定中段 71.9s 音轨 + 技能/冥狗音效。", "qa_gate": "精确 180.00s @ 48kHz、-14.8 LUFS / -1.2 dBTP、M&E 伴奏轨齐全。"},
    {"code": "B-08", "id": "ai_expansion_sandbox", "live_stage": "motion_lab", "name": "AI 扩充打斗实验沙箱与 A/B 盲测淘汰", "en_name": "AI Sakuga Quarantine & 20s Blind A/B Gate", "focus": "AI 试拍强制先小额盲测 + 20s 对比原片，不达同级立刻止损淘汰。", "qa_gate": "0 组未达标 AI 镜头污染主线；费用逐镜记账。"},
    {"code": "B-09", "id": "anti_overlap_subtitles", "live_stage": "overlay_script", "name": "烧录旁白排版与 Act-2 软字幕防重影隔离", "en_name": "Burned-In Jump Narration & Zero-Overlap Soft Subs", "focus": "头尾直烧中文旁白框与双语对白条；软字幕轨仅留第二幕 16 条战斗招式。", "qa_gate": "30 套 RGBA 达标、避头尾零孤立标点、Act 1/3/4 软字幕 == 0。"},
    {"code": "B-10", "id": "bitexact_assembly_qa", "live_stage": "final_master", "name": "比特级原片直通合成与全仓终审", "en_name": "Bit-Exact Act-2 Passthrough & Full Delivery QA", "focus": "中段 4,314 帧定版画面直通无损拼入，前后段 MPS GPU 60fps 合成，封装 H.264/HEVC。", "qa_gate": "双编码精确 10,800 帧 / 180.000s / bt709 / 软字幕 0 重影 / 36+ 单元测试 PASS。"},
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def list_scratch_projects() -> list[dict[str, Any]]:
    if not PROJECTS_DIR.is_dir():
        return []
    out = []
    for d in sorted(PROJECTS_DIR.iterdir()):
        ch = d / "01_charter" / "charter.json"
        if d.is_dir() and ch.is_file():
            try:
                data = json.loads(ch.read_text(encoding="utf-8"))
                ws = load_project_workspace(d.name)
                done_n = sum(1 for sid in ACTIVE_IDS if ws["steps"][sid].get("status") == "approved")
                out.append({
                    "slug": d.name,
                    "rel_dir": f"projects/{d.name}",
                    "done_steps": done_n,
                    **data, "stages_count": len(ACTIVE_IDS),
                })
            except Exception:
                pass
    return out


def _default_project_progress() -> dict[str, Any]:
    steps = {}
    for st in TRACK_A_FROM_SCRATCH:
        steps[st["id"]] = {
            "status": "in_progress" if st["step_no"] == 1 else "pending",
            "checked": [False] * len(st["checklist"]),
            "note": "",
            "revision": 1,
            "updated_at": _now_iso(),
        }
    return {"current_step": "project_charter", "steps": steps, "updated_at": _now_iso()}


def load_project_workspace(slug: str) -> dict[str, Any]:
    proj_dir = PROJECTS_DIR / slug
    if not proj_dir.is_dir():
        raise FileNotFoundError(f"Project not found: {slug}")
    prog_p = proj_dir / "workspace_progress.json"
    if prog_p.is_file():
        prog = json.loads(prog_p.read_text(encoding="utf-8"))
    else:
        prog = _default_project_progress()
        prog_p.write_text(json.dumps(prog, ensure_ascii=False, indent=2), encoding="utf-8")

    # Older workspaces use the same stage IDs and can pick up new steps in place.
    for sid, default in _default_project_progress()["steps"].items():
        prog["steps"].setdefault(sid, default)
    if prog.get("current_step") not in ACTIVE_IDS:
        prog["current_step"] = resume_step(prog["steps"])
    charter_p = proj_dir / "01_charter" / "charter.json"
    script_p = proj_dir / "02_script" / "script_beats.json"
    prompts_p = proj_dir / "03_bible" / "prompt_templates.json"
    shots_p = proj_dir / "05_animatic" / "shot_list.csv"
    std_p = proj_dir / "standards.json"
    charter = json.loads(charter_p.read_text(encoding="utf-8")) if charter_p.is_file() else {}
    preset = get_style_preset(charter.get("preset_id") or charter.get("style_route", ""))
    return {
        "slug": slug,
        "rel_dir": f"projects/{slug}",
        "charter": charter,
        "preset": preset,
        "standards": json.loads(std_p.read_text(encoding="utf-8")) if std_p.is_file() else {},
        "script_beats": json.loads(script_p.read_text(encoding="utf-8")) if script_p.is_file() else {},
        "prompt_templates": json.loads(prompts_p.read_text(encoding="utf-8")) if prompts_p.is_file() else (preset or {}).get("prompt_templates", {}),
        "shot_list_csv": shots_p.read_text(encoding="utf-8") if shots_p.is_file() else "",
        "current_step": prog.get("current_step", "project_charter"),
        "steps": prog.get("steps", {}),
        "updated_at": prog.get("updated_at", ""),
    }


def update_project_step(slug: str, step_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    proj_dir = PROJECTS_DIR / slug
    if not proj_dir.is_dir():
        raise FileNotFoundError(f"Project not found: {slug}")
    prog_p = proj_dir / "workspace_progress.json"
    prog = json.loads(prog_p.read_text(encoding="utf-8")) if prog_p.is_file() else _default_project_progress()
    for sid, default in _default_project_progress()["steps"].items():
        prog["steps"].setdefault(sid, default)
    if prog.get("current_step") not in ACTIVE_IDS:
        prog["current_step"] = resume_step(prog["steps"])
    if step_id not in ACTIVE_IDS:
        raise KeyError(f"Unknown Track A step: {step_id}")

    st = prog["steps"][step_id]
    if "status" in payload:
        new_status = payload["status"]
        if new_status not in {"pending", "in_progress", "approved", "needs_redo", "discarded"}:
            raise ValueError(f"Invalid step status: {new_status}")
        if new_status == "needs_redo":
            st["revision"] = int(st.get("revision", 1)) + 1
        st["status"] = new_status
    if "checked" in payload and isinstance(payload["checked"], list):
        st["checked"] = [bool(x) for x in payload["checked"]]
    if "note" in payload:
        st["note"] = str(payload["note"])
    st["updated_at"] = _now_iso()

    # Optional inline artifact edits for beginner-friendly step-by-step creation!
    if "charter" in payload and isinstance(payload["charter"], dict):
        cp = proj_dir / "01_charter" / "charter.json"
        cur = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        cur.update(payload["charter"])
        cp.write_text(json.dumps(cur, ensure_ascii=False, indent=2), encoding="utf-8")
    if "script_beats" in payload and isinstance(payload["script_beats"], dict):
        sp = proj_dir / "02_script" / "script_beats.json"
        sp.write_text(json.dumps(payload["script_beats"], ensure_ascii=False, indent=2), encoding="utf-8")
    if "shot_list_csv" in payload and isinstance(payload["shot_list_csv"], str):
        (proj_dir / "05_animatic" / "shot_list.csv").write_text(payload["shot_list_csv"], encoding="utf-8")

    # Auto-advance current_step if requested
    if payload.get("advance"):
        order = [x["id"] for x in TRACK_A_FROM_SCRATCH]
        idx = order.index(step_id)
        if idx + 1 < len(order):
            nxt = order[idx + 1]
            prog["current_step"] = nxt
            if prog["steps"][nxt]["status"] == "pending":
                prog["steps"][nxt]["status"] = "in_progress"
    else:
        prog["current_step"] = step_id

    prog["updated_at"] = _now_iso()
    prog_p.write_text(json.dumps(prog, ensure_ascii=False, indent=2), encoding="utf-8")
    return load_project_workspace(slug)


def scaffold_scratch_project(
    slug: str,
    title: str,
    style_route: str = "dark_3d_cg_24fps",
    target_duration_s: int = 180,
    budget_cap_usd: float = 20.0,
) -> dict[str, Any]:
    """Create a brand-new clean Track A (0->1) production project under projects/<slug>/."""
    clean_slug = re.sub(r"[^a-z0-9_-]+", "_", slug.strip().lower()).strip("_")
    if not clean_slug or len(clean_slug) < 2:
        raise ValueError("项目英文标识（slug）至少需要 2 个字母或数字，例如 god_valley_ep1")
    proj_dir = PROJECTS_DIR / clean_slug
    if proj_dir.exists():
        raise ValueError(f"项目目录 projects/{clean_slug} 已存在，请换一个标识名")

    preset = get_style_preset(style_route) or get_style_preset("dark_3d_cg_24fps") or {}
    preset_id = preset.get("id", "custom")
    preset_name = preset.get("name", style_route)
    ts = preset.get("technical_standards", {})

    now = _now_iso()
    for st in TRACK_A_FROM_SCRATCH:
        (proj_dir / st["dir"]).mkdir(parents=True, exist_ok=True)
        (proj_dir / st["dir"] / "STAGE_MANIFEST.json").write_text(
            json.dumps({
                "stage_code": st["code"],
                "stage_id": st["id"],
                "title": st["name"],
                "preset_id": preset_id,
                "status": "pending",
                "locked": False,
                "qa_gate": st["qa_gate"],
                "created_at": now,
                "entries": [],
            }, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    charter = {
        "slug": clean_slug,
        "title": title.strip() or clean_slug,
        "track": "Track A (0->1 From-Scratch Industrial Pipeline)",
        "preset_id": preset_id,
        "style_route": preset_name,
        "fps": int(ts.get("fps", 24 if preset_id == "dark_3d_cg_24fps" else 60)),
        "audio_mode": ts.get("audio_mode", "official_cast_slices_plus_master_score"),
        "human_scale_normalization": bool(ts.get("human_scale_normalization", False)),
        "target_duration_s": int(target_duration_s),
        "budget_cap_usd": float(budget_cap_usd),
        "created_at": now,
        "stages_count": len(TRACK_A_FROM_SCRATCH),
    }
    (proj_dir / "01_charter" / "charter.json").write_text(
        json.dumps(charter, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Write route-calibrated standards.json!
    proj_std = json.loads(STANDARDS_SRC.read_text(encoding="utf-8")) if STANDARDS_SRC.is_file() else {}
    proj_std["active_preset_id"] = preset_id
    proj_std["active_preset_name"] = preset_name
    if ts:
        proj_std.setdefault("video", {}).update({
            "master_width": ts.get("width", 1920),
            "master_height": ts.get("height", 1080),
            "fps": ts.get("fps", 24),
            "fps_rational": ts.get("fps_rational", "24/1"),
            "optical_flow_60fps_interpolation": ts.get("optical_flow_60fps_interpolation", False),
            "color_space": ts.get("color_space", "bt709"),
            "extended_duration_s": float(target_duration_s),
        })
        proj_std["route_rules"] = {
            "human_scale_normalization": ts.get("human_scale_normalization", False),
            "audio_mode": ts.get("audio_mode", ""),
            "shot_median_s": ts.get("shot_median_s", 2.5),
            "generation_clip_window_s": ts.get("generation_clip_window_s", [10, 15]),
            "pacing_mix": ts.get("pacing_mix", ""),
            "iron_rules": preset.get("iron_rules", []),
        }
        lufs_rng = ts.get("target_lufs_range")
        if lufs_rng and len(lufs_rng) == 2:
            proj_std.setdefault("audio", {}).update({
                "target_lufs_min": lufs_rng[0],
                "target_lufs_max": lufs_rng[1],
                "max_true_peak_dbtp": ts.get("max_true_peak_dbtp", -1.0),
            })
    (proj_dir / "standards.json").write_text(
        json.dumps(proj_std, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    for folder in ("03_bible", "05_animatic"):
        (proj_dir / folder).mkdir(exist_ok=True)
    # Save route-specific prompt templates into 03_bible/prompt_templates.json
    (proj_dir / "03_bible" / "prompt_templates.json").write_text(
        json.dumps({
            "preset_id": preset_id,
            "preset_name": preset_name,
            "engines": preset.get("engines", []),
            "iron_rules": preset.get("iron_rules", []),
            **preset.get("prompt_templates", {}),
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    if preset_id == "dark_3d_cg_24fps":
        beats = {
            "project": charter["title"],
            "preset": "dark_3d_cg_24fps (24fps 原生音画同步 · 70%对白氛围 + 30%高燃爆发)",
            "acts": [
                {"act": "Act 1", "title": "阴郁海雾与阵营集结（30%）", "target_s": int(target_duration_s * 0.30), "clip_count_est": max(3, int(target_duration_s * 0.30 / 12)), "summary": "24fps 电影级特写对白与军舰/岛屿大远景，原生直出日语对白立住冲突动机。"},
                {"act": "Act 2", "title": "多方遭遇与核心爆发战（45%）", "target_s": int(target_duration_s * 0.45), "clip_count_est": max(5, int(target_duration_s * 0.45 / 12)), "summary": "updream 3D 预演台排机位：特写怒吼对峙穿插 1–3 秒霸气/元素重击，人物保持写实等身比例。"},
                {"act": "Act 3", "title": "决胜一击与战后余韵（25%）", "target_s": int(target_duration_s * 0.25), "clip_count_est": max(3, int(target_duration_s * 0.25 / 12)), "summary": "终极对撞收束胜负，烟尘散去后的悲壮特写收尾＋剪映双语字幕与 BGM 升华。"},
            ],
        }
        shot_csv = (
            "clip_group,shot_id,act,start_s,end_s,shot_type,camera_3d_previs,assets_ref,native_jp_dialogue,native_sfx,status\n"
            "G01_12s,S01,Act 1,0.0,4.0,远景压迫,低空推镜穿越海雾,@舰队环境卡,(海浪与闷雷),低频雷鸣与风浪声,pending\n"
            "G01_12s,S02,Act 1,4.0,8.0,中近景特写,缓慢环绕推近面部,@主角A_3D卡,俺に続け！野郎ども！,披风猎猎作响,pending\n"
            "G01_12s,S03,Act 1,8.0,12.0,反打特写,浅景深焦点切换,@对手B_3D卡,面白い…やってやろうじゃねェか！,霸气低鸣蓄力,pending\n"
            "G02_12s,S04,Act 2,12.0,15.0,爆发撞击,3D低机位极速甩镜,@主角A_3D卡+@对手B_3D卡,いくぞォ！！,重拳碎石爆裂音+气浪冲击,pending\n"
        )
    else:
        beats = {
            "project": charter["title"],
            "preset": preset_name,
            "acts": [
                {"act": "Act 1", "title": "开篇冲突与动机交代", "target_s": int(target_duration_s * 0.25), "summary": "交代角色为何对立、如何抵达决战地。"},
                {"act": "Act 2", "title": "核心高潮与技能对决", "target_s": int(target_duration_s * 0.50), "summary": "紧节奏动作交锋与标志招式碰撞。"},
                {"act": "Act 3", "title": "胜负终局与余韵尾声", "target_s": int(target_duration_s * 0.25), "summary": "交代胜败代价、人物命运分岔与经典收尾台词。"},
            ],
        }
        shot_csv = (
            "shot_id,act,start_s,end_s,framing,camera_motion,dialogue_key,panel_file,status\n"
            "S01,Act 1,0.0,6.0,大远景,慢推 1.00->1.08,NARR_01,06_panels/s01.png,pending\n"
            "S02,Act 1,6.0,12.0,近景特写,稳态微推,LINE_01,06_panels/s02.png,pending\n"
        )

    (proj_dir / "02_script" / "script_beats.json").write_text(
        json.dumps(beats, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (proj_dir / "05_animatic" / "shot_list.csv").write_text(shot_csv, encoding="utf-8")
    (proj_dir / "workspace_progress.json").write_text(
        json.dumps(_default_project_progress(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"slug": clean_slug, "rel_dir": f"projects/{clean_slug}", "done_steps": 0, **charter}
