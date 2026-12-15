# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""கருவிகள்: 12 × 18 கட்டம் (lean/kattam.py), எழுத்து → ஒலி (senthamil_marabu.ipa), நூல் உணர்வு, நூல் குரல், வரைவு நிரப்பு."""
import importlib.util, os, sys
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import senthamil_marabu as sm
from senthamil_marabu import kuri as K
from senthamil_marabu.ipa import ipa


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def test_kattam_porunthukirathu():
    R = _load("lean/kattam.py", "kattam").nirul()
    assert R["முடிவு"] == "பொருந்துகிறது"
    assert R["க2_புள்ளிகள்"]["எண்ணிக்கை"] == 247 and R["க3_மொழிமுதல்"]["உயிர்மெய்"] == 81      # Lean points_247, muthal_81
    assert R["க4_புள்ளியீறு"]["ஈறாகும்"] == "ஞணநமயரலவழளன"                                  # எழு. 78, Lean eeru_11
    assert R["இ1_காலம்"]["கட்டவழி"] == R["இ1_காலம்"]["குறியாக்கவழி"] == 64877.5


def test_maathirai_saarbu():                               # எழு. 12, 34, 36
    m = lambda w: sum(K.maathirai(c) for c in K.saarbu_kuri(K.encode(w)) if K.is_ezhuthu(c))
    assert m("காடு") == Fr(5, 2) and m("பசு") == 2 and m("கேண்மியா") == 5


def test_ipa():
    r = {x["சொல்"]: x for x in ipa("காடு பசு கேண்மியா பச்சை குற்றம் போன்ம்")}
    assert r["காடு"]["ஒலியன்"] == "/käː.ʈɯ/" and r["காடு"]["மாத்திரை"] == "5/2"
    assert r["பசு"]["ஒலியன்"] == "/pä.t͡ɕu/"                                                   # முற்றியலுகரம்
    assert r["கேண்மியா"]["மாத்திரை"] == "5" and "ɪ̆" in r["கேண்மியா"]["ஒலியன்"]
    assert r["பச்சை"]["ஒலி"] == "[pät͡ɕt͡ɕaɪ̯]" and r["குற்றம்"]["ஒலி"] == "[kutːräm]"
    assert r["போன்ம்"]["மாத்திரை"] == "11/4"                                                    # மகரக் குறுக்கம் ¼ (எழு. 13)


def test_nool_unarvu_moolam():
    U = _load("scripts/nool_unarvu.py", "nool_unarvu")
    for name, (causes, n) in U.EZHU.items():                # நிலைக்களன் மூலச் சொல்லே (பொருள். 248–255)
        mo = sm.get(f"porul.{n}")["moolam"]
        assert name in mo and all(U.adi(c)[:3] in mo for c in causes), (n, causes)
    assert all(e in sm.get("porul.247")["moolam"] for e in U.EZHU)
    assert all(U.adi(p)[:3] in sm.get("porul.256")["moolam"] for p in U.PURAM32)
    f = lambda s: U.meyppaadu(s)["நிலை"]
    assert f("கல்வியும் கொடையும் புகழும் உடையவன்") == "பெருமிதம்" and f("இளிவே கண்டு அழுதான்") == "அழுகை"
    assert f("அவன் வந்தான் இன்று").startswith("நூல் கூறும்")


def test_nool_kural():
    N = _load("scripts/nool_kural.py", "nool_kural"); N.repo_path()
    assert N.sutti("எழு. ௩௬") == "ezhu.36" and N.aam(36) == "முப்பத்தாறாம்"
    v = N.vilakkam("ezhu.36")
    assert "நெட்டெழுத்" in v["எழுத்துரை"] and "36" not in v["குரலுரை"]
    assert "ezhu.36" in N.kandu("நெட்டெழுத் திம்பருந் தொடர்மொழி யீற்றுங் குற்றிய லுகரம் வல்லா றூர்ந்தே")


def test_varaivu_nirappu():
    V = _load("tamizh_kuriyiyal/varaivu/vithi_padi.py", "vithi_padi")
    R = V.main(os.path.join(ROOT, "tamizh_kuriyiyal", "varaivu"), os.path.join(ROOT, "sources", "moolam.json"))
    assert not R["தொடரியல்_பிழை"] and not R["மீள்மாற்றம்_பிழை"] and not R["இல்லாச்_சுட்டு"]
    assert R["நூற்பா"]["விதியுடன்"] == 166
