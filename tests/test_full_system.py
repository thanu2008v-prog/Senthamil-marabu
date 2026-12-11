import io
import json
import pathlib
import sys
import unittest
from contextlib import redirect_stdout

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from senthamil_marabu import BilingualEngine, CITAVU_CATALOG, SeyaliTranslator, UnifiedAIConsole, utti_audit
from senthamil_marabu.cli import main as cli_main


class MockCoreSM:
    def kel(self, question):
        return {"source": "mock_sm", "question": question, "status": "நேரடியாக"}


class TestSenthamilMarabuFullSystem(unittest.TestCase):
    def setUp(self):
        self.engine = BilingualEngine(data_root=BASE)
        self.translator = SeyaliTranslator(self.engine)
        self.console = UnifiedAIConsole(MockCoreSM(), self.engine)

    def test_bilingual_map_completeness(self):
        self.assertGreaterEqual(len(self.engine.entries), 30)
        domains = {entry["domain"] for entry in self.engine.entries}
        for required in ("phonetics", "morphology", "syntax", "semantics", "pragmatics", "computing", "linguistics", "editorial"):
            self.assertIn(required, domains)

    def test_three_valued_logic(self):
        direct = self.engine.kel("Rust Ownership")
        self.assertEqual(direct["status"], "நேரடியாக")
        missing = self.engine.kel("xyzzy_nonexistent_term_999")
        self.assertEqual(missing["status"], "நூலில் இல்லை")

    def test_case_and_register_mapping(self):
        self.assertTrue(self.engine.map_case("with")["found"])
        self.assertEqual(self.engine.map_case("with")["case"], 3)
        register = self.engine.select_register_verb("inferior_to_superior")
        self.assertTrue(register["found"])
        self.assertEqual(register["verb"], "ஈ")

    def test_citaivu_and_cli(self):
        self.assertEqual(len(CITAVU_CATALOG), 10)
        audit = utti_audit("The event starts at 8 a.m. in the morning.\nTODO: verify.")
        self.assertFalse(audit["passed"])
        codes = {finding["code"] for finding in audit["findings"]}
        self.assertIn("C04", codes)
        self.assertIn("C06", codes)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["--json", "kel", "Q#"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["status"], "நேரடியாக")

    def test_seyali_and_bridge(self):
        payload = self.translator.build_claude_payload(
            "Although he studied with his friend in the library, he rested.")
        plan = payload["tolkappiyam_plan"]
        self.assertTrue(any(case["case"] == 3 for case in plan["detected_cases"]))
        self.assertTrue(any(case["case"] == 7 for case in plan["detected_cases"]))
        self.assertTrue(any(clause["clause_type"] == "concessive_although" for clause in plan["detected_clauses"]))
        self.assertIn("Tolk", payload["system"])
        bridge = self.console.handle("lint: 8 a.m. in the morning.")
        self.assertFalse(bridge["result"]["passed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
