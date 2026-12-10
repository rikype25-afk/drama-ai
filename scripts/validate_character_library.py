#!/usr/bin/env python3
"""Validate a DRAMA-AI character library and its canonical reference assets."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ID_RE = re.compile(r"^CHAR-[A-Z0-9-]+$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")

def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: cannot read valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return data

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_asset(root: Path, raw: str) -> Path | None:
    rel = Path(raw)
    if rel.is_absolute() or ".." in rel.parts:
        return None
    candidate = (root / rel).resolve()
    if root not in candidate.parents:
        return None
    return candidate

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--characters-dir", type=Path, required=True)
    parser.add_argument("--package-root", type=Path, required=True)
    args = parser.parse_args()
    char_root = args.characters_dir.resolve()
    package_root = args.package_root.resolve()
    if not char_root.is_dir():
        print(f"INPUT ERROR: character directory not found: {char_root}", file=sys.stderr)
        return 2

    errors: list[str] = []
    seen_ids: set[str] = set()
    total_refs = 0
    approved = 0
    for bible_path in sorted(char_root.glob("*/bible.json")):
        try:
            bible = load_json(bible_path)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        cid = bible.get("character_id")
        if not isinstance(cid, str) or not ID_RE.fullmatch(cid):
            errors.append(f"{bible_path}: invalid character_id")
            continue
        if cid in seen_ids:
            errors.append(f"{bible_path}: duplicate character_id {cid}")
        seen_ids.add(cid)
        if bible_path.parent.name != cid:
            errors.append(f"{bible_path}: folder name must equal character_id {cid}")
        if not isinstance(bible.get("name"), str) or not bible["name"].strip():
            errors.append(f"{cid}: name is required")
        if not isinstance(bible.get("bible_version"), str) or not VERSION_RE.fullmatch(bible["bible_version"]):
            errors.append(f"{cid}: bible_version must use MAJOR.MINOR.PATCH")
        if bible.get("status") not in {"DRAFT", "REVIEW", "APPROVED", "DEPRECATED"}:
            errors.append(f"{cid}: invalid status")
        physical = bible.get("physical_identity") or {}
        for field in ("face", "skin_tone", "hair", "body"):
            if field not in physical:
                errors.append(f"{cid}: physical_identity.{field} is missing")
        continuity = bible.get("continuity") or {}
        invariants = continuity.get("invariants", [])
        if not isinstance(invariants, list) or not invariants or any(not str(x).strip() for x in invariants):
            errors.append(f"{cid}: at least one explicit continuity invariant is required")
        if continuity.get("human_review_required") is not True:
            errors.append(f"{cid}: human_review_required must be true")
        if continuity.get("identity_guarantee") is True:
            errors.append(f"{cid}: identity guarantee cannot be true")

        refs = bible.get("references", [])
        if not isinstance(refs, list):
            errors.append(f"{cid}: references must be an array")
            refs = []
        ref_ids: set[str] = set()
        approved_refs = 0
        for ref in refs:
            if not isinstance(ref, dict):
                errors.append(f"{cid}: each reference must be an object")
                continue
            rid = ref.get("reference_id")
            if not isinstance(rid, str) or not rid.strip():
                errors.append(f"{cid}: reference_id is required")
            elif rid in ref_ids:
                errors.append(f"{cid}: duplicate reference_id {rid}")
            else:
                ref_ids.add(rid)
            total_refs += 1
            relpath = ref.get("asset_path")
            if not isinstance(relpath, str) or not relpath.strip():
                errors.append(f"{cid}/{rid}: asset_path is required")
                continue
            asset = safe_asset(package_root, relpath)
            if asset is None:
                errors.append(f"{cid}/{rid}: unsafe asset path {relpath}")
                continue
            if not asset.is_file():
                errors.append(f"{cid}/{rid}: reference file missing: {relpath}")
                continue
            expected = ref.get("sha256")
            if expected and digest(asset).lower() != str(expected).lower():
                errors.append(f"{cid}/{rid}: SHA-256 mismatch")
            if ref.get("approval") == "APPROVED":
                approved_refs += 1

        if bible.get("status") == "APPROVED":
            approved += 1
            if not refs:
                errors.append(f"{cid}: approved bible must include canonical visual references")
            if approved_refs < 1:
                errors.append(f"{cid}: approved bible must have at least one APPROVED reference")
            if continuity.get("approved_by") in (None, "") or continuity.get("approved_at") in (None, ""):
                errors.append(f"{cid}: approved bible requires approver and approval date")

    if not seen_ids:
        errors.append(f"No character bible files found under {char_root} (expected */bible.json).")
    if errors:
        print(f"CHARACTER LIBRARY VALIDATION FAILED ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1
    print("CHARACTER LIBRARY VALIDATION PASSED")
    print(f"Characters: {len(seen_ids)} | Approved: {approved} | References: {total_refs}")
    print("Reference paths are contained within the package root; declared checksums match.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
