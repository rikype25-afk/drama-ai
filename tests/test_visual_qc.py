#!/usr/bin/env python3
"""Smoke tests for the DRAMA-AI Visual QC validator."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "scripts" / "validate_visual_qc.py"
CHECKS = {
    key: "PENDING" for key in (
        "face_identity", "hair", "skin_tone", "body_proportions", "wardrobe",
        "accessories_props", "age_presentation", "anatomy_artifacts", "framing_focus",
        "lighting_environment", "shot_to_shot_continuity",
    )
}


class VisualQCTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "generated/SHOT-001").mkdir(parents=True)
        output = self.root / "generated/SHOT-001/output.mp4"
        output.write_bytes(b"test-video-bytes")
        digest = hashlib.sha256(output.read_bytes()).hexdigest()

        self.manifest = self.root / "episode-manifest.json"
        self.storyboard = self.root / "storyboard.json"
        self.report = self.root / "visual-qc-report.json"
        self.manifest.write_text(json.dumps({"episode_id": "EP-001"}), encoding="utf-8")
        self.storyboard.write_text(json.dumps({
            "episode_id": "EP-001",
            "shots": [{"shot_id": "SHOT-001", "characters": []}]
        }), encoding="utf-8")
        self.report.write_text(json.dumps({
            "episode_id": "EP-001",
            "report_version": "0.1.0",
            "status": "DRAFT",
            "shots": [{
                "shot_id": "SHOT-001",
                "output": {
                    "relative_path": "generated/SHOT-001/output.mp4",
                    "sha256": digest
                },
                "characters": [],
                "checks": CHECKS,
                "decision": "PENDING",
                "reviewer": None,
                "reviewed_at": None,
                "notes": "Smoke test"
            }]
        }), encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_validator(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable, str(VALIDATOR),
                "--report", str(self.report),
                "--package-root", str(self.root),
                "--manifest", str(self.manifest),
                "--storyboard", str(self.storyboard),
            ],
            capture_output=True, text=True, check=False,
        )

    def test_valid_draft_report_passes_structure_validation(self) -> None:
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("VISUAL QC STRUCTURE PASSED", result.stdout)

    def test_checksum_mismatch_is_rejected(self) -> None:
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["shots"][0]["output"]["sha256"] = "0" * 64
        self.report.write_text(json.dumps(report), encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SHA-256 mismatch", result.stdout)

    def test_path_traversal_is_rejected(self) -> None:
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["shots"][0]["output"]["relative_path"] = "../outside.mp4"
        self.report.write_text(json.dumps(report), encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing or path is unsafe", result.stdout)


if __name__ == "__main__":
    unittest.main()
