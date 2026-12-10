# DRAMA-AI v2.0 — GitHub + Local AI Runner

## Status

Architecture decision: **GitHub control plane + user-owned self-hosted runner**.
This branch is an isolated v2 foundation. The previous Cloudflare/API implementation remains on `ai-drama-studio-v1.0`.

The local-first target has no external AI inference API, no paid provider, no paid fallback, and no automatic upgrade. GitHub Actions schedules and records work; a computer owned or controlled by the user performs local inference and rendering.

## System topology

1. **GitHub control plane** — source code, versioned configuration, workflow dispatch, logs and release history.
2. **Self-hosted runner** — a Linux computer registered with GitHub Actions using labels `self-hosted, linux, x64, drama-ai`.
3. **Local model runtime** — optional local LLM, image generation, image/video generation, TTS and lip-sync models. Model files remain on the runner's local storage.
4. **Media pipeline** — FFmpeg for assembly/encoding; Python/OpenCV for diagnostics and quality control.
5. **Human approval** — review character identity, scene continuity, dialogue, audio and final export before publication.

## Important distinction: no API is not no compute

Local inference avoids per-request AI API calls, but still requires capable hardware, disk space, model downloads during setup, electricity and time. GitHub-hosted runners are not a substitute for a user's GPU computer. A self-hosted runner is the user's own machine connected to GitHub Actions; it is not a free cloud GPU.

The current user device is Android-only. Therefore, this branch can be prepared and reviewed from a phone, but full local image/video model execution must wait until a compatible computer is available.

## Staged implementation

### Stage A — repository foundation (this branch)
- Versioned local runner configuration.
- Self-hosted runner preflight diagnostics.
- Manual workflow restricted to the self-hosted runner labels.
- Local asset handoff and FFmpeg assembly path.
- No AI API credentials or network inference calls.

### Stage B — hardware qualification
Before selecting models, collect OS, CPU, RAM, GPU model, VRAM and available storage. Run a short benchmark. Do not promise a model is compatible until it passes on the actual machine.

### Stage C — local model installation
Select and pin model versions only after hardware qualification. Candidate families:
- Local LLM: a runtime such as Ollama or llama.cpp, sized to available RAM/VRAM.
- Image generation: Stable Diffusion through a locally hosted UI/runtime such as ComfyUI or Diffusers.
- Video generation: only a model that fits the machine's VRAM and license requirements; image animation may be a lower-cost interim path.
- Indonesian TTS: verify language quality, offline operation and license before adoption.
- Lip-sync: install only after GPU and dependency compatibility are proven.

These are candidates, not installed or verified components. Model licenses, commercial-use restrictions, disk needs and hardware requirements must be checked before use.

### Stage D — production integration
Each local engine gets a separate adapter with validate, estimate, render, inspect and manifest operations. The story bible and character reference assets are locked before multi-shot generation. Render a short test scene first, inspect it, then scale to the full 60–90 second episode.

### Stage E — quality control and delivery
- Character face, hair, skin tone, costume and accessories continuity.
- Scene/story continuity, anatomy and artifact review.
- Audio intelligibility and synchronization.
- MP4 decode, 1080×1920, 30 FPS, duration and audio-stream checks.
- Contact sheet, logs and machine-readable QC report.
- Human approval before publication.

## Self-hosted runner setup

On the computer that will perform local rendering:

1. Install Git and FFmpeg, including `ffprobe`.
2. In GitHub, open **Settings → Actions → Runners → New self-hosted runner**.
3. Follow GitHub's instructions for the computer's operating system.
4. Add the custom label `drama-ai` and ensure the runner also has `self-hosted`, `linux`, and `x64`.
5. Keep the runner service stopped when it is not needed, and do not expose it to untrusted repositories or pull requests.
6. Check out this branch and run `python scripts/check_local_runner.py`.

Never place model files, personal media, tokens or credentials in Git history. The runner should process trusted workflow runs only. Use GitHub Actions secrets only if a future, explicitly approved integration actually requires them; this no-API architecture does not need AI provider secrets.

## Local asset handoff workflow

The manual workflow expects an asset folder under `~/drama-ai-assets/<asset_folder>`. The folder name must contain only letters, numbers, underscore or hyphen. Add scene clips named `scene-01.mp4`, `scene-02.mp4`, etc. Their combined duration must be 60–90 seconds. Optional audio files: `voice.wav` and `music.mp3`.

This first workflow is a **local render/assembly path**, not a claim that local AI generation is already installed. AI scene generation is intentionally gated until the computer's hardware is known and tested.

## Current capability status

| Capability | Status |
|---|---|
| GitHub branch and config | Implemented in this branch |
| Self-hosted runner preflight | Implemented; not yet run on user's computer |
| Local FFmpeg assembly workflow | Implemented; not yet run |
| Local story model | Planned; not installed |
| Local photorealistic image generation | Planned; not installed |
| True AI video generation | Planned; not installed |
| Indonesian offline TTS | Planned; not verified |
| Lip-sync | Planned; not installed |
| Character consistency QA | Human review required; automated QA planned |

## Cost and privacy rules

- No external AI inference API in this branch.
- No paid provider, paid runner or automatic fallback.
- GitHub usage is still subject to GitHub plan quotas and policies.
- Local model downloads require storage and an initial network connection; inference can be offline after the required files are installed.
- Never claim zero operating cost: hardware, electricity, storage and GitHub usage have real limits.
