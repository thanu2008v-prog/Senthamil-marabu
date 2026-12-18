import unittest

from karpanai.sutra_derivation import build_rules, load_corpus, verify


class TestSutraDerivation(unittest.TestCase):
    def test_all_1602_records_form_derivable_rules_with_source_evidence(self):
        rules = build_rules()
        _, source = load_corpus()
        report = verify(rules, source)
        self.assertEqual(len(rules), 1602)
        self.assertEqual(report["நிலை"], "தேர்ச்சி")
        self.assertEqual(report["அதிகாரம்_எண்ணிக்கை"], {"ezhu": 483, "sol": 463, "porul": 656})

    def test_source_mismatch_is_detected_instead_of_silently_fixed(self):
        rules = build_rules()
        _, source = load_corpus()
        changed = dict(source)
        changed["ezhu.1"] = "இந்த மாறுபட்ட மூலப்பாடம்"
        report = verify(rules, changed)
        mismatches = [e for e in report["பிழைகள்"] if e["குறியீடு"] == "SOURCE_MISMATCH"]
        self.assertIn("ezhu.1", {e["id"] for e in mismatches})


if __name__ == "__main__":
    unittest.main(verbosity=2)
