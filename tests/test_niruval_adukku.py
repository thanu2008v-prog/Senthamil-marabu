"""மூன்று அடுக்கு (எழு. 83, 88, 102; 3, 4, 11; 14–17)."""
import runpy
from pathlib import Path


def test_moondru_adukku():
    g = runpy.run_path(str(Path(__file__).resolve().parent.parent / "scripts/niruval_adukku.py"), run_name="sothanai")
    assert len(g["TH"]) == 3 and len(g["ADUKKU"]) == 3
