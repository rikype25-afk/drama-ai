#!/usr/bin/env python3
"""Create a clean DRAMA-AI episode workspace package without overwriting files."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--series-id", required=True, help="Example: SERIES-001")
    parser.add_argument("--episode-id", required=True, help="Example: EP-001")
    parser.add_argument("--title", required=True)
    parser.add_argument("--genre", default="TBD")
    parser.add_argument("--output", type=Path, default=Path("episode-workspace"))
    args = parser.parse_args()
    if not re.fullmatch(r"SERIES-[A-Z0-9-]+", args.series_id):
        parser.error("--series-id must match SERIES-[A-Z0-9-]+")
    if not re.fullmatch(r"EP-[A-Z0-9-]+", args.episode_id):
        parser.error("--episode-id must match EP-[A-Z0-9-]+")
    if not args.title.strip():
        parser.error("--title cannot be empty")
    root = args.output.resolve()
    if root.exists() and any(root.iterdir()):
        parser.error(f"Output directory is not empty; refusing to overwrite: {root}")
    folders = ("characters", "assets/references", "assets/locations", "assets/props",
               "scene-jobs", "generated", "reviews", "scripts")
    for folder in folders:
        (root / folder).mkdir(parents=True, exist_ok=True)
    manifest = {
        "series_id": args.series_id, "episode_id": args.episode_id,
        "title": args.title.strip(), "version": "0.1.0", "status": "DRAFT",
        "language": "id-ID", "target_duration_seconds": 60,
        "genre": {"primary": args.genre.strip() or "TBD", "secondary": None},
        "character_pins": [], "script_path": "scripts/episode-script.md",
        "storyboard_path": "storyboard.json", "continuity_state_revision": "1.0.0",
        "asset_root": "assets",
        "approval": {"script": "PENDING", "storyboard": "PENDING", "final": "PENDING", "approved_by": None}
    }
    storyboard = {
        "episode_id": args.episode_id, "version": "0.1.0", "status": "DRAFT",
        "shots": [{
            "shot_id": "SHOT-001", "scene_id": "SCENE-001", "start_seconds": 0,
            "duration_seconds": 60,
            "purpose": "TBD — define the dramatic purpose of this shot.",
            "action": "TBD — describe visible action only.", "characters": [],
            "camera": {"shot_size": "TBD", "angle": "TBD", "movement": "TBD"},
            "lighting": "TBD", "dialogue": [], "audio_cues": [],
            "continuity_notes": "TBD — record state carried into and out of this shot.",
            "review_status": "PENDING"
        }]
    }
    continuity = {
        "series_id": args.series_id, "revision": "1.0.0", "status": "DRAFT",
        "timeline": {"current_point": "TBD", "calendar_system": "TBD",
                     "notes": "Only record approved canon facts."},
        "characters": [], "relationships": [], "world_facts": [],
        "plot_threads": [], "episode_history": []
    }
    batch = {"episode_id": args.episode_id, "batch_version": "0.1.0",
             "status": "DRAFT", "jobs": []}
    write_json(root / "episode-manifest.json", manifest)
    write_json(root / "storyboard.json", storyboard)
    write_json(root / "series-continuity.json", continuity)
    write_json(root / "scene-jobs/scene-jobs.json", batch)
    (root / "scripts/episode-script.md").write_text(
        f"# {args.title.strip()}\n\n- Series: {args.series_id}\n- Episode: {args.episode_id}\n- Status: DRAFT\n\n"
        "## Logline\nTBD\n\n## Synopsis\nTBD\n\n## Script\nTBD\n", encoding="utf-8")
    (root / "reviews/README.md").write_text(
        "# Human review records\n\nRecord reviewer, date, decision, notes, and required revisions. "
        "Do not mark a scene APPROVED until identity and visual quality both pass review.\n", encoding="utf-8")
    (root / "characters/README.md").write_text(
        "# Character Bible files\n\nStart with CHAR-001/bible.json as a DRAFT example. "
        "Add canonical reference images under CHAR-001/references/ and record stable reference IDs. "
        "Do not mark the bible APPROVED until the references and identity details have been reviewed.\n", encoding="utf-8")
    sample_bible = Path(__file__).resolve().parents[1] / "config/templates/character-bible.example.json"
    character_folder = root / "characters/CHAR-001"
    (character_folder / "references").mkdir(parents=True, exist_ok=True)
    if sample_bible.is_file():
        (character_folder / "bible.json").write_text(sample_bible.read_text(encoding="utf-8"), encoding="utf-8")
    else:
        raise FileNotFoundError(f"Character Bible template missing: {sample_bible}")
    (root / "WORKSPACE-README.md").write_text(
        "# DRAMA-AI Episode Workspace\n\nThis is a blank production scaffold, not an approved episode or generated media. "
        "All statuses start as DRAFT/PENDING. Complete the script, Character Bible pins, storyboard, continuity, "
        "scene jobs and approvals before production.\n\n"
        "## Package files\n- episode-manifest.json — episode metadata and approval state\n"
        "- scripts/episode-script.md — story and dialogue\n- characters/ — Character Bible files\n"
        "- storyboard.json — shot plan\n- series-continuity.json — series canon\n"
        "- scene-jobs/scene-jobs.json — shot-level production jobs\n- assets/ — references and approved assets\n"
        "- generated/ — future local backend outputs\n- reviews/ — human review records\n", encoding="utf-8")
    print(f"WORKSPACE CREATED: {root}")
    print("Status: DRAFT — no AI generation was performed.")
    print("Next: complete script and character references, then storyboard and approvals.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
