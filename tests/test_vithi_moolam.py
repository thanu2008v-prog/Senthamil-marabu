# © 2026 Thanushanthan Varnakulasingam — செந்தமிழ் மரபு.
"""விதிகள்.விதி ↔ sources/moolam.json ஒத்திசைவு.

மூலம் மாறினால் விதி மூலமும் அதனோடு மாற வேண்டும்:
1. விதி மூலம் சுட்டும் «மூலக்_கைச்சாத்து» இன்றைய moolam.json-இன் SHA-256 ஆக இருக்க வேண்டும்.
2. நூல்விதித் திருத்தம் 2026-12 நீக்கிய பழைய வடிவம் எதுவும் விதி மூலத்தில் இருக்கக் கூடாது.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VITHI = ROOT / "tamizh_kuriyiyal" / "விதிகள்.விதி"
MOOLAM = ROOT / "sources" / "moolam.json"
THIRUTHAM = ROOT / "docs" / "THIRUTHAM_2026-12.md"


def _thirutham_pairs():
    t = THIRUTHAM.read_text(encoding="utf-8")
    pairs = dict(
        (o, n) for _, o, n in re.findall(r"^\| (\w+\.\d+) \| ([^|]+?) \| ([^|]+?) \|", t, re.M)
    )
    pairs.update(re.findall(r"^\| ([^|\d][^|]*?) \| ([^|]+?) \| [^|]+ \| \d+ \|$", t, re.M))
    return pairs


def test_moolam_fingerprint():
    text = VITHI.read_text(encoding="utf-8")
    m = re.search(r"மூலக்_கைச்சாத்து:\s*([0-9a-f]{64})", text)
    assert m, "மூலக்_கைச்சாத்து இல்லை"
    assert m.group(1) == hashlib.sha256(MOOLAM.read_bytes()).hexdigest()


def test_no_pre_correction_forms():
    text = VITHI.read_text(encoding="utf-8")
    pairs = _thirutham_pairs()
    assert len(pairs) >= 40
    left = {
        o: text.count(o)
        for o in pairs
        if o in text and not any(o in n for n in pairs.values())
    }
    assert not left, f"திருத்தத்துக்கு முந்திய வடிவம்: {left}"


def test_moolam_quotes_verbatim():
    """«மூலம்:» என்று சுட்டும் ஒவ்வொரு மேற்கோளும் நூற்பாப் பாடத்தில் எழுத்துக்கு எழுத்து இருக்க வேண்டும்."""
    import json

    def norm(x):
        return re.sub(r"\s+", " ", x).strip()

    nool = " || ".join(norm(v) for v in json.loads(MOOLAM.read_text(encoding="utf-8")).values())
    text = VITHI.read_text(encoding="utf-8")
    quotes = [norm(q).rstrip(".…").strip() for q in re.findall(r"மூலம்: «([^«»]+)»", text)]
    assert len(quotes) >= 90
    missing = [q for q in quotes if q not in nool]
    assert not missing, f"நூலில் இல்லாத மேற்கோள்: {missing}"


def test_vithi_parses_and_every_sutra_has_a_rule():
    """விதி மூலம் முழுதும் பகுபடும்; 1602 நூற்பாவுக்கும் நேர் விதி; நூல்முறைக் கோப்பு புதியது."""
    import subprocess
    import sys

    sys.path.insert(0, str(ROOT / "tamizh_kuriyiyal"))
    from vithi_parser import parse

    parse(VITHI.read_text(encoding="utf-8"))
    out = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_vithi_noolmurai.py"), "--check"],
        capture_output=True, text=True,
    )
    assert out.returncode == 0, out.stderr or out.stdout
    assert "'நூற்பா': 1602" in out.stdout and "'விதியுடன்': 1602" in out.stdout
