"""ComfyUI custom nodes for Seedance 3 via BeatAPI (seedance-2.5)."""
from __future__ import annotations

from typing import Any, Dict, Tuple

from .beatapi_client import (
    DEFAULT_MODEL,
    extract_media_url,
    resolve_model,
    submit_and_poll,
    tensor_to_png_bytes,
    upload_png_bytes,
)

MODELS = ["seedance-2.5","seedance-2.5-flash","seedance-2","seedance-2-fast"]
RESOLUTIONS = ["480p","720p","1080p","4K"]
ASPECT_RATIOS = ["adaptive","21:9","16:9","4:3","1:1","3:4","9:16"]


class BeatAPISeedance3VideoNode:
    """Generate Seedance 3 video on BeatAPI (text, first/last frame, or multimodal references)."""

    CATEGORY = "BeatAPI/Seedance 3"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("video_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "model": (MODELS, {"default": DEFAULT_MODEL}),
                "duration": ("INT", {"default": 5, "min": 4, "max": 30, "step": 1}),
                "resolution": (RESOLUTIONS, {"default": "720p"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "16:9"}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "custom_model_override": ("STRING", {"default": ""}),
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "reference_video_url": ("STRING", {"default": ""}),
                "reference_audio_url": ("STRING", {"default": ""}),
                "task_type": (["auto", "reference", "edit", "extend"], {"default": "auto"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "seed": ("INT", {"default": -1, "min": -1, "max": 2147483647}),
                "poll_timeout": ("INT", {"default": 600, "min": 30, "max": 1800}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        duration: int,
        resolution: str,
        aspect_ratio: str,
        api_key: str = "",
        custom_model_override: str = "",
        first_frame: Any = None,
        last_frame: Any = None,
        reference_video_url: str = "",
        reference_audio_url: str = "",
        task_type: str = "auto",
        generate_audio: bool = True,
        seed: int = -1,
        poll_timeout: int = 600,
    ) -> Tuple[str, str]:
        chosen_model = resolve_model(custom_model_override or model)
        payload: Dict[str, Any] = {
            "model": chosen_model,
            "prompt": prompt,
            "duration": int(duration),
            "resolution": resolution,
        }
        payload["generate_audio"] = bool(generate_audio)
        if seed >= 0:
            payload["seed"] = int(seed)

        has_ref_media = bool(reference_video_url.strip() or reference_audio_url.strip())
        if has_ref_media:
            if first_frame is not None:
                payload["reference_images"] = [upload_png_bytes(tensor_to_png_bytes(first_frame), api_key)]
            if reference_video_url.strip():
                payload["reference_videos"] = [reference_video_url.strip()]
            if reference_audio_url.strip():
                payload["reference_audios"] = [reference_audio_url.strip()]
            if task_type != "auto":
                payload["task_type"] = task_type
            if aspect_ratio:
                payload["aspect_ratio"] = aspect_ratio
        elif first_frame is not None:
            imgs = [upload_png_bytes(tensor_to_png_bytes(first_frame), api_key)]
            if last_frame is not None:
                imgs.append(upload_png_bytes(tensor_to_png_bytes(last_frame), api_key))
            payload["images"] = imgs
            payload["aspect_ratio"] = aspect_ratio
        else:
            payload["aspect_ratio"] = aspect_ratio

        task = submit_and_poll(payload, api_key=api_key, poll_timeout=poll_timeout)
        return (extract_media_url(task), str(task["id"]))


NODE_CLASS_MAPPINGS = {
    "BeatAPISeedance3VideoNode": BeatAPISeedance3VideoNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "BeatAPISeedance3VideoNode": "BeatAPI Seedance 3 Video (seedance-2.5)",
}
