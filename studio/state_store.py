"""Atomic persistent state store, review ledger, and reversible Trash/Discard manager for OnePiece Studio."""
from __future__ import annotations

import json
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from studio.pipeline_spec import AI_LAB_TAKES, BIBLE_REFS, MANGA_PANEL_SPECS, ROOT, STAGES

STUDIO_DIR = ROOT / "studio"
STATE_DIR = STUDIO_DIR / "state"
TRASH_DIR = STUDIO_DIR / "trash"
STATE_FILE = STATE_DIR / "pipeline_state.json"
LEDGER_FILE = STATE_DIR / "audit_log.jsonl"

_LOCK = threading.RLock()


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _default_state() -> dict[str, Any]:
    stages_state: dict[str, Any] = {}
    for s in STAGES:
        sid = s["id"]
        if sid == "core_restore":
            review = "approved"
        elif sid == "motion_lab":
            review = "rejected"
        elif sid in ("bible_assets", "manga_panels", "overlay_script", "audio_master", "final_master"):
            review = "pending_review"
        else:
            review = "pending_review"
        stages_state[sid] = {
            "review_status": review,        # pending_review | approved | needs_redo | rejected | discarded
            "locked": bool(s.get("default_locked", False)),
            "revision": 1,
            "notes": (
                "已定版锁定：75.85s 4× 超采样无水印正片与广播级原声母带。"
                if sid == "core_restore"
                else ("Kling 试拍未达原片锐度与打击感标准，已隔离叫停。" if sid == "motion_lab" else "")
            ),
            "last_audit": None,
            "updated_at": _now_iso(),
        }

    items: dict[str, Any] = {}
    for r in BIBLE_REFS:
        items[f"bible:{r['id']}"] = {
            "stage_id": "bible_assets",
            "item_id": r["id"],
            "file": r["file"],
            "status": "approved",
            "revision": 1,
            "note": "",
            "updated_at": _now_iso(),
        }
    for m in MANGA_PANEL_SPECS:
        items[f"panel:{m['id']}"] = {
            "stage_id": "manga_panels",
            "item_id": m["id"],
            "file": m["file"],
            "status": "approved",
            "revision": 1,
            "note": "",
            "updated_at": _now_iso(),
        }
    for t in AI_LAB_TAKES:
        items[f"lab:{t['id']}"] = {
            "stage_id": "motion_lab",
            "item_id": t["id"],
            "file": t["file"],
            "status": t["default_status"],
            "revision": 1,
            "note": t["default_note"],
            "updated_at": _now_iso(),
        }

    return {
        "schema_version": 1,
        "project": "冰与火之海：庞克哈萨德十日死斗",
        "stages": stages_state,
        "items": items,
        "trash": [],  # [{trash_id, scope, target_id, original_rel, trash_rel, discarded_at, reason}]
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
    }


def _atomic_write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def append_ledger(event: str, target: str, detail: dict[str, Any] | None = None, actor: str = "director") -> dict[str, Any]:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": _now_iso(),
        "actor": actor,
        "event": event,
        "target": target,
        "detail": detail or {},
    }
    with _LOCK:
        with LEDGER_FILE.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_ledger(limit: int = 80) -> list[dict[str, Any]]:
    if not LEDGER_FILE.is_file():
        return []
    with _LOCK:
        lines = LEDGER_FILE.read_text(encoding="utf-8").splitlines()
    out = []
    for ln in reversed(lines[-limit:]):
        try:
            out.append(json.loads(ln))
        except Exception:
            pass
    return out


def load_state() -> dict[str, Any]:
    with _LOCK:
        if not STATE_FILE.is_file():
            st = _default_state()
            _atomic_write(STATE_FILE, st)
            append_ledger("init_pipeline", "studio", {"project": st["project"]}, actor="system")
            return st
        st = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        # Ensure any newly added stages or items exist
        dflt = _default_state()
        changed = False
        for sid, sval in dflt["stages"].items():
            if sid not in st["stages"]:
                st["stages"][sid] = sval
                changed = True
        for ikey, ival in dflt["items"].items():
            if ikey not in st["items"]:
                st["items"][ikey] = ival
                changed = True
        if changed:
            st["updated_at"] = _now_iso()
            _atomic_write(STATE_FILE, st)
        return st


def update_stage_review(stage_id: str, status: str, note: str | None = None) -> dict[str, Any]:
    valid = {"pending_review", "approved", "needs_redo", "rejected", "discarded"}
    if status not in valid:
        raise ValueError(f"Invalid review status: {status}")
    with _LOCK:
        st = load_state()
        if stage_id not in st["stages"]:
            raise KeyError(f"Unknown stage: {stage_id}")
        s = st["stages"][stage_id]
        prev = s["review_status"]
        s["review_status"] = status
        if note is not None:
            s["notes"] = note
        if status == "needs_redo":
            s["revision"] = int(s.get("revision", 1)) + 1
        s["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("stage_review", stage_id, {"from": prev, "to": status, "note": note or ""})
        return s


def toggle_stage_lock(stage_id: str, locked: bool) -> dict[str, Any]:
    with _LOCK:
        st = load_state()
        if stage_id not in st["stages"]:
            raise KeyError(f"Unknown stage: {stage_id}")
        st["stages"][stage_id]["locked"] = bool(locked)
        st["stages"][stage_id]["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("stage_lock", stage_id, {"locked": bool(locked)})
        return st["stages"][stage_id]


def save_stage_audit(stage_id: str, audit_result: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        st = load_state()
        if stage_id not in st["stages"]:
            raise KeyError(f"Unknown stage: {stage_id}")
        st["stages"][stage_id]["last_audit"] = audit_result
        st["stages"][stage_id]["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("stage_audit", stage_id, {"passed": audit_result.get("passed"), "score": audit_result.get("score")}, actor="qa_engine")
        return st["stages"][stage_id]


def update_item_review(item_key: str, status: str, note: str | None = None) -> dict[str, Any]:
    valid = {"pending_review", "approved", "needs_redo", "rejected", "discarded"}
    if status not in valid:
        raise ValueError(f"Invalid item status: {status}")
    with _LOCK:
        st = load_state()
        if item_key not in st["items"]:
            raise KeyError(f"Unknown item: {item_key}")
        it = st["items"][item_key]
        prev = it["status"]
        it["status"] = status
        if note is not None:
            it["note"] = note
        if status == "needs_redo":
            it["revision"] = int(it.get("revision", 1)) + 1
        it["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("item_review", item_key, {"from": prev, "to": status, "note": note or ""})
        return it


def discard_item_file(item_key: str, reason: str = "") -> dict[str, Any]:
    """Reversibly move an item's artifact file into studio/trash/ and mark item discarded."""
    with _LOCK:
        st = load_state()
        if item_key not in st["items"]:
            raise KeyError(f"Unknown item: {item_key}")
        it = st["items"][item_key]
        stage_id = it["stage_id"]
        if st["stages"].get(stage_id, {}).get("locked"):
            raise PermissionError(f"Stage {stage_id} is LOCKED. Unlock it first before discarding.")

        rel = it["file"]
        src = (ROOT / rel).resolve()
        if not str(src).startswith(str(ROOT.resolve())):
            raise ValueError("Path outside workspace")

        trash_id = f"tr_{int(time.time()*1000)}_{it['item_id']}"
        trash_entry = None
        if src.is_file():
            dst_dir = TRASH_DIR / trash_id
            dst_dir.mkdir(parents=True, exist_ok=True)
            dst = dst_dir / src.name
            shutil.move(str(src), str(dst))
            trash_entry = {
                "trash_id": trash_id,
                "scope": "item",
                "target_id": item_key,
                "stage_id": stage_id,
                "original_rel": rel,
                "trash_rel": str(dst.relative_to(ROOT)) if dst.is_relative_to(ROOT) else str(dst),
                "discarded_at": _now_iso(),
                "reason": reason or "人工审核丢弃",
            }
            st["trash"].insert(0, trash_entry)

        it["status"] = "discarded"
        if reason:
            it["note"] = reason
        it["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("item_discard", item_key, {"trash_id": trash_id if trash_entry else None, "reason": reason})
        return {"item": it, "trash": trash_entry}


def restore_trash(trash_id: str) -> dict[str, Any]:
    """Restore a previously discarded file from studio/trash/ back to its exact workspace path."""
    with _LOCK:
        st = load_state()
        idx = next((i for i, t in enumerate(st["trash"]) if t["trash_id"] == trash_id), None)
        if idx is None:
            raise KeyError(f"Trash entry not found: {trash_id}")
        entry = st["trash"].pop(idx)
        t_path = Path(entry["trash_rel"])
        src = t_path if t_path.is_absolute() else (ROOT / t_path)
        dst = ROOT / entry["original_rel"]
        if not src.is_file():
            raise FileNotFoundError(f"Archived trash file missing: {src}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        # Clean empty trash subdir
        try:
            src.parent.rmdir()
        except OSError:
            pass

        tid = entry["target_id"]
        if tid in st["items"]:
            st["items"][tid]["status"] = "pending_review"
            st["items"][tid]["updated_at"] = _now_iso()
        st["updated_at"] = _now_iso()
        _atomic_write(STATE_FILE, st)
        append_ledger("trash_restore", tid, {"trash_id": trash_id, "restored_to": entry["original_rel"]})
        return entry
