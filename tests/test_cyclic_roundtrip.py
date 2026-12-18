import pathlib
import sys
import unittest

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from senthamil_marabu import (
    BilingualEngine, BookGapDetector, InputInspector, LanguageProfile,
    UnifiedAIConsole, UniversalTranslator, apply_number_sandhi,
    int_to_classical_tamil, normalize_tamil_spacing_and_symbols,
    tamil_numeral_to_int,
)


class TestCyclicRoundTrip(unittest.TestCase):
    def setUp(self):
        self.engine = BilingualEngine(data_root=BASE)
        self.inspector = InputInspector(self.engine)
        self.gap_detector = BookGapDetector(self.engine)
        self.utrans = UniversalTranslator(self.engine)
        self.console = UnifiedAIConsole(engine=self.engine)

    def test_tamil_numeral_roundtrip_and_sandhi(self):
        for number in (0, 1, 10, 14, 32, 37, 52, 82, 108, 158, 198, 229, 250, 419, 443, 451, 483, 653, 655, 656, 1602):
            classical = int_to_classical_tamil(number)
            self.assertEqual(tamil_numeral_to_int(classical), number)
        self.assertEqual(tamil_numeral_to_int("௧௬௦௨"), 1602)
        self.assertEqual(apply_number_sandhi(1, 10)["tamil_form"], "ஒருபஃது")
        self.assertEqual(apply_number_sandhi(9, 100)["tamil_form"], "தொள்ளாயிரம்")

    def test_spacing_symbols_and_sandhi_idempotence(self):
        dirty = "அவன்  அங்கு ச் சென்றான் , தமிழ்--இலக்கணம்  சிறந்தது ."
        first = normalize_tamil_spacing_and_symbols(dirty)
        self.assertIn("அங்குச் சென்றான்", first["normalized"])
        self.assertIn("—", first["normalized"])
        self.assertNotIn(" ,", first["normalized"])
        second = normalize_tamil_spacing_and_symbols(first["normalized"])
        self.assertEqual(second["changes"], [])
        inspected = self.inspector.inspect_and_transform(dirty)
        self.assertIn("orthography_report", inspected)

    def test_book_gap_detection_and_enrichment_cycle(self):
        audit = self.gap_detector.audit_27_iyals_coverage()
        self.assertEqual(audit["covered_count"], 27)
        partial = BilingualEngine(data_root=BASE)
        partial.entries = [entry for entry in partial.entries if "உவம" not in str(entry)]
        detector = BookGapDetector(partial)
        before = detector.detect_topic_gaps("உவமவியல் போல simile")
        self.assertTrue(before["gap_detected"])
        detector.enrich_missing_rules([{"id": "BM_TEST", "domain": "semantics",
                                        "english_term": "Simile", "tamil_term": "உவமவியல் போல"}],
                                      persist=False)
        self.assertFalse(detector.detect_topic_gaps("உவமவியல் போல simile")["gap_detected"])

    def test_universal_translation(self):
        french = self.utrans.plan_universal_translation("L'amour ressemble a la pluie.", "fr", "ta", "literary_poetry")
        self.assertIn("Mirror branching", french["tolkappiyam_pivot"]["branching_transform"])
        japanese = self.utrans.plan_universal_translation("Rust ownership protects memory.", "ja", "ta", "technical_computing")
        self.assertIn("Parallel branching", japanese["tolkappiyam_pivot"]["branching_transform"])
        arabic = self.utrans.plan_universal_translation("Article 1 protects rights.", "ar", "ta", "legal_formal")
        self.assertEqual(arabic["source_language"]["script_direction"], "RTL")
        self.utrans.register_language(LanguageProfile("sw", "Swahili", "SVO", "right", "analytic", "medium", "LTR"))
        swahili = self.utrans.plan_universal_translation("Jambo.", "sw", "ta")
        self.assertEqual(swahili["source_language"]["name"], "Swahili")

    def test_unified_console_commands(self):
        self.assertEqual(self.console.ask("numeral: 653")["classical_tamil"], "௬௱௫௰௩")
        self.assertEqual(self.console.ask("numeral: ௬௱௫௰௩")["arabic"], 653)
        self.assertEqual(self.console.ask("gaps: all")["result"]["covered_count"], 27)
        translation = self.console.ask("utrans: de->ta | academic_research | Tolkappiyam is formal.")
        self.assertEqual(translation["mode"], "universal_translation")


if __name__ == "__main__":
    unittest.main(verbosity=2)
