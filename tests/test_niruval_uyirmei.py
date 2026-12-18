"""உயிர்மெய் நிறுவல் — ⊕/⊖ நேர் எதிர் (எழு. 17, 18, 138, 139), வரிசைமாற்ற இணை (22–30)."""
import runpy
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "scripts/niruval_uyirmei.py"


def test_thetrangal_ezhu():
    g = runpy.run_path(str(S), run_name="sothanai")
    assert len(g["TH"]) == 7 and len(g["ok_set"]) == 86 and not g["veLiye"]
