"""உறுதி அட்டவணை — எந்த நூற்பா முழுதும் உறுதி (100%), எது ஐயம்: ஓத்து வாரியாக.

ஒரு நூற்பா «உறுதி» ஆவது ஆறு சோதனையும் ஒத்தால் மட்டும்:
  1. துணிவு «நூலில் நேரடியாக» (பொருள். 650)
  2. பாடம் sources/moolam.json-ஓடு எழுத்துக்கு எழுத்து (பொருள். 652)
  3. எடுத்துக்காட்டு ஒவ்வொன்றும் சுட்டிய நூற்பாவுள் உள்ளது (648; 654 «தன்னான் ஒரு பொருள் கருதிக் கூறல்» இல்லை)
  4. கூறும் எண் = எண்ணிய எண் (654 «மாறு கொளக் கூறல்» இல்லை)
  5. உத்திச் சான்று நூற்பாவுள் உள்ளது (656)
  6. நூற்பாச் சொல் ஒவ்வொன்றும் எழுத்து விதிக்கு அமைகிறது — மொழிமுதல், ஈறு, மயக்கம், ஆய்தம் (scripts/ezhuthu_vithi.py);
     தம்பெயர் (எழு. 66) ஏற்கப்படும்
  7. அடி ஒவ்வொன்றும் நூல் கூறும் அளவுக்குள் — 4 முதல் 20 எழுத்து, உயிரில் எழுத்து எண்ணப்படாது (பொருள். 342–348, 351)
  8. சீர் ஒவ்வொன்றும் நான்கு அசைக்குக் குறைவு (பொருள். 320) — senthamil_marabu.yappu

ஒன்று தவறினாலும் அந்நூற்பா ஐயப் பட்டியலில் — காரணத்தோடு. ஒவ்வொரு சுற்றிலும் மீண்டும் ஓட்டி, ஐயம் குறைவதைக் காணலாம்
(«மனத்தின் எண்ணி மாசு அறத் தெரிந்து», பொருள். 656).

    python3 scripts/uruthi_attavanai.py       # docs/URUTHI_ATTAVANAI.md, docs/uruthi.csv
"""
import csv
import glob
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import ezhuthu_vithi as EV  # noqa: E402
sys.path.insert(0, str(ROOT))
from senthamil_marabu.yappu import check as yappu_check  # noqa: E402
import porulkol  # noqa: E402
_VOC = porulkol.sorkalanjiyam(json.loads((ROOT / "sources/moolam.json").read_text("utf-8")))

NAMES = json.loads((ROOT / "sources/othu_names.json").read_text("utf-8"))
ORDER = {"ezhuthu": 0, "sol": 1, "porul": 2}
PAD = {"ezhuthu": "எழுத்து", "sol": "சொல்", "porul": "பொருள்"}
N = lambda s: "".join((s or "").split()).replace("/", "")
OK_EZHUTHU = {"தம்பெயர் (எழு. 66)"}


def sothi(r, by, moolam):
    kaaranam = []
    if r["nilai"] != "நூலில் நேரடியாக":
        kaaranam.append("துணிவு: " + r["nilai"])
    if moolam.get(r["id"]) != r["moolam"]:
        kaaranam.append("பாடம் ≠ moolam.json")
    for q in r["kaandigai"].get("eduthukkaattu", []):
        if q["from"] not in by or N(q["text"]) not in N(by[q["from"]]["moolam"]):
            kaaranam.append(f"எடுத்துக்காட்டு «{q['text']}» {q['from']}-இல் இல்லை")
    en = r["kaandigai"].get("en") or {}
    if en.get("kooruvathu") is not None and en.get("enniyathu") is not None and en["kooruvathu"] != en["enniyathu"]:
        kaaranam.append(f"எண்: கூறுவது {en['kooruvathu']} ≠ எண்ணியது {en['enniyathu']}")
    for u in r.get("utthi", []):
        if isinstance(u, dict) and N(u["saanru"]) not in N(r["moolam"]):
            kaaranam.append(f"உத்திச் சான்று «{u['saanru']}» இல்லை")
    for w, kind, det, st in EV.check_sutra(r["moolam"]):
        if st not in OK_EZHUTHU:
            kaaranam.append(f"எழுத்து: «{w}» {det} [{st}]")
    y = yappu_check(r["moolam"])
    for l in y["lines"]:
        if "நூல் கூறும்" in l["vagai"]:
            kaaranam.append(f"அடி: «{l['line']}» {l['ezhuthu']} எழுத்து — {l['vagai']} ({l['vref']})")
        for sr in l["seer"]:
            if sr["vagai"].startswith("நூல் கூறும்"):
                ab = porulkol.thunippu(sr["s"], _VOC)
                vazhi = (f"சுண்ணத் துணிப்பு «{ab[0]} {ab[1]}» முன்மொழிவு — சொல். 406, 409" if ab else
                         "அசைநிலை சீர் நிலை / கூன் — பொருள். 335, 355; ஒருதலை அன்மை")
                kaaranam.append(f"சீர்: «{sr['s']}» {len(sr['asai'])} அசை — பொருள். 320 [{vazhi}]")
    return kaaranam, y


def main():
    recs = [json.loads(l) for p in sorted(glob.glob(str(ROOT / "data_v2/*/*.jsonl"))) for l in open(p, encoding="utf-8") if l.strip()]
    recs.sort(key=lambda r: (ORDER[r["padalam"]], r["sutra"]))
    by = {r["id"]: r for r in recs}
    moolam = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))
    rows, per = [], defaultdict(Counter)
    tot_alavu = Counter()
    for r in recs:
        k, y = sothi(r, by, moolam)
        for l in y["lines"]:
            tot_alavu["அடி"] += 1; tot_alavu["சீர்"] += len(l["seer"]); tot_alavu["எழுத்து (உயிருள்ளவை)"] += l["ezhuthu"]
            tot_alavu["அசை"] += sum(len(sr["asai"]) for sr in l["seer"])
        key = (r["padalam"], r["othu"])
        per[key]["மொத்தம்"] += 1
        per[key]["உறுதி" if not k else "ஐயம்"] += 1
        if any(x.startswith("துணிவு") for x in k):
            per[key]["துணிவு ஐயம்"] += 1
        for tag in ("எழுத்து", "அடி", "சீர்"):
            if any(x.startswith(tag) for x in k):
                per[key][tag + " ஐயம்"] += 1
        rows.append({"id": r["id"], "padalam": PAD[r["padalam"]], "othu": NAMES[r["padalam"]][str(r["othu"])],
                     "nilai": "உறுதி" if not k else "ஐயம்", "kaaranam": " · ".join(k)})
    with open(ROOT / "docs/uruthi.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    tot = Counter()
    L = ["# உறுதி அட்டவணை — ஓத்து வாரியாக", "",
         "`scripts/uruthi_attavanai.py` உருவாக்கியது. ஆறு சோதனையும் ஒத்த நூற்பா «உறுதி»; ஒன்று தவறினாலும் «ஐயம்» "
         "(காரணம்: `docs/uruthi.csv`). ஒவ்வொரு சுற்றிலும் ஐயம் குறைய வேண்டும் — «மனத்தின் எண்ணி மாசு அறத் தெரிந்து» (பொருள். 656).", "",
         "| படலம் | ஓத்து | நூற்பா | உறுதி | ஐயம் | துணிவு | எழுத்து | அடி | சீர் | உறுதி % |", "|---|---|---|---|---|---|---|---|---|---|"]
    for (pad, o), c in sorted(per.items(), key=lambda x: (ORDER[x[0][0]], x[0][1])):
        tot.update(c)
        L.append(f"| {PAD[pad]} | {o:02d} {NAMES[pad][str(o)]} | {c['மொத்தம்']} | {c['உறுதி']} | {c['ஐயம்']} | "
                 f"{c['துணிவு ஐயம்']} | {c['எழுத்து ஐயம்']} | {c['அடி ஐயம்']} | {c['சீர் ஐயம்']} | {100 * c['உறுதி'] / c['மொத்தம்']:.1f} |")
    L.append(f"| **மொத்தம்** | 27 | **{tot['மொத்தம்']}** | **{tot['உறுதி']}** | **{tot['ஐயம்']}** | {tot['துணிவு ஐயம்']} | "
             f"{tot['எழுத்து ஐயம்']} | {tot['அடி ஐயம்']} | {tot['சீர் ஐயம்']} | **{100 * tot['உறுதி'] / tot['மொத்தம்']:.1f}** |")
    L += ["", "## அளவு — நூல் முழுதும் (கூட்டல்)", "", "| அலகு | எண்ணிக்கை |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in tot_alavu.items()]
    (ROOT / "docs/URUTHI_ATTAVANAI.md").write_text("\n".join(L) + "\n", "utf-8")
    print(f"உறுதி {tot['உறுதி']} / {tot['மொத்தம்']} · ஐயம் {tot['ஐயம்']} (துணிவு {tot['துணிவு ஐயம்']}, எழுத்து {tot['எழுத்து ஐயம்']}, "
          f"அடி {tot['அடி ஐயம்']}, சீர் {tot['சீர் ஐயம்']}) · {dict(tot_alavu)}")


if __name__ == "__main__":
    main()
