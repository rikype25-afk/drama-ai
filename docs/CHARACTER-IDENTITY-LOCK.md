# DRAMA-AI — Character Identity Lock

## Purpose

The Identity Lock creates a version-specific SHA-256 fingerprint of the approved visual identity canon. It detects changes to the locked physical identity, wardrobe, continuity invariants and approved canonical reference files.

## Locked fields

- Character ID and exact Character Bible version.
- Face, skin tone, hair and body description.
- Wardrobe definitions and continuity rules.
- Character identity invariants.
- Approved canonical reference IDs, paths, versions, provenance, license metadata and verified file checksums.

Narrative dialogue, episode plot and temporary expressions/poses are not part of the fingerprint unless represented in a locked field above.

## Approval and version policy

1. Complete the Character Bible and add rights-cleared canonical reference images.
2. Compute and record SHA-256 for every approved reference image.
3. Complete human visual review and set the Bible to APPROVED with approver and date.
4. Create one immutable lock file per character and Bible version.
5. Verify the lock before production and final assembly.
6. If a locked identity field or reference asset changes, verification fails. Create a new Character Bible version, review and approve it, then create a new version lock. Never overwrite the old lock.

The lock is a tamper-evident integrity record, not a digital signature or proof of identity. Store it in version control or another access-controlled archive. A person with write access can still replace both a Bible and its lock.

## Commands

Create a lock (output must not already exist):

    python3 scripts/character_identity_lock.py --create \
      --bible assets/characters/CHAR-001/bible.json \
      --package-root . \
      --lock assets/characters/CHAR-001/identity-locks/0.1.0.json

Verify an existing lock:

    python3 scripts/character_identity_lock.py --verify \
      --bible assets/characters/CHAR-001/bible.json \
      --package-root . \
      --lock assets/characters/CHAR-001/identity-locks/0.1.0.json

Both commands require an APPROVED Bible, approver/date metadata, at least one APPROVED reference, a safe in-package reference path and matching declared SHA-256. Creation refuses to overwrite an existing version lock.

## Boundaries

This performs deterministic metadata and file-integrity checks only. It does not compare faces with computer vision, generate media, call external AI APIs, download models or guarantee identical generated characters. Human review remains mandatory. No paid provider or fallback is used.
