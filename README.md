# DRAMA-AI

**Local-first AI drama production** with GitHub as the control plane and a user-owned self-hosted computer for local AI inference and rendering.

## Production profile
| Setting | Value |
|---|---|
| Visual style | Photorealistic cinematic |
| Priority | Character consistency |
| Episode target | 60–90 seconds |
| Output | 9:16 · 1080×1920 · 30 FPS · MP4/H.264 |
| AI inference | Local models; no external AI API in v2 |
| Cost policy | No paid provider, paid fallback or auto-upgrade |

## v2 branch status
This branch adds the local-runner architecture, configuration, preflight diagnostics and a manual self-hosted FFmpeg assembly workflow.

**Important:** local AI story/image/video/TTS/lip-sync models are not installed or hardware-verified yet. The current workflow assembles pre-generated scene clips from the self-hosted computer. Do not interpret the presence of the workflow as proof that full AI generation is ready.

## Start here
1. Read [docs/LOCAL-AI-ARCHITECTURE.md](docs/LOCAL-AI-ARCHITECTURE.md).
2. Prepare a Linux x64 computer and register a GitHub self-hosted runner with labels `self-hosted`, `linux`, `x64`, `drama-ai`.
3. Install Python 3 and FFmpeg.
4. Run `python scripts/check_local_runner.py` on that computer.
5. Put scene clips in `~/drama-ai-assets/<asset_folder>/`; use `scene-01.mp4`, `scene-02.mp4`, etc. Combined duration must be 60–90 seconds.
6. Run **Actions → DRAMA-AI Local AI Runner — Render**.

## Branches
- `ai-drama-studio-v2.0-local`: local-first architecture (this branch).
- `ai-drama-studio-v1.0`: previous Cloudflare Workers AI Free implementation, preserved unchanged.
- `main`: preserved unchanged.

## No-API and cost boundaries
Local inference avoids external AI API calls, but requires a capable computer, storage, electricity and model downloads. GitHub Actions hosted runners are not used for local model inference. GitHub quotas and artifact limits still apply. Model licenses and hardware compatibility must be verified before installation.

## Production blueprint

The approved creative profile and human approval gates are documented in [docs/PRODUCTION-BLUEPRINT.md](docs/PRODUCTION-BLUEPRINT.md). Machine-readable settings are in [config/production-profile.json](config/production-profile.json).

The selected direction is multi-genre, Indonesian, photorealistic cinematic and semi-automated. Script, character bible, storyboard, scene review and final export require human approval. Local AI generation remains pending hardware qualification and model installation.

## Script and storyboard system

The reusable [script/storyboard workflow](docs/SCRIPT-STORYBOARD-SYSTEM.md), [episode script template](docs/templates/EPISODE-SCRIPT-TEMPLATE.md), [episode manifest schema](config/schemas/episode-manifest.schema.json), and [storyboard schema](config/schemas/storyboard.schema.json) define recurring-series continuity and human approval gates. Episodes pin exact approved character bible versions; continuity changes must be proposed and approved.

## Series continuity engine

The [continuity engine guide](docs/CONTINUITY-ENGINE.md) defines versioned series canon, character state and approval-controlled continuity deltas. The local [episode package validator](scripts/validate_episode_package.py) checks approved Character Bible pins, series revision, storyboard shot continuity and exact runtime before production.

Run the validator on a compatible local machine with Python 3:

```bash
python scripts/validate_episode_package.py --manifest episode-manifest.json --storyboard storyboard.json --continuity series-continuity.json --characters-dir characters
```

The manual **DRAMA-AI Episode Preflight — Local Runner** workflow expects those three JSON files and a `characters/` directory inside `~/drama-ai-assets/<asset_folder>/`. The validator is metadata preflight only; visual identity still requires human review.

## Scene production engine

The [scene production engine guide](docs/SCENE-PRODUCTION-ENGINE.md) defines storyboard-to-shot jobs, asset provenance, local backend adapters and human review gates. The [scene job schema](config/schemas/scene-job.schema.json) and [batch schema](config/schemas/scene-job-batch.schema.json) define the machine-readable contract. The [scene batch validator](scripts/validate_scene_batch.py) checks storyboard coverage, pinned revisions, job metadata and local reference files.

Run locally with Python 3:

```bash
python scripts/validate_scene_batch.py --batch scene-jobs/scene-jobs.json --package-root . --manifest episode-manifest.json --storyboard storyboard.json --continuity series-continuity.json
```

The manual **DRAMA-AI Scene Batch Preflight — Local Runner** workflow runs the same checks on the self-hosted runner. This is package validation, not AI scene generation. No generative backend is installed or enabled in this branch yet.

## Android production workspace

The [Android Production Workspace guide](docs/ANDROID-PRODUCTION-WORKSPACE.md) explains how to create an episode package from an Android phone using **Actions → DRAMA-AI Android Workspace Builder**. The workflow creates a downloadable ZIP containing draft metadata and folders for script, characters, storyboard, continuity, scene jobs, assets and reviews.

The [workspace generator](scripts/create_episode_workspace.py) is metadata-only. It does not generate AI images/video, invoke external APIs, or require a self-hosted GPU runner. All generated package statuses start as DRAFT/PENDING and must pass the existing approval and validation process.

## Character Reference Manager

The [Character Reference Manager guide](docs/CHARACTER-REFERENCE-MANAGER.md) defines immutable character IDs, versioned Character Bibles, canonical visual reference views, provenance and approval rules. Use [the Character Bible JSON template](config/templates/character-bible.example.json) for new characters.

Run the [character library validator](scripts/validate_character_library.py) with Python 3:

```bash
python3 scripts/validate_character_library.py --characters-dir assets/characters --package-root .
```

The manual **DRAMA-AI Character Library Preflight** workflow checks committed character metadata and reference files on a GitHub-hosted runner. It does not generate images or guarantee visual consistency. The Android workspace builder now includes a draft `CHAR-001/bible.json` scaffold and an empty references folder.

## Visual consistency QC

The [Visual Consistency QC guide](docs/VISUAL-CONSISTENCY-QC.md) defines the per-shot human review gate for face identity, hair, skin tone, proportions, wardrobe, props, anatomy, framing, lighting and shot-to-shot continuity. Start with [the QC report template](config/templates/visual-qc-report.example.json); validate the report and output checksums with [the Visual QC validator](scripts/validate_visual_qc.py).

Run locally with Python 3:

```bash
python3 scripts/validate_visual_qc.py --report reviews/visual-qc-report.json --package-root . --manifest episode-manifest.json --storyboard storyboard.json
```

The manual **DRAMA-AI Visual QC Preflight** workflow runs this metadata and asset-integrity check on the self-hosted runner. The **DRAMA-AI Visual QC Validator Tests** workflow runs Python syntax checks, JSON parsing and smoke tests on a GitHub-hosted runner. It does not perform AI face matching or automated visual similarity. Human comparison against canonical references remains mandatory until a licensed local vision model is explicitly installed and tested.

## Character Identity Lock

The [Character Identity Lock guide](docs/CHARACTER-IDENTITY-LOCK.md) defines version-specific identity fingerprints for approved Character Bibles. Use [the lock utility](scripts/character_identity_lock.py) to create a lock once per approved Bible version and verify that locked physical identity fields, wardrobe, continuity invariants and canonical reference assets have not drifted.

Create a lock only after human approval and verified reference checksums:

```bash
python3 scripts/character_identity_lock.py --create --bible assets/characters/CHAR-001/bible.json --package-root . --lock assets/characters/CHAR-001/identity-locks/0.1.0.json
```

Verify before production:

```bash
python3 scripts/character_identity_lock.py --verify --bible assets/characters/CHAR-001/bible.json --package-root . --lock assets/characters/CHAR-001/identity-locks/0.1.0.json
```

The **DRAMA-AI Identity Lock Tests** workflow runs smoke tests on a GitHub-hosted runner. A lock is a tamper-evident integrity record, not a digital signature or automatic face-matching system. Changes require a newly approved Bible version and a new lock; existing version locks are never overwritten by the utility.

## Character Creation Studio

The [Character Creation Studio guide](docs/CHARACTER-CREATION-STUDIO.md) defines a structured, Android-friendly workflow for original character design. Start from [the creation brief schema](config/schemas/character-creation-brief.schema.json) and [blank brief template](config/templates/character-creation-brief.example.json). The package generator creates a draft brief, draft Character Bible, six reference-view folders, review notes and a checklist.

Run locally with Python 3:

\`\`\`bash
python3 scripts/create_character_package.py --character-id CHAR-001 --name "TBD" --output character-package
python3 scripts/validate_character_brief.py --brief character-package/character-creation-brief.json
\`\`\`

From Android, use **Actions → DRAMA-AI Character Creation Studio → Run workflow**, then download the \`drama-ai-character-package\` artifact. The workflow uses GitHub-hosted compute only for scaffolding and metadata tests. It does not generate character images or use AI APIs. Rights/provenance must be documented; UNKNOWN or permission-pending references cannot pass the APPROVED brief gate.
