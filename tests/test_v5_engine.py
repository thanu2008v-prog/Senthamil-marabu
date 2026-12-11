import pathlib
import sys
import unittest

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from senthamil_marabu import UnifiedAIConsole, InputInspector, CreativeStudio, SeyaliTranslator


class TestV5Engine(unittest.TestCase):
    def test_input_inspector_sandhi_and_colloquial(self):
        result = InputInspector().inspect_and_transform("அவன் அங்கு சென்றான் போய் சேர்ந்தான் வந்துட்டு இருக்கிறான்")
        self.assertIn("அங்குச் சென்றான்", result["transformed_output"])
        self.assertIn("போய்ச்சேர்ந்தான்", result["transformed_output"].replace(" ", ""))
        self.assertIn("வந்துவிட்டு", result["transformed_output"])
        self.assertGreaterEqual(len(result["issues"]), 3)

    def test_external_mt_audit(self):
        result = SeyaliTranslator().audit_and_correct_external_translation(
            "Although he went there with a friend, he returned quickly.",
            "அவன் நண்பனுடன் அங்கு சென்றான்.")
        self.assertIn("அங்குச் சென்றான்", result["corrected_tamil"])
        self.assertGreaterEqual(len(result["structural_plan"]["detected_clauses"]), 1)

    def test_creative_studio(self):
        studio = CreativeStudio()
        poem = studio.validate_poetry("அகர முதல எழுத்தெல்லாம் ஆதி\nபகவன் முதற்றே உலகு", "venpaa")
        self.assertEqual(poem["line_count"], 2)
        essay = studio.validate_essay_or_prose("# தமிழ் இலக்கணம்\n## அறிமுகம்\nதொல்காப்பியம் ஒரு இலக்கண நூல்.", "essay")
        self.assertTrue(essay["utti_checklist"]["nutaliyatu_arital_title"])

    def test_console_commands(self):
        console = UnifiedAIConsole()
        self.assertEqual(console.handle("inspect: ஓடா புலி")["mode"], "input_inspector")
        self.assertEqual(console.handle("audit_mt: Give it to the teacher || ஆசிரியருக்குக் கொடு")["mode"], "external_mt_audit")
        self.assertEqual(console.handle("CUDA")["mode"], "kel")


if __name__ == "__main__":
    unittest.main(verbosity=2)
