"""Versioned shot experiments. Keep previews outside the approved production media tree."""
from __future__ import annotations

import base64
import datetime as dt
import json
import mimetypes
import os
from pathlib import Path
import re
import subprocess
import threading
from urllib.parse import urlsplit
import uuid

from PIL import Image

from scripts.trial_audio import audio_issue, with_sound
from studio import art_direction

MODEL = "fal-ai/kling-video/v3/standard/image-to-video"
QUEUE = "https://queue.fal.run/"
ROOT_DIR = "screen_tests"
LOCK = threading.RLock()
MEDIA_DIRS = {"01_charter", "02_script", "02_storyboard", "03_bible", "04_voice", "05_animatic", "06_panels", "07_motion",
              "08_audio", "09_overlays", "10_deliverables", "canvas_media", "screen_tests"}


def _root(project):
    path = project / ROOT_DIR
    if path.is_symlink():
        raise ValueError("试拍目录无效")
    return path


def _read(project):
    path = _root(project) / "takes.json"
    if path.is_symlink():
        raise ValueError("试拍记录路径无效")
    return json.loads(path.read_text("utf8")) if path.is_file() else []


def _save(project, rows):
    root = _root(project)
    root.mkdir(exist_ok=True)
    tmp = root / (uuid.uuid4().hex + ".tmp")
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(root / "takes.json")


def view(project):
    with LOCK:
        rows = _read(project)
        path = _root(project) / "prompts.json"
        book = {}
        if not path.is_symlink() and path.is_file():
            try:
                data = json.loads(path.read_text("utf-8"))
                if isinstance(data, dict) and isinstance(data.get("scenes"), dict):
                    book = data
            except (OSError, ValueError):
                pass
    return {"cloud_ready": bool(os.environ.get("FAL_KEY")), "takes": rows, "book": book}


def _text(val, limit):
    if not isinstance(val, str) or len(val) > limit:
        raise ValueError("试拍参数格式或长度无效")
    return val.strip()


def _media(project, rel, video=False):
    p = Path(_text(rel, 1024))
    exts = {".mp4", ".mov", ".webm"} if video else art_direction.SUFFIXES
    if (len(p.parts) < 2 or p.parts[0] not in MEDIA_DIRS or p.suffix.lower() not in exts
            or any(x.startswith(".") for x in p.parts) or not (project / p).is_file()
            or (project / p).resolve() != project.resolve() / p):
        raise ValueError("素材不存在，请从当前项目重新选取")
    if not video:
        art_direction._inspect(project / p)
    return project / p


def _probe(path):
    result = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                             "-show_entries", "stream=width,height,duration", "-of", "json", str(path)],
                            check=True, capture_output=True, timeout=15)
    streams = json.loads(result.stdout).get("streams")
    if not streams or not streams[0].get("width"):
        raise ValueError("无法读取试拍视频")
    return streams[0]


def _edit(project, row, output):
    """Timed storyboard or a bookended cut of an existing shot. No synthesized motion."""
    fps = row["fps"]
    frames = fps * row["seconds"]
    first, last, clip = row["first"], row["last"], row["clip"]
    hold = round(fps * {"quick": .25, "normal": .5, "linger": 1.0}[row["pacing"]])
    if not clip:
        hold = round(frames * {"quick": .33, "normal": .5, "linger": .67}[row["pacing"]]) if last else frames
    inputs = [(first, hold, False)]
    if clip:
        inputs.append((clip, frames - hold * (2 if last else 1), True))
    if last:
        inputs.append((last, hold if clip else frames - hold, False))
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y"]
    graph = []
    for i,(rel, count, is_video) in enumerate(inputs):
        if not is_video:
            command += ["-loop", "1", "-framerate", str(fps)]
        else:
            duration = float(_probe(project/rel).get("duration", 0))
            offset = max(0, duration-count/fps) * {"quick": .75, "normal": .25, "linger": 0}[row["pacing"]]
            command += ["-ss", str(offset)]
        command += ["-i", str(project/rel)]
        graph.append(f"[{i}:v]scale=960:540:force_original_aspect_ratio=decrease,"
                     f"pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p,"
                     f"tpad=stop_mode=clone:stop_duration={row['seconds']},trim=end_frame={count},"
                     f"setpts=PTS-STARTPTS[v{i}]")
    graph.append("".join(f"[v{i}]" for i in range(len(inputs)))+f"concat=n={len(inputs)}:v=1:a=0[out]")
    command += ["-filter_complex", ";".join(graph), "-map", "[out]"]
    if clip:
        # Keep the insert's own audio in sync with the opening still.
        duration = inputs[1][1] / fps
        command += ["-map", "1:a:0?", "-af",
                    f"atrim=duration={duration},asetpts=PTS-STARTPTS,adelay={round(1000*hold/fps)}:all=1",
                    "-c:a", "aac"]
    command += ["-c:v", "libx264",
                "-preset", "veryfast", "-crf", "19", "-r", str(fps), "-frames:v", str(frames),
                "-movflags", "+faststart", str(output)]
    subprocess.run(command, capture_output=True, timeout=90, check=True)


def _cloud(project, row):
    """One explicit submission per button press. Never retry an ambiguous paid request."""
    import requests
    def image_data(rel):
        path = project / rel
        with Image.open(path) as im:
            if min(im.size)<300 or not .4 <= im.width/im.height <= 2.5:
                raise ValueError("模型要求两边至少 300 像素，宽高比在 0.4 至 2.5 之间")
        if path.stat().st_size > art_direction.MAX_BYTES:
            raise ValueError("模型输入单图不能超过 16 MB")
        return "data:"+mimetypes.guess_type(str(path))[0]+";base64,"+base64.b64encode(path.read_bytes()).decode()
    data = {"start_image_url":image_data(row["first"]), "prompt":row["prompt"], **row["params"]}
    if row["last"]:
        data["end_image_url"]=image_data(row["last"])
    resp = requests.post(QUEUE+MODEL, headers={"Authorization":"Key "+os.environ["FAL_KEY"]},
                         json=data, timeout=(10, 100), allow_redirects=False)
    if not 200<=resp.status_code<300:
        raise RuntimeError(f"模型提交返回 HTTP {resp.status_code}，请核对服务端任务后再试")
    job = resp.json()
    if not re.fullmatch(r"[\w-]{1,120}", str(job.get("request_id",""))):
        raise RuntimeError("服务未返回有效任务编号，未自动重试")
    return {"request_id": job["request_id"], "status":"queued"}


def _poll(row, temp):
    import requests
    key=os.environ.get("FAL_KEY")
    if not key:
        raise ValueError("工作台未配置 FAL_KEY")
    url=QUEUE+"fal-ai/kling-video/requests/"+row["request_id"]
    headers={"Authorization":"Key "+key}
    status=requests.get(url+"/status",headers=headers,timeout=15,allow_redirects=False)
    status.raise_for_status()
    info=status.json()
    if info.get("status") not in ("COMPLETED","FAILED"):
        return {"status":"queued"}
    if info.get("error") or info.get("status")=="FAILED":
        return {"status":"failed","error":"模型生成失败，请在服务端查看任务记录"}
    result=requests.get(url,headers=headers,timeout=25,allow_redirects=False)
    if result.status_code==422:
        return {"status":"failed","error":"模型未能生成该镜头，请检查画面与提示词"}
    result.raise_for_status()
    target=result.json()["video"]["url"]
    parsed=urlsplit(target)
    if parsed.scheme!="https" or not (parsed.hostname=="fal.media" or (parsed.hostname or "").endswith(".fal.media")):
        raise ValueError("模型返回的媒体地址不受支持，请在服务端核对")
    with requests.get(target,stream=True,timeout=60,allow_redirects=False) as res:
        res.raise_for_status()
        with temp.open("wb") as fh:
            for block in res.iter_content(512*1024):
                fh.write(block)
                if fh.tell()>200*1024*1024:
                    raise ValueError("视频文件过大")
    return {"status":"ready"}


def _preview_fields(project, rel):
    """Use the first and last decoded output frames, independent of any supplied stills."""
    clip = _media(project, rel, video=True)
    stream = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,duration,r_frame_rate,nb_frames", "-of", "json", str(clip)], timeout=12)
    streams = json.loads(stream)["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    fields = dict(width=v["width"], height=v["height"], audio=any(s["codec_type"]=="audio" for s in streams))
    if v.get("duration") not in ("N/A", None):
        fields["actual_seconds"] = float(v["duration"])
    if v.get("r_frame_rate"):
        num, den = v["r_frame_rate"].split("/")
        if int(den):
            fields["fps"] = round(int(num) / int(den), 3)
    if str(v.get("nb_frames", "")).isdigit():
        count = int(v["nb_frames"])
        paths = []
        for suffix, index in (("in",0), ("out",count-1)):
            still = clip.with_name(clip.stem+"_"+suffix+".jpg")
            if still.is_symlink() or still.exists():
                return fields
            subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(clip),
                            "-vf",f"select=eq(n\\,{index})","-frames:v","1","-q:v","2",str(still)],
                           check=True, capture_output=True, timeout=30)
            if not still.is_file():
                return fields
            paths.append(still.relative_to(project).as_posix())
        fields.update(frames=count, output_frames=paths, poster_rel=paths[0])
    return fields


def _finish(project, row, changes):
    if changes.get("status") == "ready" and changes.get("rel_proj"):
        try:
            changes.update(_preview_fields(project, changes["rel_proj"]))
        except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError):
            pass  # A missing preview must never cause another paid submission.
        issue = audio_issue(project / changes["rel_proj"])
        changes.update(audio=not issue, audio_issue=issue)
    with LOCK:
        rows = _read(project)
        saved = next(x for x in rows if x["id"]==row["id"])
        saved.update(changes)
        _save(project, rows)


def create(project, data, fps):
    if not isinstance(data, dict):
        raise ValueError("请检查试拍参数")
    fields={"shot_id":80,"title":250,"summary":4000,"dialogue":2000,"instruction":1600,
            "dialogue_zh":2000,"dialogue_ja":2000,
            "direction":art_direction.MAX_DIRECTION_CHARS,"first":1024,"last":1024,"clip":1024,
            "mode":24,"pacing":16,"timecode":64}
    row={k:_text(data.get(k,""),v) for k,v in fields.items()}
    row["source"] = "canvas" if data.get("source")=="canvas" else "script"
    if not re.fullmatch(r"[\w-]{1,80}", row["shot_id"]) or not row["summary"]:
        raise ValueError("请先填写镜头内容")
    row["dialogue"] = row["dialogue_ja"] or row["dialogue_zh"] or row["dialogue"]
    if row["mode"] not in {"local","kling"} or row["pacing"] not in {"quick","normal","linger"}:
        raise ValueError("请检查试拍模式和节奏")
    seconds=data.get("seconds")
    if type(seconds) is not int or not 3<=seconds<=10:
        raise ValueError("试拍时长应为 3 到 10 秒")
    art = art_direction.load(project) or {}
    style_images = {r['rel_proj'] for r in art.get('references', [])} if art.get('confirmed') else set()
    for rel in [row["first"]]+([row["last"]] if row["last"] else []):
        if rel in style_images:
            raise ValueError("美术参考仅用于画风，请另选剧情关键帧")
        _media(project,rel)
    if row["clip"]:
        _media(project,row["clip"],video=True)
    cloud=row["mode"]=="kling"
    if cloud and (project/"02_short_shots/plan.json").is_file():
        from studio import short_shots
        short_shots.require_ready(project, json.loads((project/"project_state.json").read_text()),
                                  released=True)
    if not cloud and not 1 <= int(fps) <= 120:
        raise ValueError("项目帧率无效")
    if cloud and (data.get("confirmed_upload") is not True or not os.environ.get("FAL_KEY")):
        raise PermissionError("需要配置 FAL_KEY 并明确确认付费上传")
    if cloud:
        row["clip"]=""
    pace={"quick":"快速切入动作","normal":"自然节奏","linger":"起势和落点适当停留"}[row["pacing"]]
    row["prompt"]="\n".join(x for x in [row["summary"], row["dialogue"], row["direction"], pace, row["instruction"]] if x)
    if cloud:
        row["prompt"]=with_sound(row["prompt"])
        row["params"]={"duration":str(seconds), "generate_audio":True}
    token=data.get("token","")
    if not isinstance(token,str) or not re.fullmatch("[0-9a-f]{32}",token):
        raise ValueError("试拍编号无效")
    row.update(id=token, seconds=seconds, fps=None if cloud else int(fps), selected=False,
               status="submitting" if cloud else "rendering", created_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    with LOCK:
        rows=_read(project)
        if any(x["id"]==token for x in rows):
            return view(project)
        row["version"]=sum(x["shot_id"]==row["shot_id"] for x in rows)+1
        _save(project,[row,*rows])
    temp=_root(project)/(token+".part.mp4")
    try:
        if cloud:
            changes=_cloud(project,row)
        else:
            _edit(project,row,temp)
            _probe(temp)
            temp.replace(_root(project)/(token+".mp4"))
            changes={"status":"ready","rel_proj":f"{ROOT_DIR}/{token}.mp4"}
    except Exception as exc:
        msg=str(exc) if isinstance(exc,(ValueError,RuntimeError)) and not isinstance(exc,json.JSONDecodeError) else (
            "提交结果未知，请先检查服务端任务，未自动重试" if cloud else "试剪失败，请检查素材格式及本机 FFmpeg")
        changes={"status":"failed","error":msg}
    finally:
        temp.unlink(missing_ok=True)
    _finish(project,row,changes)
    return view(project)


def update(project, token, action):
    with LOCK:
        rows=_read(project)
        row=next((x for x in rows if x["id"]==token),None)
        if not row:
            raise ValueError("找不到这次试拍")
        if action=="select" and row["status"]=="ready":
            chosen=not row["selected"]
            for x in rows:
                if x["shot_id"]==row["shot_id"]:
                    x["selected"]=chosen and x["id"]==token
            _save(project,rows)
            return view(project)
        if action!="refresh" or row["status"]!="queued":
            raise ValueError("当前状态无法执行此操作")
    temp=_root(project)/(uuid.uuid4().hex+".part.mp4")
    try:
        changes=_poll(row,temp)
        if changes["status"]=="ready":
            _probe(temp)
            temp.replace(_root(project)/(token+".mp4"))
            changes["rel_proj"]=f"{ROOT_DIR}/{token}.mp4"
        if changes["status"]!="queued":
            _finish(project,row,changes)
    except Exception as exc:
        raise RuntimeError("暂时无法获取模型结果，请稍后刷新原任务，无需重新提交") from exc
    finally:
        temp.unlink(missing_ok=True)
    return view(project)
