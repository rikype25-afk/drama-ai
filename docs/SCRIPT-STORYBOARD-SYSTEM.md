# DRAMA-AI — Script & Storyboard System

## Purpose

Convert an approved story concept and approved character bibles into a timed, production-ready episode plan. This system supports recurring characters and a persistent story world across episodes.

## Canonical continuity rules

1. A recurring character keeps the same immutable `character_id` across episodes.
2. Each episode pins the exact approved `character_bible_version` used.
3. Story-world facts, locations, relationships, timeline and unresolved plot threads are recorded in a series bible / episode manifest.
4. A costume, injury, hairstyle, prop, relationship or age-state change must be an explicit scripted event and recorded as a state transition.
5. Never silently overwrite an approved character bible. Create a new version and record approval.
6. A new episode may introduce new characters, but each must have a unique character ID and approved bible before final scene production.
7. Human approval is required at script, storyboard, generated-scene and final-export gates.

## Production workflow

### Step 1 — Episode brief

Capture:
- Series ID and episode ID.
- Working title and logline.
- Dominant genre and optional secondary genre.
- Target runtime between 60 and 90 seconds.
- Audience intent and emotional promise.
- Previous-episode continuity and required callbacks.
- Character IDs and story-world locations.
- Required ending: resolution, reveal or cliffhanger.

### Step 2 — Script draft

Write in natural Indonesian (id-ID) unless the episode brief explicitly overrides it. The script contains:
- Scene headings and location/time.
- Action and visual information (not unfilmable internal thoughts).
- Character dialogue with character IDs.
- Voice-over / narration clearly distinguished from dialogue.
- Emotion and performance direction.
- Sound and music cues.
- Approximate scene and beat durations.

Dialogue must be concise and speakable. Avoid exposition that can be communicated visually. Do not add characters or facts that contradict approved bibles or earlier episodes.

### Step 3 — Script timing

Default flexible beat model:
- Hook: 0–5 seconds.
- Setup: 5–20 seconds.
- Escalation: 20–50 seconds.
- Turning point: 50–70 seconds.
- Payoff / cliffhanger: 70–90 seconds.

This is a guide only. The final scene and shot durations must sum to the chosen runtime. No unexplained gaps or overlong dialogue. Read dialogue aloud or estimate at a realistic Indonesian speaking pace before approval.

### Step 4 — Storyboard

Every shot has:
- Unique scene and shot IDs.
- Exact duration in seconds.
- Story beat and purpose.
- Character IDs and pinned bible versions.
- Reference asset IDs.
- Location and continuity state.
- Shot size, camera angle, lens intent and movement.
- Screen direction, eyeline, blocking and action.
- Expression, pose and costume state.
- Lighting, atmosphere and color direction.
- Dialogue, subtitles, SFX and music cues.
- Generation notes and review status.

Storyboard shots must cover the full episode runtime without overlap or missing time. Adjacent shots must preserve geography, screen direction, props and character state unless the script motivates a change.

### Step 5 — Approval and lock

Status progression:
`DRAFT → SCRIPT_REVIEW → SCRIPT_APPROVED → STORYBOARD_REVIEW → STORYBOARD_APPROVED → PRODUCTION → SCENE_REVIEW → FINAL_REVIEW → APPROVED`

Rejected material returns to the relevant revision stage. Approved revisions increment the version and retain the prior approved record.

## Shot design guidance

- Give each shot one clear narrative purpose.
- Prefer readable staging and motivated camera movement.
- Establish geography before complex movement.
- Maintain eyelines and screen direction across cuts.
- Keep visual action achievable by the selected local generation pipeline.
- Avoid unnecessary transitions, random camera motion and repeated compositions.
- Specify what must remain unchanged in every recurring character shot.

## Indonesian dialogue and subtitle rules

- Use conversational Indonesian appropriate to the character and situation.
- Keep each line short enough for the shot duration.
- Distinguish spoken dialogue, narration, off-screen voice and non-verbal vocalization.
- Subtitle wording must match the approved spoken line.
- Do not generate subtitles as part of image/video pixels; add them in post-production where possible.
- Record pronunciation notes for names and uncommon terms.

## Recurring series continuity

Maintain a series-level record of:
- Canonical character IDs and approved bible versions.
- Relationship graph and changes.
- World rules, locations and recurring props.
- Timeline and elapsed time between episodes.
- Facts revealed, unresolved questions and plot threads.
- Character knowledge: what each character knows at each point.
- Explicit state changes: injury, costume, possession, location and emotional state.

At episode start, load the latest approved series state. At episode end, propose state updates; do not silently commit them as canon until human approval.

## Production gates

| Gate | Required evidence | Approval |
|---|---|---|
| Concept | Episode brief and continuity check | Human |
| Script | Timed dialogue and action | Human |
| Character | Approved bibles and references | Human |
| Storyboard | Complete shot list and runtime | Human |
| Scene | Rendered clips and continuity review | Human |
| Final | Technical QC and full playback review | Human |

## Readiness boundary

These documents define production data and review rules. They do not install or run local image/video models. Local generation remains gated by actual hardware qualification, model licensing and isolated smoke tests.
