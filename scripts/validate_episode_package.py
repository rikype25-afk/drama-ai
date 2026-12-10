#!/usr/bin/env python3
"""Validate a DRAMA-AI episode package before local scene production."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


class PackageError(Exception):
    pass


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise PackageError(f"File not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise PackageError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PackageError(f"Expected a JSON object: {path}")
    return value


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--storyboard", type=Path, required=True)
    parser.add_argument("--continuity", type=Path, required=True)
    parser.add_argument("--characters-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        manifest = load_json(args.manifest)
        storyboard = load_json(args.storyboard)
        continuity = load_json(args.continuity)
        if not args.characters_dir.is_dir():
            raise PackageError(f"Character directory not found: {args.characters_dir}")
        character_files = sorted(args.characters_dir.rglob("*.json"))
        bibles = {}
        for path in character_files:
            try:
                bible = load_json(path)
            except PackageError:
                continue
            cid = bible.get("character_id")
            if cid:
                if cid in bibles:
                    raise PackageError(f"Duplicate Character Bible ID {cid}: {bibles[cid][0]} and {path}")
                bibles[cid] = (path, bible)
    except PackageError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    episode_id = manifest.get("episode_id")
    series_id = manifest.get("series_id")
    target = manifest.get("target_duration_seconds")
    require(isinstance(episode_id, str) and bool(episode_id), "Manifest episode_id is required.", errors)
    require(isinstance(series_id, str) and bool(series_id), "Manifest series_id is required.", errors)
    require(isinstance(target, (int, float)) and not isinstance(target, bool) and 60 <= target <= 90,
            "Manifest target_duration_seconds must be between 60 and 90.", errors)
    require(manifest.get("status") in {"STORYBOARD_APPROVED", "PRODUCTION"},
            "Manifest status must be STORYBOARD_APPROVED or PRODUCTION.", errors)

    approval = manifest.get("approval") or {}
    require(approval.get("script") == "APPROVED", "Script approval must be APPROVED.", errors)
    require(approval.get("storyboard") == "APPROVED", "Storyboard approval must be APPROVED.", errors)

    require(storyboard.get("episode_id") == episode_id, "Storyboard episode_id does not match manifest.", errors)
    require(storyboard.get("status") == "APPROVED", "Storyboard status must be APPROVED.", errors)
    require(continuity.get("series_id") == series_id, "Continuity series_id does not match manifest.", errors)
    require(continuity.get("status") == "APPROVED", "Series continuity state must be APPROVED.", errors)
    require(manifest.get("continuity_state_revision") == continuity.get("revision"),
            "Manifest continuity_state_revision does not match the current continuity revision.", errors)

    state_chars = continuity.get("characters", [])
    state_by_id = {c.get("character_id"): c for c in state_chars if isinstance(c, dict)}
    pins = manifest.get("character_pins", [])
    pin_by_id = {}
    for pin in pins:
        if not isinstance(pin, dict):
            errors.append("Each character pin must be an object.")
            continue
        cid = pin.get("character_id")
        if cid in pin_by_id:
            errors.append(f"Duplicate character pin: {cid}")
        pin_by_id[cid] = pin
        require(cid in state_by_id, f"Character {cid} is missing from series continuity state.", errors)
        if cid in state_by_id:
            require(state_by_id[cid].get("character_bible_version") == pin.get("character_bible_version"),
                    f"Continuity state Bible version mismatch for {cid}.", errors)
        found = bibles.get(cid)
        require(found is not None, f"No Character Bible JSON found for {cid}.", errors)
        if found:
            _, bible = found
            require(bible.get("status") == "APPROVED", f"Character Bible {cid} is not APPROVED.", errors)
            require(bible.get("bible_version") == pin.get("character_bible_version"),
                    f"Character Bible version mismatch for {cid}.", errors)
            refs = bible.get("references", [])
            require(bool(refs), f"Character {cid} has no canonical references.", errors)
            require(any(isinstance(r, dict) and r.get("approval") == "APPROVED" for r in refs),
                    f"Character {cid} has no approved canonical reference.", errors)

    shots = storyboard.get("shots", [])
    require(isinstance(shots, list) and len(shots) > 0, "Storyboard must contain at least one shot.", errors)
    seen_shots = set()
    cursor = 0.0
    for index, shot in enumerate(shots if isinstance(shots, list) else []):
        if not isinstance(shot, dict):
            errors.append(f"Shot at index {index} must be an object.")
            continue
        shot_id = shot.get("shot_id")
        require(isinstance(shot_id, str) and bool(shot_id), f"Shot {index} has no shot_id.", errors)
        if shot_id in seen_shots:
            errors.append(f"Duplicate shot_id: {shot_id}")
        seen_shots.add(shot_id)
        start = shot.get("start_seconds")
        duration = shot.get("duration_seconds")
        require(isinstance(start, (int, float)) and not isinstance(start, bool), f"{shot_id}: invalid start_seconds.", errors)
        require(isinstance(duration, (int, float)) and not isinstance(duration, bool) and duration > 0,
                f"{shot_id}: duration_seconds must be positive.", errors)
        if isinstance(start, (int, float)) and isinstance(duration, (int, float)) and duration > 0:
            require(abs(float(start) - cursor) <= 0.05,
                    f"{shot_id}: expected start at {cursor:.2f}s, got {float(start):.2f}s (gap/overlap).", errors)
            cursor = float(start) + float(duration)
        require(shot.get("review_status") == "APPROVED", f"{shot_id}: review_status must be APPROVED.", errors)
        require(bool(shot.get("continuity_notes")), f"{shot_id}: continuity_notes are required.", errors)
        for appearance in shot.get("characters", []):
            if not isinstance(appearance, dict):
                errors.append(f"{shot_id}: character appearance must be an object.")
                continue
            cid = appearance.get("character_id")
            require(cid in pin_by_id, f"{shot_id}: character {cid} is not pinned in manifest.", errors)
            if cid in pin_by_id:
                require(appearance.get("bible_version") == pin_by_id[cid].get("character_bible_version"),
                        f"{shot_id}: Bible version mismatch for {cid}.", errors)

    if isinstance(target, (int, float)) and abs(cursor - float(target)) > 0.05:
        errors.append(f"Storyboard total is {cursor:.2f}s; manifest target is {float(target):.2f}s.")

    if errors:
        print(f"EPISODE PREFLIGHT FAILED ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1

    print("EPISODE PREFLIGHT PASSED")
    print(f"Series: {series_id} | Episode: {episode_id}")
    print(f"Continuity revision: {continuity.get('revision')}")
    print(f"Character pins: {len(pin_by_id)} | Approved shots: {len(shots)}")
    print(f"Storyboard duration: {cursor:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
