# DRAMA-AI — Visual Consistency Quality Control

## Purpose

Visual QC is a mandatory review gate between generated scene outputs and final episode assembly. It records whether each shot matches its approved Character Bible, canonical references, storyboard intent and adjacent-shot continuity.

## Review dimensions

For every shot, review:

1. Face identity — facial structure, eyes, nose, mouth and distinguishing marks.
2. Hair — color, hairline, length, texture and silhouette.
3. Skin tone — stable appearance under comparable lighting.
4. Body proportions — height/build, silhouette and anatomy.
5. Wardrobe — approved costume, colors, layers and condition.
6. Accessories and props — correct items, hands and ownership.
7. Age and presentation — no unintended age or identity drift.
8. Anatomy and artifacts — hands, limbs, eyes, geometry, flicker, distortions and unwanted text/watermarks.
9. Framing and focus — subject readability, crop, focus and composition.
10. Lighting and environment — scene direction, time, location and spatial continuity.
11. Shot-to-shot continuity — position, screen direction, pose, costume state and carried props.

## Human decision model

Each check is PENDING, PASS or FAIL. Each shot decision is PENDING, APPROVED, REVISION_REQUIRED or REJECTED.

A shot can be APPROVED only when every required check is PASS and reviewer identity plus review timestamp are recorded. A report can be APPROVED only when every storyboard shot has an approved QC record and its output file and SHA-256 match.

## Report and validation

Start from config/templates/visual-qc-report.example.json, then create one record per storyboard shot in reviews/visual-qc-report.json.

Run:

    python3 scripts/validate_visual_qc.py \
      --report reviews/visual-qc-report.json \
      --package-root . \
      --manifest episode-manifest.json \
      --storyboard storyboard.json

The validator checks episode/shot coverage, character ID and Bible version pins, safe output paths, non-empty output files, SHA-256 integrity and approval completeness.

## Important capability boundary

This phase is a deterministic metadata, provenance and human-review gate. It does NOT use computer vision, face recognition, embeddings or an AI similarity model. It cannot automatically decide whether two faces look alike. No external AI API, paid provider, paid fallback, implicit model download or automatic upgrade is used.

Automated visual similarity can be considered only after a compatible local computer and a properly licensed local model are explicitly selected, installed and tested. Until then, human comparison against canonical references is the source of visual approval.

## Workflow

1. Generate or import a scene output using an approved local process.
2. Pin the exact Character Bible version and canonical reference IDs used by the shot.
3. Save the output under the episode package and calculate its SHA-256.
4. Complete every review dimension against canonical references and storyboard.
5. Mark the shot APPROVED only if every check passes; otherwise request revision or reject.
6. Run the validator before assembling the episode.
