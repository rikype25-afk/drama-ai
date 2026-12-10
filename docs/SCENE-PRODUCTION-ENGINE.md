# DRAMA-AI — Scene Production Engine

## Mission

Turn an approved storyboard into a deterministic scene production package. The engine separates creative intent, asset provenance, model execution and final rendering so local AI backends can be added without changing the episode format.

## Architecture

1. **Storyboard importer** — reads approved storyboard shots and their pinned character Bible versions.
2. **Scene planner** — creates one scene job per approved shot, with duration, framing, action, dialogue and continuity constraints.
3. **Asset registry** — resolves canonical character references, location references, props and approved source assets.
4. **Backend adapter** — optional local model or procedural renderer implementing the adapter contract.
5. **Output inspector** — verifies generated files, metadata, duration and checksums.
6. **Human review gate** — records visual identity and creative approval before edit assembly.
7. **Episode assembler** — hands approved scene clips to the existing FFmpeg finishing pipeline.

## Scene package layout

```text
episode-package/
  episode-manifest.json
  storyboard.json
  series-continuity.json
  characters/
    CHAR-001.json
  scene-jobs/
    scene-jobs.json
  assets/
    references/
    locations/
    props/
  generated/
    SHOT-001/
      output.mp4
      output.json
  reviews/
    scene-review.json
```

Large media and model weights stay outside Git. Keep the package on the self-hosted runner or approved local storage.

## Backend adapter contract

Each backend adapter must expose:
- `validate(job, environment)`: verify model files, dependencies, device support, required references and settings.
- `estimate(job, environment)`: estimate runtime, memory, storage and frame count from a small representative test.
- `generate(job, output_dir)`: execute the configured local model or deterministic renderer.
- `inspect(job, output_dir)`: verify output presence, decodability, duration and dimensions.
- `manifest(job, output_dir)`: write machine-readable provenance, adapter/model versions, source IDs, settings and SHA-256 checksums.

Adapters must not download models implicitly, access external paid APIs, silently switch providers, or upgrade dependencies. Model acquisition and licensing review are separate, explicit steps.

## Shot job states

`DRAFT → READY → QUEUED → RUNNING → GENERATED → REVIEW_REQUIRED → APPROVED`

Failure states: `BLOCKED`, `FAILED`, `REJECTED`, `REVISION_REQUIRED`.

Only shots with an approved storyboard and valid pinned character references can enter READY. Only APPROVED scene clips can enter final episode assembly.

## Continuity and provenance

- Every job pins `episode_id`, `shot_id`, storyboard version, series continuity revision and character Bible versions.
- Preserve canonical reference IDs and their asset paths.
- Record seed/settings when the backend supports them; do not imply seeds guarantee identity.
- Keep source image/model license and provenance.
- Every regeneration creates a new output version; never overwrite an approved output.
- Human visual review is mandatory for face, costume, anatomy, props, lighting and shot-to-shot continuity.

## Resource and safety controls

- Local CPU-only execution is the compatibility baseline; GPU is optional and must be detected.
- Run a representative single-shot test before queueing a full episode.
- Set explicit per-job timeout, maximum retries and disk budget.
- No automatic model downloads, external API fallback, paid service or automatic upgrade.
- Do not run untrusted workflow code on a self-hosted machine. Restrict runner access to trusted repository collaborators and approved branches.
- Do not place secrets or personal media in Git.

## Current implementation boundary

The repository now defines the scene job schema, package validator and adapter interface. No local image/video generation model is installed or selected yet. The adapter interface is not itself a generative model. Until a compatible local backend passes hardware, license and smoke tests, scene generation remains NOT READY. Existing FFmpeg assembly only combines clips that already exist.
