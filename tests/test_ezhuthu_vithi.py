"""எழுத்து விதிக் கருவி — அச்சுப் பிரிப்பால் வந்த பொய் ஐயம் மீண்டும் வாராமை (சுற்று 4)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import ezhuthu_vithi as e  # noqa: E402

M = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))


@pytest.mark.parametrize("nid", ["ezhu.69", "ezhu.173", "ezhu.350", "ezhu.478"])
def test_achup_pirippu_aiyam_illai(nid):
    """உயிர்ஔ (எழு. 18), ஏஔ (உயிர்ப் பட்டியல், எழு. 66), முறைதொ கூஉம் (சீர்ப் பிரிப்பு), ஞநமந் (எழுத்துப் பட்டியல்)."""
    assert e.check_sutra(M[nid]) == []


def test_mei_pin_uyir_pirivu():
    assert e._payir_pirippu("உயிர்ஔ") == ["உயிர்", "ஔ"]


@pytest.mark.parametrize("w", ["ௐ", "ஶ்ரீ", "௵", "௷", "ஜெயம்"])
def test_puravezhuthu(w):
    """நூல் எண்ணும் எழுத்துக்குள் இல்லாதவை (எழு. 1, 2; சொல். 401) — நழுவாமல் «நூலில் இல்லை» எனக் காட்டல்."""
    fl = e.check_word(w)[1]
    assert fl and all(k == "புறவெழுத்து" for k, d, st in fl)


@pytest.mark.parametrize("w", ["அஃவ்", "அஃய்", "அஃஉ"])
def test_aytham_valliyalla(w):
    """ஆய்தம் குறிலின் பின், உயிர்மெய் வல்லினத்தின் முன் மட்டும் (எழு. 38)."""
    assert any(k == "ஆய்தம்" for k, d, st in e.check_word(w)[1])


def test_sunnath_thunippu():
    """சுண்ணம் (சொல். 406): நூலின் சொல்லாலேயே துணிப்பு; எழுத்து மாறாது."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import porulkol
    voc = porulkol.sorkalanjiyam(M)
    assert porulkol.thunippu("சினைமுதற்பெயரே", voc) == ("சினைமுதற்", "பெயரே")
    assert porulkol.thunippu("கிளவியும்", voc) is None                 # மூன்று அசைக்குள் — துணிப்பு இல்லை
    for k, v in M.items():
        assert "".join(porulkol.sutra_thunippu(v, voc).split()) == "".join(v.split())
