# Seedance 3 ComfyUI Custom Nodes (by BeatAPI)

[![Powered by BeatAPI](https://img.shields.io/badge/Powered%20by-BeatAPI-1258ff?style=flat-square)](https://beatapi.io/seedance-2.5-api)
[![ComfyUI Custom Nodes](https://img.shields.io/badge/ComfyUI-Custom%20Nodes-10b981?style=flat-square)](https://github.com/BeatAPI/seedance-3-comfyui)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

> **Watchlist Notice:** ByteDance has not published a public Seedance 3.0 API yet. This repository does not fabricate Seedance 3 specs or pricing: it ships production-tested integrations targeting BeatAPI’s live **Seedance 2.5** (`seedance-2.5`) and **Seedance 2.5 Flash** (`seedance-2.5-flash`) endpoints today, with a configurable `BEATAPI_MODEL` override ready for Day-0 switching when Seedance 3 launches.

Run **BeatAPI's Seedance 3 workflow** (`seedance-2.5`) inside ComfyUI with zero local GPU VRAM requirements. Local `IMAGE` tensors are uploaded automatically through BeatAPI `POST /v1/files`.

## Installation

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/BeatAPI/seedance-3-comfyui.git
cd seedance-3-comfyui
pip install -r requirements.txt
```

Set `BEATAPI_API_KEY` in your environment (or paste your key directly into the node's `api_key` field). Create a key at [beatapi.io/dashboard/api-keys](https://beatapi.io/dashboard/api-keys).

## Verified Live BeatAPI Pricing

| Tier | BeatAPI Rate | Notes |
| --- | --- | --- |
| `480p (seedance-2.5)` | **$0.0968** / second | $0.7745 per 8s clip (no video ref) |
| `720p (seedance-2.5)` | **$0.1954** / second | $1.5633 per 8s clip (no video ref) |
| `480p (seedance-2.5-flash)` | **$0.0597** / second | $0.4777 per 8s clip (fast tier) |
| `720p (seedance-2.5-flash)` | **$0.1284** / second | $1.0273 per 8s clip (fast tier) |

## Related BeatAPI Projects

- **Live BeatAPI Model Page:** [beatapi.io/seedance-2.5-api](https://beatapi.io/seedance-2.5-api)
- **Seedance 2.5 Flash API:** [beatapi.io/seedance-2.5-flash-api](https://beatapi.io/seedance-2.5-flash-api)
- **BeatAPI Model Directory:** [beatapi.io/models](https://beatapi.io/models)
- **BeatAPI/awesome-seedance-3-prompts:** [github.com/BeatAPI/awesome-seedance-3-prompts](https://github.com/BeatAPI/awesome-seedance-3-prompts)
- **MCP Server (Claude / Cursor / Glama):** [BeatAPI/seedance-3-mcp](https://github.com/BeatAPI/seedance-3-mcp)
- **n8n Community Node:** [BeatAPI/n8n-nodes-seedance-3](https://github.com/BeatAPI/n8n-nodes-seedance-3)
- **Python / Node / cURL Starter Kit:** [BeatAPI/seedance-3-api](https://github.com/BeatAPI/seedance-3-api)
- **BeatAPI CLI & SDK:** [BeatAPI/beatapi-cli](https://github.com/BeatAPI/beatapi-cli) · [BeatAPI/beatapi-skill](https://github.com/BeatAPI/beatapi-skill)

## License

MIT — see [LICENSE](LICENSE).
