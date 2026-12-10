# DRAMA-AI Character Creation Studio

## Purpose
A mobile-friendly, structured authoring workflow for defining original characters before reference production. The Studio creates files and validates metadata; it does not generate images, infer identity from text, or guarantee visual consistency.

## Workflow
1. Create a character package with a unique immutable ID such as CHAR-001.
2. Complete \`character-creation-brief.json\`: creative direction, narrative role, age presentation, silhouette, facial features, skin/hair/body, wardrobe, signature details, props, voice direction and continuity rules.
3. Record reference provenance honestly. Use ORIGINAL_DESIGN or USER_OWNED only when accurate; use LICENSED only when the license is documented. Keep PERMISSION_PENDING or UNKNOWN until verified.
4. Produce reference views: front, three-quarter, profile, back, expressions and full-body. Keep original source files and do not overwrite approved references.
5. Update the Character Bible from the approved brief and attach stable reference IDs, file paths, provenance, license and SHA-256 checksums.
6. Human review checks identity, anatomy, wardrobe, silhouette, age presentation, originality/rights and cross-view coherence.
7. Only after review, update the Character Bible to REVIEW/APPROVED, record approver/date and run the existing identity-lock process.

## Package contents
- \`character-creation-brief.json\`: editable creative brief.
- \`bible.json\`: DRAFT Character Bible scaffold.
- \`references/\`: canonical reference view folders.
- \`reviews/character-review.md\`: human decisions and revisions.
- \`CHARACTER-CHECKLIST.md\`: completion checklist.

## Approval gates
- DRAFT: incomplete authoring is expected.
- REVIEW: brief, Bible and references are ready for human inspection.
- APPROVED: only after all required visual views, rights/provenance, Bible fields and human review are complete.
- A brief being valid JSON is not proof of artistic quality, legal rights, or identity consistency.

## Android workflow
Run **Actions → DRAMA-AI Character Creation Studio** with a character ID and name. Download the \`drama-ai-character-package\` artifact, extract it on Android, then edit the JSON and Markdown files with a text editor. Commit only after reviewing for personal data and rights-sensitive material.

## No-API boundary
The Studio uses Python standard library and GitHub Actions for scaffolding and metadata checks only. No external AI API, paid service, model download, image generation or paid fallback is called. Rendering and generative inference remain separate local-compute stages.
