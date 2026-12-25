"""Infron still-image jobs. Authorization is confined to the fixed API origin."""
import base64
from decimal import Decimal, InvalidOperation
import json
import re
from urllib.parse import urlsplit

from scripts.infron import API, configured_key
from studio.art_direction import MAX_BYTES

SUBMIT = API + "images/generations"
STATUS = API + "images/tasks/"
ENGINES = {
    "seedream": {"label": "Seedream 4.5", "model": "bytedance/seedream-4.5",
                 "options": {"size": ["2K", "4K"]}},
    "banana": {"label": "Nano Banana Pro", "model": "google/nano-banana-pro",
               "options": {"aspect_ratio": ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"],
                           "resolution": ["1K", "2K", "4K"]}, "seed": True},
    "gpt": {"label": "GPT Image 2", "model": "openai/gpt-image-2",
            "options": {"size": ["2048x1152", "1536x1024", "1024x1536", "1024x1024", "auto"],
                        "quality": ["medium", "low", "high", "auto"]}},
    "kling4": {"label": "Kling Image 4.0", "model": "kling/kling-image-4.0", "text_only": True,
               "options": {"aspect_ratio": ["16:9", "9:16", "1:1", "3:2", "2:3", "21:9"], "resolution": ["2k", "4k"]},
               "fixed": {"output_format": "png", "response_format": "url"}},
    "qwen3": {"label": "Qwen Image 3.0 Pro", "model": "qwen/qwen-image-3.0/pro", "text_only": True,
              "options": {"size": ["2048*1152", "1152*2048", "1024*1024", "2048*2048"]},
              "fixed": {"watermark": False, "enable_prompt_expansion": False}},
    "grok2": {"label": "Grok Imagine 2.0", "model": "x-ai/grok-imagine-image-2.0", "text_only": True,
              "options": {"aspect_ratio": ["16:9", "9:16", "1:1", "3:2", "2:3"], "resolution": ["1k", "2k"],
                          "quality": ["medium", "low"]}},
    "mai27": {"label": "MAI Image 2.7", "model": "microsoft/mai-image-2.7", "text_only": True,
              "options": {"size": ["1536x864", "864x1536", "1024x1024", "2048x1152"]}},
    "nb3": {"label": "Nano Banana 3", "model": "google/gemini-nano-banana-3", "text_only": True,
            "options": {"aspect_ratio": ["16:9", "9:16", "1:1", "3:2", "2:3", "21:9"], "resolution": ["1K", "2K", "4K"]},
            "fixed": {"output_format": "png", "enable_web_search": False, "enable_image_search": False}},
    "wan27": {"label": "Wan 2.7 Pro", "model": "wan/wan2.7/pro", "text_only": True,
              "options": {"size": ["2048*1152", "1152*2048", "1024*1024", "2048*2048"]},
              "fixed": {"watermark": False, "sequential_image_generation": "disabled",
                        "output_format": "png", "response_format": "url"}},
    "sd55": {"label": "Seedream 5.5", "model": "bytedance/seedream-5.5", "text_only": True,
             "options": {"size": ["2K", "1.5K", "1K"]}},
    "sun26": {"label": "GPT Image 2.6 Sunburst", "model": "openai/gpt-image-2.6-sunburst", "text_only": True,
              "options": {"size": ["1536x864", "864x1536", "1024x1024", "2048x1152"],
                          "quality": ["medium", "low", "high"]}, "fixed": {"output_format": "png"}},
}
ID = re.compile(r"[A-Za-z0-9_-]{1,128}")


def settings(engine, params, edit):
    spec = ENGINES[engine]
    if edit and spec.get("text_only"):
        raise ValueError("该模型在工作台仅支持文生图，请移除输入图或切换模型")
    model = spec["model"] + ("/image-to-image" if edit else "/text-to-image")
    options = {**params, **spec.get("fixed", {}), "provider": {"service_tier": "standard"}}
    if engine != "nb3":
        options["n"] = 1
    if engine in ("banana", "gpt"):
        options["output_format"] = "png"
    if engine == "banana":
        options["response_format"] = "url"
    return SUBMIT, model, options


def _request(method, endpoint, key, **kwargs):
    import requests
    if not key:
        raise ValueError("缺少本项目的 Infron 密钥")
    try:
        with requests.Session() as session:
            session.trust_env = False
            with session.request(method, endpoint, headers={"Authorization": "Bearer " + key},
                                 timeout=(12, 90), allow_redirects=False, **kwargs) as response:
                if not 200 <= response.status_code < 300:
                    raise ValueError(f"Infron 返回 HTTP {response.status_code}，请核对任务状态和费用")
                result = response.json()
    except (requests.RequestException, json.JSONDecodeError):
        raise ValueError("Infron 响应不确定，请先核对请求。未自动重发。") from None
    if not isinstance(result, dict) or str(result.get("code", "200")) not in ("0", "200", "201", "202"):
        raise ValueError("Infron 未接受请求，请核对模型及参数")
    data = result.get("data", result)
    if not isinstance(data, dict):
        raise ValueError("Infron 返回的任务格式异常")
    return data


def submit(job, images, key):
    payload = {**job["params"], "model": job["model"], "prompt": job["prompt"]}
    if images:
        payload["image_urls"] = [
            "data:image/" + fmt + ";base64," + base64.b64encode(raw).decode("ascii") for raw, fmt in images]
    data = _request("POST", SUBMIT, key, json=payload)
    token = str(data.get("task_id", ""))
    if not ID.fullmatch(token) or token.startswith("sk-"):
        raise ValueError("Infron 未返回有效任务编号。请先核对请求，避免重复提交。")
    return token


def _download(url):
    import requests
    part = urlsplit(url)
    host = part.hostname or ""
    if (part.scheme != "https" or part.username is not None or part.port not in (None, 443)
            or not (host in ("infron.ai", "storage.googleapis.com") or host.endswith((".infron.ai", ".onerouter.pro",
                    ".volces.com", ".googleusercontent.com", ".bytepluses.com", ".aliyuncs.com")))):
        raise ValueError("结果地址不属于支持的 Infron 媒体主机。请保留任务编号。")
    with requests.Session() as session:
        session.trust_env = False
        with session.get(url, allow_redirects=False, timeout=(15,100), stream=True) as response:
            if response.status_code != 200:
                raise ValueError("下载图片失败，请刷新此任务。")
            buffer = bytearray()
            for chunk in response.iter_content(131072):
                buffer.extend(chunk)
                if len(buffer) > MAX_BYTES:
                    raise ValueError("返回图片超过 16 MB，请核对结果。")
            return bytes(buffer)


def poll(token, key):
    if not ID.fullmatch(token):
        raise ValueError("无效任务编号")
    data = _request("GET", STATUS + token, key)
    if str(data.get("task_id", token)) != token:
        raise ValueError("任务编号与服务器响应不符")
    status = str(data.get("status", "")).lower()
    meta = {}
    for field, name in [("provider","upstream"),("model","returned_model")]:
        value = data.get(field)
        if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_./: -]{1,145}", value) and "sk-" not in value.lower():
            meta[name] = value
    try:
        cost = Decimal(str((data.get("cost") or {}).get("total_cost")))
        if cost.is_finite() and cost >= 0:
            meta["cost_usd"] = str(cost)
    except (InvalidOperation, AttributeError):
        pass
    if type(data.get("seed")) is int:
        meta["returned_seed"] = data["seed"]
    if status in ("failed", "canceled", "cancelled", "rejected", "error", "expired"):
        return "error", None, {**meta, "error": "Infron 任务未完成 · " + status}
    if status not in ("success", "succeeded", "completed"):
        return "queued", None, meta
    results = data.get("outputs") or []
    if not results:
        raise ValueError("接口尚未返回图片，请刷新任务。")
    item = results[0]
    return "ready", _download(item["url"] if isinstance(item, dict) else item), meta

