# DRAMA-AI — Free API Strategy (v1.1)

## Locked requirements
- Infrastructure: GitHub Actions on the existing public repository.
- Priority: character consistency across all scenes.
- Cost policy: **free-only**. No paid provider, no paid fallback, no auto-upgrade.
- Episode target: 60–90 seconds, vertical 1080×1920, 30 FPS.

## Selected API
### Cloudflare Workers AI — Free plan only
- Text/story model: `@cf/zai-org/glm-4.7-flash`. Cloudflare lists this among models available on Workers Free.
- Image model: `@cf/runwayml/stable-diffusion-v1-5-img2img`. Cloudflare hosts this model; its model page currently lists $0.00 per step and supports a reference image input. The free account still has a shared daily AI allocation.
- Free allocation: 10,000 Neurons/day. The free allocation resets daily. When the limit is reached, requests return a limit error; the system must stop, not upgrade.
- Only the exact model IDs above are allow-listed. No third-party model routing or automatic provider switching.

Official references:
- https://developers.cloudflare.com/workers-ai/platform/pricing/
- https://developers.cloudflare.com/workers-ai/models/
- https://developers.cloudflare.com/workers-ai/models/stable-diffusion-v1-5-img2img/
- https://developers.cloudflare.com/workers-ai/configuration/open-ai-compatibility/

## Character consistency strategy
1. Generate one neutral character identity reference portrait.
2. Store the portrait as `generated/images/character-reference.png`.
3. Pass the same reference image to every scene's image-to-image request.
4. Repeat a locked character bible in every scene prompt.
5. Use fixed, deterministic seeds per scene and a moderate img2img strength.
6. Preserve generated reference, scene stills, and episode JSON in the artifact for review.

This improves continuity but does not guarantee pixel-identical faces. Human review is still required. The selected SD 1.5 img2img model is beta; outputs may vary.

## What this GitHub-only version can and cannot do
- Story and scene planning: automated through the selected free text model.
- Character reference and scene stills: automated through the selected free image model.
- Motion: generated with FFmpeg pan/zoom from scene stills. This is image animation, **not generative AI video**.
- Voice: not automated. Add a manually produced `voice.wav` in a later render run.
- Lip-sync: not included. No verified free hosted GPU API is approved for this GitHub-only setup.
- True text-to-video/image-to-video generation: not included in this free-only GitHub runner design.

## Why no TTS API is selected
The current Cloudflare catalog lists MeloTTS with a planned deprecation date of 2026-11-20 and a language parameter whose published examples do not establish Indonesian support. It is therefore excluded rather than treated as a dependable Indonesian voice API.
No paid voice provider is called.

## GitHub Secrets required
Add these repository Actions secrets:
- `CLOUDFLARE_ACCOUNT_ID`
- `CLOUDFLARE_API_TOKEN` — scoped to Workers AI Read/Write only.
- `DRAMA_AI_FREE_PLAN_ACK` — exact value: `I_CONFIRM_CLOUDFLARE_FREE_PLAN`

**Important:** keep the Cloudflare account on the Workers Free plan. The acknowledgement secret is a deliberate safety gate, not a remote billing-plan verification. If the account is switched to Workers Paid, usage above the free allocation can be billed. Do not upgrade, add paid credits, or enable paid models. On the Free plan, daily quota exhaustion should stop generation.

## Run
1. Confirm the Cloudflare account is on Workers Free.
2. Create the three GitHub Actions secrets above.
3. Open Actions → **DRAMA-AI Free AI Episode** → Run workflow.
4. Enter a story idea and a precise character identity description.
5. Download the artifact after the run succeeds.

## Failure policy
- HTTP 429 / daily quota reached: stop; wait for reset.
- HTTP 402/403 / model unavailable: stop; do not upgrade.
- Missing credentials or acknowledgement: stop before API calls.
- No automatic fallback to another provider or paid model.
- GitHub Actions standard runners are free for public repositories; storage and usage policies can change, so retain artifacts only as needed.
