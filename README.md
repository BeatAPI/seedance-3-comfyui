<p align="center">
  <img src="assets/banner.svg" alt="Seedance 3.0 / Seedance 3 ComfyUI Custom Nodes by BeatAPI" width="100%" />
</p>

# Seedance 3.0 / Seedance 3 ComfyUI Custom Nodes — Zero-VRAM Cloud Inference (by BeatAPI)

[![CI](https://github.com/BeatAPI/seedance-3-comfyui/actions/workflows/ci.yml/badge.svg)](https://github.com/BeatAPI/seedance-3-comfyui/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/BeatAPI/seedance-3-comfyui?style=flat-square&color=1258ff)](https://github.com/BeatAPI/seedance-3-comfyui/releases)
[![Powered by BeatAPI](https://img.shields.io/badge/Powered%20by-BeatAPI-1258ff?style=flat-square)](https://beatapi.io/seedance-2.5-api)
[![ComfyUI Custom Nodes](https://img.shields.io/badge/ComfyUI-Custom%20Nodes-10b981?style=flat-square)](https://github.com/BeatAPI/seedance-3-comfyui)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

> **Watchlist Notice:** ByteDance has not published a public Seedance 3.0 API yet. This repository does not fabricate Seedance 3 specs or pricing: it ships production-tested integrations targeting BeatAPI’s live **Seedance 2.5** (`seedance-2.5`) and **Seedance 2.5 Flash** (`seedance-2.5-flash`) endpoints today, with a configurable `BEATAPI_MODEL` override ready for Day-0 switching when Seedance 3 launches.

Run **BeatAPI's Seedance 3.0 / Seedance 3 pipeline** (`seedance-2.5`) inside ComfyUI with **zero local GPU VRAM** and **zero third-party HTTP dependencies** (built on Python's stdlib `urllib.request`). Local ComfyUI `IMAGE` tensors are encoded to PNG and uploaded automatically via BeatAPI `POST /v1/files`.

- **Live Model Page & Playground:** [beatapi.io/seedance-2.5-api](https://beatapi.io/seedance-2.5-api)
- **All BeatAPI Models:** [beatapi.io/models](https://beatapi.io/models)
- **Get a BeatAPI API Key:** [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys)

## Architecture

```mermaid
flowchart LR
  A["ComfyUI Canvas (Local IMAGE Tensors)"] --> B["BeatAPI Seedance 3 Custom Nodes"]
  B -->|"Optional local media"| C["POST /v1/files"]
  C -->|"Public HTTPS URL"| B
  B -->|"Idempotency-Key + model=seedance-2.5"| D["POST /v1/videos/tasks"]
  D -->|"task_id"| E["Poll GET /v1/tasks/{id} or Webhook"]
  E -->|"succeeded"| F["MP4 Video URL + Usage Receipt"]
  E -->|"failed / moderated"| G["100% Automatic Refund"]
```

## Included Node & Parameters (`BeatAPISeedance3VideoNode`)

Category: **`BeatAPI/Seedance 3`**

- **`BeatAPISeedance3VideoNode`** — Generates video on BeatAPI (`POST /v1/videos/tasks`), uploads ComfyUI `IMAGE` tensors via `POST /v1/files`, and returns `video_url` + `task_id`.
- **`BeatAPISeedance3VideoSaver`** — Downloads `video_url` directly into ComfyUI's `output/` folder as a local `.mp4` file (zero external packages) and returns `(file_path, bytes_written)`.

| Input / Output | Direction | Type | Description |
| --- | --- | --- | --- |
| `prompt` | Required | `STRING` | Generation script (up to 5,000 chars). |
| `model` | Required | `ENUM` | Selectable live models: `seedance-2.5`, `seedance-2.5-flash`, `seedance-2`, `seedance-2-fast`. |
| `duration` | Required | `INT` | Clip length in whole seconds (4–30s). |
| `resolution` | Required | `ENUM` | Output tier: `480p`, `720p`, `1080p`, `4K`. |
| `aspect_ratio` | Required | `ENUM` | Aspect ratio (`adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`). |
| `first_frame` / `last_frame` | Optional | `IMAGE` | Local ComfyUI tensors auto-uploaded to BeatAPI `POST /v1/files`. |
| `reference_video_url` / `reference_audio_url` | Optional | `STRING` | Public HTTPS reference media URLs for omni-modal guidance. |
| `custom_model_override` | Optional | `STRING` | Override model slug at runtime (or set `BEATAPI_MODEL` env var) for Day-0 switching. |
| `video_url` / `task_id` | Output | `STRING` | Final watermark-free MP4 URL and BeatAPI task receipt ID. |

## Installation

### Option 1: Git Clone (Recommended)

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/BeatAPI/seedance-3-comfyui.git
cd seedance-3-comfyui
pip install -r requirements.txt
```

Restart ComfyUI and search for **`BeatAPI Seedance 3`** in the node menu.

### Option 2: API Key Configuration

Create a BeatAPI Bearer key at [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys), then either:
1. Export `BEATAPI_API_KEY="sk-your-beatapi-key"` before launching ComfyUI (recommended so keys are never stored inside saved workflow JSONs), **or**
2. Paste the key directly into the node's optional `api_key` widget for quick testing.

## Ready-to-Import ComfyUI Workflows

Drag and drop any JSON file from [`workflows/`](workflows/) directly onto your ComfyUI canvas:

- [`workflows/text-to-video.json`](workflows/text-to-video.json) — Prompt-only video generation outputting `video_url` and `task_id`.
- [`workflows/image-to-video.json`](workflows/image-to-video.json) — `LoadImage` wired into `first_frame` (uploads automatically to `POST /v1/files`).
- [`workflows/reference-to-video.json`](workflows/reference-to-video.json) — Subject/character consistency template ready for multi-modal reference URLs.

## Production Prompt & Workflow Cookbook (Seedance 2.5 / Seedance 3 Watchlist)

Take advantage of ByteDance Seedance 2.5's **two-tier cost workflow** (`seedance-2.5-flash` drafts → `seedance-2.5` final renders) and **audio-only reference support**:

### Recipe 1: Two-Stage Budget Workflow (Save ~38% During Storyboarding)
1. Iterate camera blocking and pacing with `model: "seedance-2.5-flash"`, `resolution: "480p"` (**$0.0597/sec**, ~$0.48 per 8s test).
2. Lock the winning seed and prompt, then promote to `model: "seedance-2.5"`, `resolution: "1080p"` or `"4K"` for final delivery.

### Recipe 2: Audio-Driven Music / Voiceover Video (No Visual Ref Required)
- Unlike models that reject audio-only references, live `seedance-2.5` allows `reference_audios` without an accompanying image or video:
  > *"Cut kinetic neon street choreography and raindrop macro ripples in sync with the percussion transients in `@audio1`. Anamorphic 21:9 framing."*

### Recipe 3: Same-Endpoint Edit & Extend for Long-Form Continuity
- Use `task_type: "edit"` to relight or swap props in an existing take, or `task_type: "extend"` with `aspect_ratio: "adaptive"` to push a 10s hero shot up to a cohesive 20–30s sequence.

## Why Use BeatAPI for Seedance 3?

| Capability | BeatAPI (`seedance-2.5`) | Typical Third-Party Wrappers |
| --- | --- | --- |
| **Verified Pay-As-You-Go Rates** | 480p (seedance-2.5): **$0.0968**/s · 720p (seedance-2.5): **$0.1954**/s · 480p (seedance-2.5-flash): **$0.0597**/s | Often marked up or bundled into expiring credits |
| **Pricing Benchmark** | Direct ByteDance Seedance 2.5 & 2.5 Flash access with transparent per-second pay-as-you-go billing | Opaque credit multipliers |
| **Failed / Moderated Jobs** | **100% automatic refund** to balance | Frequently non-refundable |
| **Idempotency & Retries** | Native `Idempotency-Key` header prevents duplicate charges | Rare or manual |
| **Unified Multi-Model Gateway** | One Bearer key unlocks video, image, audio, and LLM routes on `api.beatapi.io` | Separate keys & schemas per vendor |
| **Zero-Code Day-0 Upgrade** | Override `BEATAPI_MODEL` when next-gen model ID ships | Hardcoded routes require rewrites |

## Verified Live BeatAPI Pricing

| Tier | BeatAPI Rate | Notes |
| --- | --- | --- |
| `480p (seedance-2.5)` | **$0.0968** / second | $0.7745 per 8s clip (no video ref) |
| `720p (seedance-2.5)` | **$0.1954** / second | $1.5633 per 8s clip (no video ref) |
| `480p (seedance-2.5-flash)` | **$0.0597** / second | $0.4777 per 8s clip (fast tier) |
| `720p (seedance-2.5-flash)` | **$0.1284** / second | $1.0273 per 8s clip (fast tier) |

## Live Gateway Contract & Practical Notes

- **Gateway Base URL:** `https://api.beatapi.io`
- **Create Task Endpoint:** `POST /v1/videos/tasks`
- **Task Status Endpoint:** `GET /v1/tasks/{task_id}`
- **Media Upload Endpoint:** `POST /v1/files` (raw binary body + exact `Content-Type` + explicit `Content-Length`)
- **Default Live Model:** `seedance-2.5` (selectable live models: `seedance-2.5`, `seedance-2.5-flash`, `seedance-2`, `seedance-2-fast`)
- Supports up to 4K resolution, 4–30 second clips, and 50 omni-modal reference inputs (30 images + 10 videos + 10 audio tracks).
- Audio-only reference generation is supported (no visual reference required when passing `reference_audios`).
- Supports same-endpoint `task_type: "edit"` and `task_type: "extend"` alongside first/last frame interpolation.
- Switch to `seedance-2.5-flash` for faster drafts at roughly 35–38% lower per-second cost.

## Troubleshooting & HTTP Status Codes

| HTTP Status | Meaning | How to Fix |
| --- | --- | --- |
| `401 Unauthorized` | Missing or invalid `BEATAPI_API_KEY` | Generate or rotate your Bearer key at [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys). |
| `402 Payment Required` | Insufficient USD balance for selected tier | Top up your BeatAPI balance; failed jobs are refunded automatically. |
| `413 / 415` | Upload file exceeds size limit or unsupported MIME | Keep images/audio ≤ 50 MB and videos ≤ 100 MB; send raw bytes with exact `Content-Type` & `Content-Length`. |
| `422 Unprocessable Entity` | Parameter outside live model contract | Verify resolution, aspect ratio, duration, and reference counts against the live model spec. |
| `429 Too Many Requests` | Short-term burst rate limit hit | Respect `Retry-After` and reuse the same `Idempotency-Key` when retrying safely. |
| `status: "failed"` | Upstream render or safety check failed | Inspect `task.error.message`; BeatAPI automatically refunds failed tasks. |

## Frequently Asked Questions (FAQ)

### 1. Is Seedance 3.0 / Seedance 3 officially released yet?
No. ByteDance has not launched a confirmed public `seedance-3` API endpoint yet. Rather than shipping fake placeholders, this ComfyUI custom node pack runs today against BeatAPI’s live **`seedance-2.5`** production route and lets you switch on Day 0 via `BEATAPI_MODEL`.

### 2. How much does it cost to run Seedance 3 via BeatAPI?
Live Seedance 2.5 on BeatAPI: 480p $0.0968/s ($0.77/8s) · 720p $0.1954/s ($1.56/8s); Flash 480p $0.0597/s ($0.48/8s). There is no monthly seat subscription—you only pay for succeeded output seconds.

### 3. How do I switch models when a new Seedance 3 model ID launches?
Set `BEATAPI_MODEL=<new-model-id>` (or pass the `model` parameter directly in your ComfyUI custom node pack). Because BeatAPI normalizes `POST /v1/videos/tasks` and `GET /v1/tasks/{task_id}`, your integration keeps working without rewriting request or polling logic.

### 4. Does this support reference images, videos, audio, and watermark-free output?
Yes. Live `seedance-2.5` accepts up to **30 reference images**, **10 reference videos**, and **10 audio files** (@image1, @video1, @audio1) with resolutions up to **4K** and clean watermark-free MP4 output.

### 5. Do I get charged if a generation fails or hits content moderation?
No. BeatAPI automatically refunds 100% of the task charge when a job ends in `failed` or `canceled` status, and every `POST` request includes an `Idempotency-Key` to prevent duplicate billing on network retries.

### 6. Do I need a local GPU with high VRAM to run these ComfyUI nodes?
No. All inference runs remotely on BeatAPI’s infrastructure. Your ComfyUI machine only converts input `IMAGE` tensors to PNG and uploads them to `POST /v1/files` using Python’s built-in `urllib.request` (zero extra HTTP dependencies).

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

Verifies node registration (`NODE_CLASS_MAPPINGS`), input schema integrity, URL extraction, and all workflow JSON files without making live network calls.

## Related BeatAPI Projects

- **Using Seedance 2.5 in Claude (MCP Guide):** [beatapi.io/blog/how-to-use-seedance-2-5-in-claude](https://beatapi.io/blog/how-to-use-seedance-2-5-in-claude)
- **Seedance 2.5 n8n Video Automation Tutorial:** [beatapi.io/blog/seedance-2-5-n8n-video-automation](https://beatapi.io/blog/seedance-2-5-n8n-video-automation)
- **Seedance 2.5 API Pricing & Guide:** [beatapi.io/blog/seedance-2-5-api-pricing](https://beatapi.io/blog/seedance-2-5-api-pricing) · [beatapi.io/blog/seedance-2-5-guide](https://beatapi.io/blog/seedance-2-5-guide)
- **Live BeatAPI Model Page & Playground:** [beatapi.io/seedance-2.5-api](https://beatapi.io/seedance-2.5-api)
- **Seedance 2.5 Flash API:** [beatapi.io/seedance-2.5-flash-api](https://beatapi.io/seedance-2.5-flash-api)
- **BeatAPI Model Directory:** [beatapi.io/models](https://beatapi.io/models)
- **BeatAPI/awesome-seedance-3-prompts:** [github.com/BeatAPI/awesome-seedance-3-prompts](https://github.com/BeatAPI/awesome-seedance-3-prompts)
- **MCP Server (Claude / Cursor / Glama):** [BeatAPI/seedance-3-mcp](https://github.com/BeatAPI/seedance-3-mcp)
- **n8n Community Node:** [BeatAPI/n8n-nodes-seedance-3](https://github.com/BeatAPI/n8n-nodes-seedance-3)
- **Python / Node.js / cURL Starter Kit:** [BeatAPI/seedance-3-api](https://github.com/BeatAPI/seedance-3-api)
- **BeatAPI CLI & Agent Skill:** [BeatAPI/beatapi-cli](https://github.com/BeatAPI/beatapi-cli) · [BeatAPI/beatapi-skill](https://github.com/BeatAPI/beatapi-skill)

## License

MIT — see [LICENSE](LICENSE).
