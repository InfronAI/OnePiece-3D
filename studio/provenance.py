"""Source records and non-destructive still-image variations, separate from graph revisions."""
import base64
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import uuid
from urllib.parse import urlsplit

from PIL import Image

from studio import art_direction, board, screen_tests, infron_images as infron

HISTORY = "asset_history.json"
OFFICIAL = Path("art_explorations/official")
SIZES = ["landscape_16_9", "portrait_16_9", "square_hd", "landscape_4_3", "portrait_4_3"]
ENGINES = {
    "imagegen": {"label": "内置 imagegen · 对话执行", "options": {"transparent_background": [False, True]}},
    "seedream": {"label": "Seedream 4.5", "model": "fal-ai/bytedance/seedream/v4.5",
                 "options": {"image_size": ["auto_2K", *SIZES, "auto_4K"]}, "seed": True},
    "banana": {"label": "Nano Banana Pro", "model": "fal-ai/nano-banana-pro",
               "options": {"aspect_ratio": ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"],
                           "resolution": ["1K", "2K", "4K"]}, "seed": True},
    "gpt": {"label": "GPT Image 2", "model": "openai/gpt-image-2",
            "options": {"image_size": [*SIZES, "auto"], "quality": ["medium", "low", "high", "auto"]}},
}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read(project, name):
    path = project / name
    if path.is_symlink():
        raise ValueError("素材记录路径无效")
    return json.loads(path.read_text("utf8")) if path.is_file() else {}


def _save(project, history, name=HISTORY):
    tmp = project / f".sources-{uuid.uuid4().hex}.tmp"
    try:
        with tmp.open("x", encoding="utf8") as file:
            json.dump(history, file, ensure_ascii=False, indent=2, allow_nan=False)
        tmp.replace(project / name)
    finally:
        tmp.unlink(missing_ok=True)


def view(project):
    history = _read(project, HISTORY)
    use_infron = bool(infron.configured_key(project))
    return {"sources": {**_read(project, "asset_sources.json"), **history.get("outputs", {})},
            "manual": history.get("manual", {}), "jobs": history.get("jobs", {}),
            "official_gallery": (project/OFFICIAL/"sources.json").is_file(),
            "provider": "Infron" if use_infron else "fal",
            "endpoint": infron.SUBMIT if use_infron else "https://fal.run/",
            "engines": {**ENGINES, **infron.ENGINES} if use_infron else ENGINES,
            "ready": use_infron or bool(os.environ.get("FAL_KEY"))}


def _text(value, limit=1024):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError(f"请使用 {limit} 字以内的文本")
    return value.strip()


def _media(project, rel, image=False):
    p = Path(_text(rel))
    if (len(p.parts) < 2 or p.parts[0] not in screen_tests.MEDIA_DIRS or p.as_posix() != rel
            or any(part.startswith(".") for part in p.parts) or (project/p).resolve() != project.resolve()/p
            or p.suffix.lower() not in (art_direction.SUFFIXES if image else board.TYPES)
            or not (project/p).is_file()):
        raise ValueError("只能引用本项目中存在的素材")
    return project/p


def _image(project, rel):
    p = _media(project, rel, True)
    if not 0 < p.stat().st_size <= art_direction.MAX_BYTES:
        raise ValueError("单张参考图需在 16 MB 以内")
    raw = p.read_bytes()
    ext = art_direction._inspect(io.BytesIO(raw))
    return raw, {".jpg": "jpeg", ".png": "png", ".webp": "webp"}[ext]


def _hash(raw):
    return hashlib.sha256(raw).hexdigest()


def _inputs(project, items):
    if not isinstance(items, list) or len(items) > 5:
        raise ValueError("请使用至多 5 张输入图")
    for item in items:
        _media(project, item, True)
    if len(items) != len(set(items)):
        raise ValueError("请移除重复的输入图")
    return items


def _check_public(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if re.search(r"(?i)(api[-_ ]?key|authorization|password|secret|access_?token|bearer|cookie|^key$)", key):
                raise ValueError("请移除密钥、令牌和授权头再保存")
            _check_public(value)
    elif isinstance(data, list):
        for item in data:
            _check_public(item)
    elif isinstance(data, str) and re.search(r"(?i)(?:\bsk-[\w-]{12,}|\bbearer\s+\S+|[?&](?:token|key|api_key|signature)=)", data):
        raise ValueError("请勿将密钥、令牌或签名链接写入记录")


def annotate(project, body):
    rel = body.get("rel")
    _media(project, rel)
    kind = body.get("kind")
    if kind not in ("web", "generated", "local"):
        raise ValueError("请选择素材来源")
    record = {"kind": kind, "note": _text(body.get("note", ""), 2000), "updated": _now()}
    if kind == "web":
        url = _text(body.get("url"), 2048)
        parsed = urlsplit(url)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None
                or "\\" in url or any(c.isspace() for c in url)):
            raise ValueError("请填写公开原帖的 http 或 https 网址")
        record["url"] = url
    if kind == "generated":
        for field, limit in (("prompt", 16000), ("api", 1024), ("model", 300)):
            record[field] = _text(body.get(field, ""), limit)
        record["inputs"] = _inputs(project, body.get("inputs", []))
        params = body.get("params", {})
        if not isinstance(params, dict) or len(json.dumps(params, ensure_ascii=False)) > 12000:
            raise ValueError("请用 JSON 对象记录 12000 字内的参数")
        record["params"] = params
    _check_public(record)
    with board.LOCK:
        history = _read(project, HISTORY)
        notes = history.setdefault("manual", {})
        if notes.get(rel, {}).get("revision", 0) != body.get("revision", 0):
            raise ValueError("来源已在其他窗口更新，请刷新后重试")
        record["revision"] = body.get("revision", 0) + 1
        notes[rel] = record
        _save(project, history)
    return {"manual": record}


def _settings(engine, options, edit, use_infron=False):
    config = (infron.ENGINES.get(engine) if use_infron else None) or ENGINES.get(engine)
    if not config:
        raise ValueError("当前项目未配置这个模型")
    if not isinstance(options, dict):
        raise ValueError("参数必须为 JSON 对象")
    params = {}
    for field, allowed in config["options"].items():
        value = options.get(field, allowed[0])
        if value not in allowed or type(value) is not type(allowed[0]):
            raise ValueError(f"请检查 {field} 参数")
        params[field] = value
    if config.get("seed") and options.get("seed") is not None:
        seed = options["seed"]
        if type(seed) is not int or not 0 <= seed < 2**31:
            raise ValueError("随机种子应为 0 至 2147483647 的整数")
        params["seed"] = seed
    if set(options) - params.keys():
        raise ValueError("所选模型不支持这些参数")
    if engine == "imagegen":
        return "image_gen.imagegen", None, params
    if use_infron:
        return infron.settings(engine, params, edit)
    model = config["model"] + ("/edit" if edit else "/text-to-image" if engine == "seedream" else "")
    params.update(num_images=1, sync_mode=True)
    if engine == "seedream":
        params["max_images"] = 1
    else:
        params["output_format"] = "png"
    return "https://fal.run/" + model, model, params



def _call(job, images, key):
    # No URL supplied by the browser, persisted authorization, external fetch of a source URL or automatic resubmission.
    import requests
    payload = {"prompt": job["prompt"], **job["params"]}
    if images:
        payload["image_urls"] = [
            f"data:image/{fmt};base64," + base64.b64encode(raw).decode("ascii") for raw, fmt in images
        ]
    with requests.post(job["api"], json=payload, headers={"Authorization": "Key " + key},
                       allow_redirects=False, timeout=(10, 300), stream=True) as response:
        if response.status_code != 200:
            raise ValueError(f"fal 返回 HTTP {response.status_code}，请核对账户或请求记录")
        data = bytearray()
        for chunk in response.iter_content(65536):
            data.extend(chunk)
            if len(data) > 32 * 1024 * 1024:
                raise ValueError("返回图片超出存储限制，请核对 fal 的请求记录")
        result = json.loads(data)
        url = result["images"][0]["url"]
        prefix, _, encoded = url.partition(",")
        if not re.fullmatch(r"data:image/(png|jpe?g|webp);base64", prefix):
            raise ValueError("接口没有返回内嵌图片，请在 fal 核对请求")
        return (base64.b64decode(encoded, validate=True),
                response.headers.get("x-fal-request-id", ""), result.get("seed"))


def generate(project, body):
    token, engine = body.get("token"), body.get("engine")
    if not isinstance(token, str) or not re.fullmatch("[0-9a-f]{32}", token):
        raise ValueError("缺少请求编号")
    if not isinstance(engine, str) or (engine not in ENGINES and engine not in infron.ENGINES):
        raise ValueError("未支持的模型")
    parent = body.get("rel")
    scene = {}
    if "storyboard_scene" in body:
        from studio import storyboard
        scene = storyboard.scene_record(project, body["storyboard_scene"], body.get("production_key"))
        excerpt = _text(body.get("storyboard_excerpt", ""), 6001)
        if excerpt:
            if excerpt not in scene["script_excerpt"]:
                raise ValueError("请从本场剧本中选择出图片段")
            scene["script_excerpt"] = excerpt
        scene.update(asset_kind=storyboard.KIND, asset_category="画面", title=scene["scene_title"]+" · 分镜候选")
    if parent or not scene:
        _media(project, parent, True)
    else:
        parent = ""
    prompt = _text(body.get("prompt"), 16000)
    if not prompt:
        raise ValueError("请填写提示词")
    _check_public(prompt)
    inputs = _inputs(project, body.get("inputs", []))
    infron_key = infron.configured_key(project)
    api, model, params = _settings(engine, body.get("params", {}), bool(inputs), bool(infron_key))
    live = body.get("action") == "generate"
    key = infron_key or os.environ.get("FAL_KEY")
    provider = ("Infron" if infron_key else "fal") if model else "imagegen"
    if live and body.get("provider", "fal") != provider:
        raise ValueError("服务配置已变更，请刷新并重新确认服务商")
    if live and (not key or not model or body.get("confirmed") is not True):
        raise ValueError("请选择已配置的云模型并确认提交")
    if sum((project/rel).stat().st_size for rel in inputs) > 32 * 1024 * 1024:
        raise ValueError("输入图合计不能超过 32 MB")
    images = [_image(project, rel) for rel in inputs]
    job = dict(id=token, engine=engine, api=api, model=model, params=params, prompt=prompt, parent=parent,
               inputs=inputs, input_sha256=[_hash(raw) for raw, _ in images], created=_now(), provider=provider,
               status="submitted" if live else "draft", **scene)
    with board.LOCK:
        history = _read(project, HISTORY)
        jobs = history.setdefault("jobs", {})
        if token in jobs:
            raise ValueError("这份请求已记录，请查看原节点的生成记录")
        jobs[token] = job
        _save(project, history)
    if not live:
        return {"job": job}
    try:
        if infron_key:
            request_id = infron.submit(job, images, key)
            with board.LOCK:
                history = _read(project, HISTORY)
                job = history["jobs"][token]
                job.update(status="queued", request_id=request_id)
                _save(project, history)
                return {"job": job}
        raw, request_id, seed = _call(job, images, key)
        return _finish(project, token, raw, request_id=request_id, returned_seed=seed if type(seed) is int else None)
    except Exception as exc:
        error = str(exc) if type(exc) is ValueError else f"未能确认生成结果。请先在 {provider} 核对请求和费用，避免重复提交。"
        with board.LOCK:
            history = _read(project, HISTORY)
            history["jobs"][token].update(status="error", error=error, completed=_now())
            _save(project, history)
        return {"job": history["jobs"][token]}


def refresh(project, token):
    if not isinstance(token, str) or not re.fullmatch("[0-9a-f]{32}", token):
        raise ValueError("请求编号无效")
    job = _read(project, HISTORY).get("jobs", {}).get(token)
    if not job or job.get("provider") != "Infron" or not job.get("request_id"):
        raise ValueError("未找到 Infron 请求")
    if job["status"] != "queued":
        return _result(project, job)
    try:
        status, raw, meta = infron.poll(job["request_id"], infron.configured_key(project))
    except Exception:
        raise ValueError("暂时无法取得 Infron 结果。可在版本记录里重新查询，无需再次提交。") from None
    with board.LOCK:
        history = _read(project, HISTORY)
        job = history["jobs"][token]
        if job["status"] != "queued" or status == "queued":
            return _result(project, job)
        if status == "ready":
            return _finish(project, token, raw, **meta)
        job.update(status="error", completed=_now(), **meta)
        _save(project, history)
        return {"job": job}


def _result(project, job):
    if job["status"] == "ready":
        return {"job": job, "media": board._media(project, _media(project, job["output"], True))}
    return {"job": job}


def _finish(project, token, raw, **metadata):
    """Archive a unique result, even when two calls happen to produce identical bytes."""
    if not 0 < len(raw) <= art_direction.MAX_BYTES:
        raise ValueError("返回图片大小不符合项目限制，请核对请求")
    ext = art_direction._inspect(io.BytesIO(raw))
    with Image.open(io.BytesIO(raw)) as im:
        size = list(im.size)
    with board.LOCK:
        history = _read(project, HISTORY)
        job = history.get("jobs", {}).get(token)
        if not job or job["status"] not in ("queued", "submitted", "draft"):
            raise ValueError("未找到待完成的请求")
        directory = board._library(project)
        directory.mkdir(exist_ok=True)
        stem = re.sub(r"_v_[0-9a-f]{12}$", "", Path(job["parent"]).stem)[:60]
        path = directory / f"{stem or 'storyboard'}_v_{token[:12]}{ext}"
        with path.open("xb") as file:
            file.write(raw)
        media = board._media(project, path)
        job.update(status="ready", output=media["rel_proj"], completed=_now(), size=size,
                   sha256=_hash(raw), **metadata)
        history.setdefault("outputs", {})[job["output"]] = {**job, "kind": "generated"}
        _save(project, history)
    return {"job": job, "media": media}


def complete_imagegen(project, token, original, title="", collection=""):
    """Attach the actual tool output to a local draft. Only callable in the local Python process."""
    with board.LOCK:
        job = _read(project, HISTORY).get("jobs", {}).get(token)
        if not job or job["engine"] != "imagegen" or job["status"] != "draft":
            raise ValueError("仅能归档待执行的内置生图请求")
        if [_hash(_image(project, rel)[0]) for rel in job["inputs"]] != job["input_sha256"]:
            raise ValueError("输入图已更改，无法匹配原请求")
        return _finish(project, token, original.read_bytes(), original=original.name, title=title, collection=collection)


def _review_catalog(project, body):
    group = body.get("collection", "official")
    if not isinstance(group, str) or not re.fullmatch(r"official|[0-9]{2}", group):
        raise ValueError("图集编号无效")
    rel = OFFICIAL.parent / group
    folder = project / rel
    if folder.resolve() != project.resolve() / rel:
        raise ValueError("参考资料目录无效")
    official = rel == OFFICIAL
    catalog = _read(folder, "sources.json" if official else "prompts.json")
    key = "id" if official else "code"
    rows = {r[key]: r for r in catalog.get("entries", []) if official or r.get("status") == "ready"}
    return folder, rows, official


def save_reference_picks(project, body):
    """Store the review separately from canvas edits and production approvals."""
    folder, valid, official = _review_catalog(project, body)
    ids = body.get("ids")
    if (not valid or not isinstance(ids, list) or any(not isinstance(i, str) or i not in valid for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("请从当前图集中选择")
    with board.LOCK:
        current = _read(folder, "selection.json")
        revision = current.get("revision", 0)
        if type(body.get("revision")) is not int or body["revision"] != revision:
            raise ValueError("另一窗口已保存新选择。请先导出当前选择，再刷新核对。")
        data = {"revision": revision+1, "ids": ids, "updated": _now()}
        if not official:
            notes = body.get("notes", {})
            if not isinstance(notes, dict) or not notes.keys() <= valid.keys():
                raise ValueError("请核对批注对应的图片")
            data["notes"] = {k: _text(v, 2000) for k, v in notes.items()}
            _check_public(data["notes"])
        _save(folder, data, "selection.json")
        return {"selection": data}


def place_reference_picks(project, body, stage_dirs):
    """Append only reviewed assets, preserving all existing graph edits."""
    with board.LOCK:
        folder, catalog, official = _review_catalog(project, body)
        saved = _read(folder, "selection.json")
        if type(body.get("revision")) is not int or body["revision"] != saved.get("revision"):
            raise ValueError("选图已在其他窗口更新，请刷新核对")
        ids = saved.get("ids", [])
        entries = [item for code, item in catalog.items() if code in ids]
        if not ids or len(entries) != len(ids):
            raise ValueError("请先保存有效的选图清单")
        graph = board.view(project)["graph"] or {"revision": 0, "nodes": [], "edges": [], "assets": {}}
        nodes = graph["nodes"]
        sources = _read(project, "asset_sources.json")
        group = "official" if official else f"art{folder.name}-selected"
        placed = [n for n in nodes if n["group"] == group]
        name = "官方原图 · 美术参考" if official else f"美术 {folder.name} · 我的初选"
        if placed:
            name = placed[0]["groupName"]
        left = min((n["x"] for n in placed), default=max((n["x"] for n in nodes), default=-500)+500)
        top = max(n["y"] for n in placed)+320 if placed else min((n["y"] for n in nodes), default=0)
        present = {n["rel"] for n in nodes}
        pending = []
        for item in sorted(entries, key=lambda e: e.get("board_order", 999)):
            if not official:
                key = item["output"]
                source = sources.get(key, {})
                if (source.get("collection") != f"art_explorations/{folder.name}/index.html"
                        or source.get("code") != item["code"] or source.get("kind") != "generated"
                        or source.get("sha256") != item["sha256"] or _hash(_image(project, key)[0]) != item["sha256"]):
                    raise ValueError("候选图已变动，请核对 " + item["code"])
                pending.append((item, None))
                continue
            rel = Path(item["file"])
            path = folder / rel
            if (len(rel.parts) != 2 or rel.parts[0] != "images" or rel.suffix.lower() not in art_direction.SUFFIXES
                    or path.resolve() != project.resolve()/OFFICIAL/rel or not path.is_file()
                    or not 0 < path.stat().st_size <= art_direction.MAX_BYTES):
                raise ValueError("原图文件路径或大小无效")
            raw = path.read_bytes()
            if _hash(raw) != item["sha256"]:
                raise ValueError("原图已变动，请重新核对 " + item["id"])
            art_direction._inspect(io.BytesIO(raw))
            pending.append((item, raw))
        added = 0
        changed = False
        for item, raw in pending:
            if official:
                code = item["id"]
                key = board.upload(project, raw, "official_"+Path(item["file"]).name)["rel_proj"]
                note = item["context"]+"。"+item["description"]
            else:
                code, key = item["code"], item["output"]
                note = saved.get("notes", {}).get(code) or item.get("note", "")
            title = code+" "+item["title"]
            if key not in sources:
                sources[key] = {**item, "kind": "web", "title": title, "code": code,
                                "collection": (OFFICIAL/"index.html").as_posix()}
                changed = True
            if key in present:
                continue
            x, y = left + (added % 4)*380, top + (added // 4)*320
            while any(abs(n["x"]-x) < 364 and n["y"]-295 < y < n["y"]+(400 if n["kind"] == "trial" else 290)
                      for n in nodes):
                y += 320
            nodes.append({"id": uuid.uuid4().hex, "kind": "image", "title": title, "text": note,
                          "group": group, "groupName": name, "rel": key, "asset": key, "x": x, "y": y,
                          "tags": ["project_charter"], "pacing": "normal"})
            graph["assets"].setdefault(key, {"category": item.get("asset_category", "画面"),
                                             "title": title, "note": note, "favorite": False})
            present.add(key)
            added += 1
        if changed:
            _save(project, sources, "asset_sources.json")
        revision = board.save(project, graph, stage_dirs) if added else graph["revision"]
        return {"added": added, "revision": revision, "group": group}


def apply(project, body, stage_dirs=None):
    if not isinstance(body, dict):
        raise ValueError("请提交素材信息")
    action = body.get("action")
    if action == "save_reference_picks":
        return save_reference_picks(project, body)
    if action == "place_reference_picks" and stage_dirs is not None:
        return place_reference_picks(project, body, stage_dirs)
    if action == "refresh":
        return refresh(project, body.get("token"))
    if action == "annotate":
        return annotate(project, body)
    if action in ("draft", "generate"):
        return generate(project, body)
    raise ValueError("未知的素材操作")

