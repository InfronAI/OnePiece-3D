"""The active edit is a sequence of narrative ranges, independent of the optional shot archives."""
from __future__ import annotations

import base64
import hashlib
import json
import math
from pathlib import Path
import re
from PIL import Image

from scripts.trial_audio import audio_issue, strip_sound_directions, with_sound
from studio import art_direction, screenplay, visual_compiler

MODEL = "kling/kling-4.5-preview/image-to-video"
MODELS = {
    "kling/kling-4.5-preview/image-to-video": {
        "label": "可灵 4.5 Preview · 首尾帧 I2V",
        "mode": "i2v",
        "max_seconds": 45,
        "min_seconds": 3,
        "resolutions": ("480p", "1080p"),
    },
    "bytedance/seedance-2.5/reference-to-video": {
        "label": "Seedance 2.5 · 多图锁脸 R2V",
        "mode": "r2v",
        "max_seconds": 30,
        "min_seconds": 4,
        "resolutions": ("480p", "720p", "1080p"),
    },
    "google/veo3.1/reference-to-video": {
        "label": "Google Veo 3.1 · 多图参考 R2V",
        "mode": "r2v",
        "max_seconds": 8,
        "min_seconds": 4,
        "max_images": 3,
        "duration_fmt": "s",
        "resolutions": ("720p", "1080p", "4k"),
    },
    "happyhorse/happyhorse1.1/reference-to-video": {
        "label": "HappyHorse 1.1 · 多图音画 R2V",
        "mode": "r2v",
        "max_seconds": 15,
        "min_seconds": 3,
        "resolutions": ("720p", "1080p", "1080P"),
    },
    "wan/wan3.0-prime/reference-to-video": {
        "label": "Wan 3.0 Prime · 多图锁脸 R2V",
        "mode": "r2v",
        "max_seconds": 30,
        "min_seconds": 2,
        "resolutions": ("480p", "720p", "1080p"),
    },
    "wan/happywan-prime/reference-to-video": {
        "label": "HappyWan Prime · 长镜音画 R2V",
        "mode": "r2v",
        "max_seconds": 45,
        "min_seconds": 4,
        "resolutions": ("480p", "720p", "1080p", "1080P"),
    },
    "minimax/minimax-h3/reference-to-video": {
        "label": "MiniMax H3 · 多图锁脸 R2V (2K)",
        "mode": "r2v",
        "max_seconds": 15,
        "min_seconds": 4,
        "resolutions": ("768P", "2K"),
    },
    "vega/vega-1.5-pro/reference-to-video": {
        "label": "Vega 1.5 Pro · 多图参考 R2V",
        "mode": "r2v",
        "max_seconds": 30,
        "min_seconds": 4,
        "duration_fmt": "str",
        "resolutions": ("480p", "720p", "1080p", "2k", "4k"),
    },
    "x-ai/grok-imagine-video-1.5/image-to-video": {
        "label": "Grok Imagine Video 1.5 · 首帧 I2V",
        "mode": "i2v_urls",
        "max_seconds": 15,
        "min_seconds": 1,
        "max_images": 1,
        "resolutions": ("480p", "720p"),
    },
    "bytedance/seedance-2.0/reference-to-video": {
        "label": "Seedance 2.0 · 多图锁脸 R2V",
        "mode": "r2v",
        "max_seconds": 15,
        "min_seconds": 4,
        "resolutions": ("480p", "720p", "1080p"),
    },
}
AUDIO_MODES = ("full", "sfx_only", "silent")
TRIAL_RESOLUTIONS = ("480p", "720p", "1080p")
STEPS = ("segments", "segment_trials", "edit", "final_delivery_qa")
PLAN = "03_segments/plan.json"
CUT = "05_edit/cut.json"
CUE = re.compile(r'【\+(\d+(?:\.\d+)?)秒】')


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def source(project):
    script = screenplay.view(project)
    art = art_direction.load(project) or {}
    dialogue = screenplay.read(project / "02_script/dialogue_ja.json")
    scenes = script.get("document", {}).get("scenes", [])
    key = fingerprint([script.get("document"), script["production_key"], dialogue,
                       art.get("references"), art.get("direction")])
    issue = ""
    if not scenes or script["status"] != "confirmed":
        issue = "请先确认剧本全文，再按场次整理段落。"
    elif script.get("published_key") != script["production_key"]:
        issue = "制作稿有更新，请回到剧本核对并确认。"
    elif sum(s["seconds"] for s in scenes) < 3:
        issue = "当前剧本不足 3 秒，请先补足段落时长。"
    elif not art.get("confirmed") or not art.get("references"):
        issue = "请先在画布确认美术参考。"
    elif any(not (project / a["rel_proj"]).is_file() for a in art["references"]):
        issue = "请先在画布补回缺失的美术参考。"
    return dict(key=key, issue=issue, scenes=scenes, dialogue=dialogue,
                art=art.get("references", []), direction=art.get("direction", ""), revision=script["revision"],
                art_revision=art.get("revision", 0), duration=sum(s["seconds"] for s in scenes))


def boundaries(scenes):
    """Fill each Kling request to 45s. Reserve at least three seconds for the last one."""
    total = sum(scene["seconds"] for scene in scenes)
    start = 0
    while total - start > 45:
        start = min(start + 45, total - 3)
        yield start
    if total > start:
        yield total


def smart_boundaries(scenes, concept_times=(), max_action_s=14, max_dialogue_s=22):
    """Split strictly at scene boundaries and sub-split long/action scenes at natural cue beats."""
    total = sum(scene["seconds"] for scene in scenes)
    anchors = {int(round(t)) for t in concept_times if 3 <= int(round(t)) <= total - 3}
    pos = 0
    out = []
    for scene in scenes:
        dur = int(scene["seconds"])
        lo, hi = pos, pos + dur
        pos = hi
        body = scene.get("body", "")
        tempo = scene.get("tempo", "")
        is_action = bool(re.search(r"击|攻|爆发|冲|裂|斩|战|追|崩|拳|刀", tempo + " " + scene.get("title", "")))
        target_max = max_action_s if is_action else max_dialogue_s
        if dur <= target_max:
            out.append(hi)
            continue
        # Candidate internal split points: concept anchors first, then cue offsets
        cue_pts = sorted({
            lo + int(round(float(m.group(1))))
            for m in CUE.finditer(body)
            if lo + 4 <= lo + int(round(float(m.group(1)))) <= hi - 4
        } | {a for a in anchors if lo + 4 <= a <= hi - 4})
        cur = lo
        while hi - cur > target_max:
            ideal = cur + max(6, round((hi - cur) / math.ceil((hi - cur) / target_max)))
            # Prefer a concept anchor within [cur+4, min(cur+target_max, hi-4)]
            in_win = [p for p in cue_pts if cur + 4 <= p <= min(cur + target_max + 2, hi - 4)]
            concept_in_win = [p for p in in_win if p in anchors]
            if concept_in_win:
                pick = min(concept_in_win, key=lambda p: abs(p - ideal))
            elif in_win:
                pick = min(in_win, key=lambda p: abs(p - ideal))
            else:
                pick = min(cur + target_max, hi - 4)
            if pick <= cur + 2 or hi - pick < 3:
                break
            out.append(pick)
            cur = pick
        out.append(hi)
    return out


def excerpt(scenes, start, end):
    """Range is [start, end). Keep dialogue with its action cue, rebasing only the prompt."""
    sections = []
    pos = 0
    for scene in scenes:
        lo, hi = pos, pos + scene["seconds"]
        pos = hi
        if start >= hi or end <= lo:
            continue
        body = scene["body"]
        markers = list(CUE.finditer(body))
        cues = []
        if not markers:
            cues.append((lo, body))
        else:
            if body[:markers[0].start()].strip():
                cues.append((lo, body[:markers[0].start()].strip()))
            for i, m in enumerate(markers):
                stop = markers[i+1].start() if i+1 < len(markers) else len(body)
                cues.append((lo+float(m[1]), body[m.end():stop].strip()))
        active = [(t, text) for t, text in cues if start <= t < end]
        carry = [c for c in cues if c[0] < start]
        if carry and (not active or active[0][0] > start):
            # Context is visual only. A line already spoken must not be repeated.
            text = next((line for line in reversed(carry[-1][1].splitlines())
                         if line and not line.startswith("字幕") and not screenplay.DIALOGUE.fullmatch(line)), "")
            pose = re.split(r"(?<=[。！？])", text.rstrip("。！？"))[-1]
            active.insert(0, (start, "接住上段结束时的姿态，不重复已发生的动作和台词。" + (pose+"。" if pose else "")))
        sections.append(dict(id=scene["id"], title=scene["title"], heading=scene.get("heading", ""),
            start=max(start, lo), end=min(end, hi), offset=max(start-lo, 0),
            cues=[dict(at=round(t-start, 3), text=text) for t, text in active]))
    return sections


def blank(end, sections):
    return dict(end=end, title=" · ".join(s["title"] for s in sections)[:120],
                goal="", direction="", landing="", refs=[], opening="", closing="",
                resolution="480p", override="", takes=[], selected="", trim=None)


def new_plan(src):
    start, rows = 0, []
    for end in boundaries(src["scenes"]):
        rows.append(blank(end, excerpt(src["scenes"], start, end)))
        start = end
    return dict(version=1, revision=0, source=src["key"], script=src["revision"],
                art=src["art_revision"], rows=rows, approved=[], style=src["direction"], final="")


def safe_path(project, rel):
    if not isinstance(rel, str) or not rel or "\x00" in rel or Path(rel).is_absolute() or any(
            part.startswith(".") for part in rel.split("/") if part):
        raise ValueError("请选项目内的文件")
    path = project / rel
    if path.resolve() != project.resolve()/rel:
        raise ValueError("项目文件路径无效")
    return path


def media(project, rel, video=False):
    from studio.project_engine import STAGE_DIRS
    path = safe_path(project, rel)
    if (Path(rel).parts[0] not in {*STAGE_DIRS.values(), "canvas_media", "screen_tests"}
            or not path.is_file() or path.suffix.lower() not in
            ((".mp4", ".mov", ".webm") if video else (".jpg", ".jpeg", ".png", ".webp"))):
        raise ValueError("请选择可用的项目视频" if video else "请选择项目中的 PNG 或 JPG 图片")
    return path


def _validate_raster(path: Path):
    if path.stat().st_size > 30 * 1024**2:
        raise ValueError("首尾帧文件不能超过 30 MB")
    try:
        with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as im:
            w, h = im.size
            if min(w, h) < 300 or not .4 <= w/h <= 2.5:
                raise ValueError("首尾帧短边至少 300 像素，宽高比应在 2:5 至 5:2 之间")
            im.verify()
    except (OSError, SyntaxError) as e:
        raise ValueError("请检查首尾帧图片") from e


def image_input(project, rel):
    path = media(project, rel)
    if any(x["rel_proj"] == rel for x in (art_direction.load(project) or {}).get("references", [])):
        raise ValueError("美术图用于核对造型，请另选剧情画面")
    _validate_raster(path)
    return path


def ref_image_input(project, rel):
    path = media(project, rel)
    _validate_raster(path)
    return path


def video_duration(project, rel):
    from studio.project_engine import _ffprobe_json
    info = _ffprobe_json(media(project, rel, video=True)) or {}
    seconds = next((s.get("duration") or info.get("format", {}).get("duration")
                    for s in info.get("streams", []) if s.get("codec_type") == "video"), 0)
    if not seconds or not math.isfinite(float(seconds)) or float(seconds) <= 0:
        raise ValueError("无法读取视频时长")
    return round(float(seconds), 3)


def timeline(rows):
    start = 0
    for row in rows:
        yield start, row["end"], row
        start = row["end"]


def row_model(row):
    m = row.get("model") or MODEL
    return m if m in MODELS else MODEL


def validate(rows, duration):
    if not rows or rows[-1]["end"] != duration:
        raise ValueError("段落需要完整覆盖剧本")
    for start, end, row in timeline(rows):
        seg_dur = end - start
        m_spec = MODELS[row_model(row)]
        if type(end) is not int or not 3 <= seg_dur <= 45:
            raise ValueError("调整后每段都应在 3–45 秒内")
        if seg_dur > m_spec["max_seconds"]:
            raise ValueError(f"{m_spec['label']} 单段最长 {m_spec['max_seconds']} 秒，请先拆分本段或切换为可灵 4.5")
        if not row["title"].strip():
            raise ValueError("请填写段落名")


def read_plan(project, src):
    saved = screenplay.read(safe_path(project, PLAN))
    return saved or new_plan(src)


def overview(project, src, plan):
    stale = plan["source"] != src["key"]
    issue = src["issue"] or ("剧本或美术参考已变更，请核对新版后更新分段。" if stale else "")
    rows = plan["rows"]
    if not issue:
        try:
            validate(rows, src["duration"])
        except ValueError as e:
            issue = str(e)
    chosen = sum(bool(r["selected"]) and safe_path(project, r["selected"]).is_file() for r in rows)
    approved = [] if issue else list(plan["approved"])
    if chosen != len(rows):
        approved = approved[:1]
    if not plan.get("final") or not safe_path(project, plan["final"]).is_file():
        approved = approved[:3]
    return dict(count=len(rows), duration=rows[-1]["end"] if rows else 0, selected=chosen,
                approved=approved, issue=issue, stale=stale, source_issue=src["issue"],
                draft=bool(src["scenes"] and src["issue"].startswith("请先确认剧本")),
                revision=plan["revision"], token=fingerprint([src["key"], plan]))


def summary(project):
    src = source(project)
    return overview(project, src, read_plan(project, src))


def sync_status(st, info):
    """Derive only the new phases. Never credit old voice/motion approvals to a new cut."""
    steps = st["steps"]
    if info["draft"]:
        steps["script_beats"]["status"] = "in_progress"
    for idx, sid in enumerate(STEPS):
        status = "approved" if sid in info["approved"] else "pending"
        if idx == len(info["approved"]) and all(steps[k]["status"] == "approved"
                                               for k in ("project_charter","script_beats")):
            status = "in_progress"
        if steps[sid]["status"] != status:
            steps[sid].update(status=status, last_audit=None)
    if (info["draft"] or st["current_step"] == "project_charter" and steps["script_beats"]["status"] != "approved") and steps["project_charter"]["status"] == "approved":
        st["current_step"] = "script_beats"
    elif st["current_step"] in STEPS or all(steps[k]["status"] == "approved"
                                          for k in ("project_charter","script_beats")):
        st["current_step"] = STEPS[min(len(info["approved"]), 3)]


def instructions(plan, src, index, sections, seconds):
    row = plan["rows"][index]
    audio_mode = plan.get("audio_mode") or "full"
    style_clean = strip_sound_directions(plan.get("style", ""))
    parts = [
        f"整段 {seconds} 秒，连续表演，允许按动作和视线自然切镜。不要显示时间码、场次标记或字幕。",
        "在同一固定参照下交代运动方向。先拍接触和支点，再拍重心与惯性变化。切镜后延续受力方向，解除支撑后交代去向。",
        style_clean,
        visual_compiler.compile_visual_text(row["goal"]),
        visual_compiler.compile_visual_text(row["direction"]),
    ]
    if index and plan["rows"][index-1]["landing"]:
        parts.append("承接上段：" + visual_compiler.compile_visual_text(plan["rows"][index-1]["landing"]))
    cue_Accumulator = []
    for section in sections:
        parts.append(section["heading"])
        for cue in section["cues"]:
            lines = []
            for line in cue["text"].splitlines():
                if line.startswith("字幕"):
                    continue
                match = screenplay.DIALOGUE.fullmatch(line)
                if match and line in src["dialogue"]:
                    line = f"{match[1]}「{src['dialogue'][line]}」"
                else:
                    line = visual_compiler.compile_visual_text(line)
                lines.append(line)
            joined = "\n".join(lines)
            cue_Accumulator.append(joined)
            parts.append(f"【{cue['at']:g} 秒】" + joined)
    notes = visual_compiler.glossary_notes("\n".join(cue_Accumulator))
    if notes:
        parts.append("原著视觉规范：" + "；".join(notes) + "。")
    if row["landing"]:
        parts.append("收在：" + visual_compiler.compile_visual_text(row["landing"]))
    return with_sound("\n".join(str(x) for x in parts if x), mode=audio_mode)


def model_settings(row, seconds, audio_mode="full"):
    """Build exact request fields matching the chosen I2V or Multi-Ref R2V model."""
    m = row_model(row)
    spec = MODELS[m]
    res = row["resolution"] if row["resolution"] in spec["resolutions"] else spec["resolutions"][0]
    dur_fmt = spec.get("duration_fmt")
    if dur_fmt == "s":
        snapped = min(8, max(4, 8 if seconds >= 7 else (6 if seconds >= 5 else 4)))
        dur_val = f"{snapped}s"
    elif dur_fmt == "str":
        dur_val = str(seconds)
    else:
        dur_val = seconds

    if spec["mode"] == "r2v":
        urls = []
        for candidate in [row.get("opening", ""), *(row.get("refs") or [])[:3], row.get("closing", "")]:
            if candidate and candidate not in urls:
                urls.append(candidate)
        if spec.get("max_images"):
            urls = urls[:spec["max_images"]]
        out = dict(
            model=m,
            duration=dur_val,
            resolution=res,
            aspect_ratio="16:9",
            image_urls=urls,
        )
        if m == "minimax/minimax-h3/reference-to-video":
            out["watermark"] = False
        elif m == "happyhorse/happyhorse1.1/reference-to-video":
            out["n"] = 1
        else:
            out["generate_audio"] = (audio_mode != "silent")
        return out

    if spec["mode"] == "i2v_urls":
        urls = [row["opening"]] if row.get("opening") else []
        return dict(
            model=m,
            duration=dur_val,
            resolution=res,
            aspect_ratio="16:9",
            image_urls=urls,
            n=1,
        )

    fields = dict(model=m, duration=dur_val, resolution=res, watermark=False,
                  start_image_url=row["opening"])
    if row["closing"]:
        fields["end_image_url"] = row["closing"]
    return fields


def view(project):
    src = source(project)
    plan = read_plan(project, src)
    info = overview(project, src, plan)
    audio_mode = plan.get("audio_mode") or "full"
    renders = []
    if "edit" in info["approved"]:
        for path in sorted((project/"10_deliverables").glob("cut_*.mp4"),key=lambda p:p.stat().st_mtime,reverse=True):
            rel = str(path.relative_to(project))
            if path.is_symlink() or path.with_suffix(".json").is_symlink():
                continue
            try:
                saved = screenplay.read(path.with_suffix(".json"))
            except (OSError, ValueError):
                continue
            if isinstance(saved, dict) and saved.get("source") == plan["source"] and saved.get("cuts") == cut_list(plan)["cuts"]:
                renders.append(rel)
    rows = []
    for i, (start, end, row) in enumerate(timeline(plan["rows"])):
        sections = [] if info["stale"] else excerpt(src["scenes"], start, end)
        auto = instructions(plan, src, i, sections, end-start) if sections else ""
        prompt = with_sound(row["override"], mode=audio_mode) if row["override"] else auto
        m = row_model(row)
        lint = visual_compiler.lint_segment(
            prompt,
            model=m,
            seconds=end-start,
            opening=row.get("opening", ""),
            closing=row.get("closing", ""),
            refs=row.get("refs") or [],
            sections=sections,
        )
        rows.append(dict(
            row,
            model=m,
            start=start,
            seconds=end-start,
            sections=sections,
            settings=model_settings(row, end-start, audio_mode=audio_mode),
            incoming=plan["rows"][i-1]["landing"] if i else "",
            prompt=prompt,
            generated=auto,
            lint=lint,
        ))
    available_final = plan["final"] if "final_delivery_qa" in info["approved"] else ""
    return dict(
        info=info,
        model=MODEL,
        models=MODELS,
        audio_mode=audio_mode,
        renders=renders,
        rows=rows,
        style=plan["style"],
        final=available_final,
        script=plan["script"],
        art=plan["art"],
        active_script=src["revision"],
        active_art=src["art_revision"],
    )


def _encode_data_uri(path: Path) -> str:
    ext = path.suffix.lower()
    mime = "png" if ext == ".png" else ("webp" if ext == ".webp" else "jpeg")
    return f"data:image/{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def request(project, data, index):
    """Materialise a local API payload only on explicit export. Never submit or expose a key."""
    if "segments" not in data["info"]["approved"]:
        raise ValueError("请先确认当前分段")
    row = data["rows"][index]
    prompt = row["prompt"]
    ascii_chars = sum(c.isascii() for c in prompt)
    if not prompt.strip() or ascii_chars/52000 + (len(prompt)-ascii_chars)/22000 > 1:
        raise ValueError("请核对提示词长度")
    payload = dict(row["settings"], prompt=prompt)
    if "image_urls" in payload:
        urls = payload["image_urls"]
        if not urls:
            raise ValueError("请至少选择一张首帧或角色锁脸参考图")
        encoded = []
        for rel in urls:
            if rel in (row.get("opening"), row.get("closing")):
                f = image_input(project, rel)
            else:
                f = ref_image_input(project, rel)
            encoded.append(_encode_data_uri(f))
        payload["image_urls"] = encoded
    else:
        for key in ("start_image_url", "end_image_url"):
            if key not in payload:
                continue
            f = image_input(project, payload[key])
            payload[key] = _encode_data_uri(f)
    return payload


def reset_take(row):
    row.update(selected="", trim=None)


def invalidate(plan, keep):
    plan["approved"] = plan["approved"][:keep]
    if keep < 4:
        plan["final"] = ""


def cut_list(plan):
    cuts, total = [], 0
    for start, end, row in timeline(plan["rows"]):
        if not row["selected"] or not row["trim"]:
            raise ValueError("请先完成选片")
        a, b = row["trim"]
        cuts.append(dict(title=row["title"], rel=row["selected"], start=a, end=b,
                         at=total, script_start=start, script_end=end))
        total = round(total+b-a, 3)
    return dict(revision=plan["revision"], source=plan["source"], duration=total, cuts=cuts)


def field(val, limit):
    if not isinstance(val, str) or len(val) > limit:
        raise ValueError(f"内容应为 {limit} 字以内的文字")
    return val.strip()


def rewrite(plan, i, changes, src, project):
    """Boundaries are shared. Never reuse a take automatically across a changed cut."""
    if not isinstance(changes, dict):
        raise ValueError("请核对修改内容")
    rows = plan["rows"]
    row = rows[i]
    for k, value in changes.items():
        if k == "refs":
            pool = {a["rel_proj"] for a in src["art"]}
            if not isinstance(value, list) or not all(isinstance(v, str) and v in pool for v in value):
                raise ValueError("请选择已确认的美术参考")
            value = list(dict.fromkeys(value))
        elif k in ("opening", "closing"):
            if value != "":
                image_input(project, value)
        elif k == "model":
            if value not in MODELS:
                raise ValueError("不支持的视频生成模型")
            seg_dur = row["end"] - (rows[i-1]["end"] if i else 0)
            if seg_dur > MODELS[value]["max_seconds"]:
                raise ValueError(f"{MODELS[value]['label']} 单段最长 {MODELS[value]['max_seconds']} 秒，请先拆分本段")
            if row["resolution"] not in MODELS[value]["resolutions"]:
                row["resolution"] = MODELS[value]["resolutions"][0]
        elif k == "resolution":
            allowed = MODELS[row_model(row)]["resolutions"]
            if value not in allowed:
                raise ValueError("当前模型不支持该分辨率")
        elif k == "end":
            if type(value) is not int:
                raise ValueError("请以整秒调整切点")
        elif k in ("title", "goal", "landing", "direction", "override"):
            value = field(value, {"title":120, "override":52000}.get(k, 3000))
        else:
            raise ValueError("未知的段落字段")
        if row.get(k) == value:
            continue
        if k == "model" and value == MODEL and "model" not in row:
            continue
        row[k] = value
        planning = k in ("title", "end", "goal", "landing", "direction", "refs", "model")
        invalidate(plan, 0 if planning else 1)
        if k != "title":
            reset_take(row)
        if k in ("end", "landing", "direction", "goal"):
            row["override"] = ""
        if k == "end":
            row.pop("comparison",None)
            row["closing"] = ""
        if k in ("end", "landing") and i+1 < len(rows):
            following = rows[i+1]
            reset_take(following)
            following["override"] = ""
            if k == "end":
                following.pop("comparison",None)
                following["opening"] = ""


def restructure(plan, src, i, action, at, opening_for_second=""):
    rows = plan["rows"]
    row = rows[i]
    if action == "split":
        if type(at) is not int:
            raise ValueError("请选择分段时间")
        other = blank(row["end"], excerpt(src["scenes"], at, row["end"]))
        if row.get("model") and row["model"] != MODEL:
            other["model"] = row["model"]
        other.update(refs=row["refs"][:], opening=opening_for_second, closing=row["closing"], landing=row["landing"])
        row.update(end=at, closing=opening_for_second, landing="")
        rows.insert(i+1, other)
    else:
        if i+1 >= len(rows):
            raise ValueError("没有下一段可合并")
        other = rows.pop(i+1)
        merged_dur = other["end"] - (rows[i-1]["end"] if i else 0)
        if merged_dur > MODELS[row_model(row)]["max_seconds"]:
            row.pop("model", None)
        row.update(end=other["end"], closing=other["closing"], landing=other["landing"],
                   title=" · ".join(dict.fromkeys((row["title"],other["title"])))[:120],
                   refs=list(dict.fromkeys(row["refs"]+other["refs"])))
        for k in ("goal", "direction"):
            row[k] = field("\n".join([x for x in (row[k], other[k]) if x]), 3000)
        row["takes"].extend(t for t in other["takes"] if t not in row["takes"])
    row.pop("comparison",None)
    row["override"] = ""
    reset_take(row)
    invalidate(plan, 0)


def apply_smart_resegment(plan, src, project):
    """Resegment the active screenplay along scene & concept-frame boundaries without losing history."""
    guides = [g for r in plan["rows"] for g in r.get("concept_frames", [])]
    old_by_start = {}
    old_by_end = {}
    for s0, s1, r in timeline(plan["rows"]):
        old_by_start[s0] = r
        old_by_end[s1] = r
    all_takes = [t for r in plan["rows"] for t in r.get("takes", [])]
    guide_by_time = {int(round(g["at"])): g["file"] for g in guides if g.get("file")}
    valid_art = {a["rel_proj"] for a in src["art"]}

    ends = smart_boundaries(src["scenes"], concept_times=[g["at"] for g in guides if "at" in g])
    new_rows = []
    start = 0
    for end in ends:
        secs = excerpt(src["scenes"], start, end)
        item = blank(end, secs)
        prev_start = old_by_start.get(start)
        prev_end = old_by_end.get(end)
        # Inherit opening/closing or concept anchor at exact cut timestamp
        cand_open = guide_by_time.get(start) or (prev_start.get("opening") if prev_start else "")
        cand_close = guide_by_time.get(end) or (prev_end.get("closing") if prev_end else "")
        for key_name, cand in (("opening", cand_open), ("closing", cand_close)):
            if cand and Path(cand).name not in visual_compiler.DEPRECATED_FRAMES:
                try:
                    image_input(project, cand)
                    item[key_name] = cand
                except ValueError:
                    pass
        if prev_start:
            item["refs"] = [v for v in prev_start.get("refs", []) if v in valid_art]
            if start == 0 and all_takes:
                item["takes"] = [{**t, "history": True} for t in prev_start.get("takes", [])]
        seg_dur = end - start
        # Route 4-15s character-heavy segments without close-up bookends to R2V if under 15s
        cue_blob = "\n".join(c["text"] for s in secs for c in s["cues"])
        if 4 <= seg_dur <= 15 and visual_compiler.has_character_closeup(cue_blob):
            if not (visual_compiler.frame_has_face(item["opening"]) and visual_compiler.frame_has_face(item["closing"])):
                item["model"] = "wan/happywan-prime/reference-to-video"
        item["resolution"] = MODELS[row_model(item)]["resolutions"][0]
        matches = [g for g in guides if start <= g["at"] < end or g["at"] == end == src["duration"]]
        if matches:
            item["concept_frames"] = matches
        new_rows.append(item)
        start = end
    plan["rows"] = new_rows
    invalidate(plan, 0)


def update(slug, body):
    from studio import project_engine as pe
    with pe._LOCK:
        project = pe._proj_dir(slug)
        src = source(project)
        plan = read_plan(project, src)
        info = overview(project, src, plan)
        action, i = body.get("action"), body.get("index", 0)
        if body.get("token") != info["token"]:
            raise ValueError("其他窗口已更新分段，请刷新后核对")
        if info["source_issue"] or (info["issue"] and action not in ("rebase", "smart_resegment")):
            raise ValueError(info["issue"])
        rows = plan["rows"]
        if action not in ("rebase", "smart_resegment", "style", "batch_settings", "confirm"):
            if type(i) is not int or not 0 <= i < len(rows):
                raise ValueError("段落编号无效")
        elif rows and (type(i) is not int or not 0 <= i < len(rows)):
            i = 0
        previous = json.loads(json.dumps(plan))
        if action == "export":
            return {"payload": request(project, view(project), i)}
        if action == "rebase":
            if not info["stale"]:
                raise ValueError("当前分段已经是最新版")
            if info["duration"] == src["duration"]:
                plan.update(source=src["key"], script=src["revision"], art=src["art_revision"])
                refs = {r["rel_proj"] for r in src["art"]}
                for r in rows:
                    r.update(override="", refs=[v for v in r["refs"] if v in refs])
                    reset_take(r)
                invalidate(plan, 0)
            else:
                plan = new_plan(src)
                plan["style"] = previous["style"]
                if "audio_mode" in previous:
                    plan["audio_mode"] = previous["audio_mode"]
        elif action == "smart_resegment":
            plan.update(source=src["key"], script=src["revision"], art=src["art_revision"])
            apply_smart_resegment(plan, src, project)
        elif action == "clean_prompt":
            row = rows[i]
            if row.get("override"):
                row["override"] = visual_compiler.compile_visual_text(row["override"])
            for k in ("goal", "direction", "landing"):
                if row.get(k):
                    row[k] = visual_compiler.compile_visual_text(row[k])
            reset_take(row)
            invalidate(plan, 0)
        elif action == "batch_settings":
            res = body.get("resolution")
            if res == "min":
                for r in rows:
                    low = MODELS[row_model(r)]["resolutions"][0]
                    if r["resolution"] != low:
                        r["resolution"] = low
                        reset_take(r)
                invalidate(plan, 1)
            elif res:
                if res not in TRIAL_RESOLUTIONS:
                    raise ValueError("不支持的分辨率")
                for r in rows:
                    if res in MODELS[row_model(r)]["resolutions"] and r["resolution"] != res:
                        r["resolution"] = res
                        reset_take(r)
                invalidate(plan, 1)
        elif action == "style":
            style = field(body.get("style"), 8000)
            audio_mode = body.get("audio_mode", plan.get("audio_mode", "full"))
            if audio_mode not in AUDIO_MODES:
                raise ValueError("不支持的声音策略")
            changed_audio = ("audio_mode" in body) and (audio_mode != plan.get("audio_mode", "full"))
            if style != plan["style"] or changed_audio:
                plan["style"] = style
                if "audio_mode" in body or "audio_mode" in plan:
                    plan["audio_mode"] = audio_mode
                for r in rows:
                    r["override"] = ""
                    reset_take(r)
                invalidate(plan, 0)
        elif action == "save":
            rewrite(plan, i, body.get("changes"), src, project)
        elif action in ("split", "merge"):
            opening_second = ""
            if action == "split" and body.get("opening"):
                image_input(project, body["opening"])
                opening_second = body["opening"]
            restructure(plan, src, i, action, body.get("at"), opening_for_second=opening_second)
        elif action == "confirm":
            phase = body.get("step")
            if phase not in STEPS or STEPS.index(phase) != len(info["approved"]):
                raise ValueError("请先完成上一阶段")
            if phase == "segment_trials" and info["selected"] != len(rows):
                raise ValueError("请为每一段选好样片")
            if phase == "final_delivery_qa":
                rel = body.get("rel")
                length = video_duration(project, rel)
                if abs(length-cut_list(plan)["duration"]) > .5:
                    raise ValueError("交付视频时长与当前剪辑相差超过半秒，请检查文件")
                issue = audio_issue(project/rel)
                if issue:
                    raise ValueError(f"交付视频{issue}，请补好声音再定版")
                plan["final"] = rel
            plan["approved"] = info["approved"] + [phase]
        elif action == "take":
            row = rows[i]
            rel = body.get("rel")
            length = video_duration(project, rel)
            if not any(t["rel"] == rel for t in row["takes"]):
                issue = audio_issue(project/rel)
                row["takes"].append(dict(rel=rel, duration=length, label=Path(rel).stem,
                                         audio=not issue, audio_issue=issue))
        elif action == "select":
            row = rows[i]
            rel = body.get("rel")
            if rel:
                if not any(t["rel"] == rel for t in row["takes"]):
                    raise ValueError("此版本尚未加入当前段落")
                length = video_duration(project, rel)
                stop = row["end"]-(rows[i-1]["end"] if i else 0)
                row.update(selected=rel, trim=[0, min(length, stop)])
            else:
                reset_take(row)
            invalidate(plan, 1)
        elif action == "trim":
            row = rows[i]
            if "segment_trials" not in info["approved"]:
                raise ValueError("请先确认选片")
            a, b = body.get("start"), body.get("end")
            if not all(type(t) in (int, float) and math.isfinite(t) for t in (a,b)) or not (
                    0 <= a < b <= video_duration(project, row["selected"]) and b-a >= .04):
                raise ValueError("请检查入点、出点和样片时长")
            row["trim"] = [round(a, 3), round(b, 3)]
            invalidate(plan, 2)
        else:
            raise ValueError("未知的段落操作")
        validate(plan["rows"], src["duration"])
        # Guide times are absolute. Keep a guide on the same beat if a cut moves.
        if action not in ("rebase", "smart_resegment") and [r["end"] for r in previous["rows"]] != [r["end"] for r in plan["rows"]]:
            guides = [g for r in previous["rows"] for g in r.get("concept_frames", [])]
            for start, end, r in timeline(plan["rows"]):
                r.pop("concept_frames", None)
                matches = [g for g in guides if start <= g["at"] < end or g["at"] == end == src["duration"]]
                if matches:
                    r["concept_frames"] = matches
        if plan != previous:
            plan["revision"] = previous["revision"]+1
            plan["updated_at"] = pe._now_iso()
            old = safe_path(project, f"03_segments/versions/{previous['revision']:05}.json")
            if not old.exists():
                write(old, previous)
            if action == "confirm" and body["step"] == "edit":
                write(safe_path(project, CUT), cut_list(plan))
            write(safe_path(project, PLAN), plan)
            st = pe.load_project_state(slug)
            sync_status(st, overview(project, src, plan))
            st["updated_at"] = plan["updated_at"]
            pe._atomic_write(project/"project_state.json", st)
            pe.append_project_ledger(slug, "segment_"+action, body.get("step") or f"S{i+1:02}",
                                     dict(revision=plan["revision"]))
        return {"sequence":view(project)}


def write(path, data):
    from studio.project_engine import _atomic_write
    if path.with_suffix(".tmp").is_symlink():
        raise ValueError("项目文件路径无效")
    _atomic_write(path, data)
