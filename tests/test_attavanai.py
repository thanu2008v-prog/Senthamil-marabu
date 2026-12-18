"""அச்சு வடிவம் அட்டவணையின் வரைவு மட்டும் (எழு. 15–18): 1602 நூற்பாவும் அட்டவணை இடங்களிலிருந்து மீள்கின்றன."""
import json
from pathlib import Path

from senthamil_marabu import attavanai as A

M = json.loads((Path(__file__).resolve().parent.parent / "sources/moolam.json").read_text("utf-8"))


def test_meelkai_1602():
    assert all(A.varai(A.kuri(v)) == v for v in M.values())


def test_attavanai_alavu():
    """எழு. 8, 9: உயிர் 12 × மெய் 18; புள்ளி இல்லா மெய் அகரமோடு (எழு. 17)."""
    assert len(A.UYIR) == 12 and len(A.MEY) == 18
    assert A.kuri("க") == [(1, 1)] and A.kuri("க்") == [(1, 0)] and A.kuri("ஃ") == [(-1, 0)]


def test_puram_maRukkappadum():
    import pytest
    for ch in "ௐஶ௵௷":
        with pytest.raises(ValueError):
            A.kuri(ch)


def test_mozhi_nilai_moonRu():
    """எழு. 45 — ஓரெழுத்து, ஈரெழுத்து, தொடர்மொழி."""
    assert [v for _, v in A.mozhigal(A.kuri("ஆ மணி பவளம்"))] == ["ஓரெழுத்து ஒருமொழி", "ஈரெழுத்து ஒருமொழி", "தொடர்மொழி"]


def test_iru_ennal():
    """எழுத்ததிகாரம் புள்ளியை எண்ணும் (எழு. 407 «ஈரொற்றுத் தொடர்மொழி»); யாப்பு எண்ணாது (பொருள். 351)."""
    c = A.kuri("பட்டு அம்")
    assert [v for _, v in A.mozhigal(c)] == ["தொடர்மொழி", "ஈரெழுத்து ஒருமொழி"]
    assert [v for _, v in A.mozhigal(c, pulli=False)] == ["ஈரெழுத்து ஒருமொழி", "ஓரெழுத்து ஒருமொழி"]
