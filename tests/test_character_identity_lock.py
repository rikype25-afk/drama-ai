#!/usr/bin/env python3
"""Smoke tests for DRAMA-AI character identity lock utility."""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "character_identity_lock.py"

class IdentityLockTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        refs = self.root / "assets/characters/CHAR-001/references"
        refs.mkdir(parents=True)
        image = refs / "front.png"
        image.write_bytes(b"canonical-reference-image")
        checksum = hashlib.sha256(image.read_bytes()).hexdigest()
        self.bible = self.root / "bible.json"
        self.lock = self.root / "identity-locks/0.1.0.json"
        bible = {
            "character_id": "CHAR-001", "name": "Test Character",
            "bible_version": "0.1.0", "status": "APPROVED",
            "physical_identity": {
                "face": {"shape": "oval", "eyes": "brown"},
                "skin_tone": "medium", "hair": {"color": "black", "style": "short"},
                "body": {"build": "slim", "proportions": "balanced"}
            },
            "wardrobe": [{"item_id": "OUTFIT-01", "description": "Blue jacket", "continuity_rule": "same"}],
            "continuity": {
                "invariants": ["black short hair"], "human_review_required": True,
                "identity_guarantee": False, "approved_by": "Reviewer", "approved_at": "2026-12-10"
            },
            "references": [{
                "reference_id": "REF-FRONT", "view": "front", "asset_path": "assets/characters/CHAR-001/references/front.png",
                "approval": "APPROVED", "sha256": checksum, "version": "1"
            }]
        }
        self.bible.write_text(json.dumps(bible), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self, mode):
        return subprocess.run([
            sys.executable, str(SCRIPT), mode,
            "--bible", str(self.bible), "--package-root", str(self.root),
            "--lock", str(self.lock)
        ], capture_output=True, text=True, check=False)

    def test_create_then_verify(self):
        created = self.run_tool("--create")
        self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
        verified = self.run_tool("--verify")
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        self.assertIn("IDENTITY LOCK VERIFIED", verified.stdout)

    def test_identity_drift_is_detected(self):
        self.assertEqual(self.run_tool("--create").returncode, 0)
        bible = json.loads(self.bible.read_text(encoding="utf-8"))
        bible["physical_identity"]["hair"]["style"] = "long"
        self.bible.write_text(json.dumps(bible), encoding="utf-8")
        result = self.run_tool("--verify")
        self.assertEqual(result.returncode, 1)
        self.assertIn("IDENTITY DRIFT", result.stderr)

    def test_existing_lock_is_not_overwritten(self):
        self.assertEqual(self.run_tool("--create").returncode, 0)
        result = self.run_tool("--create")
        self.assertEqual(result.returncode, 1)
        self.assertIn("already exists", result.stderr)

if __name__ == "__main__":
    unittest.main()
