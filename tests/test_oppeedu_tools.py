"""tools/oppeedu உதவிக் கருவிகளின் சோதனைகள்."""
import importlib.util
import json
import os

import pytest

TOOLS = os.path.join(os.path.dirname(__file__), "..", "tools", "oppeedu")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TOOLS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


apply_mod = _load("apply")
check_mod = _load("check")


def test_new_text_containing_old_is_not_doubled():
    old = "ந, ம, வ மூன்றோடு பொருந்தி"
    new = "முன்: " + old + " — திருத்தம்"
    text = "காண்டிகை: " + old + ". முடிவு."
    out, report = apply_mod.apply_to_text(text, [["ezhu.450", old, new]])
    assert out == "காண்டிகை: " + new + ". முடிவு."
    assert report == [("ezhu.450", 1)]


def test_json_escaped_form_is_replaced():
    old = "இயல்பு"
    new = "ணகரம்"
    text = json.dumps({"ezhu.450": "காண்டிகை: " + old}, ensure_ascii=True)
    out, report = apply_mod.apply_to_text(text, [["ezhu.450", old, new]])
    assert json.loads(out)["ezhu.450"] == "காண்டிகை: " + new
    assert report == [("ezhu.450", 1)]


def test_no_match_leaves_text_unchanged():
    out, report = apply_mod.apply_to_text("வேறு உரை", [["ezhu.1", "இல்லாதது", "புதியது"]])
    assert out == "வேறு உரை"
    assert report == []


def test_check_detects_non_unique(tmp_path):
    ref = tmp_path / "k.json"
    ref.write_text(json.dumps({"a.1": "ஒன்று உரை", "a.2": "ஒன்று உரை"}, ensure_ascii=False), encoding="utf-8")
    rmap = tmp_path / "r.json"
    rmap.write_text(json.dumps([["a.1", "ஒன்று உரை", "புது"]], ensure_ascii=False), encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        import sys
        argv = sys.argv
        sys.argv = ["check.py", "--rmap", str(rmap), "--ref", str(ref)]
        try:
            check_mod.main()
        finally:
            sys.argv = argv
    assert exc.value.code == 1
