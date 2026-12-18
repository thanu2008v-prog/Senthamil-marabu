import unittest
from types import MappingProxyType

from karpanai.two_pass_compiler import TwoPassTolkappiyamCompiler


def sutra(sid, **updates):
    record = {
        "id": sid,
        "moolam": "அகர முதல",
        "nilai": "நூலில் நேரடியாக",
        "pothu": {"kind": "rule", "nested": {"items": ["அ", "ஆ"]}},
    }
    record.update(updates)
    return record


class TestTwoPassTolkappiyamCompiler(unittest.TestCase):
    def test_resolves_forward_reference_after_collecting_symbols(self):
        compiler = TwoPassTolkappiyamCompiler(expected_count=2)
        records = [sutra("ezhu.1"), sutra("ezhu.2")]
        verified = compiler.compile(records, {"ezhu.1": ["ezhu.2"]})
        self.assertEqual([item.sutra_id for item in verified], ["ezhu.1", "ezhu.2"])
        self.assertEqual(compiler.compile_errors, [])

    def test_rejects_invalid_id_duplicate_blank_source_and_status(self):
        compiler = TwoPassTolkappiyamCompiler()
        records = [
            sutra("unknown.1"),
            sutra("ezhu.1"),
            sutra("ezhu.1"),
            sutra("sol.1", moolam=""),
            sutra("porul.1", nilai="invalid"),
        ]
        verified = compiler.compile(records)
        self.assertEqual([item.sutra_id for item in verified], ["ezhu.1"])
        self.assertEqual(
            {error["குறியீடு"] for error in compiler.compile_errors},
            {"INVALID_SUTRA_ID", "DUPLICATE_SUTRA_ID", "EMPTY_SUTRA_TEXT", "INVALID_THUNIVU"},
        )

    def test_reports_missing_references_and_cycles_but_recovers(self):
        compiler = TwoPassTolkappiyamCompiler()
        records = [sutra("ezhu.1"), sutra("ezhu.2"), sutra("ezhu.3"), sutra("ezhu.4")]
        verified = compiler.compile(
            records,
            {"ezhu.1": ["ezhu.99"], "ezhu.2": ["ezhu.3"], "ezhu.3": ["ezhu.2"]},
        )
        self.assertEqual([item.sutra_id for item in verified], ["ezhu.4"])
        codes = [error["குறியீடு"] for error in compiler.compile_errors]
        self.assertIn("UNRESOLVED_REFERENCE", codes)
        self.assertEqual(codes.count("CYCLIC_REFERENCE"), 2)

    def test_sutra_and_nested_rules_are_immutable(self):
        compiler = TwoPassTolkappiyamCompiler()
        compiled = compiler.compile([sutra("ezhu.1")])[0]
        self.assertIsInstance(compiled.pothu_rules, MappingProxyType)
        with self.assertRaises((AttributeError, TypeError)):
            compiled.sutra_id = "ezhu.2"
        with self.assertRaises(TypeError):
            compiled.pothu_rules["kind"] = "changed"
        with self.assertRaises(TypeError):
            compiled.pothu_rules["nested"]["items"] = ()
        self.assertEqual(compiled.pothu_rules["nested"]["items"], ("அ", "ஆ"))

    def test_compiles_repository_corpus(self):
        compiler = TwoPassTolkappiyamCompiler()
        verified = compiler.compile_repository()
        self.assertEqual(len(compiler.symbol_table), 1602)
        self.assertEqual(len(verified), 1602)
        self.assertEqual(compiler.compile_errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
