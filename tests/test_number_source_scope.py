import json
from pathlib import Path

from senthamil_marabu.number_format import preserve_sutra_moolam, reader_enn


ROOT = Path(__file__).resolve().parent.parent


def test_moolam_source_has_no_ascii_or_tamil_digits():
    source = json.loads((ROOT / "sources" / "moolam.json").read_text(encoding="utf-8"))
    assert len(source) == 1602
    combined = "\n".join(source.values())
    assert not any("0" <= char <= "9" for char in combined)
    assert not any("\u0be6" <= char <= "\u0bef" for char in combined)


def test_only_sutra_moolam_is_preserved_as_corpus_text():
    sutras = {}
    for path in sorted((ROOT / "data_v2").glob("*/*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            sutras[record["id"]] = record

    assert len(sutras) == 1602
    for record in sutras.values():
        assert "moolam" in record
        assert preserve_sutra_moolam(record["moolam"]) == record["moolam"]
        assert "kaandigai" in record
        assert "urai" in record

    assert reader_enn(1602) == "1602"
