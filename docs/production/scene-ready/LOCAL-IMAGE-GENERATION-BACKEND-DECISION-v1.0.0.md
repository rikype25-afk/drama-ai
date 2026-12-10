# THE SILENT PATIENT — Local Image Generation Backend Decision

- Document version: 1.0.0
- Status: PROVISIONAL ARCHITECTURE DECISION
- Date: 2026-12-10
- Scope: character consistency test image generation
- Cost policy: no new spending; no paid API; no paid GPU runner

## 1. Decision

Adopt **ComfyUI as the preferred candidate local image-generation backend**, subject to hardware qualification and model-license review.

Keep GitHub Actions as the control plane for repository validation, workflow orchestration, logs and artifact handoff. Actual image inference must run on a compatible user-controlled local computer through the existing self-hosted runner architecture.

This is a provisional backend choice, not an installation or a claim that image generation is operational.

## 2. Why this architecture

The existing branch already contains:
- `.github/workflows/local-ai-render.yml`, which targets a self-hosted Linux x64 runner labelled `drama-ai`.
- `docs/LOCAL-AI-ARCHITECTURE.md`, which defines GitHub as control plane and user-owned hardware as the inference host.
- `docs/SCENE-PRODUCTION-ENGINE.md`, which defines a backend adapter contract and prohibits implicit model downloads, paid API fallback and silent provider switching.
- `scripts/check_local_runner.py`, which performs basic read-only prerequisite diagnostics.

The current Android phone is a control/review device, not a qualified local diffusion host. The user's future computer specifications are not yet known. Do not assume CPU, RAM, GPU, VRAM, OS, storage or compatibility.

Standard GitHub-hosted runners are intended for ordinary CI workloads and are not a dependable free GPU inference environment. GitHub documents GPU-powered larger runners as a separate capability with plan and billing constraints. This project must not select a paid GPU runner under its current no-new-spending policy.

## 3. Backend comparison

| Candidate | Role | Decision |
|---|---|---|
| ComfyUI local | Node-based local image-generation runtime with reusable workflows and local API | PREFERRED CANDIDATE; hardware and model not yet qualified |
| Diffusers local | Python library for direct model pipelines and custom integration | ALTERNATIVE if a later adapter needs code-first control |
| GitHub standard-hosted runner | Lightweight CI, validation and package operations | KEEP for orchestration; do not depend on it for image inference |
| GitHub GPU larger runner | Managed GPU inference | EXCLUDED under current no-new-spending constraint |
| Android-only on-device inference | Phone-local image generation | NOT SELECTED; current phone is not qualified and no compatible pipeline has been tested |

ComfyUI is a runtime/workflow engine, not a model. A separate checkpoint/model, VAE, text encoder and compatible runtime dependencies may be required depending on the chosen workflow.

## 4. Target topology

1. Android: edit project documents, start approved GitHub workflows, inspect artifacts and submit review decisions.
2. GitHub: versioned source, branch protection, preflight validation, job metadata and workflow history.
3. Future local computer: self-hosted runner and ComfyUI process.
4. Local storage: pinned model files, canonical references and generated test outputs; large binary files stay outside Git.
5. Visual QC: human comparison against the approved master references; checksum/provenance validation in the repository.
6. Episode assembly: existing FFmpeg path only after clips exist and pass review.

The local ComfyUI service must not be exposed publicly. Prefer loopback/local network access, authenticated runner execution, and trusted workflow dispatch only. Never place model weights, personal media or credentials in Git history.

## 5. Hardware qualification gate

Before selecting or downloading any model, record:
- Operating system and version.
- CPU model and architecture.
- Installed RAM and available RAM.
- GPU model, driver and VRAM.
- Available disk space for runtime, model weights, cache and outputs.
- Python version and compatible PyTorch build.
- Whether the runner can stay online during a test render.

Then run a small representative benchmark. Record peak VRAM/RAM, generation time, output dimensions, errors and thermal/power behaviour. Do not use generic minimum requirements as proof of compatibility.

If no compatible GPU exists, stop before model download. Do not automatically fall back to a paid cloud API or runner. A CPU-only experiment may be considered separately only if the user explicitly accepts potentially very slow performance and the selected model supports it.

## 6. Model selection and licensing gate

Only after hardware passes:
1. Shortlist a model suitable for realistic character references and the available VRAM.
2. Verify the exact model card, license, permitted commercial use, attribution obligations, redistribution restrictions and any gated access terms.
3. Pin exact model file revisions and hashes.
4. Record the ComfyUI commit/version, node versions, workflow JSON and runtime dependencies.
5. Download explicitly, not during a production workflow.
6. Run one neutral portrait test per character before two-character shots.
7. Human-review outputs before using them in any production scene.

No model name, checkpoint, version, generation quality, commercial permission or performance is approved by this decision document.

## 7. Character consistency integration

The first integration target is the existing five-case matrix:
- SCT-001 — Siwan close-up.
- SCT-002 — Han Seo-yun close-up.
- SCT-003 — two-character medium shot.
- SCT-004 — three-quarter view and restrained expressions.
- SCT-005 — full-body reference.

Use the pinned Bible versions and canonical master reference IDs from the test matrix. Record prompts, workflow version, model hash, seed where supported, dimensions, output path and SHA-256. A seed is provenance information, not a guarantee of identical identity.

All visual approvals remain human decisions. The existing Visual QC validator checks report structure, files, hashes and pinned character versions; it does not determine face similarity.

## 8. Current status

| Item | Status |
|---|---|
| Architecture direction | DECIDED PROVISIONALLY |
| ComfyUI installed | NO |
| Local image model selected | NO |
| Model license reviewed | NO |
| Target computer qualified | NO |
| Backend adapter implemented | NO |
| SCT outputs generated | NO |
| Human visual QC | NOT RUN |

Overall backend status: **BLOCKED — WAITING FOR TARGET COMPUTER SPECIFICATIONS**.

## 9. Next actionable gate

When a compatible computer is available, first complete a hardware inventory and read-only runner preflight. Do not install ComfyUI or download model weights until the actual machine's specifications are known and the owner approves the selected model and license.
