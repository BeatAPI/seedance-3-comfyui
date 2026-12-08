# Changelog

All notable changes to **BeatAPI/seedance-3-comfyui** are documented in this file.

## [1.1.0] - 2026-12-08

### Added
- Custom vector hero banner (`assets/banner.svg`) and model-specific production Prompt & Workflow Cookbook.
- Community standards suite (`CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`).
- New `VideoSaver` ComfyUI node for automatic local MP4 downloads plus updated end-to-end `workflows/*.json`.

## [1.0.0] - 2026-12-08

### Added
- Initial release integrating **Seedance 3.0 / Seedance 3** (default live BeatAPI route `seedance-2.5`) against `POST https://api.beatapi.io/v1/videos/tasks`, `GET /v1/tasks/{task_id}`, and `POST /v1/files`.
- Automated GitHub Actions CI (`.github/workflows/ci.yml`) validating build and test suite on every push.
