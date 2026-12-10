# DRAMA-AI — Series Continuity Engine

## Purpose

The continuity engine is a local, deterministic preflight validator. It checks the episode manifest, storyboard timing and character pins against approved Character Bible JSON files and an approved series continuity state.

It does not generate creative content, infer missing canon, or guarantee visual identity.

## Canonical state

- One `series_id` owns one continuity state document.
- Every approved continuity change increments the revision.
- Episode manifests pin the continuity revision they were authored against.
- Every recurring character keeps one stable `character_id`.
- The manifest pins the exact Character Bible version used for that episode.
- Only approved Character Bibles and approved canonical references may pass preflight.
- Episode changes are recorded in a continuity delta. A delta is not canon until every change and the delta itself are approved.
- Never mutate an approved historical manifest or continuity revision in place; create a new version.

## Validation command

```bash
python scripts/validate_episode_package.py \
  --manifest path/to/episode-manifest.json \
  --storyboard path/to/storyboard.json \
  --continuity path/to/series-continuity.json \
  --characters-dir assets/characters
```

The command uses Python standard library only. Exit code 0 means checks passed; exit code 1 means validation errors were found; exit code 2 means invalid invocation or unreadable input.

## Checks performed

1. Manifest and storyboard JSON structure and required fields.
2. Series and episode IDs agree across manifest, continuity state and storyboard.
3. Continuity state is approved and the manifest pins its exact revision.
4. Manifest status and script/storyboard approvals permit production.
5. Character IDs are unique in the manifest and exist in the series state.
6. Every manifest character pin resolves to a matching approved Character Bible version.
7. Canonical character references exist and at least one reference is approved.
8. Storyboard shot IDs are unique; shot start times are contiguous from zero.
9. Total storyboard duration equals the episode target within 0.05 seconds.
10. Every character appearing in a shot is pinned in the manifest with the same Bible version.
11. Each shot has a continuity note and review status approved before production preflight.

## Continuity delta protocol

1. At episode end, prepare a delta against the exact base continuity revision.
2. Describe each proposed state/fact/relationship/timeline change with a reason and before/after values.
3. Human reviewer approves or rejects each change.
4. Only when the whole delta and all individual changes are approved may the canonical continuity state be updated.
5. Increment the revision and add the approved episode to history.
6. Keep the old state revision and delta as immutable audit records.

## Current boundary

This engine validates metadata and declared references. It cannot inspect whether a rendered face visually matches a reference, whether a costume is visually identical, or whether a generated scene truly depicts the approved action. Those remain human visual QC tasks. JSON Schema files are provided as contracts; the Python validator performs the production-critical cross-file checks without third-party dependencies.
