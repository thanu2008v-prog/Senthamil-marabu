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
