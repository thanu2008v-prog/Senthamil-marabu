"""பொருள்கோள் (சொல். 404–409) — அச்சுச் சொல்லும் சீரும் ஒன்றல்ல.

சுண்ணம்: «ஒட்டு வழி அறிந்து துணித்தனர் இயற்றல்» (சொல். 406) — மூன்று அசையின் மிக்க அச்சுச் சொல்லை (பொருள். 320) சீர்களாகத் துணித்தல்.
மொழிமாற்று: «முன்னும் பின்னும் கொள் வழிக் கொளாஅல்» (சொல். 409) — துணிப்பு நூலின் சொல்லாலேயே (தன் நூலான், பொருள். 650):
  (1) இரண்டாம் துண்டு நூலுள் தனிச் சொல்லாக வருகிறது; (2) அது மொழிமுதல் ஏற்கும் எழுத்தில் தொடங்குகிறது (எழு. 59–66);
  (3) முதல் துண்டு நூலுள் வருகிறது, அல்லது புணர்ச்சி ஒற்றை மீட்டால் வருகிறது (ற்→ல், ட்→ள், ங்/ஞ்/ந்→ம், மிகுந்த ஒற்று);
  (4) இரு துண்டும் மூன்று அசைக்கு மிகாது. எழுத்து ஒன்றும் மாறாது — இடைவெளி மட்டும்.
துணியாதவை: அசைநிலை சீர் நிலை பெறல் (பொருள். 335), கூன் (355, 356) — நூல் இடம் தருகிறது; எது என்பது ஒருதலை அன்மை.
"""
import collections
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from senthamil_marabu.yappu import check  # noqa: E402
import ezhuthu_vithi as e  # noqa: E402

REV = {"ற்": ["ல்"], "ட்": ["ள்"], "ங்": ["ம்"], "ஞ்": ["ம்"], "ந்": ["ம்"], "ன்": ["ல்", "ம்"]}


@lru_cache(None)
def asai(w):
    return len(check(w)["lines"][0]["seer"][0]["asai"])


def sorkalanjiyam(moolam):
    return collections.Counter(w for v in moolam.values() for w in v.split())


def _nooluL(a, voc):
    if voc[a]:
        return True
    for k, vs in REV.items():
        if a.endswith(k) and any(voc[a[:-2] + v] for v in vs):
            return True
    return bool(re.search(r"்$", a)) and voc[a[:-2]] > 0


def thunippu(w, voc):
    """ஒரு அச்சுச் சொல் → (முன், பின்) அல்லது None."""
    if asai(w) <= 3:
        return None
    best = None
    for i in range(1, len(w)):
        a, b = w[:i], w[i:]
        if b[0] in "்ாிீுூெேைொோௌ":
            continue
        if voc[b] and e._ok_initial(e.letters(b)) and _nooluL(a, voc) and asai(a) <= 3 and asai(b) <= 3:
            best = (a, b)
    return best


def sutra_thunippu(text, voc):
    lines = []
    for line in text.split("\n"):
        ws = []
        for w in line.split(" "):
            ab = thunippu(w, voc) if w else None
            ws.extend(ab if ab else [w])
        lines.append(" ".join(ws))
    return "\n".join(lines)


if __name__ == "__main__":
    m = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))
    voc = sorkalanjiyam(m)
    n = sum(1 for k, v in m.items() if sutra_thunippu(v, voc) != v)
    print(f"சுண்ணத் துணிப்பு முன்மொழிவு: {n} நூற்பா")
