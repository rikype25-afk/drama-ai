# DRAMA-AI — Character Reference Manager

## Purpose

Maintain one versioned source of truth per character, with stable IDs, identity invariants, canonical image references, provenance, checksums and explicit human approval. This system manages reference metadata and files; it does not generate images or guarantee visual identity.

## Character folder contract

```text
assets/characters/
  CHAR-001/
    bible.json
    references/
      front-neutral.png
      three-quarter.png
      side-profile.png
      back-view.png
      expression-sheet.png
      full-body-sheet.png
```

Use immutable character IDs. Do not reuse an ID for a different character. Each reference record in bible.json must point to an existing file inside the declared package root. Record source, rights/license, reference view, version and SHA-256 when available.

## Reference views

- Front neutral: facial proportions and baseline identity.
- Three-quarter: face depth and asymmetry.
- Side profile: nose, jaw, forehead and silhouette.
- Back view: hair and costume silhouette.
- Expression sheet: emotional range without redesigning identity.
- Full-body sheet: height impression, proportions, wardrobe and footwear.

These are recommended views, not a claim that every generation model supports all views simultaneously.

## Approval lifecycle

DRAFT → REVIEW → APPROVED → DEPRECATED

Approval requires a completed Character Bible, concrete identity invariants, rights-cleared canonical references, an approver and approval date. The validator enforces at least one approved reference and required approval metadata. Human visual judgment remains mandatory.

## Android workflow

1. Create an episode workspace with the Android Workspace Builder.
2. In the extracted package, open characters/ and create a folder named with the immutable character ID, for example CHAR-001.
3. Add bible.json based on the Character Bible template in config/templates/character-bible.example.json.
4. Put reference images in that character folder or the shared assets/characters/CHAR-001/references/ directory, and ensure asset_path is relative to the package root.
5. Fill the reference metadata and keep approval PENDING until reviewed.
6. To run repository preflight, add the character folder and assets to the repository branch, then use Actions → DRAMA-AI Character Library Preflight. For an episode package outside Git, run the validator on the future local runner with --package-root set to that package.

## Validation

```bash
python3 scripts/validate_character_library.py --characters-dir assets/characters --package-root .
```

The validator checks character IDs and folder names, version format, required identity fields, continuity invariants, reference IDs, safe file paths, file presence and optional SHA-256 checksums. APPROVED bibles must have at least one APPROVED reference plus approver/date metadata.

## Limits and rights

Reference conditioning and consistent prompts may reduce character drift but cannot guarantee identical faces, anatomy or wardrobe. Review every generated shot. Use original or rights-cleared assets; do not upload private personal images without explicit authorization. Keep large media out of Git when practical.
