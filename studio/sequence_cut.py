"""Render an explicitly confirmed edit locally without modifying any source media."""
from pathlib import Path
import subprocess
import tempfile
import threading
import uuid

from scripts.trial_audio import audio_issue
from studio import segments, screenplay

_RENDER = threading.Lock()


def render(slug, token):
    from studio import project_engine as pe
    if not _RENDER.acquire(blocking=False):
        raise ValueError("另一个剪辑正在合成，请稍后再试")
    try:
        with pe._LOCK:
            project = pe._proj_dir(slug)
            info = segments.summary(project)
            if info["token"] != token or "edit" not in info["approved"]:
                raise ValueError("请确认最新剪辑后再合成")
            cut = segments.cut_list(segments.read_plan(project, segments.source(project)))
            settings = screenplay.read(project/"01_charter/charter.json")
            fps = min(60, max(1, int(settings.get("fps", 24))))
            target = f"10_deliverables/cut_{cut['revision']:03}_{uuid.uuid4().hex[:10]}.mp4"
            output = segments.safe_path(project, target)
            output.parent.mkdir(parents=True, exist_ok=True)
        # Encode one clip at a time to keep decoder memory bounded. Only the final
        # atomic rename publishes the movie. A failed render leaves no broken take.
        with tempfile.TemporaryDirectory(dir=output.parent, prefix=".cut-") as folder:
            tmp = Path(folder)
            args = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror"]
            files = []
            w = h = 0
            for i, item in enumerate(cut["cuts"]):
                path = segments.media(project, item["rel"], video=True)
                streams = (pe._ffprobe_json(path) or {}).get("streams", [])
                video = next((s for s in streams if s["codec_type"] == "video"), None)
                if not video:
                    raise ValueError(f"第 {i+1} 段缺少视频轨道")
                if not i:
                    w = 2 * min(1920, video["width"]//2)
                    h = 2 * min(1920, video["height"]//2)
                length = round(item["end"]-item["start"], 3)
                part = f"part_{i:04}.mkv"
                files.append(f"file '{part}'\nduration {length}")
                cmd = args+["-ss", str(item["start"]), "-protocol_whitelist", "file",
                            "-format_whitelist", "mov,matroska", "-i", str(path)]
                if not any(s["codec_type"] == "audio" for s in streams):
                    raise ValueError(f"第 {i+1} 段缺少音轨，请选择有声版本或先完成配音")
                cmd += ["-map","0:v:0","-map","0:a:0",
                        "-t",str(length),"-vf",
                        f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease,"
                        f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p",
                        "-af","aresample=48000:async=1:first_pts=0,apad",
                        "-c:v","libx264","-preset","veryfast","-crf","17","-ac","2","-c:a","pcm_s16le",part]
                subprocess.run(cmd, cwd=tmp, capture_output=True, check=True, timeout=600)
                issue = audio_issue(tmp/part)
                if issue:
                    raise ValueError(f"第 {i+1} 段选用范围内{issue}，请核对入点、出点或更换样片")
            (tmp/"parts.txt").write_text("\n".join(files)+"\n", encoding="utf8")
            subprocess.run(args+["-f","concat","-i","parts.txt","-c:v","copy","-c:a","aac",
                                  "-b:a","256k","-t",str(cut["duration"]),"-movflags","+faststart","cut.mp4"],
                           cwd=tmp,capture_output=True,check=True,timeout=600)
            issue = audio_issue(tmp/"cut.mp4")
            if issue:
                raise ValueError(f"合成视频{issue}，请检查音源")
            with pe._LOCK:
                if segments.summary(project)["token"] != token:
                    raise ValueError("合成期间剪辑已修改，请核对后重新合成")
                info = pe._ffprobe_json(tmp/"cut.mp4") or {}
                duration = float(info.get("format", {}).get("duration", 0))
                if abs(duration-cut["duration"]) > .5:
                    raise ValueError("合成时长与剪辑不符，请检查原文件与切点")
                (tmp/"cut.mp4").replace(output)
                segments.write(output.with_suffix(".json"),cut)
                pe.append_project_ledger(slug,"segment_render",target,{"duration":duration,"revision":cut["revision"]})
                return {"rel":target, "duration":duration}
    except (subprocess.SubprocessError, OSError) as exc:
        raise ValueError("本地合成失败，请检查 FFmpeg 与段落视频文件") from exc
    finally:
        _RENDER.release()
