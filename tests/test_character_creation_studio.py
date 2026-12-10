import json, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CharacterCreationStudioTests(unittest.TestCase):
    def test_scaffold_creates_expected_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"CHAR-TEST"
            subprocess.run([sys.executable,str(ROOT/"scripts/create_character_package.py"),"--character-id","CHAR-TEST","--name","Test Hero","--output",str(out),"--template",str(ROOT/"config/templates/character-bible.example.json"),"--brief-template",str(ROOT/"config/templates/character-creation-brief.example.json")],check=True,capture_output=True,text=True)
            self.assertTrue((out/"bible.json").is_file()); self.assertTrue((out/"character-creation-brief.json").is_file())
            self.assertTrue((out/"references/front").is_dir()); self.assertTrue((out/"references/expressions").is_dir())
            brief=json.loads((out/"character-creation-brief.json").read_text())
            self.assertEqual(brief["character_id"],"CHAR-TEST"); self.assertEqual(brief["character_name"],"Test Hero"); self.assertEqual(brief["status"],"DRAFT")
    def test_nonempty_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"existing"; out.mkdir(); marker=out/"keep.txt"; marker.write_text("keep")
            result=subprocess.run([sys.executable,str(ROOT/"scripts/create_character_package.py"),"--character-id","CHAR-TEST","--output",str(out),"--template",str(ROOT/"config/templates/character-bible.example.json"),"--brief-template",str(ROOT/"config/templates/character-creation-brief.example.json")],capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0); self.assertEqual(marker.read_text(),"keep")
    def test_draft_passes_and_approved_unknown_rights_fails(self):
        sys.path.insert(0,str(ROOT/"scripts")); from validate_character_brief import validate
        brief=json.loads((ROOT/"config/templates/character-creation-brief.example.json").read_text())
        self.assertEqual(validate(brief),[]); brief["status"]="APPROVED"; self.assertTrue(validate(brief))
if __name__=="__main__": unittest.main()
