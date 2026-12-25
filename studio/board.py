"""A project's editable graph and local imports, independent of stage approvals."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import threading
import uuid

from studio import art_direction

LOCK = threading.RLock()
MAX_UPLOAD = 128 * 1024 * 1024
TYPES = {".mp4":"video", ".mov":"video", ".webm":"video", ".m4a":"audio", ".mp3":"audio",
         ".wav":"audio", ".flac":"audio", ".ogg":"audio", **{k:"image" for k in art_direction.SUFFIXES}}


def _read(project):
    path = project / "canvas.json"
    if path.is_symlink():
        raise ValueError("画布文件路径无效")
    return json.loads(path.read_text("utf8")) if path.is_file() else None


def _library(project):
    directory = project / "canvas_media"
    if directory.is_symlink():
        raise ValueError("画布素材目录无效")
    return directory


def _media(project, path):
    rel = path.relative_to(project).as_posix()
    return {"item_id":rel, "name":path.name, "stem":re.sub(r"_[0-9a-f]{20}$","",path.stem),
            "step_id":"canvas", "kind":TYPES[path.suffix.lower()], "rel_proj":rel,
            "rel_root":f"projects/{project.name}/{rel}", "size_bytes":path.stat().st_size,
            "mtime":int(path.stat().st_mtime), "state":{"status":"pending_review"}}


def view(project):
    directory = _library(project)
    media = [_media(project, p) for p in sorted(directory.glob("*"))
             if p.is_file() and not p.is_symlink() and not p.name.startswith(".") and p.suffix.lower() in TYPES]
    result = {"graph":_read(project), "media":media}
    # A snapshot can prove that a node used to exist, but not how/when it left.
    snapshot = project/"art_explorations"/"canvas_recovery.json"
    if snapshot.is_file() and snapshot.resolve()==project.resolve()/"art_explorations"/snapshot.name:
        try:
            old = json.loads(snapshot.read_text("utf8"))
            if isinstance(old, dict) and isinstance(old.get("nodes"), list) and isinstance(old.get("edges"), list):
                result["history"] = old
        except (OSError, ValueError):
            pass  # An unreadable optional snapshot must not block the working canvas.
    return result


def upload(project, raw, name):
    ext = Path(name).suffix.lower()
    kind = TYPES.get(ext)
    if not kind or not 0 < len(raw) <= MAX_UPLOAD:
        raise ValueError("请上传 128 MB 以内的图片、视频或音频")
    if kind == "image" and len(raw) > art_direction.MAX_BYTES:
        raise ValueError("图片不能超过 16 MB")
    directory = _library(project)
    directory.mkdir(exist_ok=True)
    tmp = directory / ("." + uuid.uuid4().hex + ext)
    try:
        tmp.write_bytes(raw)
        if kind == "image":
            ext = art_direction._inspect(tmp)
        else:
            probe = subprocess.run(["ffprobe","-v","error","-protocol_whitelist","file",
                                    "-format_whitelist","mov,matroska,mp3,wav,flac,ogg",
                                    "-show_entries","stream=codec_type","-of","json",str(tmp)],
                                   capture_output=True, timeout=20)
            if probe.returncode or not any(s.get("codec_type")==kind for s in json.loads(probe.stdout).get("streams",[])):
                raise ValueError("无法读取该素材，请检查文件格式")
        stem = re.sub(r"[^\w-]+", "_", Path(name).stem).strip("_")[:60] or kind
        digest = hashlib.sha256(raw).hexdigest()[:20]
        with LOCK:
            dest = next(directory.glob(f"*_{digest}{ext}"), directory/f"{stem}_{digest}{ext}")
            if dest.is_symlink():
                raise ValueError("素材路径无效")
            if not dest.exists():
                tmp.replace(dest)
            return _media(project, dest)
    finally:
        tmp.unlink(missing_ok=True)


def _normalize(project, data, stage_dirs):
    if not isinstance(data, dict) or not isinstance(data.get("nodes"), list) or not isinstance(data.get("edges"), list):
        raise ValueError("画布数据格式无效")
    seen, pairs = set(), set()
    nodes, edges = [], []
    for raw in data["nodes"]:
        if not isinstance(raw, dict) or raw.get("kind") not in ("text","script","image","video","audio","trial","palette"):
            raise ValueError("画布节点类型无效")
        node = {"kind":raw["kind"]}
        for field, limit in (("id",80), ("title",250), ("text",12000), ("group",80), ("groupName",100),
                             ("rel",1024), ("scene",80), ("take",80), ("pacing",16), ("asset",1024)):
            val = raw.get(field,"")
            if not isinstance(val,str) or len(val)>limit:
                raise ValueError("画布节点内容长度或格式无效")
            node[field] = val
        if not re.fullmatch(r"[a-zA-Z0-9_-]+",node["id"]) or node["id"] in seen:
            raise ValueError("画布节点编号无效或重复")
        seen.add(node["id"])
        for axis in ("x","y"):
            v = raw.get(axis)
            if type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e8:
                raise ValueError("节点坐标无效")
            node[axis] = v
        tags = raw.get("tags", [])
        if not isinstance(tags, list) or any(not isinstance(t,str) or t not in stage_dirs for t in tags):
            raise ValueError("无法关联到该阶段")
        node["tags"] = list(dict.fromkeys(tags))
        seconds = raw.get("seconds",5)
        if type(seconds) is not int or not 3<=seconds<=10 or node["pacing"] not in ("","normal","quick","linger"):
            raise ValueError("试拍设置无效")
        node["seconds"] = seconds
        if node["rel"]:
            path = Path(node["rel"])
            if (len(path.parts)<2 or path.parts[0] not in {*stage_dirs.values(), "screen_tests", "canvas_media"}
                    or any(x.startswith(".") for x in path.parts) or TYPES.get(path.suffix.lower())!=node["kind"]
                    or (project/path).resolve()!=project.resolve()/path):
                raise ValueError("画布只能引用本项目的媒体")
        nodes.append(node)
    for e in data["edges"]:
        if not isinstance(e,dict) or not all(isinstance(e.get(k),str) and e[k] in seen for k in ("a","b")):
            raise ValueError("连线端点无效")
        pair = e["a"], e["b"]
        if pair[0]==pair[1] or pair in pairs:
            raise ValueError("连线重复或指向自身")
        pairs.add(pair)
        edges.append({"a":pair[0], "b":pair[1]})
    assets = {}
    if not isinstance(data.get("assets",{}),dict):
        raise ValueError("项目资产格式无效")
    for key, meta in data.get("assets",{}).items():
        if (not isinstance(meta,dict) or not key or len(key)>1024 or
                meta.get("category") not in ("人物","画面","色彩","背景","动作","场景","声音","其他")):
            raise ValueError("资产分类无效")
        item = {"category":meta["category"], "favorite":bool(meta.get("favorite"))}
        for field,limit in (("title",250),("note",2000)):
            if not isinstance(meta.get(field,""),str) or len(meta.get(field,""))>limit:
                raise ValueError("资产说明格式无效")
            item[field] = meta.get(field,"")
        colors = meta.get("colors",[])
        if (not isinstance(colors,list) or len(colors)>16 or
                any(not isinstance(c,str) or not re.fullmatch("#[0-9a-fA-F]{6}",c) for c in colors)):
            raise ValueError("色卡格式无效")
        item["colors"] = colors
        assets[key] = item
    return {"nodes":nodes, "edges":edges, "assets":assets}


def _recycle(project, before, after, pending, stage_dirs):
    """Capture removed nodes and incident links in the same commit as the canvas.

    A new/edited node can be removed before its first debounced save. Validate
    those snapshots with the same rules as the regular graph.
    """
    if not isinstance(pending,dict) or not isinstance(pending.get("nodes",[]),list):
        raise ValueError("画布回收记录无效")
    live = {n["id"] for n in after["nodes"]}
    old = before.get("recycle", {})
    gone = {n["id"]:n for n in old.get("nodes",[]) if n["id"] not in live}
    removed = {n["id"]:n for n in before.get("nodes",[]) if n["id"] not in live}
    edges = list(old.get("edges",[])) + before.get("edges",[])
    if pending.get("nodes"):
        extras = pending["nodes"]
        verified = _normalize(project, {"nodes": after["nodes"]+extras, "edges": pending.get("edges",[])}, stage_dirs)
        for n in verified["nodes"][len(after["nodes"]):]:
            if n["id"] not in gone:
                removed[n["id"]] = n
        edges.extend(verified["edges"])
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    items = [dict(n,removedAt=now) for n in removed.values()] + list(gone.values())
    ids = {n["id"] for n in items}
    allowed = live | ids
    keep = {(e["a"],e["b"]):e for e in edges
            if (e["a"] in ids or e["b"] in ids) and e["a"] in allowed and e["b"] in allowed}
    return {"nodes":items, "edges":list(keep.values())}


def save(project, data, stage_dirs):
    out = _normalize(project, data, stage_dirs)
    with LOCK:
        before = _read(project) or {}
        revision = before.get("revision",0)
        if data.get("revision")!=revision:
            raise ValueError("另一窗口已经更新画布，本窗口的修改已保留，请另存副本后刷新")
        recycle = _recycle(project, before, out, data.get("recycle",{}), stage_dirs)
        if recycle["nodes"]:
            out["recycle"] = recycle
        out["revision"] = revision+1
        tmp = project / (".canvas-" + uuid.uuid4().hex + ".tmp")
        tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf8")
        tmp.replace(project/"canvas.json")
    return out["revision"]
