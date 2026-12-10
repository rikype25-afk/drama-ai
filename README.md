# DRAMA-AI

**Free-first AI drama production**, orchestrated by GitHub Actions. Priority: consistent character identity across scenes.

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
- [x] Story/scene generation using Cloudflare Workers AI Free model
- [x] Character reference image + img2img scene generation
- [x] FFmpeg image pan/zoom clips and final vertical episode render
- [x] GitHub Actions manual workflow
- [x] Render validation and artifact upload
- [ ] Verified Indonesian TTS
- [ ] Generative AI video and lip-sync

**Important:** the current GitHub-only pipeline animates generated still images with FFmpeg. It does not create true AI video motion or lip-sync. No free Indonesian TTS API has been approved. Generated scene images use the same reference portrait to improve identity consistency, but exact face continuity is not guaranteed.

## Free API policy
Selected provider: Cloudflare Workers AI **Workers Free plan only**.
- Text: `@cf/zai-org/glm-4.7-flash`
- Image: `@cf/runwayml/stable-diffusion-v1-5-img2img`
- Daily free allocation: 10,000 Neurons.
- If quota is exhausted or the API denies a request, the workflow stops. It never switches providers or asks to upgrade.
- Keep the Cloudflare account on Workers Free. The GitHub secret acknowledgement is a safety gate, not a billing-plan detector.

See [docs/FREE-API-STRATEGY.md](docs/FREE-API-STRATEGY.md) and [docs/AI-PIPELINE.md](docs/AI-PIPELINE.md).

## Required GitHub Actions Secrets
- `CLOUDFLARE_ACCOUNT_ID`
- `CLOUDFLARE_API_TOKEN` (Workers AI Read/Write only)
- `DRAMA_AI_FREE_PLAN_ACK` = `I_CONFIRM_CLOUDFLARE_FREE_PLAN`

## Run
1. Add the three secrets after confirming Cloudflare Workers Free plan.
2. Open Actions → **DRAMA-AI Free AI Episode** → Run workflow.
3. Enter story idea and character identity description.
4. Download the generated MP4 and source assets artifact.

The legacy editor is preserved in `src/editor.py` and `render.yml` on this branch.
