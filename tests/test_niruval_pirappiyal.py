"""பிறப்பியல் நிறுவல் (எழு. 83–102) — பத்துத் தேற்றமும் நிற்க வேண்டும்; வரையறைச் சொல் மூலத்தில் இல்லையெனில் தோல்வி."""
import runpy
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "scripts/niruval_pirappiyal.py"


def test_thetrangal_pathu():
    g = runpy.run_path(str(S), run_name="sothanai")
    assert len(g["TH"]) == 10
    assert len(g["OBJ"]) == 30 and len(g["key"]) == 24


def test_varaiyarai_noolil():
    g = runpy.run_path(str(S), run_name="sothanai")
    import pytest
    with pytest.raises(AssertionError):
        g["saanru"]("ezhu.85", "அங்காந் தியலும்")        # நினைவிலிருந்து எழுதிய பிழை மேற்கோள் — மறுக்கப்பட வேண்டும்
