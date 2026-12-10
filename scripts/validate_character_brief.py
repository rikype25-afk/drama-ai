#!/usr/bin/env python3
"""Validate DRAMA-AI Character Creation Brief metadata using only Python stdlib."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
REQUIRED = ("character_id", "brief_version", "status", "character_name", "creative_direction", "story_role", "visual_design", "continuity_rules", "reference_rights")
def validate(data: dict) -> list[str]:
    errors = [f"missing required field: {k}" for k in REQUIRED if k not in data]
    if errors: return errors
    if not isinstance(data["character_id"], str) or not re.fullmatch(r"CHAR-[A-Z0-9-]+", data["character_id"]): errors.append("character_id must match CHAR-[A-Z0-9-]+")
    if not isinstance(data["brief_version"], str) or not re.fullmatch(r"\d+\.\d+\.\d+", data["brief_version"]): errors.append("brief_version must use semantic versioning")
    if data["status"] not in ("DRAFT", "REVIEW", "APPROVED"): errors.append("invalid status")
    if not isinstance(data["character_name"], str) or not data["character_name"].strip(): errors.append("character_name cannot be empty")
    for section, keys in (("creative_direction", ("genre","world","visual_style")), ("story_role", ("role","age_presentation","personality","motivation")), ("visual_design", ("silhouette","face","skin_tone","hair","body","wardrobe","signature_details")), ("reference_rights", ("source_status","rights_notes"))):
        value = data[section]
        if not isinstance(value, dict): errors.append(f"{section} must be an object"); continue
        for key in keys:
            if key not in value: errors.append(f"{section}.{key} is required")
    rights = data["reference_rights"]
    if isinstance(rights, dict) and rights.get("source_status") not in ("ORIGINAL_DESIGN","USER_OWNED","LICENSED","PERMISSION_PENDING","UNKNOWN"): errors.append("reference_rights.source_status is invalid")
    if not isinstance(data["continuity_rules"], list) or not data["continuity_rules"]: errors.append("continuity_rules must contain at least one invariant")
    if data["status"] == "APPROVED":
        placeholders = []
        def scan(value, path=""):
            if isinstance(value, str) and value.strip().upper() == "TBD": placeholders.append(path or "value")
            elif isinstance(value, dict):
                for k,v in value.items(): scan(v, f"{path}.{k}" if path else k)
            elif isinstance(value, list):
                for i,v in enumerate(value): scan(v, f"{path}[{i}]")
        scan(data)
        if placeholders: errors.append("APPROVED brief contains TBD placeholders: " + ", ".join(placeholders[:8]))
        if isinstance(rights, dict) and rights.get("source_status") in ("UNKNOWN","PERMISSION_PENDING"): errors.append("APPROVED brief requires verified reference rights/provenance")
    return errors
def main() -> int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--brief",type=Path,required=True); a=p.parse_args()
    try: data=json.loads(a.brief.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: print(f"INVALID: {exc}"); return 1
    if not isinstance(data,dict): print("INVALID: brief root must be a JSON object"); return 1
    errors=validate(data)
    if errors:
        print("INVALID CHARACTER BRIEF")
        for error in errors: print(f"- {error}")
        return 1
    print(f"CHARACTER BRIEF VALID: {data['character_id']} ({data['status']})"); return 0
if __name__ == "__main__": raise SystemExit(main())
