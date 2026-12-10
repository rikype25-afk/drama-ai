# DRAMA-AI — Android Production Workspace

## Purpose

Provide an Android-friendly way to create, download, edit and organize episode packages while the project has no local AI computer. Android is the control and review device; it is not treated as a video-generation GPU.

## Current capabilities

- Create a structured episode package through GitHub Actions.
- Download the package as a ZIP artifact from the Actions run.
- Edit JSON and Markdown files with Android-compatible file or code editors.
- Upload approved character references and other assets through GitHub or transfer them to a future local runner.
- Keep story, character canon, storyboard and scene-job metadata portable.

## Create a workspace from Android

1. Open the repository and select branch ai-drama-studio-v2.0-local.
2. Open Actions.
3. Select DRAMA-AI Android Workspace Builder and choose Run workflow.
4. Enter a Series ID such as SERIES-001, an Episode ID such as EP-001, the episode title and genre.
5. Start the workflow. It creates only a metadata/template package; it does not call an AI API or generate images/video.
6. Open the completed run, download the drama-ai-episode-workspace artifact, and extract it on Android.

## Package lifecycle

DRAFT → SCRIPT_REVIEW → SCRIPT_APPROVED → STORYBOARD_REVIEW → STORYBOARD_APPROVED → PRODUCTION → SCENE_REVIEW → FINAL_REVIEW → APPROVED

Never skip approvals to make the validator pass. The initial workspace intentionally starts in DRAFT with pending approvals and placeholder content.

## Android editing recommendations

Use a trusted Android text/code editor that preserves UTF-8 and JSON punctuation. Edit JSON carefully; do not add comments inside JSON files. Keep filenames and folder paths unchanged. Store large reference images outside Git when practical, then include them in the episode package or transfer them to the future local runner.

## Validation and limitations

The builder runs on a GitHub-hosted runner only for lightweight file creation and ZIP packaging. It does not perform AI inference, GPU rendering, or FFmpeg video generation. GitHub Actions usage is subject to the account's current included minutes and artifact limits; no paid upgrade or billing fallback is configured.

The package must pass the existing episode and scene-batch validators after required fields, approvals and assets have been completed. Visual identity and story quality still require human review.
