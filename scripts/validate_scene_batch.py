#!/usr/bin/env python3
"""Validate scene job batch metadata and all referenced local assets."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return value


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=Path, required=True)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--storyboard", type=Path, required=True)
    parser.add_argument("--continuity", type=Path, required=True)
    args = parser.parse_args()

    try:
        batch = read_json(args.batch)
        manifest = read_json(args.manifest)
        storyboard = read_json(args.storyboard)
        continuity = read_json(args.continuity)
    except ValueError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    root = args.package_root.resolve()
    if batch.get("episode_id") != manifest.get("episode_id"):
        errors.append("Batch episode_id does not match episode manifest.")
    if storyboard.get("episode_id") != manifest.get("episode_id"):
        errors.append("Storyboard episode_id does not match episode manifest.")
    if continuity.get("series_id") != manifest.get("series_id"):
        errors.append("Continuity series_id does not match episode manifest.")
    if continuity.get("status") != "APPROVED":
        errors.append("Series continuity state is not APPROVED.")
    if manifest.get("continuity_state_revision") != continuity.get("revision"):
        errors.append("Manifest continuity revision does not match series state.")
    if manifest.get("status") not in {"STORYBOARD_APPROVED", "PRODUCTION"}:
        errors.append("Episode manifest is not approved for scene production.")
    approvals = manifest.get("approval") or {}
    if approvals.get("script") != "APPROVED" or approvals.get("storyboard") != "APPROVED":
        errors.append("Script and storyboard must both be approved.")

    storyboard_shots = {s.get("shot_id"): s for s in storyboard.get("shots", []) if isinstance(s, dict)}
    seen: set[str] = set()
    jobs = batch.get("jobs", [])
    if not isinstance(jobs, list) or not jobs:
        errors.append("Scene batch must contain at least one job.")
        jobs = []

    for job in jobs:
        if not isinstance(job, dict):
            errors.append("Each scene job must be an object.")
            continue
        sid = job.get("shot_id")
        if sid in seen:
            errors.append(f"Duplicate scene job for {sid}.")
        seen.add(sid)
        shot = storyboard_shots.get(sid)
        if not shot:
            errors.append(f"{sid}: no matching storyboard shot.")
            continue
        if job.get("episode_id") != manifest.get("episode_id"):
            errors.append(f"{sid}: episode_id mismatch.")
        if job.get("duration_seconds") != shot.get("duration_seconds"):
            errors.append(f"{sid}: duration differs from storyboard.")
        if job.get("storyboard_version") != storyboard.get("version"):
            errors.append(f"{sid}: storyboard version mismatch.")
        if job.get("continuity_state_revision") != continuity.get("revision"):
            errors.append(f"{sid}: continuity revision mismatch.")
        if shot.get("review_status") != "APPROVED":
            errors.append(f"{sid}: storyboard shot is not approved.")
        shot_characters = {
            item.get("character_id"): item.get("bible_version")
            for item in shot.get("characters", []) if isinstance(item, dict)
        }
        job_characters = {
            item.get("character_id"): item.get("bible_version")
            for item in job.get("characters", []) if isinstance(item, dict)
        }
        if shot_characters != job_characters:
            errors.append(f"{sid}: scene job character IDs/versions do not exactly match storyboard.")
        if job.get("status") not in {"READY", "QUEUED", "RUNNING", "GENERATED", "REVIEW_REQUIRED", "APPROVED"}:
            errors.append(f"{sid}: invalid or blocked job status {job.get('status')}.")
        if job.get("review", {}).get("status") == "APPROVED" and (
            job.get("review", {}).get("identity_check") != "PASS" or
            job.get("review", {}).get("visual_quality_check") != "PASS"
        ):
            errors.append(f"{sid}: approved review must have identity and visual quality PASS.")

        for ref in job.get("references", []):
            rel = Path(ref.get("asset_path", ""))
            if rel.is_absolute() or ".." in rel.parts:
                errors.append(f"{sid}: unsafe reference path {rel}.")
                continue
            asset = (root / rel).resolve()
            if root not in asset.parents and asset != root:
                errors.append(f"{sid}: reference escapes package root: {rel}.")
                continue
            if not asset.is_file():
                errors.append(f"{sid}: reference asset missing: {rel}.")
                continue
            expected = ref.get("sha256")
            if expected and sha256(asset).lower() != expected.lower():
                errors.append(f"{sid}: SHA-256 mismatch for {rel}.")

    if set(storyboard_shots) != seen:
        missing = sorted(set(storyboard_shots) - seen)
        extra = sorted(seen - set(storyboard_shots))
        if missing:
            errors.append("Missing scene jobs for storyboard shots: " + ", ".join(missing))
        if extra:
            errors.append("Scene jobs not present in storyboard: " + ", ".join(extra))

    if errors:
        print(f"SCENE BATCH VALIDATION FAILED ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1

    print("SCENE BATCH VALIDATION PASSED")
    print(f"Episode: {manifest.get('episode_id')} | Jobs: {len(jobs)}")
    print(f"Continuity revision: {continuity.get('revision')}")
    print("All referenced assets exist and declared checksums match.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
