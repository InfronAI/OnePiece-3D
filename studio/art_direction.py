"""Project-local stills and a director-reviewed visual brief for step 01."""
from __future__ import annotations

import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any

from PIL import Image

MAX_BYTES = 16 * 1024 * 1024
MAX_DIRECTION_CHARS = 8000
FORMATS = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp"}
SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
BRIEF_PATH = "01_charter/art_direction.json"


def load(project: Path) -> dict[str, Any] | None:
    path = project / BRIEF_PATH
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _inspect(source) -> str:
    try:
        with Image.open(source, formats=list(FORMATS)) as im:
            if im.width * im.height > 40_000_000 or getattr(im, "is_animated", False):
                raise ValueError("请使用不超过 4000 万像素的静态图片")
            im.load()
            return FORMATS[im.format]
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("无法读取图片，请选择有效的 PNG、JPG 或 WebP 静态图") from exc


def store_image(project: Path, raw: bytes, filename: str) -> tuple[str, bool]:
    """Use the decoded file type, never a client-provided extension or path."""
    if not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("单张参考图不能超过 16 MB，文件不能为空")
    suffix = _inspect(io.BytesIO(raw))
    directory = project / "01_charter" / "references"
    if directory.resolve() != project.resolve() / "01_charter" / "references":
        raise ValueError("参考图目录无效")
    directory.mkdir(exist_ok=True)
    digest = hashlib.sha256(raw).hexdigest()[:20]
    existing = next(directory.glob(f"*_{digest}{suffix}"), None)
    if existing and existing.is_file() and not existing.is_symlink():
        return existing.relative_to(project).as_posix(), False
    stem = re.sub(r"[^\w-]+", "_", Path(filename).stem).strip("_")[:60] or "ref"
    path = directory / f"{stem}_{digest}{suffix}"
    with path.open("xb") as f:
        f.write(raw)
    return path.relative_to(project).as_posix(), True


def _text(value: Any, limit: int) -> str:
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError(f"参考说明需为不超过 {limit} 字的文本")
    return value.strip()


def prepare(project: Path, data: Any, stage_dirs, now: str) -> dict[str, Any]:
    """Validate the full selection before changing any project state. First image leads."""
    if not isinstance(data, dict) or not isinstance(data.get("references"), list):
        raise ValueError("美术参考格式不正确")
    old = load(project) or {}
    if data.get("revision", 0) != old.get("revision", 0):
        raise ValueError("参考板已在另一窗口更新，请刷新后重试")
    refs = []
    seen = set()
    for item in data["references"]:
        if not isinstance(item, dict):
            raise ValueError("参考图记录无效")
        rel = _text(item.get("rel_proj"), 1024)
        path = Path(rel)
        if (path.is_absolute() or len(path.parts) < 2 or path.as_posix() != rel
                or path.parts[0] not in stage_dirs or path.suffix.lower() not in SUFFIXES
                or any(part.startswith(".") for part in path.parts)
                or (project / path).resolve() != project.resolve() / path
                or not (project / path).is_file()):
            raise ValueError(f"找不到本项目的参考图，请移除或替换「{path.name}」")
        if rel in seen:
            raise ValueError("同一张图只能选一次")
        _inspect(project / path)
        seen.add(rel)
        refs.append({"rel_proj": rel, "focus": _text(item.get("focus", ""), 32),
                     "note": _text(item.get("note", ""), 500)})
    confirmed = data.get("confirmed") is True
    if confirmed and not refs:
        raise ValueError("请先添加参考图，再确认画风")
    # Editing the written brief does not constitute a new selection of images.
    same_selection = old.get("confirmed") and old.get("references") == refs
    confirmed_at = old.get("confirmed_at") if same_selection else now
    return {"references": refs, "direction": _text(data.get("direction", ""), MAX_DIRECTION_CHARS),
            "confirmed": confirmed, "confirmed_at": (confirmed_at or now) if confirmed else None,
            "revision": old.get("revision", 0) + 1}

def readable(project: Path, rel: str) -> bool:
    path = project / rel
    if not path.is_file() or path.resolve() != project.resolve()/rel or not path.resolve().is_relative_to(project.resolve()):
        return False
    try:
        with Image.open(path, formats=list(FORMATS)) as image:
            image.verify()
        return True
    except (ValueError, OSError, SyntaxError, Image.DecompressionBombError):
        return False
