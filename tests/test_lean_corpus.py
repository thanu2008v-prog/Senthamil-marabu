import unittest
from pathlib import Path

from scripts.generate_lean_pothu import ROOT, load_corpus, render_lean


class LeanCorpusTests(unittest.TestCase):
    def test_generated_lean_corpus_covers_authoritative_records(self):
        records = load_corpus(ROOT)
        self.assertEqual(len(records), 1602)
        self.assertEqual(
            {
                name: sum(sutra["id"].startswith(name + ".") for sutra, _ in records)
                for name in ("ezhu", "sol", "porul")
            },
            {"ezhu": 483, "sol": 463, "porul": 656},
        )
        self.assertEqual(len({sutra["id"] for sutra, _ in records}), 1602)
        self.assertEqual(
            render_lean(records),
            (ROOT / "lean" / "MuzhuNoorpa.lean").read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
