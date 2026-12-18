import unittest
from pathlib import Path

from scripts.generate_lean_pothu import (
    ROOT,
    load_corpus,
    render_lean,
    render_lean_modules,
)
from senthamil_marabu.punarchi import punar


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
            (ROOT / "lean" / "SenthamilMarabu" / "MuzhuNool.lean").read_text(encoding="utf-8"),
        )

    def test_generator_splits_by_iyal_as_othu(self):
        records = load_corpus(ROOT)
        generated = render_lean_modules(records)
        corpus_modules = [
            content for path, content in generated.items()
            if path.startswith("SenthamilMarabu/NoolCorpus/")
        ]
        self.assertEqual(
            sum(content.count(": PothuNoorpa :=") for content in corpus_modules),
            1602,
        )
        self.assertEqual(
            len(corpus_modules),
            len(list((ROOT / "data_v2").glob("*/*.jsonl"))),
        )
        lakefile = (ROOT / "lean" / "lakefile.lean").read_text(encoding="utf-8")
        for path in generated:
            if path.startswith("SenthamilMarabu/NoolCorpus/"):
                module_name = Path(path).stem
                self.assertIn(f"`SenthamilMarabu.NoolCorpus.{module_name}", lakefile)
                self.assertIn(
                    f"import SenthamilMarabu.NoolCorpus.{module_name}",
                    generated["SenthamilMarabu/MuzhuNool.lean"],
                )
        ezhu_302_module = generated[
            "SenthamilMarabu/NoolCorpus/EzhuthuOthu08.lean"
        ]
        self.assertIn("iyal := 8", ezhu_302_module)

    def test_letter_model_treats_uyirmei_forms_as_single_letters(self):
        maiya_source = (
            ROOT / "lean" / "SenthamilMarabu" / "Maiyam.lean"
        ).read_text(encoding="utf-8")
        for symbol in ("கா", "கீ", "கொ"):
            self.assertIn(f'kuriyidu := "{symbol}"', maiya_source)
        self.assertIn("kaKiKoSol : TamilSol := [kaEzhuthu, kiEzhuthu, koEzhuthu]", maiya_source)

    def test_ezhu_302_example_matches_repository_rule_and_engine(self):
        records = {sutra["id"]: (sutra, rule) for sutra, rule in load_corpus(ROOT)}
        sutra, rule = records["ezhu.302"]
        self.assertEqual((sutra["padalam"], sutra["othu"], sutra["sutra"]), ("ezhuthu", 8, 302))
        self.assertEqual(sutra["links"], ["ezhu.303", "ezhu.309"])
        self.assertEqual(rule["ezhuvaai"], ["ண ஈறு"])
        self.assertEqual(rule["nibanthanai"], ["வேற்றுமை"])
        self.assertEqual(rule["vilaivu"], ["ண→ட"])
        self.assertNotIn("maatteru", rule)
        self.assertEqual(punar("மண்", "குடம்", "வேற்றுமை")[0]["sol"], "மட்குடம்")
        self.assertEqual(punar("மண்", "கடிது", "அல்வழி")[0]["sol"], "மண்கடிது")


if __name__ == "__main__":
    unittest.main()
