#!/opt/homebrew/bin/python3.11
"""Materialize and verify the canonical 7-stage industrial `pipeline/` directory layout.

Creates clean relative symlinks and per-stage `STAGE_MANIFEST.json` files inside `pipeline/01_bible`
through `pipeline/07_deliverables` + `pipeline/_archive`, preserving 100% backward compatibility
with all legacy paths and unit tests while providing a crystal-clear industrial hierarchy.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.pipeline_spec import (
    AI_LAB_TAKES,
    BIBLE_REFS,
    MANGA_PANEL_SPECS,
    STAGES,
    load_overlay_manifest,
)

PIPELINE = ROOT / "pipeline"


def _link(src_rel: str, dst: Path) -> dict:
    src = ROOT / src_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    exists = src.exists()
    if dst.is_symlink() or dst.exists():
        if dst.is_symlink():
            dst.unlink()
        elif dst.is_file():
            dst.unlink()
    if exists:
        rel_target = os.path.relpath(src, dst.parent)
        dst.symlink_to(rel_target)
    return {
        "name": dst.name,
        "source_rel": src_rel,
        "pipeline_rel": str(dst.relative_to(ROOT)),
        "exists": exists,
        "size_bytes": src.stat().st_size if src.is_file() else 0,
    }


def _write_manifest(stage_dir: Path, stage_code: str, stage_id: str, title: str, entries: list[dict]) -> None:
    manifest = {
        "stage_code": stage_code,
        "stage_id": stage_id,
        "title": title,
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "item_count": len(entries),
        "online_count": sum(1 for e in entries if e["exists"]),
        "entries": entries,
    }
    (stage_dir / "STAGE_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def sync_pipeline_layout() -> dict:
    PIPELINE.mkdir(parents=True, exist_ok=True)
    summary = {}

    # 01_bible
    d1 = PIPELINE / "01_bible"
    e1 = [_link(r["file"], d1 / "visual_anchors" / Path(r["file"]).name) for r in BIBLE_REFS]
    e1.append(_link("manga/studio/castbook.py", d1 / "voice_cast" / "castbook.py"))
    e1.append(_link("build/retake/cast", d1 / "voice_cast" / "official_wav_pool"))
    _write_manifest(d1, "STG-01", "bible_assets", "资产与画风基准库", e1)
    summary["01_bible"] = len(e1)

    # 02_core_master
    d2 = PIPELINE / "02_core_master"
    e2 = [
        _link("build/v4/picture.mp4", d2 / "picture_4x_restored.mp4"),
        _link("out/Strait_JP_v4.wav", d2 / "audio_official_master.wav"),
        _link("out/Strait_OP_JP.mp4", d2 / "Strait_OP_JP.mp4"),
        _link("out/Strait_OP_JP_HEVC.mp4", d2 / "Strait_OP_JP_HEVC.mp4"),
        _link("out/Strait_OP-audit.json", d2 / "Strait_OP-audit.json"),
        _link("reference/BV1MBmdzrEgv.mp4", d2 / "source_reference_BV1MBmdzrEgv.mp4"),
    ]
    _write_manifest(d2, "STG-02", "core_restore", "第二幕正片无痕精修（定版锁定）", e2)
    summary["02_core_master"] = len(e2)

    # 03_storyboard_panels
    d3 = PIPELINE / "03_storyboard_panels"
    e3 = [_link(m["file"], d3 / "panels" / Path(m["file"]).name) for m in MANGA_PANEL_SPECS]
    e3.append(_link("build/manga_ext/audit/manga_panels_17.jpg", d3 / "contact_sheet_17.jpg"))
    _write_manifest(d3, "STG-03", "manga_panels", "尾田风 Jump 漫画原画池（17 镜）", e3)
    summary["03_storyboard_panels"] = len(e3)

    # 04_overlays_subtitles
    d4 = PIPELINE / "04_overlays_subtitles"
    e4 = [_link(o["file"], d4 / "rgba_layers" / Path(o["file"]).name) for o in load_overlay_manifest()]
    e4.extend([
        _link("build/manga_ext/overlays/manifest.json", d4 / "overlays_manifest.json"),
        _link("build/manga_ext/Strait_OP_Extended_act2only.zh.srt", d4 / "subtitles_act2only.zh.srt"),
        _link("build/manga_ext/Strait_OP_Extended_act2only.ja.srt", d4 / "subtitles_act2only.ja.srt"),
        _link("out/Strait_OP_Extended.zh.srt", d4 / "subtitles_full_external.zh.srt"),
        _link("out/Strait_OP_Extended.ja.srt", d4 / "subtitles_full_external.ja.srt"),
    ])
    _write_manifest(d4, "STG-04", "overlay_script", "旁白框、标题卡与双语字幕排版", e4)
    summary["04_overlays_subtitles"] = len(e4)

    # 05_audio_master
    d5 = PIPELINE / "05_audio_master"
    e5 = [
        _link("build/manga_ext/MangaExt_JP.wav", d5 / "MangaExt_JP_180s.wav"),
        _link("build/manga_ext/MangaExt_ME.wav", d5 / "MangaExt_ME_180s.wav"),
        _link("build/manga_ext/audio_stats.json", d5 / "audio_stats.json"),
    ]
    _write_manifest(d5, "STG-05", "audio_master", "广播级 180 秒四幕母带混音", e5)
    summary["05_audio_master"] = len(e5)

    # 06_sandbox_lab (Quarantined AI experiments)
    d6 = PIPELINE / "06_sandbox_lab"
    e6 = [_link(t["file"], d6 / "raw_takes" / Path(t["file"]).name) for t in AI_LAB_TAKES]
    e6.extend([
        _link("out/Strait_Kling_Demo_10s.mp4", d6 / "Strait_Kling_Demo_10s.mp4"),
        _link("out/Strait_Kling_Seamless_Test.mp4", d6 / "Strait_Kling_Seamless_Test.mp4"),
        _link("out/strait-kling-demo-board.jpg", d6 / "strait-kling-demo-board.jpg"),
    ])
    _write_manifest(d6, "STG-06", "motion_lab", "AI 扩充打斗实验沙箱（隔离区）", e6)
    summary["06_sandbox_lab"] = len(e6)

    # 07_deliverables
    d7 = PIPELINE / "07_deliverables"
    e7 = [
        _link("out/Strait_OP_Extended_JP.mp4", d7 / "Strait_OP_Extended_JP.mp4"),
        _link("out/Strait_OP_Extended_JP_HEVC.mp4", d7 / "Strait_OP_Extended_JP_HEVC.mp4"),
        _link("out/strait-op-ext-poster.jpg", d7 / "strait-op-ext-poster.jpg"),
        _link("out/strait-op-ext-board.jpg", d7 / "strait-op-ext-board.jpg"),
        _link("out/Strait_OP_Extended-audit.json", d7 / "Strait_OP_Extended-audit.json"),
        _link("观看.html", d7 / "观看.html"),
    ]
    _write_manifest(d7, "STG-07", "final_master", "60fps 全片合成封装与出厂终审", e7)
    summary["07_deliverables"] = len(e7)

    # _archive index of legacy / abandoned workspaces
    da = PIPELINE / "_archive"
    ea = [
        _link("build/ext", da / "legacy_v9_vidu_prologue_abandoned"),
        _link("out/Strait_JP_v3.mp4", da / "legacy_v3_original_chars.mp4"),
    ]
    _write_manifest(da, "ARCH", "archive", "历史实验与旧版归档索引", ea)
    summary["_archive"] = len(ea)

    # Top-level pipeline index
    top_index = {
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "standards_file": "pipeline/standards.json",
        "architecture_doc": "pipeline/ARCHITECTURE.md",
        "stages_count": len(STAGES),
        "folders": summary,
    }
    (PIPELINE / "PIPELINE_INDEX.json").write_text(
        json.dumps(top_index, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return top_index


if __name__ == "__main__":
    res = sync_pipeline_layout()
    print("PIPELINE LAYOUT SYNCED:", json.dumps(res, ensure_ascii=False))
