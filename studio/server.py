#!/opt/homebrew/bin/python3.11
"""OnePiece Studio Workbench HTTP/REST + Byte-Range Media Server."""
from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.build_pipeline_layout import sync_pipeline_layout
from studio.dual_track import (
    TRACK_A_FROM_SCRATCH,
    TRACK_B_REFERENCE_EXPAND,
    list_scratch_projects,
    load_project_workspace,
    load_style_presets,
    scaffold_scratch_project,
    update_project_step,
)
from studio import project_engine as pe, screen_tests, board, provenance, screenplay, short_shots, segments
from studio.art_direction import MAX_BYTES
from studio.pipeline_spec import (
    AI_LAB_TAKES,
    BIBLE_REFS,
    MANGA_PANEL_SPECS,
    STAGES,
    load_dialogue_meta,
    load_overlay_manifest,
)
from studio.qa_engine import STAGE_PIPELINE_DIR, audit_stage, load_standards, save_standards
from studio.runner import cancel_job, list_jobs, start_stage_job
from studio.state_store import (
    append_ledger,
    discard_item_file,
    load_state,
    read_ledger,
    restore_trash,
    toggle_stage_lock,
    update_item_review,
    update_stage_review,
)

WEB_DIR = ROOT / "studio" / "web"

mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("audio/wav", ".wav")
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/png", ".png")
mimetypes.add_type("image/x-icon", ".ico")


def _file_info(rel: str) -> dict:
    p = ROOT / rel
    if p.is_file():
        st = p.stat()
        return {"rel": rel, "exists": True, "size_bytes": st.st_size, "mtime": int(st.st_mtime)}
    return {"rel": rel, "exists": False, "size_bytes": 0, "mtime": 0}


def _load_pipeline_tree() -> list[dict]:
    pdir = ROOT / "pipeline"
    if not pdir.is_dir():
        return []
    out = []
    for sub in sorted(pdir.iterdir()):
        if not sub.is_dir():
            continue
        mf = sub / "STAGE_MANIFEST.json"
        if mf.is_file():
            try:
                data = json.loads(mf.read_text(encoding="utf-8"))
                out.append({"folder": f"pipeline/{sub.name}", **data})
            except Exception:
                pass
    return out


def build_overview() -> dict:
    st = load_state()
    stages_out = []
    for spec in STAGES:
        sid = spec["id"]
        s_state = st["stages"][sid]
        arts = [_file_info(a) for a in spec["artifacts"]]
        stages_out.append({
            **spec,
            "pipeline_dir": STAGE_PIPELINE_DIR.get(sid, ""),
            "state": s_state,
            "artifact_files": arts,
        })

    bible_out = []
    for r in BIBLE_REFS:
        key = f"bible:{r['id']}"
        bible_out.append({**r, "key": key, "state": st["items"].get(key, {}), "file_info": _file_info(r["file"])})

    panels_out = []
    for m in MANGA_PANEL_SPECS:
        key = f"panel:{m['id']}"
        panels_out.append({**m, "key": key, "state": st["items"].get(key, {}), "file_info": _file_info(m["file"])})

    lab_out = []
    for t in AI_LAB_TAKES:
        key = f"lab:{t['id']}"
        lab_out.append({
            **t,
            "key": key,
            "state": st["items"].get(key, {}),
            "file_info": _file_info(t["file"]),
            "strip_info": _file_info(t["strip"]),
        })

    overlays_out = [
        {**o, "file_info": _file_info(o["file"])} for o in load_overlay_manifest()
    ]

    return {
        "project": st["project"],
        "updated_at": st["updated_at"],
        "standards": load_standards(),
        "pipeline_tree": _load_pipeline_tree(),
        "dual_track": {
            "track_a": TRACK_A_FROM_SCRATCH,
            "track_b": TRACK_B_REFERENCE_EXPAND,
            "style_presets": load_style_presets(),
            "scratch_projects": list_scratch_projects(),
            "blueprint_doc": "pipeline/DUAL_TRACK_INDUSTRIAL_BLUEPRINT.md",
        },
        "stages": stages_out,
        "bible_refs": bible_out,
        "manga_panels": panels_out,
        "ai_lab_takes": lab_out,
        "overlays": overlays_out,
        "dialogue_meta": load_dialogue_meta(),
        "trash": st.get("trash", []),
        "jobs": list_jobs(25),
        "ledger": read_ledger(60),
    }


class StudioHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        if args and str(args[1]).startswith(("4", "5")):
            sys.stderr.write(f"[studio] {self.address_string()} - {fmt % args}\n")

    def _send_json(self, payload: dict | list, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0:
            return {}
        raw = self.rfile.read(n).decode("utf-8", "replace")
        return json.loads(raw) if raw.strip() else {}

    def _serve_file(self, path: Path, cache: bool = False) -> None:
        # /media also serves project HTML and JSON. Never serve a credentials file, even via a symlink.
        resolved = path.resolve()
        if (any(part.lower().startswith(".env") for part in resolved.parts)
                or resolved.suffix.lower() in (".key", ".pem")):
            return self.send_error(HTTPStatus.NOT_FOUND, "File not found")
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        size = path.stat().st_size
        ctype, _ = mimetypes.guess_type(str(path))
        ctype = ctype or "application/octet-stream"

        range_hdr = self.headers.get("Range")
        start, end = 0, size - 1
        status = HTTPStatus.OK

        if range_hdr and range_hdr.startswith("bytes="):
            m = re.match(r"bytes=(\d*)-(\d*)", range_hdr)
            if m:
                s_str, e_str = m.group(1), m.group(2)
                if s_str:
                    start = int(s_str)
                    end = int(e_str) if e_str else size - 1
                elif e_str:
                    start = max(0, size - int(e_str))
                    end = size - 1
                if start >= size or start > end:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    return
                end = min(end, size - 1)
                status = HTTPStatus.PARTIAL_CONTENT

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == HTTPStatus.PARTIAL_CONTENT:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Cache-Control", "public, max-age=60" if cache else "no-cache")
        self.end_headers()

        try:
            with path.open("rb") as fh:
                fh.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = fh.read(min(262144, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/overview":
            return self._send_json(build_overview())
        if path == "/api/standards":
            return self._send_json({"ok": True, "standards": load_standards()})
        if path == "/api/jobs":
            return self._send_json({"jobs": list_jobs(30)})
        if path == "/api/ledger":
            return self._send_json({"ledger": read_ledger(100)})
        if path == "/api/health":
            return self._send_json({"ok": True, "root": str(ROOT), "studio": "OnePiece Studio v5 Project-First"})

        if path == "/api/v5/projects":
            return self._send_json({"ok": True, "projects": pe.list_projects(), "deleted_projects":pe.deleted_projects(),
                                    "style_presets": load_style_presets()})
        if path == "/api/v5/deleted-projects":
            return self._send_json({"ok": True, "deleted_projects":pe.deleted_projects()})

        seq = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/segments", path)
        if seq:
            try:
                with pe._LOCK:
                    data = segments.view(pe._proj_dir(seq[1]))
                return self._send_json({"ok": True, "sequence": data})
            except (FileNotFoundError, ValueError) as exc:
                return self._send_json({"ok": False, "error": str(exc)}, status=400)

        shorts = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/short-shots(/approved)?", path)
        if shorts:
            slug, approved = shorts.groups()
            try:
                project = pe._proj_dir(slug)
                st = pe.load_project_state(slug)
                if approved:
                    result = short_shots.handoff(project, st)
                else:
                    doc, key = short_shots.plan(project)
                    step = st["steps"][short_shots.STEP]
                    result = dict(plan=doc, key=key, summary=short_shots.summary(project, st),
                                  reviews=step.get("reviews", {}) if step.get("plan_key")==key else {})
                return self._send_json({"ok": True, **result})
            except FileNotFoundError as exc:
                return self._send_json({"ok": False, "error": str(exc)}, status=404)
            except ValueError as exc:
                return self._send_json({"ok": False, "error": str(exc)}, status=409)

        m_v5p = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)", path)
        if m_v5p:
            try:
                return self._send_json({
                    "ok": True,
                    "project": pe.get_project_detail(m_v5p.group(1)),
                    "projects": pe.list_projects(),
                    "style_presets": load_style_presets(),
                })
            except FileNotFoundError as exc:
                return self._send_json({"ok": False, "error": str(exc)}, status=404)

        m_proj = re.fullmatch(r"/api/projects/([a-z0-9_-]+)", path)
        if m_proj:
            try:
                return self._send_json({"ok": True, "workspace": load_project_workspace(m_proj.group(1))})
            except FileNotFoundError as exc:
                return self._send_json({"ok": False, "error": str(exc)}, status=404)

        if path.startswith("/media/"):
            rel = path[len("/media/"):].lstrip("/")
            target = (ROOT / rel).resolve()
            if not target.is_relative_to(ROOT.resolve()):
                return self.send_error(HTTPStatus.FORBIDDEN, "Access denied")
            return self._serve_file(target, cache=False)

        if path == "/" or path == "/index.html":
            return self._serve_file(WEB_DIR / "index.html", cache=False)
        if path == "/favicon.ico":
            fav = WEB_DIR / "assets" / "favicon.png"
            return self._serve_file(fav, cache=True)
        rel_web = path.lstrip("/")
        target_web = (WEB_DIR / rel_web).resolve()
        if target_web.is_relative_to(WEB_DIR.resolve()) and target_web.is_file():
            return self._serve_file(target_web, cache=False)

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        try:
            script = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/screenplay", path)
            if script:
                origin = self.headers.get('Origin')
                if (self.headers.get_content_type() != 'application/json' or
                        (origin and urlparse(origin).netloc != self.headers.get('Host'))):
                    self.close_connection = True
                    raise PermissionError("请从本机剧本页保存")
                if not 0 < int(self.headers.get("Content-Length", "0")) <= 4*1024*1024:
                    self.close_connection = True
                    return self._send_json({"ok":False,"error":"剧本不能超过 4 MB"},status=413)
                return self._send_json({"ok": True, "screenplay": screenplay.save(script.group(1), self._read_json())})
            trace = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/provenance", path)
            if trace:
                host = self.headers.get("Host", "")
                origin = self.headers.get("Origin")
                if (urlparse("//" + host).hostname not in ("127.0.0.1", "localhost", "::1")
                        or origin and urlparse(origin).netloc != host
                        or self.headers.get_content_type() != "application/json"):
                    raise PermissionError("请从本机工作台操作")
                if not 0 < int(self.headers.get("Content-Length", "0")) <= 256 * 1024:
                    self.close_connection = True
                    return self._send_json({"ok": False, "error": "素材说明过长"}, status=413)
                project = pe._proj_dir(trace.group(1))
                result = provenance.apply(project, self._read_json(), pe.STAGE_DIRS)
                return self._send_json({"ok": True, **result})
            canvas = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/canvas(/media)?", path)
            if canvas:
                origin = self.headers.get("Origin")
                if origin and urlparse(origin).netloc != self.headers.get("Host"):
                    raise PermissionError("请从本机画布操作")
                project = pe._proj_dir(canvas.group(1))
                size = int(self.headers.get("Content-Length", "0"))
                media = bool(canvas.group(2))
                if not 0 < size <= (board.MAX_UPLOAD if media else 16*1024*1024):
                    self.close_connection = True
                    return self._send_json({"ok":False,"error":"画布或素材超过大小限制"},status=413)
                if media:
                    name = parse_qs(parsed.query).get("name", [""])[0]
                    raw = self.rfile.read(size)
                    if len(raw)!=size:
                        raise ValueError("上传不完整")
                    return self._send_json({"ok":True, "media":board.upload(project,raw,name)})
                if self.headers.get_content_type()!="application/json":
                    raise ValueError("请提交 JSON 画布数据")
                revision = board.save(project, self._read_json(), pe.STAGE_DIRS)
                return self._send_json({"ok":True, "revision":revision})
            upload = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/references", path)
            if upload:
                size = int(self.headers.get("Content-Length", "0"))
                if size <= 0 or size > MAX_BYTES:
                    self.close_connection = True
                    return self._send_json({"ok": False, "error": "请上传不超过 16 MB 的图片"}, status=413)
                filename = parse_qs(parsed.query).get("name", ["ref"])[0]
                data = self.rfile.read(size)
                if len(data) != size:
                    raise ValueError("图片上传不完整，请重试")
                media = pe.upload_reference(upload.group(1), data, filename)
                return self._send_json({"ok": True, "media": media})
            seq = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/segments", path)
            if seq:
                origin = self.headers.get("Origin")
                host = self.headers.get("Host", "")
                if (urlparse("//"+host).hostname not in ("127.0.0.1", "localhost", "::1")
                        or origin and urlparse(origin).netloc != host
                        or self.headers.get_content_type() != "application/json"):
                    raise PermissionError("请从本机工作台操作")
                if not 0 < int(self.headers.get("Content-Length", 0)) <= 512*1024:
                    self.close_connection = True
                    return self._send_json({"ok":False, "error":"段落修改内容过长"}, status=413)
                data = self._read_json()
                if not isinstance(data, dict):
                    raise ValueError("请提交段落数据")
                if data.get("action") == "render":
                    from studio import sequence_cut
                    return self._send_json({"ok": True, **sequence_cut.render(seq[1], data.get("token"))})
                return self._send_json({"ok": True, **segments.update(seq[1], data)})
            body = self._read_json()
            shorts = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/short-shots", path)
            if shorts:
                origin = self.headers.get("Origin")
                if (self.headers.get_content_type() != "application/json" or
                        (origin and urlparse(origin).netloc != self.headers.get("Host"))):
                    raise PermissionError("请从本机制作画布操作")
                return self._send_json({"ok": True, **short_shots.review(shorts.group(1), body)})
            trial = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/takes(?:/([0-9a-f]{32})/(select|refresh))?", path)
            if trial:
                slug, token, action = trial.groups()
                origin = self.headers.get("Origin")
                if (self.headers.get_content_type() != "application/json" or
                        (origin and urlparse(origin).netloc != self.headers.get("Host"))):
                    raise PermissionError("请从本机制作画布操作")
                project = pe._proj_dir(slug)
                if action:
                    result = screen_tests.update(project, token, action)
                else:
                    charter = json.loads((project/"01_charter/charter.json").read_text("utf8"))
                    result = screen_tests.create(project, body, charter.get("fps", 24))
                    token = body["token"]
                if action != "refresh":
                    pe.append_project_ledger(slug, "take_" + (action or "create"), token)
                return self._send_json({"ok": True, "screen_tests": result})

            if path == "/api/v5/projects":
                detail = pe.create_project(
                    slug=str(body.get("slug") or "film_"+uuid.uuid4().hex[:12]),
                    title=str(body.get("title", "")),
                    preset_id=str(body.get("preset_id", "dark_3d_cg_24fps")),
                    target_duration_s=int(body.get("target_duration_s", 180)),
                    budget_cap_usd=float(body.get("budget_cap_usd", 25.0)),
                    premise=str(body.get("premise", "")),
                )
                return self._send_json({"ok": True, "project": detail, "projects": pe.list_projects()})

            m_v5_all = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/audit-all", path)
            if m_v5_all:
                slug = m_v5_all.group(1)
                res = pe.audit_project_all(slug)
                return self._send_json({"ok": True, "results": res, "project": pe.get_project_detail(slug), "projects": pe.list_projects()})

            m_v5_fa = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/forensic-audit", path)
            if m_v5_fa:
                slug = m_v5_fa.group(1)
                rel_proj = str(body.get("rel_proj", ""))
                target = (pe._proj_dir(slug) / rel_proj).resolve()
                if not target.is_file() or not str(target).startswith(str(pe._proj_dir(slug).resolve())):
                    raise FileNotFoundError(f"Video not found: {rel_proj}")
                metrics = pe.afx.measure_combat_metrics(target)
                pe.append_project_ledger(slug, "forensic_combat_audit", rel_proj, metrics, actor="qa_engine")
                return self._send_json({"ok": True, "metrics": metrics})

            manage = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/(rename|delete)", path)
            restore = re.fullmatch(r"/api/v5/deleted-projects/([a-z0-9_-]+)/restore", path)
            if manage or restore:
                origin = self.headers.get("Origin")
                if (self.headers.get_content_type() != "application/json" or
                        (origin and urlparse(origin).netloc != self.headers.get("Host"))):
                    raise PermissionError("请从本机工作台管理项目")
                if not isinstance(body, dict):
                    raise ValueError("项目操作无效")
                if restore:
                    result = {"slug": pe.restore_project(restore[1])}
                elif manage[2] == "rename":
                    result = pe.rename_project(manage[1], body.get("title"), body.get("previous"))
                else:
                    result = pe.delete_project(manage[1], body.get("title"), body.get("revision"))
                return self._send_json({"ok": True, **result, "projects": pe.list_projects(),
                                        "deleted_projects":pe.deleted_projects()})

            m_v5_sa = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/steps/([a-z0-9_]+)/audit", path)
            if m_v5_sa:
                slug, sid = m_v5_sa.group(1), m_v5_sa.group(2)
                res = pe.audit_project_step(slug, sid)
                return self._send_json({"ok": True, "audit": res, "project": pe.get_project_detail(slug), "projects": pe.list_projects()})

            m_v5_st = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/steps/([a-z0-9_]+)", path)
            if m_v5_st:
                slug, sid = m_v5_st.group(1), m_v5_st.group(2)
                detail = pe.update_step(slug, sid, body)
                return self._send_json({"ok": True, "project": detail, "projects": pe.list_projects()})

            m_v5_ir = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/items/(review|discard)", path)
            if m_v5_ir:
                slug, op = m_v5_ir.group(1), m_v5_ir.group(2)
                if op == "review":
                    detail = pe.review_project_item(slug, str(body.get("rel_proj", "")), str(body.get("status", "pending_review")), str(body.get("note", "")))
                else:
                    detail = pe.discard_project_item(slug, str(body.get("rel_proj", "")), str(body.get("reason", "")))
                return self._send_json({"ok": True, "project": detail, "projects": pe.list_projects()})

            m_v5_tr = re.fullmatch(r"/api/v5/projects/([a-z0-9_-]+)/trash/([^/]+)/restore", path)
            if m_v5_tr:
                slug, tid = m_v5_tr.group(1), m_v5_tr.group(2)
                detail = pe.restore_project_trash(slug, tid)
                return self._send_json({"ok": True, "project": detail, "projects": pe.list_projects()})

            if path == "/api/audit-all":
                results = {s["id"]: audit_stage(s["id"]) for s in STAGES}
                return self._send_json({"ok": True, "results": results, "overview": build_overview()})

            if path == "/api/pipeline/sync":
                idx = sync_pipeline_layout()
                append_ledger("pipeline_sync", "pipeline/", {"folders": idx["folders"]})
                results = {s["id"]: audit_stage(s["id"]) for s in STAGES}
                return self._send_json({"ok": True, "index": idx, "results": results, "overview": build_overview()})

            if path == "/api/standards":
                if not isinstance(body.get("standards"), dict):
                    raise ValueError("Missing 'standards' object")
                saved = save_standards(body["standards"])
                append_ledger("standards_update", "pipeline/standards.json", {"version": saved.get("schema_version")})
                results = {s["id"]: audit_stage(s["id"]) for s in STAGES}
                return self._send_json({"ok": True, "standards": saved, "results": results, "overview": build_overview()})

            if path == "/api/projects/scaffold":
                proj = scaffold_scratch_project(
                    slug=str(body.get("slug", "")),
                    title=str(body.get("title", "")),
                    style_route=str(body.get("style_route", "Jump黑白精选点色动态漫")),
                    target_duration_s=int(body.get("target_duration_s", 180)),
                    budget_cap_usd=float(body.get("budget_cap_usd", 20.0)),
                )
                append_ledger("project_scaffold", proj["rel_dir"], {"title": proj["title"], "style": proj["style_route"]})
                return self._send_json({"ok": True, "project": proj, "workspace": load_project_workspace(proj["slug"]), "overview": build_overview()})

            m_ps = re.fullmatch(r"/api/projects/([a-z0-9_-]+)/steps/([a-z0-9_]+)", path)
            if m_ps:
                slug, step_id = m_ps.group(1), m_ps.group(2)
                ws = update_project_step(slug, step_id, body)
                append_ledger("track_a_step", f"{slug}:{step_id}", {"status": body.get("status"), "advance": bool(body.get("advance"))})
                return self._send_json({"ok": True, "workspace": ws, "overview": build_overview()})

            m = re.fullmatch(r"/api/stages/([a-z0-9_]+)/(audit|review|lock|run)", path)
            if m:
                sid, op = m.group(1), m.group(2)
                if op == "audit":
                    res = audit_stage(sid)
                    return self._send_json({"ok": True, "audit": res, "overview": build_overview()})
                if op == "review":
                    s = update_stage_review(sid, body["status"], body.get("note"))
                    return self._send_json({"ok": True, "stage": s, "overview": build_overview()})
                if op == "lock":
                    s = toggle_stage_lock(sid, bool(body.get("locked", False)))
                    return self._send_json({"ok": True, "stage": s, "overview": build_overview()})
                if op == "run":
                    job = start_stage_job(sid, body.get("action_id", "run"))
                    return self._send_json({"ok": True, "job": job, "overview": build_overview()})

            m = re.fullmatch(r"/api/items/([^/]+)/(review|discard)", path)
            if m:
                ikey, op = m.group(1), m.group(2)
                if op == "review":
                    it = update_item_review(ikey, body["status"], body.get("note"))
                    return self._send_json({"ok": True, "item": it, "overview": build_overview()})
                if op == "discard":
                    res = discard_item_file(ikey, body.get("reason", ""))
                    return self._send_json({"ok": True, **res, "overview": build_overview()})

            m = re.fullmatch(r"/api/trash/([^/]+)/restore", path)
            if m:
                entry = restore_trash(m.group(1))
                return self._send_json({"ok": True, "restored": entry, "overview": build_overview()})

            m = re.fullmatch(r"/api/jobs/([^/]+)/cancel", path)
            if m:
                job = cancel_job(m.group(1))
                return self._send_json({"ok": True, "job": job, "overview": build_overview()})

            return self._send_json({"ok": False, "error": f"Unknown endpoint: {path}"}, status=404)
        except PermissionError as exc:
            return self._send_json({"ok": False, "error": str(exc)}, status=403)
        except KeyError as exc:
            return self._send_json({"ok": False, "error": str(exc)}, status=404)
        except (ValueError, RuntimeError, FileNotFoundError) as exc:
            return self._send_json({"ok": False, "error": str(exc)}, status=400)
        except Exception as exc:
            return self._send_json({"ok": False, "error": f"Internal error: {exc}"}, status=500)


def main() -> None:
    ap = argparse.ArgumentParser(description="OnePiece Studio Industrial Workbench Server")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8787)
    args = ap.parse_args()

    # Keep pipeline/ layout synchronized on startup and run initial QA audit
    sync_pipeline_layout()
    for s in STAGES:
        try:
            audit_stage(s["id"])
        except Exception:
            pass

    httpd = ThreadingHTTPServer((args.host, args.port), StudioHandler)
    print(f"OnePiece Studio Workbench v5 (Project-First) listening on http://{args.host}:{args.port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
