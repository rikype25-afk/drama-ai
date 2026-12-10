# RIKYPEE AI Drama Studio — AI Pipeline

## Production profile
- Photorealistic cinematic drama
- Full-AI production target
- 60–90 seconds per episode
- 9:16, 1080×1920, 30 FPS, MP4/H.264
- Default language: Indonesian

## Pipeline stages
1. Story generation: premise, hook, conflict, twist, ending.
2. Script and shot plan: timed dialogue, scene descriptions, camera direction.
3. Character bible: stable identity descriptions and approved reference images.
4. Image generation: scene keyframes using character references.
5. Video generation: image-to-video or text-to-video scene clips.
6. Voice generation: character-specific voice tracks and narration.
7. Lip-sync: align generated dialogue to character performance.
8. Assembly: normalize scene clips, mix audio, render final MP4.
9. QC: duration, dimensions, frame rate, audio presence, decode integrity, and human review.

## Asset handoff contract
Create a GitHub Release and attach:
- `scene-01.mp4`, `scene-02.mp4`, ... (required; ordered scene clips)
- `voice.wav` (optional dialogue/voice track)
- `music.mp3` (optional background music)
- `subtitles.srt` (optional subtitle sidecar)

Scene clips should already contain the intended character motion and lip-sync. The renderer crops/fits them to 9:16 and 1080×1920. Voice and music are mixed when both exist; music is reduced to 18% by default.

## Important implementation boundary
GitHub Actions orchestrates and renders; it does not itself generate AI images, video, speech, or lip-sync. Those stages require a selected external provider and API credentials. No provider has been silently selected and no paid API is called by this repository yet. Provider adapters should be added only after provider choice, API terms, cost limits, and secret names are approved.

## Run
1. Attach the generated assets to a GitHub Release.
2. Open Actions → RIKYPEE AI Drama Production → Run workflow.
3. Enter the Release tag, episode title, and duration limits.
4. Download the `rikypee-ai-drama-<run>` artifact after the run succeeds.

## Safety and cost controls
- Never commit API keys or personal credentials.
- Store approved provider credentials as GitHub Actions Secrets.
- Add provider spend caps and per-episode limits before enabling generation calls.
- Human review remains required before publishing.
