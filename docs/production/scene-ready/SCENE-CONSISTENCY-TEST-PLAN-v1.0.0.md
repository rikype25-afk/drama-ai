# THE SILENT PATIENT — Scene Consistency Test Plan

- Document version: 1.0.0
- Status: TEST PLAN APPROVED FOR EXECUTION; TESTS NOT RUN
- Created: 2026-12-10
- Scope: character visual continuity and production-readiness checks
- Spoken language for any future dialogue test: Bahasa Indonesia

## 1. Purpose and honest status

This plan defines a repeatable five-case visual consistency test for the two approved lead characters. It is a test protocol, not evidence that generated shots have passed. No generated test frames, scene outputs, or human review decisions are recorded by this document.

The repository currently supports metadata validation, output checksums and human Visual QC. It does not contain an installed and approved local face-similarity model. Therefore, face identity is reviewed by a human against the canonical master references; automated similarity must not be claimed.

## 2. Pinned source of truth

| Character | Character Bible | Visual identity lock | Master reference ID |
|---|---:|---:|---|
| CHAR-001 — Siwan | 0.4.0 | 0.3.0 | SIWAN-REF-001 |
| CHAR-002 — Han Seo-yun | 1.1.0 | 1.0.0 | SEOYUN-REF-001 |

Canonical master assets:
- `assets/characters/CHAR-001/siwan-master-character-reference-v0.3.0.png`
- `assets/characters/CHAR-002/han-seo-yun-master-character-reference-v1.0.0.png`

The Character Bible version contains the current voice and acting profile. The visual identity lock remains on its existing approved version because voice direction is separate from the locked visual identity payload. Do not rewrite or regenerate either identity lock during this test.

## 3. Test cases

All cases are neutral character-reference tests, not new story scenes. Use the approved base wardrobe and a neutral, non-story-specific background unless a case states otherwise. Do not invent props, dialogue, plot events, or wardrobe changes.

| Test ID | Character(s) | Framing / condition | Main continuity risks |
|---|---|---|---|
| SCT-001 | Siwan | Front-facing close-up, neutral expression | Face shape, eyes, jaw, skin tone, hairline |
| SCT-002 | Han Seo-yun | Front-facing close-up, neutral expression | Face shape, eyes, skin tone, long wavy hair |
| SCT-003 | Siwan + Seo-yun | Medium two-shot, both standing, neutral expressions | Relative scale, each face identity, wardrobe separation, anatomy |
| SCT-004 | Siwan + Seo-yun | Three-quarter view, restrained emotional expressions | Identity under pose/expression change, hair silhouette, natural facial anatomy |
| SCT-005 | Siwan + Seo-yun | Full-body reference, front or slight three-quarter angle | Body proportions, approved base wardrobe, shoes, anatomy, consistent scale |

Each case must be generated as a separate output and recorded with its own output path and SHA-256. If the selected generation backend cannot preserve two identities in one frame, SCT-003 and SCT-004 must be split into single-character tests; do not accept identity drift as a limitation to ignore.

## 4. Test input requirements

Before generation:
1. Load the exact Character Bible versions in Section 2.
2. Load each canonical master reference and corresponding active visual identity lock.
3. Use the relevant Scene-Ready Character Profile.
4. Use a documented model/backend version, settings and seed where supported.
5. Use a neutral background and consistent, soft reference lighting for comparison.
6. Do not add unapproved facial marks, accessories, facial hair, medical clothing, logos, or props.
7. Record model/backend and settings; do not silently switch provider or download model weights.

No voice sample or lip-sync test is included in this visual-only test plan. Voice profile consistency is assessed separately against the approved Voice & Acting Bible.

## 5. Human review checklist

For every output, mark each item PASS, FAIL, or PENDING in the Visual QC report:
- Face identity: facial outline and feature relationships match the canonical reference.
- Hair: color, length, texture, hairline and silhouette remain stable.
- Skin tone: remains consistent under comparable lighting.
- Body proportions: realistic and consistent; do not treat unapproved height/build estimates as canon.
- Wardrobe: matches approved base wardrobe and character role.
- Accessories/props: no unapproved additions; any present item is justified by the test brief.
- Age presentation: no unintended age shift.
- Anatomy/artifacts: hands, limbs, eyes and geometry are plausible; no major distortions, flicker, text or watermark.
- Framing/focus: face and character are clearly readable.
- Lighting/environment: does not obscure or redefine identity.
- Shot-to-shot continuity: pose, scale, wardrobe and character identity remain consistent across the set.

A test case passes only when every applicable check is PASS. A FAIL requires regeneration or explicit human review disposition; PENDING is not a pass.

## 6. Acceptance criteria

The test set passes only if:
- All five test cases have generated output files.
- Every output has a recorded SHA-256 that matches the actual file.
- Character IDs, Bible versions and canonical reference IDs are recorded correctly.
- Every applicable Visual QC check is PASS.
- A human reviewer and review timestamp are recorded for each approved output.
- No unapproved visual identity, costume, prop, or story detail is introduced.
- A reviewer confirms the two characters remain individually distinguishable in any two-character frame.

The test set is BLOCKED if the generation backend is not available, a canonical reference is missing, or the required inputs cannot be pinned.

## 7. Result record

Current execution state:
- SCT-001: NOT RUN — no generated output.
- SCT-002: NOT RUN — no generated output.
- SCT-003: NOT RUN — no generated output.
- SCT-004: NOT RUN — no generated output.
- SCT-005: NOT RUN — no generated output.

Overall result: NOT RUN. No pass rate is calculated.

## 8. Next gate

After the five outputs are generated and reviewed, create a Visual QC report using `config/templates/visual-qc-report.example.json` and validate it with `scripts/validate_visual_qc.py`. Only approved outputs may be used as production references. Passing this test does not approve an episode scene or replace script, storyboard, and series-continuity approvals.
