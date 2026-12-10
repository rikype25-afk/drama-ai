#!/usr/bin/env python3
"""Create a safe, editable DRAMA-AI character authoring package."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

VIEWS = ("front", "three-quarter", "profile", "back", "expressions", "full-body")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character-id", required=True)
    parser.add_argument("--name", default="TBD")
    parser.add_argument("--output", type=Path, default=Path("character-package"))
    parser.add_argument("--template", type=Path, default=Path("config/templates/character-bible.example.json"))
    parser.add_argument("--brief-template", type=Path, default=Path("config/templates/character-creation-brief.example.json"))
    args = parser.parse_args()
    if not re.fullmatch(r"CHAR-[A-Z0-9-]+", args.character_id):
        parser.error("--character-id must match CHAR-[A-Z0-9-]+")
    root = args.output.resolve()
    if root.exists() and any(root.iterdir()):
        parser.error(f"Output directory is not empty; refusing to overwrite: {root}")
    if not args.template.is_file() or not args.brief_template.is_file():
        parser.error("Character Bible and creation brief templates must both exist")
    root.mkdir(parents=True, exist_ok=True)
    for view in VIEWS:
        (root / "references" / view).mkdir(parents=True, exist_ok=True)
    (root / "reviews").mkdir(parents=True, exist_ok=True)
    bible = json.loads(args.template.read_text(encoding="utf-8"))
    brief = json.loads(args.brief_template.read_text(encoding="utf-8"))
    bible["character_id"] = args.character_id
    bible["name"] = args.name.strip() or "TBD"
    brief["character_id"] = args.character_id
    brief["character_name"] = args.name.strip() or "TBD"
    (root / "bible.json").write_text(json.dumps(bible, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (root / "character-creation-brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checklist = ["# Character Creation Checklist", "", "## Authoring", "- [ ] Creative direction and story role completed", "- [ ] Age presentation and visual identity defined", "- [ ] Silhouette, face, hair, skin, body and wardrobe specified", "- [ ] Signature details, props and voice direction reviewed", "- [ ] Continuity invariants are concrete and testable", "", "## Visual references", *[f"- [ ] {view} view added and reviewed" for view in VIEWS], "", "## Rights and approval", "- [ ] Reference provenance and rights verified", "- [ ] Character Bible updated with reference IDs and SHA-256 checksums", "- [ ] Human review recorded with reviewer and date", "- [ ] Character Bible approved before identity lock", ""]
    (root / "CHARACTER-CHECKLIST.md").write_text("\n".join(checklist), encoding="utf-8")
    (root / "reviews" / "character-review.md").write_text("# Character Review\n\n- Status: DRAFT\n- Reviewer: TBD\n- Date: TBD\n\n## Identity and design notes\nTBD\n\n## Required revisions\nTBD\n\n## Decision\nPENDING\n", encoding="utf-8")
    (root / "README.md").write_text("# DRAMA-AI Character Package\n\nAll files start as DRAFT. This package is an authoring scaffold, not generated or approved character art. Complete the brief, add rights-cleared reference assets, update the Character Bible and obtain human approval before creating an identity lock.\n", encoding="utf-8")
    print(f"CHARACTER PACKAGE CREATED: {root}")
    print("Status: DRAFT — no image generation or external API was used.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
