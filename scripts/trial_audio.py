"""Shared sound direction and checks for locally downloaded and exported video."""
import re
import subprocess


SOUND_DIRECTION = (
    "输出与画面同步的原声音轨。按剧本语言和时间说出对白、喊出招式名，口型与发声同步。"
    "按场景保留环境声、呼吸、动作和撞击音效。对白时压低背景声，停顿按剧情处理。"
    "不朗读动作说明，不加配乐。"
)

SFX_ONLY_DIRECTION = (
    "输出与画面同步的现场环境声与动作音效轨（海浪、寒冰凝结碎裂、岩浆翻涌、武装色霸气闪电撞击与呼吸发力声）。"
    "人物按剧本台词节奏做自然日语口型表演，但不直接输出随机合成语音对白，预留后期官方声优配音母带轨。不朗读动作说明，不加配乐。"
)

SILENT_DIRECTION = (
    "保留开口、发力和呼吸的视觉表演。全程静默，无声轨，无配乐，无字幕，无片头片尾文字。"
)

ALL_SOUND_DIRECTIONS = (SOUND_DIRECTION, SFX_ONLY_DIRECTION, SILENT_DIRECTION)


def strip_sound_directions(prompt: str) -> str:
    text = prompt.rstrip()
    changed = True
    while changed:
        changed = False
        for marker in ALL_SOUND_DIRECTIONS:
            if text.endswith(marker):
                text = text[: -len(marker)].rstrip()
                changed = True
    return text


def with_sound(prompt: str, mode: str = "full") -> str:
    """Keep the complete prompt identical in the editor and the model request."""
    target = {
        "full": SOUND_DIRECTION,
        "sfx_only": SFX_ONLY_DIRECTION,
        "silent": SILENT_DIRECTION,
    }.get(mode or "full", SOUND_DIRECTION)
    if target in prompt:
        return prompt
    cleaned = strip_sound_directions(prompt)
    return (cleaned + "\n" + target) if cleaned else target


def audio_issue(path):
    """Check the track we actually play. A provider usage flag or an AAC header isn't enough."""
    try:
        result = subprocess.run(
            ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
             "-protocol_whitelist", "file", "-format_whitelist", "mov,matroska",
             "-i", str(path), "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"],
            capture_output=True, timeout=120, text=True, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return "音轨检查失败，请检查 FFmpeg 和源文件"
    if result.returncode:
        if "matches no streams" in result.stderr:
            return "缺少音轨"
        return "无法解码音轨"
    # volumedetect reports -91 dB for digital silence in its 16-bit input.
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", result.stderr)
    if not peak or float(peak[1]) <= -90:
        return "音轨为空或全程静音"
    return ""
