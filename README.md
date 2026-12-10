# DRAMA-AI

**Free-only AI drama production**, orchestrated by GitHub Actions. Highest priority: consistent character identity across scenes.

## Production profile
| Setting | Value |
|---|---|
| Visual style | Photorealistic cinematic |
| Priority | Character consistency |
| Production | AI story + reference-guided scene images + FFmpeg motion |
| Episode target | 60–90 seconds |
| Output | 9:16 · 1080×1920 · 30 FPS · MP4/H.264 |
| Cost policy | Free-only, no paid fallback |

## Implemented
- [x] Free-only provider allow-list and no-paid-fallback policy
- [x] Story/scene generation using Cloudflare Workers AI Free
- [x] Character reference portrait + img2img scene generation
- [x] FFmpeg pan/zoom motion clips and final vertical episode render
- [x] Manual GitHub Actions workflow and artifact upload
- [ ] Verified Indonesian TTS
- [ ] Generative AI video and lip-sync

**Important:** the GitHub-only pipeline animates generated still images with FFmpeg. It does not create true AI video motion or lip-sync. No automatic Indonesian TTS API is enabled. Reference-guided img2img improves identity consistency but cannot guarantee identical faces. Human review remains required.

## Free API policy
Selected provider: Cloudflare Workers AI **Workers Free plan only**.
- Text: `@cf/zai-org/glm-4.7-flash`
- Image: `@cf/runwayml/stable-diffusion-v1-5-img2img`
- Daily free allocation: 10,000 Neurons.
- If quota is exhausted or the API denies a request, the workflow stops. It never switches providers or asks to upgrade.
- Keep the Cloudflare account on Workers Free. The GitHub acknowledgement secret is a safety gate, not a billing-plan detector.

## Required GitHub Actions Secrets
- `CLOUDFLARE_ACCOUNT_ID`
- `CLOUDFLARE_API_TOKEN` (Workers AI Read/Write only)
- `DRAMA_AI_FREE_PLAN_ACK` = `I_CONFIRM_CLOUDFLARE_FREE_PLAN`

## Run
1. Confirm the Cloudflare account is on Workers Free.
2. Add the three secrets under **Settings → Secrets and variables → Actions**.
3. Open **Actions → DRAMA-AI Free AI Episode → Run workflow**.
4. Enter an episode idea and the main character's identity description.
5. Download the generated MP4 and source assets artifact.

Details: [docs/FREE-API-STRATEGY.md](docs/FREE-API-STRATEGY.md) · [docs/AI-PIPELINE.md](docs/AI-PIPELINE.md)

The legacy editor is preserved in `src/editor.py` and `render.yml` on this branch.
