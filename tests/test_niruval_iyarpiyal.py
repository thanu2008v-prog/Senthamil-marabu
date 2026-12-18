"""இயற்பியல் நிறுவல் — மாத்திரைக் கணக்கு, குழாய் மாதிரி."""
import runpy
from pathlib import Path


def test_iyarpiyal():
    g = runpy.run_path(str(Path(__file__).resolve().parent.parent / "scripts/niruval_iyarpiyal.py"), run_name="sothanai")
    assert g["vagai"]["குற்றியலுகரம் ½ (12, 36)"] == 1853        # ஆய்வு 24-இன் எண்ணோடு ஒத்தது
    assert len(g["TH"]) == 6
