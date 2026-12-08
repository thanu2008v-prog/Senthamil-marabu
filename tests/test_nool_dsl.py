"""நூல் DSL (nool/) — பிண்டம் › படலம் › ஓத்து › நூற்பா (பொருள். 470–474). pytest tests/test_nool_dsl.py"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import senthamil_marabu as sm
from senthamil_marabu import nool

ROOT = Path(__file__).resolve().parent.parent


def test_build_in_sync():                         # data_v2 ஒரே மூலம்
    r = subprocess.run([sys.executable, "scripts/build_nool_dsl.py", "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_thogai_murai():                          # 1602 · 3 · 27; முறை பிறழாமை (656)
    out = nool.check(ROOT / "nool")
    assert out["padalam_ennikkai"] == {"ezhuthu": 483, "sol": 463, "porul": 656}
    assert out["data_v2"] == "ஒத்தது"


def test_moolam_unchanged():                      # பொருள். 652
    p = nool.load(ROOT / "nool")
    assert all(sm.get(n.id)["moolam"] == n.moolam for n in p.noorpakkal())


def test_othu_thalaippu_utthi():                  # ஒவ்வோர் ஓத்தும் உத்திப் பெயரால் வாசிக்கப்படும் (656)
    p = nool.load(ROOT / "nool")
    for x in p.padalangal:
        for o in x.othukkal:
            assert {"நுதலியது அறிதல்", "அதிகார முறை", "தொகுத்துக் கூறல்", "முறை பிறழாமை"} <= set(o.thalaippu)
            assert o.thalaippu["தொகுத்துக் கூறல்"] == f"{len(o.noorpakkal)} நூற்பா"
    names = " ".join(p.utthi_noorpa)
    assert all(u in names for o in p.padalangal for t in o.othukkal for u in t.thalaippu)


def test_utthi_saanru_in_moolam():
    p = nool.load(ROOT / "nool")
    for n in p.noorpakkal():
        assert all(s in n.moolam for _, s in n.utthi)
        assert [(u["peyar"], u["saanru"]) for u in sm.get(n.id).get("utthi", [])] == n.utthi


def test_tamper_detected(tmp_path):              # ஒரு சொல் மாறினாலும் கைரேகை பிடிக்கும்
    dst = tmp_path / "nool"
    shutil.copytree(ROOT / "nool", dst)
    f = next(dst.glob("2_*/08_*.nool"))
    f.write_text(f.read_text("utf-8").replace("| செல்லல் இன்னல்", "| சல்லல் இன்னல்"), "utf-8")
    with pytest.raises(nool.DSLError):
        nool.load(dst)


def test_bad_saanru_rejected():
    text = "படலம் 1 ezhuthu எழுத்து\nஓத்து 1 x எழு.1-1\nநூற்பா ezhu.1 எழு.1\n| அ\nஉத்தி தொகுத்துக் கூறல் «முப்பஃ»\nமுடிவு\n"
    with pytest.raises(nool.DSLError):
        nool.parse_othu(text)


def test_nannool_utthi_oppu():                   # பிறன் கோள் — நன்னூல் பொதுப்பாயிரம் 14
    from pirankol import nannool_utthi as nu
    t = nu.table()
    assert len(t["rows"]) == 32 and len(nu.NANNOOL) == 32
    assert all(r["nannool"] in nu.NANNOOL + nu.NANNOOL_PIRA for r in t["rows"] if r["nannool"])
    flat = nu.MOOLAM.replace("\n", "")
    assert "லெதிரது போற்றல்" in flat and flat.endswith("வுத்தியெண் ணான்கே.")
