"""திருத்த வரைபடத்தை (rmap) கோப்புகளில் பயன்படுத்தும். இயல்பாக உலர் ஓட்டம் (எழுதாது).

பயன்பாடு:
    python3 tools/oppeedu/apply.py --rmap rmap.json --root . --skip docs          # உலர் ஓட்டம்
    python3 tools/oppeedu/apply.py --rmap rmap.json --root . --skip docs --write  # எழுது

- ஒவ்வொரு (பழைய, புதிய) இணைக்கும் ஒவ்வொரு கோப்பிலும் ஒருமுறை மட்டுமே மாற்றப்படும்.
- புதிய உரை பழைய உரையைக் கொண்டிருந்தாலும் (எ.கா. "X" → "X + Y") இரட்டிப்பாகாது:
  புதிய உரை முதலில் ஒரு குறியீட்டால் மறைக்கப்பட்டு, பின் பழையது மாற்றப்பட்டு,
  பின் குறியீடு மீண்டும் புதிய உரையால் மாற்றப்படும். (முந்தைய apply.py இங்கே தவறியது.)
- JSON-இல் எழுதப்பட்ட (\\uXXXX / \\") வடிவங்களும் பொருந்தும்.
- --skip: பாதையில் இந்த சரம் இருந்தால் அந்தக் கோப்பைத் தவிர்க்கும் (பல முறை தரலாம்).
"""
import argparse
import json
import os
import re

TEXT_EXT = re.compile(r"\.(json|jsonl|md|tsv|txt|py|html|csv)$")
MARK_OPEN, MARK_CLOSE = "", ""


def esc(text):
    """JSON சரத்தின் உள் வடிவம் (\\uXXXX, \\" உட்பட)."""
    return json.dumps(text)[1:-1]


def variants(old, new):
    pairs = [(old, new), (esc(old), esc(new))]
    return list(dict.fromkeys(pairs))  # ஒரே இணை இரண்டு முறை வராது


def replace_once(text, old, new):
    """`old` → `new`; `new` உள்ளே இருக்கும் `old` மீண்டும் மாற்றப்படாது."""
    protected = text.replace(new, MARK_OPEN + new + MARK_CLOSE)
    count = protected.count(old)
    if count == 0:
        return text, 0
    protected = protected.replace(old, new)
    return protected.replace(MARK_OPEN + new + MARK_CLOSE, new), count


def apply_to_text(text, rmap):
    report = []
    for entry_id, old, new in rmap:
        for o, n in variants(old, new):
            text, count = replace_once(text, o, n)
            if count:
                report.append((entry_id, count))
                break  # ஒரு உருவம் பொருந்தினால் அதே பதிவுக்கு வேறு உருவம் வேண்டாம்
    return text, report


def walk(root, skips):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != ".git"]
        for f in fn:
            p = os.path.join(dp, f)
            if not TEXT_EXT.search(f) or any(s in p for s in skips):
                continue
            yield p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rmap", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--skip", action="append", default=[])
    ap.add_argument("--write", action="store_true", help="கோப்புகளில் எழுது (இல்லையெனில் உலர் ஓட்டம்)")
    a = ap.parse_args()

    rmap = json.load(open(a.rmap, encoding="utf-8"))
    total = 0
    for p in walk(a.root, a.skip):
        try:
            text = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        new_text, report = apply_to_text(text, rmap)
        if report:
            total += len(report)
            print(p, report)
            if a.write and new_text != text:
                open(p, "w", encoding="utf-8").write(new_text)
    print("மொத்தம்:", total, "(எழுதப்பட்டது)" if a.write else "(உலர் ஓட்டம்; --write தேவை)")


if __name__ == "__main__":
    main()
