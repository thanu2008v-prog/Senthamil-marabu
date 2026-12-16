"""திருத்த வரைபடத்தின் (rmap) பழைய சொற்றொடர்கள் காண்டிகையில் ஒரே இடத்தில் உள்ளனவா என சோதிக்கும்.

பயன்பாடு:
    python3 tools/oppeedu/check.py --rmap rmap.json
    python3 tools/oppeedu/check.py --rmap rmap.json --ref kaandigai_HEAD.json

- rmap: [[id, பழைய உரை, புதிய உரை], ...]
- --ref: சோதிக்கப்படும் காண்டிகை JSON. இயல்பாக repo-வின் sources/kaandigai_live.json.
  மாற்றம் ஏற்கனவே பயன்படுத்தப்பட்டிருந்தால் பழைய உரை இல்லாமல் போகும்; அப்போது
  `git show HEAD:sources/kaandigai_live.json > /tmp/k.json` கொடுத்துச் சோதிக்கவும்.
- ஒவ்வொரு பழைய உரையும் சரியாக அதன் id-இல் மட்டும் இருக்க வேண்டும்; இல்லையெனில் FAIL.
"""
import argparse
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rmap", required=True)
    ap.add_argument("--ref", default=os.path.join(REPO, "sources", "kaandigai_live.json"))
    a = ap.parse_args()

    kaandigai = json.load(open(a.ref, encoding="utf-8"))
    ok = True
    for entry_id, old, _new in json.load(open(a.rmap, encoding="utf-8")):
        hits = [k for k, v in kaandigai.items() if old in v]
        if hits != [entry_id]:
            print(f"NOT UNIQUE {entry_id}: {hits}")
            ok = False
    print("OK" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
