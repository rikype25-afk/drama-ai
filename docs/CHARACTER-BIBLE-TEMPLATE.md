# DRAMA-AI — Character Bible Template

**Purpose:** canonical source of truth for recurring character identity and continuity.
**Status values:** DRAFT → REVIEW → APPROVED → DEPRECATED.
**Rule:** never invent missing identity details silently. Mark unknown values as `TBD` and resolve them before the character is approved.

---

## 1. Record control

| Field | Value |
|---|---|
| Character ID | `CHAR-001` |
| Character name | `TBD` |
| Bible version | `1.0.0` |
| Status | `DRAFT` |
| Created / updated | `YYYY-MM-DD` |
| Story / episode IDs | `TBD` |
| Canonical reference folder | `assets/characters/CHAR-001/` |
| Approved by | `TBD` |

## 2. Narrative identity

- **Role in story:** TBD
- **Age / apparent age range:** TBD
- **Pronouns:** TBD
- **Personality:** TBD
- **Motivation / desire:** TBD
- **Fear / vulnerability:** TBD
- **Character arc:** TBD
- **Relationships:** TBD
- **Genre-specific behavior constraints:** TBD

## 3. Physical identity — locked attributes

Describe observable traits precisely. Avoid vague terms such as “ordinary face” or “beautiful.”

- **Face shape and jaw:** TBD
- **Forehead / eyebrows:** TBD
- **Eyes:** shape, color, spacing, distinctive details — TBD
- **Nose:** TBD
- **Lips / mouth:** TBD
- **Ears / distinguishing marks:** TBD
- **Skin tone:** descriptive value and reference swatch if available — TBD
- **Hair:** color, length, texture, hairline, parting and style — TBD
- **Height / body proportions:** TBD
- **Build / posture:** TBD
- **Hands / other distinguishing features:** TBD

**Identity invariants:** list details that must not change between shots.

1. TBD
2. TBD
3. TBD

## 4. Wardrobe and props

| Item ID | Description | Color/material | Allowed variation | Continuity rule |
|---|---|---|---|---|
| COSTUME-01 | TBD | TBD | TBD | TBD |
| FOOTWEAR-01 | TBD | TBD | TBD | TBD |
| ACCESSORY-01 | TBD | TBD | TBD | TBD |
| PROP-01 | TBD | TBD | TBD | TBD |

Costume changes must be explicitly recorded with the story reason and the shot/scene where the change occurs.

## 5. Expression and pose library

Create approved reference images or model poses for:
- Neutral front, three-quarter and profile.
- Back view and full-body front/side/back.
- Happy, sad, angry, afraid, surprised and other story-critical expressions.
- Neutral standing, walking, sitting and story-specific poses.

Record any expression or pose that changes facial structure or recognizable identity. Do not treat lighting, expression or camera angle as permission to redesign the character.

## 6. Voice and dialogue identity

- **Language / locale:** Indonesian (id-ID), unless story requires otherwise.
- **Voice age impression:** TBD
- **Pitch / texture / resonance:** TBD
- **Accent / dialect:** TBD
- **Speaking pace and articulation:** TBD
- **Emotional range:** TBD
- **Pronunciation exceptions / names:** TBD
- **Voice asset and license/provenance:** TBD

Voice attributes remain unapproved until a suitable offline voice/model and its license are verified. Never imply a voice model is installed merely because it is documented here.

## 7. Canonical visual references

| Reference ID | Required view | File path | Version | Approval |
|---|---|---|---|---|
| REF-CHAR-001-FRONT | Front neutral | TBD | TBD | Pending |
| REF-CHAR-001-3Q | Three-quarter | TBD | TBD | Pending |
| REF-CHAR-001-SIDE | Side profile | TBD | TBD | Pending |
| REF-CHAR-001-BACK | Back view | TBD | TBD | Pending |
| REF-CHAR-001-EXP | Expression sheet | TBD | TBD | Pending |
| REF-CHAR-001-FULL | Full-body sheet | TBD | TBD | Pending |

Keep source images and generated media outside Git unless they are small, rights-cleared reference assets intended for version control. Store provenance, license and source information for every reference.

## 8. Generation and continuity controls

For every shot, record:
- Character ID and exact bible version.
- Canonical reference IDs used.
- Model name/version and local workflow configuration, if known.
- Seed and generation parameters, if supported.
- Costume state, props, expression and pose.
- Any intentional deviation and its narrative justification.

**Do not claim identity consistency is guaranteed.** Reference conditioning and seeds can reduce drift but must be followed by visual review.

## 9. Per-shot continuity review

| Check | Pass / Fail / N/A | Notes |
|---|---|---|
| Face identity and apparent age | Pending | |
| Hairline, style and color | Pending | |
| Skin tone and distinguishing marks | Pending | |
| Body proportions and silhouette | Pending | |
| Costume and footwear | Pending | |
| Accessories and props | Pending | |
| Expression and pose match the script | Pending | |
| Lighting and environment continuity | Pending | |
| No morphing, flicker or anatomy defects | Pending | |
| Reference IDs and bible version recorded | Pending | |

A failed critical identity check blocks scene approval. Fix or regenerate the affected shot; do not hide the mismatch through editing.

## 10. Change log

| Version | Date | Change | Reason | Approved by |
|---|---|---|---|---|
| 1.0.0 | TBD | Initial character record | Initial creation | Pending |

## 11. Approval gate

- [ ] Narrative identity reviewed.
- [ ] Physical identity fully specified.
- [ ] Wardrobe and props locked.
- [ ] Canonical reference views available.
- [ ] Voice direction documented or marked not applicable.
- [ ] Provenance and usage rights recorded.
- [ ] Continuity invariants reviewed.
- [ ] Human approval recorded.

**Approval decision:** PENDING  
**Approver:** TBD  
**Date:** TBD

---

## Production rule

A character is eligible for multi-shot production only when this bible is marked **APPROVED**, required reference views exist, and the episode storyboard references the exact approved bible version. If a story requires an intentional change (injury, disguise, costume change, aging or transformation), document it as a versioned state change rather than allowing uncontrolled drift.
