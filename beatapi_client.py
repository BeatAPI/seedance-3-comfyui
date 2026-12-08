"""Zero-dependency BeatAPI gateway client for Seedance 3 ComfyUI custom nodes."""
from __future__ import annotations

import io
import json
import os
import time
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict

DEFAULT_BASE_URL = "https://api.beatapi.io"
DEFAULT_MODEL = "seedance-2.5"
MODEL_ENDPOINT = "/v1/videos/tasks"


class BeatAPIError(RuntimeError):
    """Raised when the BeatAPI gateway returns an error response."""


def resolve_api_key(explicit: str = "") -> str:
    key = (explicit or os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise BeatAPIError(
            "Missing BeatAPI API key. Pass api_key in the node or set BEATAPI_API_KEY "
            "(create one at https://beatapi.io/dashboard/api-keys)."
        )
    return key


def resolve_base_url(explicit: str = "") -> str:
    return (explicit or os.environ.get("BEATAPI_BASE_URL", DEFAULT_BASE_URL)).strip().rstrip("/")


def resolve_model(explicit: str = "") -> str:
    return (explicit or os.environ.get("BEATAPI_MODEL", DEFAULT_MODEL)).strip() or DEFAULT_MODEL


def _http_json(method: str, url: str, headers: Dict[str, str], body: bytes | None = None, timeout: int = 45) -> Dict[str, Any]:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw) if raw else {}
        except ValueError:
            parsed = {}
        err = parsed.get("error") or parsed
        msg = err.get("message") if isinstance(err, dict) else None
        raise BeatAPIError(msg or f"BeatAPI request failed (HTTP {exc.code})") from exc


def upload_png_bytes(png_bytes: bytes, api_key: str, base_url: str = "") -> str:
    """Upload PNG bytes to BeatAPI POST /v1/files with explicit Content-Length."""
    url = f"{resolve_base_url(base_url)}/v1/files"
    data = _http_json(
        "POST",
        url,
        headers={
            "Authorization": f"Bearer {resolve_api_key(api_key)}",
            "Content-Type": "image/png",
            "Content-Length": str(len(png_bytes)),
            "User-Agent": "beatapi-comfyui/1.0.0",
        },
        body=png_bytes,
        timeout=60,
    )
    payload = data.get("data") or data
    file_url = payload.get("url")
    if not file_url:
        raise BeatAPIError("BeatAPI /v1/files response did not include a file URL.")
    return str(file_url)


def submit_and_poll(
    payload: Dict[str, Any],
    api_key: str,
    base_url: str = "",
    poll_timeout: int = 600,
) -> Dict[str, Any]:
    """Submit an async generation task to BeatAPI and poll GET /v1/tasks/{id} until terminal."""
    key = resolve_api_key(api_key)
    root = resolve_base_url(base_url)
    body = _http_json(
        "POST",
        f"{root}{MODEL_ENDPOINT}",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
            "User-Agent": "beatapi-comfyui/1.0.0",
        },
        body=json.dumps(payload).encode("utf-8"),
        timeout=45,
    )
    task = body.get("data") or body
    task_id = task["id"]
    deadline = time.time() + max(15, poll_timeout)

    while task.get("status") not in ("succeeded", "failed", "canceled"):
        if time.time() >= deadline:
            raise BeatAPIError(f"Task {task_id} timed out after {poll_timeout}s (status={task.get('status')}).")
        wait_s = max(4, min(15, int(task.get("poll_after_seconds") or 6)))
        time.sleep(wait_s)
        poll_body = _http_json(
            "GET",
            f"{root}/v1/tasks/{task_id}",
            headers={"Authorization": f"Bearer {key}", "User-Agent": "beatapi-comfyui/1.0.0"},
            timeout=30,
        )
        task = poll_body.get("data") or poll_body

    if task.get("status") != "succeeded":
        err = task.get("error") or {}
        raise BeatAPIError(err.get("message") or task.get("error_message") or f"Task {task_id} {task.get('status')}")
    return task


def extract_media_url(task: Dict[str, Any]) -> str:
    output = task.get("output") or {}
    if isinstance(output.get("url"), str) and output["url"]:
        return output["url"]
    media = output.get("media")
    if isinstance(media, list) and media and isinstance(media[0], dict) and media[0].get("url"):
        return str(media[0]["url"])
    raise BeatAPIError(f"Task {task.get('id')} succeeded without an output URL.")


def tensor_to_png_bytes(image_tensor: Any) -> bytes:
    """Convert a ComfyUI IMAGE tensor [B,H,W,C] float32 (0..1) into PNG bytes."""
    import numpy as np
    from PIL import Image

    arr = image_tensor[0].cpu().numpy() if hasattr(image_tensor, "cpu") else np.asarray(image_tensor[0])
    arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()
