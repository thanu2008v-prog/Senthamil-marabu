import json
import tempfile
import unittest
from pathlib import Path

from scripts.olai_validator import OlaiChuvadiValidator


VALID_TEMPLATE = """# செந்தமிழ் மரபு — வழிநூல் ஓலைச்சுவடி

## ஏடு ௧ (முன்பக்கம்) — காப்பு

வளந்தமிழ் மரபே.

## ஏடு ௧ (பின்பக்கம்) — பாயிரம்

* **முதல் நூல்:** தொல்காப்பியம்.
* **வழிநூல் நெறி:** தொகுத்தல், விரித்தல், தொகைவிரி.
* **அளவுகோல்:** நூல் சான்றே.

### நூற்பா ௧

> அகர முதல னகர இறுவாய்

* **காண்டிகை — பொருள்:** எழுத்து முதன்மை.
* **காண்டிகை — ஏது:** வரிசை விதி.
* **காண்டிகை — எடுத்துக்காட்டு:** அ, ஆ.
* **நூற்பாச் சான்று:** எழுத்து. ௧
* **துணிவு:** நூலில் நேரடியாக

## ஏடு ௨ (பின்பக்கம்) — நிறைவு

* **சுவடி முற்றும்.**
"""


class TestOlaiChuvadiValidator(unittest.TestCase):
    def test_world_comparison_is_explicitly_a_reconstruction(self):
        comparison = Path(__file__).resolve().parent.parent / "docs" / "OLAI_OPPEEDU.md"
        text = comparison.read_text(encoding="utf-8")
        self.assertIn("மீளுருவாக்கம்", text)
        self.assertIn("புரதநிலைப் பிரதியல்ல", text)
        self.assertIn("உண்மையான சுவடியைக் காட்ட", text)

    def test_valid_template(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "sample.md"
            file_path.write_text(VALID_TEMPLATE, encoding="utf-8")
            report = OlaiChuvadiValidator(temp_dir).validate_file(file_path)
            self.assertEqual(report["நிலை"], "உறுதி")
            self.assertEqual(report["பிழைகள்"], [])
            self.assertEqual(report["மொத்த_நூற்பாக்கள்"], 1)

    def test_missing_sections_are_reported(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "sample.md"
            file_path.write_text("### நூற்பா ௧\n> சுட்டு\n", encoding="utf-8")
            report = OlaiChuvadiValidator(temp_dir).validate_file(file_path)
            self.assertEqual(report["நிலை"], "சீரமைப்பு தேவை")
            self.assertGreaterEqual(len(report["பிழைகள்"]), 6)

    def test_json_output_is_valid_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            karpanai = root / "karpanai"
            karpanai.mkdir()
            (karpanai / "moolam.json").write_text(
                json.dumps({"ஏடு": "௧", "நூற்பா": "௧"}, ensure_ascii=False),
                encoding="utf-8",
            )
            validator = OlaiChuvadiValidator(karpanai)
            validator.report_file = root / "data_v2" / "validation.json"
            summary = validator.run_all()
            self.assertEqual(summary["சரிபார்க்கப்பட்ட_கோப்புகள்"], 1)
            self.assertTrue(validator.report_file.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
