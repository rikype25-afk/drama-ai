# DRAMA-AI v2.0 — Production Blueprint

## 1. Approved production direction

| Dimension | Configuration |
|---|---|
| Genre | Multi-genre: family drama, romance, action, horror, fantasy and hybrids |
| Language | Indonesian (id-ID) |
| Visual direction | Photorealistic cinematic |
| Automation | Semi-automated with human approval gates |
| Episode duration | 60–90 seconds |
| Frame | Vertical 9:16, 1080×1920, 30 FPS |
| Delivery | MP4 / H.264 |
| Highest quality priority | Character identity and continuity |
| Infrastructure | GitHub control plane + user-owned self-hosted runner |
| AI services | No external AI API; no paid provider or paid fallback |

This is a production configuration, not evidence that local AI models are installed or operational.

## 2. Semi-automated operating model

DRAMA-AI prepares and executes repeatable production steps. The human operator retains creative authority at these gates:

1. Approve concept, premise and genre treatment.
2. Approve the Indonesian script and dialogue.
3. Approve the character bible and canonical reference images.
4. Approve the storyboard and shot timing.
5. Review generated scenes for identity, visual defects and story continuity.
6. Approve the final cut before publication.

No automatic publishing. No paid service activation. No provider fallback. No model or dependency auto-upgrade.

## 3. Episode structure (60–90 seconds)

Use this as a flexible timing template, not a rigid formula:

| Beat | Target | Purpose |
|---|---:|---|
| Hook | 0–5 s | A striking image, question or conflict |
| Setup | 5–20 s | Establish character, place and stakes |
| Escalation | 20–50 s | Complication, reveal or emotional pressure |
| Turning point | 50–70 s | Decision, reversal or climax |
| Payoff / cliffhanger | 70–90 s | Emotional resolution or compelling next-episode hook |

The script and shot list must add up exactly to the selected runtime. Every shot needs a narrative purpose.

## 4. Genre treatment

Genre changes atmosphere and story mechanics, not the identity of recurring characters.

- **Family drama:** relational conflict, emotional subtext, grounded environments.
- **Romance:** chemistry, restrained gestures, readable emotional progression.
- **Action:** clear geography, cause-and-effect movement, legible choreography.
- **Horror:** controlled reveal, motivated darkness, suspense and spatial continuity.
- **Fantasy:** coherent world rules, consistent costume/props and grounded physical scale.
- **Hybrid:** define one dominant genre and one supporting genre; avoid tonal collision.

All stories and characters must be original or based on material the user has rights to use.

## 5. Character continuity bible

Create one canonical record per recurring character before scene production.

Required fields:
- Character ID and approved name.
- Narrative role, age range and personality.
- Face shape, eye shape, nose, lips and distinguishing features.
- Skin tone, hair style, hair color and body proportions.
- Full costume breakdown, footwear, accessories and recurring props.
- Front, side, back and expression reference views.
- Voice profile and Indonesian pronunciation notes, if dialogue is used.
- Approved reference asset paths, version and provenance.
- Explicit invariants: details that must not change between shots.

### Per-shot continuity checklist

- Same facial identity and apparent age.
- Same hair, skin tone and body proportions.
- Same costume, accessories and carried props unless the script explicitly changes them.
- Consistent lighting and environment geography where shots are contiguous.
- Correct screen direction, eyelines, pose progression and object positions.
- No unexplained changes between adjacent shots.

Reference images and stable seeds can help where the selected local model supports them, but they do not guarantee identity. Human review remains mandatory.

## 6. Storyboard and shot specification

Each shot must record:
- Shot ID and exact duration.
- Story beat and intended emotion.
- Character IDs and canonical reference IDs.
- Action, pose, expression and screen position.
- Shot size, lens intent, camera angle and movement.
- Environment, time of day, lighting and color palette.
- Dialogue / voice-over, subtitle text, SFX and music cue.
- Required assets and continuity dependencies.
- Review status: draft, approved, rejected or revision required.

Avoid random camera movement, excessive transitions, repeated compositions and decorative effects without narrative purpose.

## 7. Local-first engine routing

Engine selection happens after hardware qualification. Do not install every engine by default.

| Production task | Candidate local capability | Current status |
|---|---|---|
| Story and script assistance | Local LLM runtime | Planned |
| Character and scene stills | ComfyUI / Diffusers with a compatible model | Planned |
| Image-to-video / video generation | Hardware-compatible open model | Planned |
| Indonesian voice | Offline TTS with verified Indonesian voice and license | Planned |
| Lip-sync | Compatible local lip-sync model | Planned |
| Editing and encoding | FFmpeg | Available in project; runner test pending |
| Visual diagnostics | Python / OpenCV | Planned |

A model is not approved until its hardware requirements, license, offline behavior, storage footprint and a representative test are verified.

## 8. Quality assurance gates

### Story
- Clear hook, conflict and payoff.
- Dialogue sounds natural in Indonesian.
- Visuals support the script; no filler scenes.
- Runtime and pacing meet the episode target.

### Visual continuity
- Character identity, wardrobe and props match approved references.
- No visible face drift, anatomy defects, morphing, flicker or texture instability.
- Camera, lighting, geography and screen direction remain coherent.
- No accidental watermark, logo or placeholder text.

### Audio
- Dialogue is intelligible and synchronized.
- No clipping, abrupt cuts or unintended silence.
- Music and sound effects are licensed or original and balanced.
- Subtitles match approved dialogue and timing.

### Technical export
- MP4 decodes successfully.
- 1080×1920, 30 FPS and 9:16 aspect ratio.
- Duration is 60–90 seconds.
- Audio streams match the approved mix.
- Keep render logs, contact sheet and machine-readable QC report.

Automated checks are defect detectors, not proof of artistic quality. A human must inspect the final cut.

## 9. Repository and asset rules

- Keep source code, configuration and small documentation in Git.
- Keep model weights, generated video, voice files and personal media outside Git history.
- Use versioned asset folders and manifests.
- Record asset origin and license.
- Never commit API keys, runner tokens or personal credentials.
- Run workflows only from trusted branches and approved inputs.

## 10. Implementation sequence

### P0 — Production profile
- [x] Record selected genre, language, visual style and automation mode.
- [x] Define output format and human approval gates.

### P1 — Character and story foundation
- [ ] Add reusable character bible template.
- [ ] Add script and storyboard schemas.
- [ ] Add episode manifest and asset naming convention.

### P2 — Hardware qualification
- [ ] Run preflight on the actual computer.
- [ ] Record OS, CPU, RAM, GPU/VRAM and free storage.
- [ ] Benchmark a representative workload.

### P3 — Local model integration
- [ ] Select and license-check models against hardware.
- [ ] Install pinned versions.
- [ ] Run isolated smoke tests for each selected capability.

### P4 — End-to-end production
- [ ] Generate one approved test character and reference set.
- [ ] Produce a short scene test.
- [ ] Integrate audio, editing and QC.
- [ ] Produce and inspect one complete 60–90 second episode.

## 11. Current readiness statement

The production direction and profile are configured. The repository currently has a local FFmpeg assembly path, but no local AI models have been installed or verified. The full AI generation pipeline is therefore **not ready for end-to-end production**. The next technical dependency is hardware qualification on a compatible computer.
