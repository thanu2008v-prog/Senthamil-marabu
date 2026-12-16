"""காண்டிகை / மூலம் ↔ CICT உரை பொருத்துதல் (ஒப்பீட்டுக்கான உதவி).

பயன்பாடு:
    python3 tools/oppeedu/pair.py --cict <CICT.html> --adhikaram 0 --iyal 9 \
        --from 406 --to 444 --prefix ezhu

- --cict: CICT (tolkappiyam-portal) HTML கோப்பு. இது repo-வில் இல்லை; பதிப்புரிமை
  காரணமாக அதை repo-வில் சேர்க்கக்கூடாது. பாதையை இங்கே கொடுக்கவும்.
- --adhikaram: CICT மரத்தில் அதிகாரக் குறியீடு (tree[ADHIKARAM]).
- --iyal: அந்த அதிகாரத்தின் இயல் குறியீடு (tree[..]['i'][IYAL]).
- --prefix: 'ezhu' (எழுத்ததிகாரம்) அல்லது 'sol' (சொல்லதிகாரம்).
- ஒவ்வொரு நூற்பாவுக்கும் K: (காண்டிகை) மற்றும் C: (CICT உரை) வரிகளை அச்சிடும்.
  பொருத்த விகிதம் 0.8-க்கு கீழ் இருந்தால் r= காட்டப்படும் — கைமுறை சரிபார்ப்பு தேவை.
"""
import argparse
import difflib
import json
import os
import re

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def norm(text):
    """தமிழ் எழுத்துகள் மட்டும் (குறியீடுகள், இடைவெளி நீக்கப்படும்)."""
    return re.sub(r"[^஀-௿]", "", text)


def load_cict(path):
    html = open(path, encoding="utf-8", errors="ignore").read()
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)
    return json.loads(max(scripts, key=len))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cict", required=True, help="CICT HTML கோப்பின் பாதை (repo-வில் இல்லை)")
    ap.add_argument("--moolam", default=os.path.join(REPO, "sources", "moolam.json"))
    ap.add_argument("--kaandigai", default=os.path.join(REPO, "sources", "kaandigai_live.json"))
    ap.add_argument("--adhikaram", type=int, required=True)
    ap.add_argument("--iyal", type=int, required=True)
    ap.add_argument("--from", dest="start", type=int, required=True)
    ap.add_argument("--to", dest="end", type=int, required=True)
    ap.add_argument("--prefix", required=True, choices=["ezhu", "sol", "porul"])
    a = ap.parse_args()

    moolam = json.load(open(a.moolam, encoding="utf-8"))
    kaandigai = json.load(open(a.kaandigai, encoding="utf-8"))
    tree = load_cict(a.cict)["tree"]
    cict_units = [v for v in tree[a.adhikaram]["i"][a.iyal]["v"] if v.get("m")]

    for n in range(a.start, a.end + 1):
        key = f"{a.prefix}.{n}"
        x = norm(moolam[key])
        best = max(cict_units, key=lambda v: difflib.SequenceMatcher(None, x, norm(v["m"])).ratio())
        ratio = difflib.SequenceMatcher(None, x, norm(best["m"])).ratio()
        flag = f" r={ratio:.2f}" if ratio < 0.8 else ""
        print(f"## {n}{flag}")
        print(f"K: {kaandigai.get(key, '')[:300]}")
        print(f"C: {re.sub(chr(10), ' ', best['u'])[:280]}")


if __name__ == "__main__":
    main()
