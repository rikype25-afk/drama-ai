#!/usr/bin/env python3
"""Validate human visual-QC decisions, character pins, output assets and checksums."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

CHECKS = (
    "face_identity", "hair", "skin_tone", "body_proportions", "wardrobe",
    "accessories_props", "age_presentation", "anatomy_artifacts", "framing_focus",
    "lighting_environment", "shot_to_shot_continuity",
)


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


def safe_file(root: Path, relative: str) -> Path | None:
    rel = Path(relative)
    if not relative or rel.is_absolute() or ".." in rel.parts:
        return None
    candidate = (root / rel).resolve()
    if root not in candidate.parents:
        return None
    return candidate if candidate.is_file() else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--storyboard", type=Path, required=True)
    args = parser.parse_args()

    try:
        report = read_json(args.report)
        manifest = read_json(args.manifest)
        storyboard = read_json(args.storyboard)
    except ValueError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    root = args.package_root.resolve()
    episode_id = manifest.get("episode_id")
    if report.get("episode_id") != episode_id:
        errors.append("QC report episode_id does not match episode manifest.")
    if storyboard.get("episode_id") != episode_id:
        errors.append("Storyboard episode_id does not match episode manifest.")

    shots = {
        item.get("shot_id"): item for item in storyboard.get("shots", [])
        if isinstance(item, dict) and item.get("shot_id")
    }
    qc_items = report.get("shots", [])
    if not isinstance(qc_items, list) or not qc_items:
        errors.append("QC report must contain at least one shot record.")
        qc_items = []

    seen: set[str] = set()
    all_approved = True
    for item in qc_items:
        if not isinstance(item, dict):
            errors.append("Each QC shot record must be an object.")
            all_approved = False
            continue
        shot_id = item.get("shot_id")
        if shot_id in seen:
            errors.append(f"{shot_id}: duplicate QC record.")
        seen.add(shot_id)
        shot = shots.get(shot_id)
        if shot is None:
            errors.append(f"{shot_id}: no matching storyboard shot.")
            all_approved = False
            continue

        output = item.get("output") or {}
        relative = output.get("relative_path", "")
        asset = safe_file(root, relative)
        if asset is None:
            errors.append(f"{shot_id}: output file is missing or path is unsafe: {relative}.")
            all_approved = False
        else:
            expected_hash = output.get("sha256", "")
            if not re.fullmatch(r"[a-fA-F0-9]{64}", expected_hash):
                errors.append(f"{shot_id}: output SHA-256 must contain 64 hexadecimal characters.")
                all_approved = False
            elif sha256(asset).lower() != expected_hash.lower():
                errors.append(f"{shot_id}: output SHA-256 mismatch.")
                all_approved = False
            if asset.stat().st_size == 0:
                errors.append(f"{shot_id}: output file is empty.")
                all_approved = False

        expected_characters = {
            c.get("character_id"): c.get("bible_version")
            for c in shot.get("characters", []) if isinstance(c, dict)
        }
        actual_characters = {
            c.get("character_id"): c.get("bible_version")
            for c in item.get("characters", []) if isinstance(c, dict)
        }
        if expected_characters != actual_characters:
            errors.append(f"{shot_id}: QC character IDs/versions do not match storyboard pins.")
            all_approved = False

        checks = item.get("checks") or {}
        missing_checks = [key for key in CHECKS if checks.get(key) not in {"PASS", "FAIL", "PENDING"}]
        if missing_checks:
            errors.append(f"{shot_id}: missing or invalid checks: {', '.join(missing_checks)}.")
            all_approved = False
        failed_checks = [key for key in CHECKS if checks.get(key) == "FAIL"]
        pending_checks = [key for key in CHECKS if checks.get(key) != "PASS"]
        decision = item.get("decision")
        if decision == "APPROVED":
            if failed_checks or pending_checks:
                errors.append(f"{shot_id}: cannot approve with failed or pending checks.")
                all_approved = False
            if not item.get("reviewer") or not item.get("reviewed_at"):
                errors.append(f"{shot_id}: approval requires reviewer and reviewed_at.")
                all_approved = False
        else:
            all_approved = False
            if decision not in {"PENDING", "REVISION_REQUIRED", "REJECTED"}:
                errors.append(f"{shot_id}: invalid QC decision {decision}.")

    missing = sorted(set(shots) - seen)
    if missing:
        errors.append("Missing QC records for storyboard shots: " + ", ".join(missing))
        all_approved = False

    report_status = report.get("status")
    if report_status == "APPROVED" and not all_approved:
        errors.append("Report cannot be APPROVED until every storyboard shot passes all checks.")
    if report_status not in {"DRAFT", "REVIEW", "APPROVED", "BLOCKED"}:
        errors.append(f"Invalid report status: {report_status}.")

    if errors:
        print(f"VISUAL QC VALIDATION FAILED ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1

    if report_status == "APPROVED":
        print("VISUAL QC VALIDATION PASSED — all shots have human approval.")
    else:
        print(f"VISUAL QC STRUCTURE PASSED — report status: {report_status}; human review is not complete.")
    print(f"Episode: {episode_id} | QC shot records: {len(qc_items)}")
    print("Note: this validator checks metadata and files; it does not judge visual similarity.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
