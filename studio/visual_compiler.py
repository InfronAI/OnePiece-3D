"""Dual-track One Piece Visual Prompt Compiler & Hallucination / Canon Linter.

Separates human-readable literary screenplay prose from camera-observable AI video prompts,
flags known DiT video model hallucination triggers, checks character face-anchor coverage,
and injects canonical One Piece physical visual descriptors for named techniques and props.
"""
from __future__ import annotations

import re
from typing import Any

# Landscape / macro keyframes that contain 0 readable character faces (<8px)
MACRO_NO_FACE_FRAMES = {
    "F01a1_D01.png",
    "F07a1_D07.png",
    "F16b4_D16.png",
    "Q08a1_D08.png",
    "sea.png",
    "caldera.png",
    "wing.png",
    "eye.png",
    "palm.png",
    "inlet.png",
    "bridge-wide.png",
}

# Known cross-version defective keyframes that cause continuity/costume bugs
DEPRECATED_FRAMES = {
    "Q08a1_D08.png": "旧版 V03 分镜（关联废案绿头巾造型），建议换为 day9_pillar_shade.png",
    "F14a1_D14.png": "旧版 V05 分镜（赤犬趴地失态且战损方向不符），建议换为 final_inch_standoff.png",
    "F14b4_D14.png": "旧版 V05 分镜（库赞断腿后双腿完好跪坐且衣服满血复原），建议换为 denden_standing_order.png",
    "F16b4_D16.png": "旧版 V05 分镜（正义大衣被误画为红/紫袖口），建议换为 ice_leg_solitary_departure.png",
}

# Hallucination-inducing literary metaphors, negative editing jargon, andcel-frame counts
HALLUCINATION_PATTERNS: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(r"岸边水尺[^。！？\n]*零以下|水尺向下狂退[^。！？\n]*"),
        "「水尺/零以下」易被模型误画成矗立海面的巨型家用温度计与挂钟",
        "海岸海水急速倒退，黑色礁床与生锈铁锚裸露出来",
    ),
    (
        re.compile(r"山壁里，?一只蓝眼[^。！？\n]*"),
        "「山壁里一只蓝眼」易被字面生成岩石长出独眼巨怪眼球",
        "库赞半身嵌在冰崖凹槽内，冷峻双眼透过飞舞碎冰望向右侧",
    ),
    (
        re.compile(r"每片冰板底下都有一条越来越亮的红线，?尽头全指着他的背"),
        "「红线指着他的背」易生成角色背上放射状二维红激光贴图",
        "透明层冰内部潜伏的暗红岩浆脉络逐层亮起，在库赞下方汇聚成喷发火口",
    ),
    (
        re.compile(r"锐到几乎看不见的红指[^。！？\n]*冒出一寸"),
        "「细红指冒出一寸」会将大招冥狗弱化为光滑红色塑料尖锥",
        "赤犬右臂化作翻涌的暗红粘稠岩浆巨爪，缠绕黑红霸气闪电轰穿厚冰壁直逼咽喉",
    ),
    (
        re.compile(r"海床翘出一排巨齿|像一顶打翻的帽子"),
        "「巨齿/打翻的帽子」易被字面生成长满鲨鱼白牙的岩石怪兽或真实帽子",
        "海峡冰床斜向掀出巨型锯齿状冰川尖峰，将东岸黑色岩壁整块撞塌入海",
    ),
    (
        re.compile(r"库赞张臂唤雉[^。！？\n]*那片翼主动折起"),
        "主体未分离时「库赞张臂…左翼折起」易导致库赞背上直接长出白色天使羽翼",
        "库赞挥臂放出的巨型半透明冰晶雉鸟在高空收拢左侧冰翼，避开扑来的熔岩犬头",
    ),
    (
        re.compile(r"停[一二三四两\d]+格"),
        "视频扩散模型无法理解二维动画「停X格」，易导致画面静止卡死",
        "接触瞬间短暂蓄力定格，随即爆发气浪",
    ),
    (
        re.compile(r"黑场[一二三四两\d]+格|[一二三四两\d]+格暗影"),
        "「黑场X格/暗影」易导致整段视频中途黑屏闪烁（冲击帧应交由后期引擎合成）",
        "强烈明暗对比闪光掠过画面",
    ),
    (
        re.compile(r"不画出肉掌|不切反打|没有爆光"),
        "否定句会反向激活「肉掌/爆光」词元，应改为肯定句描述画面可见物",
        "保持单侧机位与写实材质光影",
    ),
    (
        re.compile(r"铅笔在纸上添了第二横"),
        "特写纸面写字极易生成 AI 乱码外星文字",
        "接线水兵郑重按下通话键，身旁军医提起急救药箱",
    ),
]

# Canonical One Piece visual glossary injected concisely when moves/props appear in a segment
CANON_VISUAL_GLOSSARY: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(r"电话虫"),
        "电话虫",
        "电话虫为海贼王标志性生物蜗牛（螺旋背壳连着黑色小听筒，蜗牛竖起眼柄、蜗牛嘴随说话同步张合，严禁画成粘着眼珠的塑料电话机）",
    ),
    (
        re.compile(r"流星[—\-…]*火山|りゅうせい[…]*かざん"),
        "流星火山",
        "流星火山为遮天浓烟中数十颗裹着黑岩壳的巨大炽热熔岩陨石拳拖着火尾倾斜砸落，严禁画成整齐排列的小拳头图标",
    ),
    (
        re.compile(r"冥狗|めいごう"),
        "冥狗",
        "冥狗为赤犬整条前臂化作暴涌翻滚的暗红粘稠岩浆巨爪并缠绕黑红武装色闪电凶猛突刺，严禁画成细红激光线或光滑红尖锥",
    ),
    (
        re.compile(r"暴雉嘴|フェザントベック"),
        "冰块·暴雉嘴",
        "暴雉嘴为脱手飞出的纯粹半透明棱角蓝冰巨型雉鸟投射体（全由锋利冰晶切面构成，无真实白羽毛，严禁长在库赞背上）",
    ),
    (
        re.compile(r"冰军刀|アイスサーベル"),
        "冰军刀",
        "冰军刀为由草叶或寒气凝成的无护手不规则尖刺半透明蓝冰晶刃，严禁画成带铁护手的金属西洋剑",
    ),
    (
        re.compile(r"犬啮[—\-…]*红莲|いぬがみ[…]*ぐれん"),
        "犬啮红莲",
        "犬啮红莲为赤犬手臂延伸喷涌出的黑岩裂隙熔岩恶犬巨首（由流动岩浆构成，无独立四足，不画西式双翼火龙）",
    ),
]


def compile_visual_text(text: str) -> str:
    """Clean known hallucination triggers into concrete camera-observable descriptions."""
    out = text
    for pattern, _reason, replacement in HALLUCINATION_PATTERNS:
        out = pattern.sub(replacement, out)
    return out


def glossary_notes(text: str) -> list[str]:
    """Return concise canonical One Piece visual rules for moves/props present in text."""
    notes = []
    for pattern, _name, spec in CANON_VISUAL_GLOSSARY:
        if pattern.search(text) and spec not in notes:
            notes.append(spec)
    return notes


def has_character_closeup(text: str) -> bool:
    return bool(re.search(r"库赞「|萨卡斯基「|水兵「|特写|近景|侧脸|眉心|眼神|嘴角", text))


def frame_has_face(rel_path: str) -> bool:
    if not rel_path:
        return False
    name = rel_path.rsplit("/", 1)[-1]
    return name not in MACRO_NO_FACE_FRAMES


def lint_segment(
    prompt: str,
    *,
    model: str,
    seconds: int,
    opening: str,
    closing: str,
    refs: list[str],
    sections: list[dict[str, Any]],
) -> dict[str, Any]:
    """Return structured QA warnings and canon/hallucination score for a segment."""
    warnings: list[dict[str, str]] = []

    # 1. Check deprecated cross-version keyframes
    for label, path in (("首帧", opening), ("尾帧", closing)):
        if not path:
            continue
        bn = path.rsplit("/", 1)[-1]
        if bn in DEPRECATED_FRAMES:
            warnings.append({
                "level": "error",
                "code": "deprecated_frame",
                "title": f"{label}使用了旧版穿帮分镜（{bn}）",
                "detail": DEPRECATED_FRAMES[bn],
            })

    # 2. Check zero-face blind generation risk
    is_r2v = "reference-to-video" in (model or "")
    if has_character_closeup(prompt):
        if not is_r2v and not (frame_has_face(opening) or frame_has_face(closing)):
            warnings.append({
                "level": "warn",
                "code": "blind_face",
                "title": "零人脸锚点风险（I2V 首尾均为大远景/空镜）",
                "detail": "本段含人物台词或近景，但首尾帧均无清晰正侧脸。建议切换为「多图锁脸 R2V 模型」或在人物切近景处拆分段落。",
            })
        elif is_r2v and not refs and not frame_has_face(opening):
            warnings.append({
                "level": "warn",
                "code": "r2v_missing_refs",
                "title": "R2V 模式尚未勾选角色锁脸参考卡",
                "detail": "请在「造型与场景参考」中勾选库赞/赤犬官方骨相设定卡，随请求上传锁脸。",
            })

    # 3. Check duration & multi-scene overload
    if seconds > 25 or len(sections) > 1:
        warnings.append({
            "level": "warn" if seconds <= 35 else "info",
            "code": "duration_overload",
            "title": f"单段承载 {seconds} 秒 / {len(sections)} 场戏",
            "detail": "高燃打斗建议 6–15 秒/段，文戏建议 10–22 秒/段；跨场或超长单段易引发中途变装与尾帧强行贴合。",
        })

    # 4. Check hallucination triggers remaining in prompt
    for pattern, reason, _rep in HALLUCINATION_PATTERNS:
        if pattern.search(prompt):
            warnings.append({
                "level": "error",
                "code": "hallucination_phrase",
                "title": "检测到高危致幻修辞/动画黑话",
                "detail": reason,
            })

    # 5. Check Den Den Mushi / special prop without explicit visual rule
    if "电话虫" in prompt and "生物蜗牛" not in prompt:
        warnings.append({
            "level": "warn",
            "code": "prop_unspecified",
            "title": "出现「电话虫」但未注明生物蜗牛形态",
            "detail": "模型默认不认识海贼王电话虫，需写明「带螺旋壳与眼柄的生物蜗牛」或使用一键视觉化清洗。",
        })

    error_n = sum(1 for w in warnings if w["level"] == "error")
    warn_n = sum(1 for w in warnings if w["level"] == "warn")
    status = "error" if error_n else ("warn" if warn_n else "clean")
    return {
        "status": status,
        "error_count": error_n,
        "warn_count": warn_n,
        "is_r2v": is_r2v,
        "face_locked": is_r2v and bool(refs) or frame_has_face(opening) or frame_has_face(closing),
        "warnings": warnings,
    }
