# Character Consistency Test Workspace

**Workspace version:** 1.0.0  
**Overall status:** NOT RUN  
**Story:** THE SILENT PATIENT

This folder is the execution workspace for the five-case test plan. It stores the pinned test matrix and provides a predictable location for future generated outputs and review records.

## Files

- [Scene consistency test plan](../SCENE-CONSISTENCY-TEST-PLAN-v1.0.0.md) — scope, test cases, acceptance criteria and limitations.
- `scene-consistency-test-matrix-v1.0.0.json` — machine-readable case list, pinned character versions and execution status.
- `outputs/` — reserved for actual generated test images or clips. No outputs are included yet.
- `reviews/` — reserved for completed human QC reports. No approvals are recorded yet.

## Pinned character inputs

| Character | Bible | Visual lock | Canonical reference |
|---|---:|---:|---|
| Siwan (CHAR-001) | 0.4.0 | 0.3.0 | SIWAN-REF-001 |
| Han Seo-yun (CHAR-002) | 1.1.0 | 1.0.0 | SEOYUN-REF-001 |

## Execution rules

1. Generate each case only after a local generation backend and its version/settings are explicitly selected and tested.
2. Store actual outputs under `outputs/SCT-00X/`; record their real SHA-256 values in the QC report.
3. Compare outputs against the canonical master references and pinned Character Bible versions.
4. Complete every applicable Visual QC item. PENDING is never a pass.
5. Record reviewer and review timestamp before approving a case.
6. Do not modify existing identity-lock files or fingerprints as part of routine testing.
7. Do not add story events, dialogue, props, or wardrobe states that are not supported by approved production materials.

## Current result

All five cases are NOT RUN. The workspace is prepared, not visually validated. There are no generated images, video outputs, reviewer decisions, or passing scores at this time.
