# DRAMA-AI — Production Pipeline

## Locked production profile
- Photorealistic cinematic drama; character consistency is the highest visual priority.
- 60–90 seconds per episode; vertical 9:16; 1080×1920; 30 FPS; MP4/H.264.
- GitHub Actions orchestrates story generation, image generation, FFmpeg motion and final rendering.
- Free-only provider policy. No paid provider, automatic fallback, or auto-upgrade.

## Implemented free workflow
Use **Actions → DRAMA-AI Free AI Episode → Run workflow**.
Required inputs:
- Episode idea
- Character identity description (face, apparent age, hairstyle, hair color, skin tone, clothes, accessories)

The workflow uses:
1. Cloudflare Workers AI Free text model `@cf/zai-org/glm-4.7-flash` to create six scene beats and prompts.
2. Cloudflare-hosted Stable Diffusion img2img `@cf/runwayml/stable-diffusion-v1-5-img2img` to create one character reference and scene images based on that same reference.
3. FFmpeg pan/zoom motion from the six generated still images.
4. Existing renderer to assemble a 60–90 second 1080×1920 MP4 and upload the episode plus source assets as a seven-day artifact.

## Character consistency design
- Generate a neutral character reference portrait once.
- Reuse the exact same reference image as img2img input for all scene images.
- Repeat the same identity bible in each prompt and use deterministic seeds.
- Retain the reference, scene stills and scene JSON for visual review.
- This method improves visual continuity but cannot guarantee identical faces in every generated frame. Human QC remains required.

## Capability boundaries
This GitHub-only implementation does **not** generate true AI video. Scene motion is a Ken Burns-style FFmpeg animation from still images.
- Automatic Indonesian TTS: not enabled.
- Lip-sync: not enabled.
- True image-to-video/text-to-video: not enabled.
- Add a manually created `voice.wav` or `music.mp3` to the existing release-based render workflow if desired.

MeloTTS is intentionally excluded: Cloudflare currently lists a planned deprecation date of 2026-11-20, and its published model page does not establish Indonesian language support.

## Secrets
Create GitHub Actions secrets:
- `CLOUDFLARE_ACCOUNT_ID`
- `CLOUDFLARE_API_TOKEN` — scope to Workers AI Read/Write only.
- `DRAMA_AI_FREE_PLAN_ACK` — exact value `I_CONFIRM_CLOUDFLARE_FREE_PLAN`.

The Cloudflare account must remain on **Workers Free**. The acknowledgement secret is a deliberate operator gate, not an automatic billing-plan check. On the Free plan, the 10,000-Neuron daily allocation resets each day; quota exhaustion must stop the run. Never upgrade, add prepaid credits, or use a paid model.

## Failure policy
- Missing secrets or free-plan acknowledgement: stop before any API request.
- HTTP 429: stop and wait for the free daily allocation to reset.
- HTTP 402/403 or unavailable model: stop. Do not upgrade or switch providers.
- No paid fallback or alternative provider is configured.
- Never commit API keys to the repository.

## Existing release renderer
The older release-based renderer remains available as **RIKYPEE AI Drama Production** for pre-generated `scene-*.mp4` clips and optional `voice.wav`, `music.mp3`, and `subtitles.srt`.
