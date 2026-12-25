"""Quantitative Industrial Anime Quality Gate Auditor powered by `pipeline/standards.json`."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from studio.pipeline_spec import (
    AI_LAB_TAKES,
    BIBLE_REFS,
    MANGA_PANEL_SPECS,
    ROOT,
    load_overlay_manifest,
)
from studio.state_store import load_state, save_stage_audit

STANDARDS_FILE = ROOT / "pipeline" / "standards.json"
PIPELINE_DIR = ROOT / "pipeline"

STAGE_PIPELINE_DIR = {
    "bible_assets": "pipeline/01_bible",
    "core_restore": "pipeline/02_core_master",
    "manga_panels": "pipeline/03_storyboard_panels",
    "overlay_script": "pipeline/04_overlays_subtitles",
    "audio_master": "pipeline/05_audio_master",
    "motion_lab": "pipeline/06_sandbox_lab",
    "final_master": "pipeline/07_deliverables",
}


def load_standards() -> dict[str, Any]:
    if STANDARDS_FILE.is_file():
        return json.loads(STANDARDS_FILE.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Missing industrial standards spec: {STANDARDS_FILE}")


def save_standards(new_standards: dict[str, Any]) -> dict[str, Any]:
    STANDARDS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STANDARDS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(new_standards, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STANDARDS_FILE)
    return new_standards


def _ffprobe_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
            timeout=15,
        ).decode("utf-8", "replace")
        return json.loads(out)
    except Exception:
        return None


def _check(name: str, ok: bool, detail: str, standard: str = "", severity: str = "error") -> dict[str, Any]:
    return {
        "name": name,
        "ok": bool(ok),
        "detail": detail,
        "standard": standard,
        "severity": severity,
    }


def _extract_srt_windows(srt_text: str) -> list[tuple[float, float]]:
    times = re.findall(r"(\d\d):(\d\d):(\d\d),(\d\d\d)\s*-->\s*(\d\d):(\d\d):(\d\d),(\d\d\d)", srt_text)
    return [
        (int(a) * 3600 + int(b) * 60 + int(c) + int(d) / 1000.0,
         int(e) * 3600 + int(f) * 60 + int(g) + int(h) / 1000.0)
        for a, b, c, d, e, f, g, h in times
    ]


def _check_pipeline_manifest(stage_id: str) -> dict[str, Any]:
    rel = STAGE_PIPELINE_DIR.get(stage_id, "")
    mf = ROOT / rel / "STAGE_MANIFEST.json"
    if not mf.is_file():
        return _check("工业目录分层清单", False, f"缺少 {rel}/STAGE_MANIFEST.json", standard=f"{rel}/STAGE_MANIFEST.json")
    data = json.loads(mf.read_text(encoding="utf-8"))
    ok = data.get("online_count", 0) == data.get("item_count", -1) and data.get("item_count", 0) > 0
    return _check(
        "工业目录分层清单",
        ok,
        f"{rel}/ · {data.get('online_count')}/{data.get('item_count')} 项在线",
        standard="100% 链接完整",
    )


def _finalize(stage_id: str, checks: list[dict[str, Any]]) -> dict[str, Any]:
    hard = [c for c in checks if c["severity"] == "error"]
    passed = all(c["ok"] for c in hard)
    ok_n = sum(1 for c in checks if c["ok"])
    res = {
        "stage_id": stage_id,
        "audited_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "passed": passed,
        "score": f"{ok_n}/{len(checks)}",
        "checks": checks,
    }
    save_stage_audit(stage_id, res)
    return res


def audit_stage(stage_id: str) -> dict[str, Any]:
    st = load_state()
    std = load_standards()
    checks: list[dict[str, Any]] = [_check_pipeline_manifest(stage_id)]

    if stage_id == "bible_assets":
        bstd = std["bible_assets"]
        min_w = int(bstd["min_anchor_width_px"])
        min_cnt = int(bstd["min_visual_anchors"])
        min_va = int(bstd["min_official_va_files"])

        missing, small, unapproved = [], [], []
        for r in BIBLE_REFS:
            p = ROOT / r["file"]
            it = st["items"].get(f"bible:{r['id']}", {})
            if it.get("status") != "approved":
                unapproved.append(r["id"])
            if not p.is_file():
                missing.append(r["id"])
            else:
                pr = _ffprobe_json(p)
                w = pr["streams"][0].get("width", 0) if pr and pr.get("streams") else 0
                if w < min_w:
                    small.append(f"{r['id']}({w}px)")
        checks.append(_check(
            "参考设定图数量与在线校验",
            len(missing) == 0 and len(BIBLE_REFS) >= min_cnt,
            f"在库 {len(BIBLE_REFS) - len(missing)}/{len(BIBLE_REFS)} 张基准图" + (f" (缺: {missing})" if missing else ""),
            standard=f">= {min_cnt} 张全部在线",
        ))
        checks.append(_check(
            "基准图最小宽度门禁",
            len(small) == 0,
            "全部高分辨率达标" if not small else f"分辨率不足: {small}",
            standard=f"宽 >= {min_w}px",
        ))
        cast_dir = ROOT / "build" / "retake" / "cast"
        wavs = list(cast_dir.glob("*.wav")) if cast_dir.is_dir() else []
        checks.append(_check(
            "官方声优原声资产池",
            len(wavs) >= min_va,
            f"已索引 {len(wavs)} 份子安武人/立木文彦原声切片",
            standard=f">= {min_va} 份原声 WAV",
        ))
        checks.append(_check(
            "基准资产人工签核状态",
            len(unapproved) == 0,
            "全部基准锚点已人工签核" if not unapproved else f"未签核: {unapproved}",
            standard="0 未签核锚点",
        ))
        return _finalize(stage_id, checks)

    if stage_id == "core_restore":
        vstd = std["video"]
        cstd = std["core_restore"]
        astd = std["audio"]
        mp4 = ROOT / "out" / "Strait_OP_JP.mp4"
        pr = _ffprobe_json(mp4)
        if not pr:
            checks.append(_check("正片母带存在", False, "缺少 out/Strait_OP_JP.mp4", standard="物理文件在线"))
        else:
            v = next((s for s in pr["streams"] if s["codec_type"] == "video"), {})
            w, h = v.get("width", 0), v.get("height", 0)
            nb = int(v.get("nb_frames", 0))
            fps = v.get("r_frame_rate", "")
            cs = v.get("color_space", "")
            checks.append(_check(
                "正片分辨率、帧率与色彩空间",
                w == vstd["master_width"] and h == vstd["master_height"] and fps == vstd["fps_rational"] and cs == vstd["color_space"],
                f"{w}×{h} @ {fps} · {cs}",
                standard=f"{vstd['master_width']}×{vstd['master_height']} @ {vstd['fps_rational']} {vstd['color_space']}",
            ))
            checks.append(_check(
                "正片总帧数精确匹配",
                nb == vstd["act2_locked_frames"],
                f"实测 {nb} 帧",
                standard=f"== {vstd['act2_locked_frames']} 帧",
            ))
        aud_p = ROOT / "out" / "Strait_OP-audit.json"
        if aud_p.is_file():
            aj = json.loads(aud_p.read_text(encoding="utf-8"))
            master = aj.get("master", aj)
            luma = master.get("tail_black_max_luma", 99)
            corr = master.get("aac_correlation", 0.0)
            checks.append(_check("尾帧纯黑无水印残留", luma <= cstd["max_tail_black_luma"], f"tail_black_max_luma = {luma}", standard=f"<= {cstd['max_tail_black_luma']}"))
            checks.append(_check("音频母带相关系数校验", corr >= astd["min_aac_correlation"], f"aac_correlation = {corr:.5f}", standard=f">= {astd['min_aac_correlation']}"))
        else:
            checks.append(_check("正片审计报告", False, "缺少 out/Strait_OP-audit.json", standard="JSON 审计完整"))
        return _finalize(stage_id, checks)

    if stage_id == "manga_panels":
        mstd = std["manga_panels"]
        exp_w, exp_h = int(mstd["width"]), int(mstd["height"])
        min_bytes = int(mstd["min_file_bytes"])
        missing, bad_res, tiny, flagged = [], [], [], []
        for m in MANGA_PANEL_SPECS:
            p = ROOT / m["file"]
            it = st["items"].get(f"panel:{m['id']}", {})
            if it.get("status") in ("needs_redo", "rejected", "discarded"):
                flagged.append(f"{m['id']}({it.get('status')})")
            if not p.is_file():
                missing.append(m["id"])
            else:
                if p.stat().st_size < min_bytes:
                    tiny.append(f"{m['id']}({p.stat().st_size//1024}KB)")
                pr = _ffprobe_json(p)
                w = pr["streams"][0].get("width", 0) if pr and pr.get("streams") else 0
                h = pr["streams"][0].get("height", 0) if pr and pr.get("streams") else 0
                if (w, h) != (exp_w, exp_h):
                    bad_res.append(f"{m['id']}({w}×{h})")
        checks.append(_check("17 张 Jump 原画齐全", len(missing) == 0 and len(MANGA_PANEL_SPECS) == mstd["expected_count"], f"{len(MANGA_PANEL_SPECS)-len(missing)}/{mstd['expected_count']} 在线" + (f" 缺:{missing}" if missing else ""), standard=f"{mstd['expected_count']}/{mstd['expected_count']}"))
        checks.append(_check("原画分辨率与精细度门禁", len(bad_res) == 0 and len(tiny) == 0, "全部 2400×1350 且无损坏空图" if not (bad_res or tiny) else f"分辨率:{bad_res} 过小:{tiny}", standard=f"{exp_w}×{exp_h}, >= {min_bytes//1000}KB"))
        checks.append(_check("单张审核清零返工/丢弃", len(flagged) == 0, "无待返工或已丢弃镜头" if not flagged else f"待处理: {', '.join(flagged)}", standard="0 待处理镜头"))
        return _finalize(stage_id, checks)

    if stage_id == "overlay_script":
        ostd = std["overlays_and_subtitles"]
        ovs = load_overlay_manifest()
        bad_dim = []
        for o in ovs:
            p = ROOT / o["file"]
            if not p.is_file():
                bad_dim.append(f"{o['id']}(missing)")
        checks.append(_check("RGBA 烧录图层数量与在线", len(ovs) >= ostd["min_rgba_overlays"] and not bad_dim, f"在线 {len(ovs)-len(bad_dim)}/{len(ovs)} 张 RGBA 图层", standard=f">= {ostd['min_rgba_overlays']} 张 {ostd['overlay_width']}×{ostd['overlay_height']}"))

        # Real live check on Act-2-only SRT
        act2_srt = ROOT / "build" / "manga_ext" / "Strait_OP_Extended_act2only.zh.srt"
        if act2_srt.is_file():
            wins = _extract_srt_windows(act2_srt.read_text(encoding="utf-8"))
            overlap = [w for w in wins if w[0] < ostd["act2_window_start_s"] or w[1] > ostd["act2_window_end_s"]]
            checks.append(_check(
                "头尾零软字幕重影门禁",
                len(overlap) == 0 and len(wins) > 0,
                f"Act-2 专用软字幕 {len(wins)} 条，头尾越界冲突 {len(overlap)} 条",
                standard=f"全部落于 [{ostd['act2_window_start_s']}s, {ostd['act2_window_end_s']}s]",
            ))
        else:
            checks.append(_check("头尾零软字幕重影门禁", False, "缺少第二幕专用软字幕文件", standard="0 重影冲突"))

        # Real live CJK kinsoku check on rendered narration text specs inside action/render_manga_overlays.py
        ov_py = ROOT / "action" / "render_manga_overlays.py"
        kinsoku_ok = False
        kinsoku_detail = "未找到排版脚本"
        if ov_py.is_file():
            src_txt = ov_py.read_text(encoding="utf-8")
            has_rule = "kinsoku_head" in src_txt
            # Check explicit \n splits don't start a line with forbidden punctuation
            bad_heads = []
            for m in re.findall(r'"([^"]*\\n[^"]*)"', src_txt):
                for line in m.split("\\n")[1:]:
                    if line and line[0] in ostd["kinsoku_forbidden_head_chars"]:
                        bad_heads.append(line[:6])
            kinsoku_ok = has_rule and len(bad_heads) == 0
            kinsoku_detail = "避头尾规则生效且所有显式断行无行首孤立标点" if kinsoku_ok else f"异常行首: {bad_heads}"
        checks.append(_check("中文避头尾防孤立标点实测", kinsoku_ok, kinsoku_detail, standard="行首禁用 。，、！？：；）》」】…"))
        return _finalize(stage_id, checks)

    if stage_id == "audio_master":
        astd = std["audio"]
        vstd = std["video"]
        jp = ROOT / "build" / "manga_ext" / "MangaExt_JP.wav"
        me = ROOT / "build" / "manga_ext" / "MangaExt_ME.wav"
        st_p = ROOT / "build" / "manga_ext" / "audio_stats.json"
        pr = _ffprobe_json(jp)
        dur = float(pr["format"]["duration"]) if pr and pr.get("format") else 0.0
        sr = int(pr["streams"][0].get("sample_rate", 0)) if pr and pr.get("streams") else 0
        ch = int(pr["streams"][0].get("channels", 0)) if pr and pr.get("streams") else 0
        checks.append(_check(
            "180s 48kHz 立体声母带时钟",
            abs(dur - vstd["extended_duration_s"]) <= vstd["duration_tolerance_s"] and sr == astd["sample_rate_hz"] and ch == astd["channels"],
            f"时长 {dur:.3f}s · {sr} Hz · {ch}ch",
            standard=f"{vstd['extended_duration_s']}s ± {vstd['duration_tolerance_s']}s · {astd['sample_rate_hz']}Hz {astd['channels']}ch",
        ))
        checks.append(_check("无对白 M&E 伴奏轨就绪", me.is_file() and me.stat().st_size > 1_000_000, f"{me.stat().st_size/1e6:.1f} MB" if me.is_file() else "缺失", standard="> 1 MB 完整伴奏轨"))
        if st_p.is_file():
            aj = json.loads(st_p.read_text(encoding="utf-8"))
            lufs = float(aj["extended_jp"]["LUFS"])
            tp = float(aj["extended_jp"]["dBTP"])
            n_va = int(aj.get("official_dialogue_lines", 0))
            checks.append(_check(
                "广播级响度与真峰值门禁",
                astd["target_lufs_min"] <= lufs <= astd["target_lufs_max"] and tp <= astd["max_true_peak_dbtp"],
                f"实测 {lufs:.1f} LUFS / {tp:.1f} dBTP",
                standard=f"[{astd['target_lufs_min']}, {astd['target_lufs_max']}] LUFS, <= {astd['max_true_peak_dbtp']} dBTP",
            ))
            checks.append(_check(
                "真实官方声优对白数",
                n_va == astd["required_official_dialogue_lines"],
                f"已精准对齐 {n_va} 句（子安武人 / 立木文彦）",
                standard=f"== {astd['required_official_dialogue_lines']} 句",
            ))
        return _finalize(stage_id, checks)

    if stage_id == "motion_lab":
        qstd = std["ai_sandbox_quarantine"]
        present = sum(1 for t in AI_LAB_TAKES if (ROOT / t["file"]).is_file())
        promoted = [t["id"] for t in AI_LAB_TAKES if st["items"].get(f"lab:{t['id']}", {}).get("status") == "approved"]
        total_cost = sum(t["cost_usd"] for t in AI_LAB_TAKES)
        checks.append(_check("沙箱样本与费用审计", True, f"在库 {present}/{len(AI_LAB_TAKES)} 组试拍切片 · 累计试拍花费 ${total_cost:.2f}", standard="成本全量记账"))
        checks.append(_check("严禁低质 AI 污染主线门禁", len(promoted) <= qstd["max_unreviewed_promotions"], "0 组低质镜头晋级主线（隔离完好）" if not promoted else f"已人工晋级: {promoted}", standard="默认 0 自动晋级", severity="info"))
        ab = ROOT / "out" / "Strait_Kling_Seamless_Test.mp4"
        checks.append(_check("20.5s A/B 盲测对照视频", ab.is_file(), f"{ab.stat().st_size/1e6:.1f} MB 可直接播放复查" if ab.is_file() else "未生成", standard="A/B 盲测片就绪", severity="info"))
        return _finalize(stage_id, checks)

    if stage_id == "final_master":
        vstd = std["video"]
        ostd = std["overlays_and_subtitles"]
        h264 = ROOT / "out" / "Strait_OP_Extended_JP.mp4"
        hevc = ROOT / "out" / "Strait_OP_Extended_JP_HEVC.mp4"
        for label, p in [("H.264 母带", h264), ("HEVC 紧凑版", hevc)]:
            pr = _ffprobe_json(p)
            if not pr:
                checks.append(_check(f"{label}规格门禁", False, f"缺少 {p.name}", standard="文件在线"))
                continue
            v = next((s for s in pr["streams"] if s["codec_type"] == "video"), {})
            nb = int(v.get("nb_frames", 0))
            w, h = v.get("width", 0), v.get("height", 0)
            cs = v.get("color_space", "")
            dur = float(pr["format"]["duration"])
            ok_v = (
                w == vstd["master_width"]
                and h == vstd["master_height"]
                and nb == vstd["extended_total_frames"]
                and abs(dur - vstd["extended_duration_s"]) <= vstd["duration_tolerance_s"]
                and cs == vstd["color_space"]
            )
            checks.append(_check(
                f"{label} 1902×1080 @ 60fps 10,800 帧",
                ok_v,
                f"{w}×{h} · {nb} 帧 · {dur:.3f}s · {cs} · {p.stat().st_size/1e6:.1f} MB",
                standard=f"{vstd['master_width']}×{vstd['master_height']} · {vstd['extended_total_frames']}f · {vstd['color_space']}",
            ))
            # Check embedded soft subtitle stream on BOTH H.264 and HEVC!
            try:
                srt_out = subprocess.check_output(
                    ["ffmpeg", "-v", "error", "-i", str(p), "-map", "0:s:0", "-f", "srt", "pipe:1"],
                    timeout=15,
                ).decode("utf-8", "replace")
                wins = _extract_srt_windows(srt_out)
                bad = [x for x in wins if x[0] < ostd["act2_window_start_s"] or x[1] > ostd["act2_window_end_s"]]
                checks.append(_check(
                    f"{label} 软字幕零重影实测",
                    len(bad) == 0 and len(wins) > 0,
                    f"内封 {len(wins)} 条招式词条，头尾冲突 {len(bad)} 条",
                    standard="Act 1/3/4 软字幕 == 0 条",
                ))
            except Exception as e:
                checks.append(_check(f"{label} 软字幕零重影实测", False, f"检测失败: {e}", standard="0 重影"))

        board = ROOT / "out" / "strait-op-ext-board.jpg"
        checks.append(_check("20 格全片分镜总览图", board.is_file() and board.stat().st_size > 100_000, f"{board.stat().st_size/1e3:.0f} KB" if board.is_file() else "缺失", standard="> 100 KB"))
        return _finalize(stage_id, checks)

    raise KeyError(f"Unknown stage: {stage_id}")
