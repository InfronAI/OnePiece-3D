"""OnePiece Studio v5 — Pure Project-First ("项目制") Multi-Project Industrial Engine.

Every project is an isolated, self-contained workspace under `projects/<slug>/` with:
  - 01_charter/ .. 10_deliverables/  (stable production folders)
  - standards.json                   (route-calibrated quantitative QA gates)
  - project_state.json               (atomic per-stage & per-item review/lock state + trash index)
  - audit_log.jsonl                  (append-only director & QA ledger)
  - .trash/                          (reversible zero-data-loss archive for discarded assets)
"""
from __future__ import annotations

import io
import csv
import json
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from studio.dual_track import (
    TRACK_A_FROM_SCRATCH, ARCHIVE_STAGES, ACTIVE_IDS, resume_step,
    get_style_preset,
    load_style_presets,
)
from studio import action_fx_engine as afx, art_direction, screen_tests, board, provenance, screenplay, storyboard, short_shots, segments

ROOT = Path(__file__).resolve().parents[1]
PROJECTS_DIR = ROOT / "projects"
STANDARDS_SRC = ROOT / "pipeline" / "standards.json"

_LOCK = threading.RLock()

STAGE_SPECS = TRACK_A_FROM_SCRATCH
ALL_STAGES = STAGE_SPECS + ARCHIVE_STAGES
STAGE_BY_ID = {s["id"]: s for s in ALL_STAGES}
STAGE_DIRS = {s["id"]: s["dir"] for s in ALL_STAGES}

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".wav", ".mp3", ".flac"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _atomic_write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def _ffprobe_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
            timeout=12,
        ).decode("utf-8", "replace")
        return json.loads(out)
    except Exception:
        return None


def _proj_dir(slug: str) -> Path:
    clean = re.sub(r"[^a-z0-9_-]+", "", slug.lower())
    if clean != slug or not clean:
        raise ValueError(f"Invalid project slug: {slug}")
    p = PROJECTS_DIR / clean
    if not p.is_dir() or p.is_symlink():
        raise FileNotFoundError(f"Project not found: {slug}")
    return p


def append_project_ledger(slug: str, event: str, target: str, detail: dict[str, Any] | None = None, actor: str = "director") -> dict[str, Any]:
    pdir = _proj_dir(slug)
    entry = {"ts": _now_iso(), "actor": actor, "event": event, "target": target, "detail": detail or {}}
    with _LOCK:
        with (pdir / "audit_log.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_project_ledger(slug: str, limit: int = 80) -> list[dict[str, Any]]:
    lf = _proj_dir(slug) / "audit_log.jsonl"
    if not lf.is_file():
        return []
    with _LOCK:
        lines = lf.read_text(encoding="utf-8").splitlines()
    out = []
    for ln in reversed(lines[-limit:]):
        try:
            out.append(json.loads(ln))
        except Exception:
            pass
    return out


def _default_project_state(slug: str) -> dict[str, Any]:
    steps = {}
    for st in ALL_STAGES:
        steps[st["id"]] = {
            "status": "in_progress" if st["step_no"] == 1 else "pending",
            "locked": False,
            "checked": [False] * len(st["checklist"]),
            "note": "",
            "revision": 1,
            "last_audit": None,
            "updated_at": _now_iso(),
        }
    return {
        "schema_version": 3,
        "slug": slug,
        "current_step": "project_charter",
        "steps": steps,
        "items": {},     # rel_inside_proj -> {status, note, revision, updated_at}
        "trash": [],     # [{trash_id, rel, trash_rel, step_id, discarded_at, reason}]
        "updated_at": _now_iso(),
    }


def load_project_state(slug: str) -> dict[str, Any]:
    pdir = _proj_dir(slug)
    sf = pdir / "project_state.json"
    with _LOCK:
        if not sf.is_file():
            # Migrate from legacy workspace_progress.json if present
            legacy = pdir / "workspace_progress.json"
            st = _default_project_state(slug)
            if legacy.is_file():
                old = json.loads(legacy.read_text(encoding="utf-8"))
                st["current_step"] = old.get("current_step", "project_charter")
                for sid, sv in (old.get("steps") or {}).items():
                    if sid in st["steps"]:
                        st["steps"][sid].update(sv)
            st["schema_version"] = 2
        else:
            st = json.loads(sf.read_text(encoding="utf-8"))
        # Preserve reviews by stage ID when the project workflow grows.
        dflt = _default_project_state(slug)
        changed = False
        for sid, sv in dflt["steps"].items():
            if sid not in st.setdefault("steps", {}):
                st["steps"][sid] = sv
                changed = True
        if st.get("schema_version", 1) < 3 or st.get("current_step") not in ACTIVE_IDS:
            st["schema_version"] = 3
            st["current_step"] = resume_step(st["steps"])
            current = st["steps"][st["current_step"]]
            if current["status"] == "pending":
                current["status"] = "in_progress"
            changed = True
        if changed:
            _atomic_write(sf, st)
        return st


def media_stage(rel_proj):
    # Early storyboard batches were filed with later production artwork. Preserve their URLs.
    if re.match(r"^06_panels/storyboard_v\d+_\d+/", rel_proj):
        return storyboard.STEP
    return next((s["id"] for s in ALL_STAGES if rel_proj.startswith(s["dir"] + "/")), "character_bible")


def scan_stage_media(slug: str, step_id: str, state: dict[str, Any]) -> list[dict[str, Any]]:
    pdir = _proj_dir(slug)
    sdir = pdir / STAGE_DIRS[step_id]
    files = list(sdir.rglob("*"))
    if step_id == storyboard.STEP:
        files.extend((pdir/"06_panels").glob("storyboard_v*/**/*"))
    out = []
    for p in sorted(files):
        if not p.is_file():
            continue
        if p.name.startswith(".") or p.suffix.lower() not in MEDIA_EXTS:
            continue
        rel_proj = str(p.relative_to(pdir))
        if media_stage(rel_proj) != step_id:
            continue
        rel_root = str(p.relative_to(ROOT))
        st_item = state.get("items", {}).get(rel_proj, {
            "status": "pending_review", "note": "", "revision": 1, "updated_at": "",
        })
        ext = p.suffix.lower()
        kind = "video" if ext in (".mp4", ".mov") else ("audio" if ext in (".wav", ".mp3", ".flac") else "image")
        out.append({
            "item_id": rel_proj,
            "name": p.name,
            "stem": p.stem,
            "step_id": step_id,
            "kind": kind,
            "rel_proj": rel_proj,
            "rel_root": rel_root,
            "size_bytes": p.stat().st_size,
            "mtime": int(p.stat().st_mtime),
            "state": st_item,
        })
    return out


def list_projects() -> list[dict[str, Any]]:
    if not PROJECTS_DIR.is_dir():
        return []
    items = []
    for d in sorted(PROJECTS_DIR.iterdir()):
        ch_p = d / "01_charter" / "charter.json"
        if d.name.startswith(".") or d.is_symlink() or not d.is_dir() or not ch_p.is_file():
            continue
        try:
            ch = json.loads(ch_p.read_text(encoding="utf-8"))
            st = load_project_state(d.name)
            segments.sync_status(st, segments.summary(d))
            active = [st["steps"][sid] for sid in ACTIVE_IDS]
            done_n = sum(1 for v in active if v.get("status") == "approved")
            qa_n = sum(1 for v in active if (v.get("last_audit") or {}).get("passed"))
            items.append({
                "slug": d.name,
                "title": ch.get("title", d.name),
                "preset_id": ch.get("preset_id", "dark_3d_cg_24fps"),
                "style_route": ch.get("style_route", ""),
                "fps": ch.get("fps", 24),
                "target_duration_s": ch.get("target_duration_s", 180),
                "budget_cap_usd": ch.get("budget_cap_usd", 25.0),
                "done_steps": done_n,
                "qa_passed_steps": qa_n,
                "total_steps": len(STAGE_SPECS),
                "current_step": st.get("current_step", "project_charter"),
                "trash_count": len(st.get("trash", [])) + len((board._read(d) or {}).get("recycle", {}).get("nodes", [])),
                "updated_at": st.get("updated_at", ch.get("created_at", "")),
                "rel_dir": f"projects/{d.name}",
            })
        except Exception:
            pass
    # Newest updated first
    items.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
    return items


def create_project(
    slug: str,
    title: str,
    preset_id: str = "dark_3d_cg_24fps",
    target_duration_s: int = 180,
    budget_cap_usd: float = 25.0,
    premise: str = "",
) -> dict[str, Any]:
    clean_slug = re.sub(r"[^a-z0-9_-]+", "_", slug.strip().lower()).strip("_")
    if not clean_slug or len(clean_slug) < 2:
        raise ValueError("项目代号（slug）至少需要 2 个英文/数字字符，例如 punk_hazard_zero")
    pdir = PROJECTS_DIR / clean_slug
    if pdir.exists():
        raise ValueError(f"项目 projects/{clean_slug} 已存在，请更换项目代号")

    preset = get_style_preset(preset_id) or get_style_preset("dark_3d_cg_24fps") or {}
    pid = preset.get("id", "dark_3d_cg_24fps")
    pname = preset.get("name", preset_id)
    ts = preset.get("technical_standards", {})
    now = _now_iso()

    # Compatibility folders for imports from earlier projects. No legacy manifests or gates.
    for legacy in ARCHIVE_STAGES:
        (pdir / legacy["dir"]).mkdir(parents=True, exist_ok=True)
    for st in STAGE_SPECS:
        (pdir / st["dir"]).mkdir(parents=True, exist_ok=True)
        _atomic_write(pdir / st["dir"] / "STAGE_MANIFEST.json", {
            "stage_code": st["code"],
            "stage_id": st["id"],
            "title": st["name"],
            "preset_id": pid,
            "qa_gate": st["qa_gate"],
            "created_at": now,
        })

    charter = {
        "slug": clean_slug,
        "title": title.strip() or clean_slug,
        "premise": premise.strip(),
        "origin_mode": "0->1 Original (Zero Reference Video)",
        "preset_id": pid,
        "style_route": pname,
        "fps": int(ts.get("fps", 24)),
        "width": int(ts.get("width", 1920)),
        "height": int(ts.get("height", 1080)),
        "audio_mode": ts.get("audio_mode", "joint_native_audio_video_plus_bgm_bed"),
        "human_scale_normalization": bool(ts.get("human_scale_normalization", pid == "dark_3d_cg_24fps")),
        "target_duration_s": int(target_duration_s),
        "budget_cap_usd": float(budget_cap_usd),
        "created_at": now,
    }
    _atomic_write(pdir / "01_charter" / "charter.json", charter)

    proj_std = json.loads(STANDARDS_SRC.read_text(encoding="utf-8")) if STANDARDS_SRC.is_file() else {}
    proj_std["active_preset_id"] = pid
    proj_std["active_preset_name"] = pname
    proj_std["zero_reference_video"] = True
    proj_std.setdefault("video", {}).update({
        "master_width": charter["width"],
        "master_height": charter["height"],
        "fps": charter["fps"],
        "fps_rational": ts.get("fps_rational", f"{charter['fps']}/1"),
        "optical_flow_60fps_interpolation": bool(ts.get("optical_flow_60fps_interpolation", False)),
        "color_space": ts.get("color_space", "bt709"),
        "extended_duration_s": float(target_duration_s),
    })
    proj_std["route_rules"] = {
        "human_scale_normalization": charter["human_scale_normalization"],
        "audio_mode": charter["audio_mode"],
        "shot_median_s": ts.get("shot_median_s", 2.5),
        "generation_clip_window_s": ts.get("generation_clip_window_s", [10, 15]),
        "pacing_mix": ts.get("pacing_mix", ""),
        "iron_rules": preset.get("iron_rules", []),
    }
    proj_std["action_combat_gates"] = {
        "action_shot_max_s": 2.5,
        "min_action_mae": 12.0,
        "min_hit_stops_per_15s": 4,
        "min_impact_flashes_per_15s": 2,
        "min_sub_bass_20_90hz_pct": 48.0,
        "discard_budget_multiplier": 3.0,
    }
    _atomic_write(pdir / "standards.json", proj_std)

    _atomic_write(pdir / "03_bible" / "prompt_templates.json", {
        "preset_id": pid,
        "preset_name": pname,
        "engines": preset.get("engines", []),
        "iron_rules": preset.get("iron_rules", []),
        **preset.get("prompt_templates", {}),
    })

    _atomic_write(pdir / "02_script" / "script_beats.json", {
        "project": charter["title"],
        "premise": charter["premise"],
        "acts": [
            {"act": "Act 1", "title": "开篇冲突与动机交代", "target_s": int(target_duration_s * 0.28), "summary": ""},
            {"act": "Act 2", "title": "核心激战与高潮爆发", "target_s": int(target_duration_s * 0.44), "summary": ""},
            {"act": "Act 3", "title": "决胜终局与余韵尾声", "target_s": int(target_duration_s * 0.28), "summary": ""},
        ],
    })
    (pdir / "02_script" / "dialogue_script.csv").write_text(
        "line_id,act,speaker,emotion,ja,kana_reading,zh,target_s\n", encoding="utf-8"
    )
    (pdir / "02_script" / "action_beats.csv").write_text(
        "beat_id,shot_id,phase,duration_s,camera_angle,action_physics,kana_shout,sfx_trigger\n", encoding="utf-8"
    )
    _atomic_write(pdir / "04_voice" / "beat_markers.json", {"bpm": 152.0, "downbeats_s": []})
    (pdir / "05_animatic" / "shot_list.csv").write_text(
        "clip_group,shot_id,act,start_s,end_s,shot_type,camera_3d_previs,assets_ref,native_jp_dialogue,native_sfx,status\n",
        encoding="utf-8",
    )
    _atomic_write(pdir / "07_motion" / "golden_slices.json", {"slices": []})

    state = _default_project_state(clean_slug)
    _atomic_write(pdir / "project_state.json", state)
    append_project_ledger(clean_slug, "project_create", f"projects/{clean_slug}", {"title": charter["title"], "preset_id": pid})
    audit_project_step(clean_slug, "project_charter")
    return get_project_detail(clean_slug)


def rename_project(slug: str, title: str, previous: str | None = None) -> dict[str, Any]:
    """A display name is independent of the project's paths, art approval and script title."""
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 160 or any(ord(c)<32 for c in title):
        raise ValueError("请填写 1 至 160 字的项目标题")
    with _LOCK:
        root = _proj_dir(slug)
        charter = root / "01_charter" / "charter.json"
        if charter.resolve()!=root.resolve()/"01_charter"/"charter.json":
            raise ValueError("项目路径无效")
        data = json.loads(charter.read_text("utf-8"))
        old = data.get("title",slug)
        if previous is not None and previous != old:
            raise ValueError("项目名称已在另一窗口更新，请刷新后再试")
        title = title.strip()
        if title != old:
            data["title"] = title
            _atomic_write(charter, data)
            append_project_ledger(slug,"project_rename",slug,{"from":old,"to":title})
        return {"title":title, "slug":slug}


def _archive_root() -> Path:
    root = PROJECTS_DIR / ".deleted"
    if root.is_symlink():
        raise ValueError("项目回收站目录无效")
    return root


def deleted_projects() -> list[dict[str, Any]]:
    """Include projects archived by the earlier workspace as well."""
    items = []
    with _LOCK:
        for d in _archive_root().glob("*"):
            match = re.fullmatch(r"([0-9]{10,19})_([a-z0-9_-]+)", d.name)
            if not match or d.is_symlink() or not d.is_dir():
                continue
            f = d/"01_charter"/"charter.json"
            if f.resolve() != d.resolve()/"01_charter"/"charter.json":
                continue
            try:
                title = json.loads(f.read_text("utf8")).get("title") or match[2]
                ts = int(match[1][:10])
                items.append({"id":d.name, "slug":match[2], "title":title,
                              "deleted_at":datetime.fromtimestamp(ts,timezone.utc).isoformat()})
            except (ValueError, OSError, OverflowError):
                continue
    return sorted(items,key=lambda a:(a["deleted_at"], a["id"]),reverse=True)


def delete_project(slug: str, expected_title=None, revision=None) -> dict[str, Any]:
    """Move the whole folder on one filesystem, preserving its links and media."""
    with _LOCK, board.LOCK:
        pdir = _proj_dir(slug)
        if expected_title is not None:
            title = json.loads((pdir/"01_charter"/"charter.json").read_text("utf8")).get("title")
            if title != expected_title:
                raise ValueError("项目名称已变化，请刷新后重新确认")
        if revision is not None and (board._read(pdir) or {}).get("revision",0) != revision:
            raise ValueError("其他窗口已修改画布，请刷新后确认项目")
        root = _archive_root()
        root.mkdir(exist_ok=True)
        arc = root / f"{time.time_ns()}_{slug}"
        if arc.exists() or arc.is_symlink():
            raise ValueError("归档编号重复，请重试")
        pdir.rename(arc)
        return {"archived_to": str(arc.relative_to(ROOT)), "id": arc.name}


def restore_project(archive_id: str) -> str:
    with _LOCK, board.LOCK:
        item = next((a for a in deleted_projects() if a["id"] == archive_id),None)
        if not item:
            raise ValueError("项目已恢复或回收记录不存在")
        slug = item["slug"]
        dest = PROJECTS_DIR/slug
        if dest.exists() or dest.is_symlink():
            raise ValueError("原项目目录已被占用，已保留两份项目和全部文件")
        (_archive_root()/archive_id).rename(dest)
        append_project_ledger(slug,"project_restore",slug)
        return slug


def upload_reference(slug: str, raw: bytes, filename: str) -> dict[str, Any]:
    """Importing a still adds it to the local library without confirming a look."""
    with _LOCK:
        pdir = _proj_dir(slug)
        state = load_project_state(slug)
        if state["steps"]["project_charter"]["locked"]:
            raise PermissionError("美术参考与立项已锁定，请先解锁")
        rel, created = art_direction.store_image(pdir, raw, filename)
        if created:
            append_project_ledger(slug, "reference_upload", rel, {"bytes": len(raw)})
        return next(m for m in scan_stage_media(slug, "project_charter", state) if m["rel_proj"] == rel)


def audit_project_step(slug: str, step_id: str) -> dict[str, Any]:
    """Run real file- and media-backed quantitative QA checks for a specific project step."""
    pdir = _proj_dir(slug)
    if step_id not in STAGE_BY_ID:
        raise KeyError(f"Unknown step: {step_id}")
    st = load_project_state(slug)
    std = json.loads((pdir / "standards.json").read_text(encoding="utf-8")) if (pdir / "standards.json").is_file() else {}
    checks: list[dict[str, Any]] = []

    def chk(name: str, ok: bool, detail: str, standard: str = "", severity: str = "error"):
        checks.append({"name": name, "ok": bool(ok), "detail": detail, "standard": standard, "severity": severity})

    sdir = pdir / STAGE_DIRS[step_id]
    if step_id not in (*ACTIVE_IDS, storyboard.STEP, short_shots.STEP):
        chk("阶段目录与清单就绪", (sdir / "STAGE_MANIFEST.json").is_file(), f"projects/{slug}/{STAGE_DIRS[step_id]}/", standard="STAGE_MANIFEST.json 在线")

    if step_id == "project_charter":
        brief = art_direction.load(pdir) or {}
        refs = brief.get("references", [])
        picked = {r["rel_proj"] for r in refs}
        present = sum(art_direction.readable(pdir, path) for path in picked)
        graph = board.view(pdir).get("graph") or {}
        linked = {n.get("rel") for n in graph.get("nodes", []) if n["kind"] == "image"} & picked
        ready = bool(refs and brief.get("confirmed"))
        level = "error" if brief else "info"
        chk("美术参考已确认", ready, f"共 {len(refs)} 张，主参考图取第一张" if ready else "在画布选择图片并确认", severity=level)
        chk("原图可以读取", bool(refs) and present == len(refs), f"{present} / {len(refs)} 张原图可用", severity=level)
        chk("画布关联", bool(refs) and len(linked)==len(refs), f"画布保留 {len(linked)} / {len(refs)} 张参考，移除节点不会删除原图", severity="info")
        prompt = brief.get("direction","").strip()
        chk("创作 Prompt", bool(prompt), f"已保存 {len(prompt)} 字" if prompt else "可在工作台补充故事、画风与工艺要求", severity="info")
    elif step_id == "script_beats":
        draft = screenplay.view(pdir)
        scenes = draft.get("document", {}).get("scenes", [])
        chk("全文与时长", bool(scenes) and all(x["body"].strip() and x["seconds"] for x in scenes),
            f"{len(scenes)} 场，共 {sum(x['seconds'] for x in scenes)} 秒")
        chk("已确认剧本", draft["status"] == "confirmed" and draft.get("published_key") == draft["production_key"],
            f"第 {draft['revision']} 版")
    elif step_id in segments.STEPS:
        info = segments.summary(pdir)
        chk("分段与剧本一致", info["count"] and not info["issue"], info["issue"] or f"{info['count']} 段，共 {info['duration']} 秒")
        chk("阶段确认", step_id in info["approved"], f"选用 {info['selected']} / {info['count']} 段")
    elif step_id == storyboard.STEP:
        info = storyboard.links(pdir, st, provenance.view(pdir)['sources'])
        frames = info['frames']
        covered = {f['scene'] for f in frames.values() if not f['stale']}
        scenes = info['scenes']
        stale = sum(f['stale'] for f in frames.values())
        chk("剧情分镜", bool(frames), f"可用候选 {len(frames)} 张，美术参考不计入")
        chk("剧本场次与原文", bool(covered) and not stale, f"{len(covered)} 场已关联，{stale} 张需核对剧本")
        chk("场次覆盖", True, f"已配图 {len(covered)} / {len(scenes)} 场，可只画关键场次", severity="info")
    elif step_id == short_shots.STEP:
        progress = short_shots.summary(pdir, st)
        chk("短镜时间线", progress["count"] > 0, f"共 {progress['count']} 条")
        chk("剧本、分镜与参考图", not progress["issue"] and progress["count"] > 0,
            progress["issue"] or ("来源一致" if progress["count"] else "尚未拆解"))
        chk("逐条审阅", progress["ready"],
            f"通过 {progress['approved']} / {progress['count']}，待改 {progress['revise']} 条")
    elif step_id == "character_bible":
        takes = screen_tests.view(pdir)["takes"]
        if takes:
            selected = [t for t in takes if t["selected"]]
            playable = sum((pdir / t["rel_proj"]).is_file() for t in selected)
            chk("已选试拍可用于分镜预演", playable == len(selected),
                f"共 {len(takes)} 版试拍，已选 {len(selected)} 版，可播放 {playable} 版",
                standard="已选用的试拍文件均存在", severity="info")
        media = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "image"]
        small, flagged = [], []
        for m in media:
            if m["state"].get("status") in ("needs_redo", "rejected", "discarded"):
                flagged.append(m["name"])
            pr = _ffprobe_json(ROOT / m["rel_root"])
            w = pr["streams"][0].get("width", 0) if pr and pr.get("streams") else 0
            if w < 1024:
                small.append(f"{m['name']}({w}px)")
        has_turn = any("turnaround" in m["name"].lower() or "back" in m["name"].lower() for m in media)
        chk("角色与场景画风圣经图", len(media) >= 3, f"在库 {len(media)} 张高精设定图", standard=">= 3 张核心角色/场景卡")
        chk("多视角背面/三视图锁脸覆盖", has_turn, "已锁定背面「正義」三视图" if has_turn else "建议补齐背面三视图以解锁 360° 环绕机位", standard="含 back/turnaround 多视角卡", severity="info")
        chk("设定图清晰度门禁", len(media) > 0 and len(small) == 0, "全部 >= 1024px 达标" if (media and not small) else (f"偏小: {small}" if small else "待生成"), standard="宽 >= 1024px")
        chk("单张审核无待返工残留", len(flagged) == 0, "无待返工设定图" if not flagged else f"待处理: {flagged}", standard="0 待返工")
    elif step_id == "animatic_layout":
        sp = pdir / "05_animatic" / "shot_list.csv"
        rows = [ln for ln in sp.read_text(encoding="utf-8").splitlines()[1:] if ln.strip()] if sp.is_file() else []
        chk("逐镜分镜脚本表", len(rows) >= 6, f"已规划 {len(rows)} 个分镜镜头", standard=">= 6 镜完整时间轴")
        vids = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "video"]
        chk("动态预演 / 3D 骨架视频 (Animatic / Pre-Vis)", len(vids) >= 1, f"在库 {len(vids)} 条预演视频", standard=">= 1 条 24fps 节奏/动作预演", severity="info")
    elif step_id == "keyframe_production":
        media = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "image"]
        flagged = [m["name"] for m in media if m["state"].get("status") in ("needs_redo", "rejected", "discarded")]
        action_ext = [m for m in media if any(k in m["name"].lower() for k in ("_start", "_end", "v2_c", "fisheye", "knockback", "saber"))]
        chk("分镜原画/关键帧产出", len(media) >= 4, f"当前 {len(media)} 张关键帧", standard=">= 4 张关键帧")
        chk("大透视动作连招帧 / 首尾对覆盖", len(action_ext) >= 4, f"已入库 {len(action_ext)} 张动作连招关键帧", standard=">= 4 张大透视/首尾对", severity="info")
        chk("灯箱复查待返工清零", len(flagged) == 0, "0 待返工" if not flagged else f"待返工: {flagged}", standard="0 待返工")
    elif step_id == "motion_and_sandbox":
        vids = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "video"]
        gs_p = pdir / "07_motion" / "golden_slices.json"
        gs_n = len(json.loads(gs_p.read_text(encoding="utf-8")).get("slices", [])) if gs_p.is_file() else 0
        chk("动态片段 / 沙箱产出", len(vids) >= 1, f"当前 {len(vids)} 段动态视频", standard=">= 1 段经审视频")
        chk("黄金切片时间码表 (1.2–2.2s 精剪)", gs_n >= 4, f"已标定 {gs_n} 条黄金动作切片", standard=">= 4 条黄金切片起止码", severity="info")
    elif step_id in ("voice_premix", "audio_mastering"):
        auds = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "audio"]
        chk("音频资产就绪", len(auds) >= 1, f"当前 {len(auds)} 路音频文件", standard=">= 1 路 48kHz 音频")
        if step_id == "voice_premix":
            bm_p = pdir / "04_voice" / "beat_markers.json"
            chk("鼓点节拍表 (beat_markers.json)", bm_p.is_file(), "已锁定 BPM 节拍落点" if bm_p.is_file() else "待生成节拍表", standard="先锁鼓点再切镜", severity="info")
    elif step_id == "typography_subtitles":
        imgs = [m for m in scan_stage_media(slug, step_id, st) if m["kind"] == "image"]
        srts = list(sdir.glob("*.srt"))
        chk("排版图层与字幕文件", len(imgs) >= 1 or len(srts) >= 1, f"{len(imgs)} 张图层 · {len(srts)} 份 SRT", standard="图层或防重影 SRT 就绪")
        chk("卡肉/冲击帧/甩镜后期引擎就绪", (ROOT / "studio" / "action_fx_engine.py").is_file(), "action_fx_engine.py 已接入（Hit-Stop/Impact Flash/Whip-Pan）", standard="v7 打击感合成引擎在线", severity="info")
    passed = all(c["ok"] for c in checks if c["severity"] == "error")
    ok_n = sum(1 for c in checks if c["ok"])
    res = {
        "step_id": step_id,
        "audited_at": _now_iso(),
        "passed": passed,
        "score": f"{ok_n}/{len(checks)}",
        "checks": checks,
    }
    with _LOCK:
        st = load_project_state(slug)
        st["steps"][step_id]["last_audit"] = res
        st["steps"][step_id]["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(pdir / "project_state.json", st)
    append_project_ledger(slug, "step_audit", step_id, {"passed": passed, "score": res["score"]}, actor="qa_engine")
    return res


def audit_project_all(slug: str) -> dict[str, Any]:
    return {s["id"]: audit_project_step(slug, s["id"]) for s in STAGE_SPECS}


def get_project_detail(slug: str) -> dict[str, Any]:
    pdir = _proj_dir(slug)
    st = load_project_state(slug)
    progress = short_shots.summary(pdir, st)
    ss = st["steps"][short_shots.STEP]
    if ss["status"] == "approved" and not progress["released"]:
        ss.update(status="in_progress", last_audit=None)
    # Serve individual notes and prompt overrides only in the review workspace.
    ss.pop("reviews", None)
    ch_p = pdir / "01_charter" / "charter.json"
    charter = json.loads(ch_p.read_text(encoding="utf-8")) if ch_p.is_file() else {}
    preset = get_style_preset(charter.get("preset_id") or charter.get("style_route", "")) or {}
    std_p = pdir / "standards.json"
    std = json.loads(std_p.read_text(encoding="utf-8")) if std_p.is_file() else {}
    sb_p = pdir / "02_script" / "script_beats.json"
    dlg_p = pdir / "02_script" / "dialogue_script.csv"
    ab_p = pdir / "02_script" / "action_beats.csv"
    tl_p = pdir / "02_script" / "script_timeline.json"
    bm_p = pdir / "04_voice" / "beat_markers.json"
    pr_p = pdir / "03_bible" / "prompt_templates.json"
    sh_p = pdir / "05_animatic" / "shot_list.csv"
    gs_p = pdir / "07_motion" / "golden_slices.json"
    fm_p = pdir / "10_deliverables" / "combat_forensic_telemetry.json"

    trace = provenance.view(pdir)
    canvas = board.view(pdir)
    for media in canvas["media"]:
        media["state"] = st.get("items", {}).get(media["rel_proj"], media["state"])
    flow = segments.summary(pdir)
    segments.sync_status(st, flow)
    stages_hydrated = []
    for base in ALL_STAGES:
        sid = base["id"]
        ov = {} if sid in ACTIVE_IDS else (preset.get("step_overrides") or {}).get(sid, {})
        media = scan_stage_media(slug, sid, st)
        if sid in ("project_charter", "script_beats") and st["steps"][sid].get("checked_labels") != base["checklist"]:
            # A manual sign-off for an older checklist does not approve new criteria.
            st["steps"][sid]["checked"] = [False]*len(base["checklist"])
        stages_hydrated.append({
            **base,
            "beginner_goal": ov.get("beginner_goal", base["beginner_goal"]),
            "how_to": ov.get("how_to", base["how_to"]),
            "pitfall": ov.get("pitfall", base["pitfall"]),
            "state": st["steps"][sid],
            "media": media,
            "rel_dir": f"projects/{slug}/{base['dir']}",
        })

    return {
        "slug": slug,
        "rel_dir": f"projects/{slug}",
        "charter": charter,
        "art_direction": art_direction.load(pdir),
        "art_direction_limit": art_direction.MAX_DIRECTION_CHARS,
        "screenplay": screenplay.view(pdir),
        "screen_tests": screen_tests.view(pdir),
        "short_shots": progress,
        "canvas": canvas,
        "provenance": trace,
        "storyboard": storyboard.links(pdir, st, trace["sources"]),
        "preset": preset,
        "standards": std,
        "script_beats": json.loads(sb_p.read_text(encoding="utf-8")) if sb_p.is_file() else {},
        "script_timeline": json.loads(tl_p.read_text(encoding="utf-8")) if tl_p.is_file() else None,
        "dialogue_csv": dlg_p.read_text(encoding="utf-8") if dlg_p.is_file() else "",
        "action_beats_csv": ab_p.read_text(encoding="utf-8") if ab_p.is_file() else "",
        "beat_markers": json.loads(bm_p.read_text(encoding="utf-8")) if bm_p.is_file() else {},
        "prompt_templates": json.loads(pr_p.read_text(encoding="utf-8")) if pr_p.is_file() else preset.get("prompt_templates", {}),
        "shot_list_csv": sh_p.read_text(encoding="utf-8") if sh_p.is_file() else "",
        "golden_slices": json.loads(gs_p.read_text(encoding="utf-8")) if gs_p.is_file() else {"slices": []},
        "combat_telemetry": json.loads(fm_p.read_text(encoding="utf-8")) if fm_p.is_file() else None,
        "current_step": st.get("current_step", "project_charter"),
        "stages": stages_hydrated[:len(STAGE_SPECS)],
        "archive_stages": stages_hydrated[len(STAGE_SPECS):],
        "sequence": flow,
        "trash": st.get("trash", []),
        "ledger": read_project_ledger(slug, 60),
        "updated_at": st.get("updated_at", ""),
    }


def update_step(slug: str, step_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    pdir = _proj_dir(slug)
    if step_id not in STAGE_BY_ID:
        raise KeyError(f"Unknown step: {step_id}")
    with _LOCK:
        st = load_project_state(slug)
        s = st["steps"][step_id]
        if step_id in segments.STEPS and any(k in payload for k in ("advance", "status", "locked")):
            raise ValueError("请在段落工作台核对当前版本并确认")
        if step_id == short_shots.STEP and (payload.get("advance") or payload.get("status") == "approved"):
            ready = short_shots.require_ready(pdir, st)
            if payload.get("status") != "approved" or payload.get("plan_key") != ready["key"]:
                raise ValueError("请确认当前版本的短镜拆解")
            s["release_key"] = ready["key"]
        if "storyboard_binding" in payload:
            if step_id != storyboard.STEP:
                raise ValueError("请在关键分镜中关联场次")
            binding = payload['storyboard_binding']
            storyboard.bind(pdir, st, binding)
            append_project_ledger(slug, "storyboard_binding", binding["rel"], {"scene": binding["scene"]})
        if any(k in payload for k in ("script_timeline", "script_beats", "action_beats_csv", "dialogue_csv")):
            if step_id != "script_beats" or s["locked"]:
                raise PermissionError("剧本已锁定或步骤不符")
        if "script_timeline" in payload:
            timeline = payload["script_timeline"]
            if not isinstance(timeline, dict) or not isinstance(timeline.get("nodes"), list):
                raise ValueError("镜头列表无效")
            scene_ids = set()
            for node in timeline["nodes"]:
                if (not isinstance(node, dict) or not isinstance(node.get("id"), str)
                        or not re.fullmatch(r"[\w-]{1,80}", node["id"]) or node["id"] in scene_ids):
                    raise ValueError("镜头编号缺失或重复")
                node.pop("reference_rel", None)
                fields = ("act", "timecode", "short_title", "beat_summary", "dialogue_zh", "dialogue_ja", "sample_rel")
                if any(not isinstance(node.get(k, ""), str) for k in fields):
                    raise ValueError("镜头内容应为文字")
                if node.get("sample_rel"):
                    source = Path(node["sample_rel"])
                    if (source.is_absolute() or ".." in source.parts or not source.parts
                            or source.parts[0] not in STAGE_DIRS.values()
                            or not (pdir / source).resolve().is_relative_to(pdir.resolve())):
                        raise ValueError("请使用项目内的镜头素材")
                scene_ids.add(node["id"])
        if "art_direction" in payload or "charter" in payload:
            if step_id != "project_charter":
                raise ValueError("请在第一步修改美术参考与项目规格")
            if s["locked"]:
                raise PermissionError("美术参考与立项已锁定，请先解锁")
        brief = None
        if step_id == "project_charter":
            if "art_direction" in payload:
                brief = art_direction.prepare(pdir, payload["art_direction"], [*STAGE_DIRS.values(), "canvas_media"], _now_iso())
            active = brief or art_direction.load(pdir)
            if active and (payload.get("advance") or payload.get("status") == "approved"):
                if not active["confirmed"] or not all((pdir / r["rel_proj"]).is_file() for r in active["references"]):
                    raise ValueError("请先检查参考图并确认画风")
        if "locked" in payload:
            s["locked"] = bool(payload["locked"])
            append_project_ledger(slug, "step_lock", step_id, {"locked": s["locked"]})
        if "status" in payload and payload["status"]:
            new_st = payload["status"]
            if new_st not in {"pending", "in_progress", "approved", "needs_redo", "rejected", "discarded"}:
                raise ValueError(f"Invalid step status: {new_st}")
            prev = s["status"]
            if new_st == "needs_redo":
                s["revision"] = int(s.get("revision", 1)) + 1
            s["status"] = new_st
            append_project_ledger(slug, "step_review", step_id, {"from": prev, "to": new_st, "note": payload.get("note", "")})
        if "checked" in payload and isinstance(payload["checked"], list):
            s["checked"] = [bool(x) for x in payload["checked"]]
            s["checked_labels"] = STAGE_BY_ID[step_id]["checklist"]
        if "note" in payload and payload["note"] is not None:
            s["note"] = str(payload["note"])
        s["updated_at"] = _now_iso()

        # Optional live inline file saves
        if brief:
            old_brief = art_direction.load(pdir) or {}
            changed_refs = brief["references"] != old_brief.get("references", [])
            if "checked" not in payload and changed_refs:
                s["checked"] = [False]*len(STAGE_BY_ID[step_id]["checklist"])
            _atomic_write(pdir / art_direction.BRIEF_PATH, brief)
            event = "art_confirm" if brief["confirmed"] else "art_draft"
            if not changed_refs and brief["confirmed"] and old_brief.get("confirmed"):
                event = "art_direction_edit"
            append_project_ledger(slug, event,
                                  art_direction.BRIEF_PATH, {"revision": brief["revision"], "count": len(brief["references"])})
        if isinstance(payload.get("charter"), dict):
            cp = pdir / "01_charter" / "charter.json"
            cur = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
            cur.update(payload["charter"])
            _atomic_write(cp, cur)
        if isinstance(payload.get("script_beats"), dict):
            _atomic_write(pdir / "02_script" / "script_beats.json", payload["script_beats"])
        if isinstance(payload.get("script_timeline"), dict):
            path = pdir / "02_script" / "script_timeline.json"
            if screenplay.read(path) != payload["script_timeline"]:
                review = st["steps"][storyboard.STEP]
                review["last_audit"] = None
                review["checked"] = [False] * len(STAGE_BY_ID[storyboard.STEP]["checklist"])
                if review["status"] == "approved":
                    review["status"] = "in_progress"
            _atomic_write(path, payload["script_timeline"])
        if isinstance(payload.get("dialogue_csv"), str):
            (pdir / "02_script" / "dialogue_script.csv").write_text(payload["dialogue_csv"], encoding="utf-8")
        if isinstance(payload.get("action_beats_csv"), str):
            (pdir / "02_script" / "action_beats.csv").write_text(payload["action_beats_csv"], encoding="utf-8")
        if isinstance(payload.get("shot_list_csv"), str):
            (pdir / "05_animatic" / "shot_list.csv").write_text(payload["shot_list_csv"], encoding="utf-8")
        if isinstance(payload.get("golden_slices"), dict):
            _atomic_write(pdir / "07_motion" / "golden_slices.json", payload["golden_slices"])
        if isinstance(payload.get("standards"), dict):
            _atomic_write(pdir / "standards.json", payload["standards"])

        if step_id not in ACTIVE_IDS:
            pass  # Auxiliary reviews never move the main production cursor.
        elif payload.get("advance"):
            order = [x["id"] for x in STAGE_SPECS]
            idx = order.index(step_id)
            if idx + 1 < len(order):
                nxt = order[idx + 1]
                st["current_step"] = nxt
                if st["steps"][nxt]["status"] == "pending":
                    st["steps"][nxt]["status"] = "in_progress"
        elif not payload.get("preserve_cursor") and not (step_id == "project_charter" and st["current_step"] != step_id and
                  (brief or set(payload) <= {"locked", "standards"})):
            st["current_step"] = step_id

        st["updated_at"] = _now_iso()
        _atomic_write(pdir / "project_state.json", st)

    audit_project_step(slug, step_id)
    return get_project_detail(slug)


def review_project_item(slug: str, rel_proj: str, status: str, note: str = "") -> dict[str, Any]:
    pdir = _proj_dir(slug)
    if status not in {"pending_review", "approved", "needs_redo", "rejected", "discarded"}:
        raise ValueError(f"Invalid item status: {status}")
    with _LOCK:
        st = load_project_state(slug)
        cur = st.setdefault("items", {}).get(rel_proj, {"status": "pending_review", "note": "", "revision": 1})
        prev = cur["status"]
        cur["status"] = status
        cur["note"] = note
        if status == "needs_redo":
            cur["revision"] = int(cur.get("revision", 1)) + 1
        cur["updated_at"] = _now_iso()
        st["items"][rel_proj] = cur
        st["updated_at"] = _now_iso()
        _atomic_write(pdir / "project_state.json", st)
    append_project_ledger(slug, "item_review", rel_proj, {"from": prev, "to": status, "note": note})
    return get_project_detail(slug)


def discard_project_item(slug: str, rel_proj: str, reason: str = "") -> dict[str, Any]:
    pdir = _proj_dir(slug)
    src = (pdir / rel_proj).resolve()
    if not src.is_relative_to(pdir.resolve()):
        raise ValueError("Path outside project directory")
    rel_proj = src.relative_to(pdir.resolve()).as_posix()
    step_id = media_stage(rel_proj)

    with _LOCK, board.LOCK:
        st = load_project_state(slug)
        if st["steps"].get(step_id, {}).get("locked"):
            raise PermissionError(f"步骤 {step_id} 已锁定保护，请先解锁再丢弃素材。")
        refs = (art_direction.load(pdir) or {}).get("references", [])
        if any(r["rel_proj"] == rel_proj for r in refs):
            raise ValueError("这张图仍是美术参考，请先在画布更换并确认参考图。")
        if any(n.get("rel")==rel_proj for n in (board._read(pdir) or {}).get("nodes", [])):
            raise ValueError("这张素材仍在画布中，请先移除对应节点。")
        if not src.is_file() or Path(rel_proj).parts[0] not in {*STAGE_DIRS.values(), "canvas_media"} or src.suffix.lower() not in board.TYPES:
            raise ValueError("找不到可回收的项目素材")
        tid = f"tr_{time.time_ns()}"
        trash_root = pdir / ".trash"
        if trash_root.is_symlink():
            raise ValueError("素材回收站目录无效")
        dst_dir = trash_root / tid
        dst_dir.mkdir(parents=True)
        dst = dst_dir / src.name
        shutil.move(str(src), str(dst))
        st.setdefault("trash", []).insert(0, {
            "trash_id": tid,
            "step_id": step_id,
            "rel_proj": rel_proj,
            "trash_rel_proj": str(dst.relative_to(pdir)),
            "discarded_at": _now_iso(),
            "reason": reason or "导演复查丢弃",
        })
        cur = st.setdefault("items", {}).get(rel_proj, {"revision": 1})
        cur["status"] = "discarded"
        cur["note"] = reason or cur.get("note", "")
        cur["updated_at"] = _now_iso()
        st["items"][rel_proj] = cur
        st["updated_at"] = _now_iso()
        _atomic_write(pdir / "project_state.json", st)
    append_project_ledger(slug, "item_discard", rel_proj, {"trash_id": tid, "reason": reason})
    audit_project_step(slug, step_id)
    return get_project_detail(slug)


def _transfer_trial_batch(root, state, entry, restoring=False):
    """Move the review page, original clips and take records as one recoverable unit."""
    batch, tid = entry["batch"], entry["trash_id"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", batch) or not re.fullmatch(r"tr_\d+", tid):
        raise ValueError("试拍批次无效")
    active = screen_tests._root(root)
    bin_dir = root / ".trash" / tid
    if bin_dir.resolve() != bin_dir or active.resolve() != active:
        raise ValueError("试拍存储目录无效")
    before = screen_tests._read(root)
    held = [row for row in before if row.get("batch") == batch]
    if restoring:
        if held or (bin_dir / "takes.json").is_symlink():
            raise ValueError("试拍批次已存在或记录不可读")
        selected = json.loads((bin_dir / "takes.json").read_text("utf-8"))
        start, end, after = bin_dir, active, before + selected
    else:
        selected = held
        start, end, after = active, bin_dir, [row for row in before if row.get("batch") != batch]
    if not selected or any(r.get("batch") != batch or r.get("status") != "ready" or r.get("selected")
            or not re.fullmatch("[a-f0-9]{32}", r["id"]) or r["rel_proj"] != f"screen_tests/{r['id']}.mp4"
            for r in selected):
        raise ValueError("只能回收已有成片且未选用的试拍批次")
    if len({r['id'] for r in after}) != len(after):
        raise ValueError("试拍编号已使用")
    names = [batch] + [Path(row["rel_proj"]).name for row in selected]
    for name in names:
        src, dst = start / name, end / name
        if src.is_symlink() or not (src.is_dir() if name == batch else src.is_file()):
            raise ValueError("试拍文件已变化")
        if dst.exists() or dst.is_symlink():
            raise ValueError("目标已有同名试拍文件")
    if not restoring:
        files = {r["rel_proj"] for r in selected}
        if any(n.get("rel") in files for n in (board._read(root) or {}).get("nodes", [])):
            raise ValueError("这批样片仍在画布中使用")
        bin_dir.mkdir(parents=True)
        _atomic_write(bin_dir / "takes.json", selected)
    moved = []
    try:
        for name in names:
            (start / name).rename(end / name)
            moved.append(name)
        screen_tests._save(root, after)
        state["updated_at"] = _now_iso()
        _atomic_write(root / "project_state.json", state)
    except Exception:
        for name in reversed(moved):
            (end / name).rename(start / name)
        screen_tests._save(root, before)
        raise
    if restoring:
        (bin_dir / "takes.json").unlink()
        bin_dir.rmdir()


def discard_trial_batch(slug, batch, title, reason):
    root = _proj_dir(slug).resolve()
    with _LOCK, board.LOCK, screen_tests.LOCK:
        state = load_project_state(slug)
        if state["steps"]["character_bible"].get("locked"):
            raise PermissionError("试拍阶段已锁定")
        tid = f"tr_{time.time_ns()}"
        entry = dict(kind="trial_batch", batch=batch, title=title, trash_id=tid, step_id="character_bible",
                     rel_proj=f"screen_tests/{batch}", trash_rel_proj=f".trash/{tid}/{batch}",
                     discarded_at=_now_iso(), reason=reason)
        state["trash"].insert(0, entry)
        _transfer_trial_batch(root, state, entry)
        append_project_ledger(slug, "item_discard", entry["rel_proj"], {"trash_id":tid,"reason":reason})
        return tid


def restore_project_trash(slug: str, trash_id: str) -> dict[str, Any]:
    pdir = _proj_dir(slug)
    with _LOCK:
        st = load_project_state(slug)
        idx = next((i for i, t in enumerate(st.get("trash", [])) if t["trash_id"] == trash_id), None)
        if idx is None:
            raise KeyError(f"Trash entry not found: {trash_id}")
        entry = st["trash"].pop(idx)
        root = pdir.resolve()
        if entry.get("kind") == "trial_batch":
            with screen_tests.LOCK:
                _transfer_trial_batch(root, st, entry, restoring=True)
            append_project_ledger(slug, "trash_restore", entry["rel_proj"], {"trash_id":trash_id})
            return get_project_detail(slug)
        src = root / entry["trash_rel_proj"]
        dst = root / entry["rel_proj"]
        if (src.resolve() != src or src.parent != root / ".trash" / trash_id
                or dst.resolve() != dst or not dst.is_relative_to(root) or dst.name != src.name):
            raise ValueError("回收文件路径无效")
        if not src.is_file():
            raise FileNotFoundError("回收的原文件缺失")
        if dst.exists() or dst.is_symlink():
            raise ValueError("原位置已有同名文件，已保留两份文件")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        try:
            src.parent.rmdir()
        except OSError:
            pass
        if entry["rel_proj"] in st.get("items", {}):
            st["items"][entry["rel_proj"]]["status"] = "pending_review"
            st["items"][entry["rel_proj"]]["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(pdir / "project_state.json", st)
    append_project_ledger(slug, "trash_restore", entry["rel_proj"], {"trash_id": trash_id})
    audit_project_step(slug, entry.get("step_id", "character_bible"))
    return get_project_detail(slug)
