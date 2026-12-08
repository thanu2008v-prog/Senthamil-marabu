"""கோட்பாட்டு முறை — கோள்கள் மூலத்தோடு பிணைந்தவை; எட்டுத் தேற்றமும் பிரதியீட்டால் நிற்கின்றன."""
import runpy
from pathlib import Path


def test_kotpaadu():
    g = runpy.run_path(str(Path(__file__).resolve().parent.parent / "scripts/kotpaadu.py"), run_name="sothanai")
    assert len(g["KOL"]) == 15 and len(g["TH"]) == 8
