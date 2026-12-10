#!/usr/bin/env python3
"""Create and verify immutable, versioned DRAMA-AI character identity lock records."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
LOCK_SCHEMA_VERSION = "1.0.0"

def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value

def canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()

def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def safe_asset(root: Path, raw: str) -> Path:
    rel = Path(raw)
    if not raw or rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"Unsafe reference asset path: {raw!r}")
    candidate = (root / rel).resolve()
    if root not in candidate.parents or not candidate.is_file():
        raise ValueError(f"Reference asset missing or outside package root: {raw}")
    return candidate

def identity_payload(bible: dict[str, Any], package_root: Path) -> dict[str, Any]:
    physical = bible.get("physical_identity")
    wardrobe = bible.get("wardrobe")
    refs = bible.get("references")
    if not isinstance(physical, dict):
        raise ValueError("physical_identity is required")
    if not isinstance(wardrobe, list):
        raise ValueError("wardrobe must be an array")
    if not isinstance(refs, list) or not refs:
        raise ValueError("At least one canonical reference is required")
    approved_refs = []
    for ref in refs:
        if not isinstance(ref, dict) or ref.get("approval") != "APPROVED":
            continue
        rid, relpath = ref.get("reference_id"), ref.get("asset_path")
        if not isinstance(rid, str) or not rid.strip() or not isinstance(relpath, str):
            raise ValueError("Approved reference requires reference_id and asset_path")
        asset = safe_asset(package_root, relpath)
        actual, declared = file_hash(asset), ref.get("sha256")
        if not isinstance(declared, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", declared):
            raise ValueError(f"{rid}: approved reference must declare SHA-256")
        if actual.lower() != declared.lower():
            raise ValueError(f"{rid}: declared SHA-256 does not match reference file")
        approved_refs.append({
            "reference_id": rid, "view": ref.get("view", ""),
            "asset_path": relpath, "sha256": actual,
            "version": ref.get("version", ""),
            "provenance": ref.get("provenance", ""),
            "license": ref.get("license", "")
        })
    if not approved_refs:
        raise ValueError("At least one APPROVED canonical reference with verified checksum is required")
    approved_refs.sort(key=lambda item: item["reference_id"])
    continuity = bible.get("continuity") or {}
    return {
        "character_id": bible.get("character_id"),
        "bible_version": bible.get("bible_version"),
        "physical_identity": physical,
        "wardrobe": wardrobe,
        "approved_references": approved_refs,
        "continuity_invariants": continuity.get("invariants", [])
    }

def validate_approvals(bible: dict[str, Any]) -> None:
    if bible.get("status") != "APPROVED":
        raise ValueError("Character Bible status must be APPROVED before identity lock")
    if not isinstance(bible.get("character_id"), str) or not re.fullmatch(r"CHAR-[A-Z0-9-]+", bible["character_id"]):
        raise ValueError("Invalid character_id")
    if not isinstance(bible.get("bible_version"), str) or not VERSION_RE.fullmatch(bible["bible_version"]):
        raise ValueError("bible_version must use MAJOR.MINOR.PATCH")
    continuity = bible.get("continuity") or {}
    if continuity.get("human_review_required") is not True or continuity.get("identity_guarantee") is True:
        raise ValueError("Human review must remain required and identity_guarantee must not be true")
    if not continuity.get("approved_by") or not continuity.get("approved_at"):
        raise ValueError("Character Bible approval metadata is required")

def create_lock(bible_path: Path, package_root: Path, output: Path) -> None:
    bible = load_json(bible_path)
    validate_approvals(bible)
    payload = identity_payload(bible, package_root.resolve())
    fingerprint = canonical_hash(payload)
    lock = {
        "lock_schema_version": LOCK_SCHEMA_VERSION, "lock_status": "ACTIVE",
        "character_id": bible["character_id"], "bible_version": bible["bible_version"],
        "identity_fingerprint_sha256": fingerprint,
        "locked_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "approved_by": (bible.get("continuity") or {}).get("approved_by"),
        "approved_at": (bible.get("continuity") or {}).get("approved_at"),
        "identity_payload": payload,
        "change_policy": "Identity changes require a new approved Character Bible version and a new lock. Never overwrite an existing version lock."
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        json.dump(lock, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"IDENTITY LOCK CREATED: {output}")
    print(f"Character: {bible['character_id']} | Bible: {bible['bible_version']}")
    print(f"Fingerprint SHA-256: {fingerprint}")

def verify_lock(bible_path: Path, package_root: Path, lock_path: Path) -> None:
    bible, lock = load_json(bible_path), load_json(lock_path)
    validate_approvals(bible)
    if lock.get("lock_status") != "ACTIVE":
        raise ValueError("Identity lock is not ACTIVE")
    if lock.get("character_id") != bible.get("character_id"):
        raise ValueError("Character ID does not match identity lock")
    if lock.get("bible_version") != bible.get("bible_version"):
        raise ValueError("Bible version does not match identity lock; create a new version lock after approval")
    fingerprint = canonical_hash(identity_payload(bible, package_root.resolve()))
    if fingerprint != lock.get("identity_fingerprint_sha256"):
        raise ValueError("IDENTITY DRIFT: current Character Bible or approved reference assets differ from locked identity")
    if canonical_hash(lock.get("identity_payload")) != fingerprint:
        raise ValueError("Identity lock payload integrity check failed")
    print("IDENTITY LOCK VERIFIED — no canon identity drift detected.")
    print(f"Character: {bible['character_id']} | Bible: {bible['bible_version']}")
    print(f"Fingerprint SHA-256: {fingerprint}")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--create", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--bible", type=Path, required=True)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.create:
            create_lock(args.bible, args.package_root, args.lock)
        else:
            verify_lock(args.bible, args.package_root, args.lock)
    except (ValueError, OSError) as exc:
        print(f"IDENTITY LOCK ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
