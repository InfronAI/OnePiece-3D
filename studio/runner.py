"""Asynchronous stage task runner with live log buffer and cancellation for OnePiece Studio."""
from __future__ import annotations

import subprocess
import threading
import time
from collections import deque
from datetime import datetime, timezone
from typing import Any

from studio.pipeline_spec import PY_SYS, ROOT, STAGE_BY_ID
from studio.qa_engine import audit_stage
from studio.state_store import append_ledger, load_state

_LOCK = threading.RLock()
_JOBS: dict[str, dict[str, Any]] = {}
_PROCS: dict[str, subprocess.Popen] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def list_jobs(limit: int = 20) -> list[dict[str, Any]]:
    with _LOCK:
        jobs = sorted(_JOBS.values(), key=lambda j: j["created_at"], reverse=True)[:limit]
        return [{**j, "logs": list(j["logs"])} for j in jobs]


def get_job(job_id: str) -> dict[str, Any] | None:
    with _LOCK:
        j = _JOBS.get(job_id)
        if not j:
            return None
        return {**j, "logs": list(j["logs"])}


def cancel_job(job_id: str) -> dict[str, Any]:
    with _LOCK:
        proc = _PROCS.get(job_id)
        j = _JOBS.get(job_id)
        if not j:
            raise KeyError(f"Job not found: {job_id}")
        if proc and proc.poll() is None:
            proc.terminate()
            j["status"] = "cancelled"
            j["finished_at"] = _now_iso()
            j["logs"].append("[CANCELLED BY DIRECTOR]")
            append_ledger("job_cancel", j["stage_id"], {"job_id": job_id})
        return {**j, "logs": list(j["logs"])}


def start_stage_job(stage_id: str, action_id: str = "run") -> dict[str, Any]:
    if stage_id not in STAGE_BY_ID:
        raise KeyError(f"Unknown stage: {stage_id}")
    spec = STAGE_BY_ID[stage_id]
    st = load_state()
    s_state = st["stages"][stage_id]

    if action_id in ("run", "rebuild_sheet") and s_state.get("locked"):
        raise PermissionError(f"阶段 {spec['name']} 已锁定（定版保护），请先解锁后再执行重做。")

    if action_id == "run_tests":
        cmd = [PY_SYS, "-m", "unittest", "discover", "-s", "tests", "-v"]
    else:
        cmd = spec.get("script")
        if not cmd:
            raise ValueError(f"Stage {stage_id} has no runnable command")

    with _LOCK:
        # Prevent duplicate concurrent run of the same stage
        for existing in _JOBS.values():
            if existing["stage_id"] == stage_id and existing["status"] == "running":
                raise RuntimeError(f"阶段 {spec['name']} 正在运行中（{existing['job_id']}），请等待或先中止。")

        job_id = f"job_{int(time.time()*1000)}_{stage_id}"
        job = {
            "job_id": job_id,
            "stage_id": stage_id,
            "action_id": action_id,
            "cmd": " ".join(cmd),
            "status": "running",
            "returncode": None,
            "created_at": _now_iso(),
            "finished_at": None,
            "logs": deque(maxlen=250),
        }
        _JOBS[job_id] = job
        append_ledger("job_start", stage_id, {"job_id": job_id, "action": action_id})

    def _worker():
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=str(ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            with _LOCK:
                _PROCS[job_id] = proc
            assert proc.stdout is not None
            for line in proc.stdout:
                with _LOCK:
                    job["logs"].append(line.rstrip("\r\n"))
            rc = proc.wait()
            with _LOCK:
                if job["status"] != "cancelled":
                    job["returncode"] = rc
                    job["status"] = "succeeded" if rc == 0 else "failed"
                    job["finished_at"] = _now_iso()
            append_ledger("job_finish", stage_id, {"job_id": job_id, "returncode": rc, "status": job["status"]}, actor="runner")
            if rc == 0 and action_id != "run_tests":
                try:
                    audit_stage(stage_id)
                except Exception as exc:
                    with _LOCK:
                        job["logs"].append(f"[WARN] Auto-audit failed: {exc}")
        except Exception as exc:
            with _LOCK:
                job["status"] = "failed"
                job["finished_at"] = _now_iso()
                job["logs"].append(f"[ERROR] {exc}")
            append_ledger("job_error", stage_id, {"job_id": job_id, "error": str(exc)}, actor="runner")
        finally:
            with _LOCK:
                _PROCS.pop(job_id, None)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return {**job, "logs": list(job["logs"])}
