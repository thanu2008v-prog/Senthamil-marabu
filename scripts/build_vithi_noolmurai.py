# © 2026 Thanushanthan Varnakulasingam — செந்தமிழ் மரபு. அனைத்து உரிமைகளும் காக்கப்பட்டவை.
"""விதிகள்.விதி → விதிகள்_நூல்முறை.விதி — விதிகளை மூல நூலின் முறையிலேயே வாசித்தல்.

படலம் → ஓத்து → நூற்பா (1602) என்ற நூலின் வரிசையில், ஒவ்வொரு நூற்பாவுக்கும்:
  பாடம்          — sources/moolam.json (மாற்றமின்றி; வரி பிரிவு « / »)
  விதிகள்        — விதிகள்.விதியில் அந்நூற்பாவைச் சுட்டும் விதிகளின் இடம்
  பிற_சுட்டு     — தனி விதி இல்லாத நூற்பா பிற விதிகளுள் (எடுத்துக்காட்டு, தொடர்பு, மேல் …) சுட்டப்படும் இடம்
  உத்தி          — 32 உத்தி (பொருள். 656) வரிசையில்: விதி மூலத்தின் உத்திக் குறி ∪ நூலின் சொல் அடையாளம்
  உத்தி_அடையாளம் — உத்தியைச் சுட்டும் சூத்திரச் சொல் (tamizh_kuriyiyal/உத்தி_அடையாளம்.json);
                   அது இல்லையேல் விதி மூலத்தின் உத்தி_வரையறை தரும் «சொல்_அடையாளம்»
  உத்தி_நிலை     — எதிலிருந்து; இரண்டும் இல்லையேல் «பொருளால் அறிய வேண்டியது — ஒருதலை அன்மை»

மூலம் விதிகள்.விதி மட்டுமே; இக்கோப்பு அதிலிருந்து உருவாவது — நேரடியாகத் திருத்தக் கூடாது.
    python3 scripts/build_vithi_noolmurai.py          # எழுது
    python3 scripts/build_vithi_noolmurai.py --check  # மாறியிருந்தால் பிழை
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tamizh_kuriyiyal"))
from vithi_parser import Pala, parse  # noqa: E402

VITHI = ROOT / "tamizh_kuriyiyal" / "விதிகள்.விதி"
OUT = ROOT / "tamizh_kuriyiyal" / "விதிகள்_நூல்முறை.விதி"
MOOLAM = ROOT / "sources" / "moolam.json"
OTHU = ROOT / "sources" / "othu_names.json"
ADAIYALAM = ROOT / "tamizh_kuriyiyal" / "உத்தி_அடையாளம்.json"
SUTRAS = ROOT / "data" / "sutras"

ADHI = (("ezhuthu", "ezhu", "எழுத்து"), ("sol", "sol", "சொல்"), ("porul", "porul", "பொருள்"))
TN = "௦௧௨௩௪௫௬௭௮௯"
CROSS = {"மேல்", "தொடர்பு", "நூல்_அடிப்படை", "எடுத்துக்காட்டு", "முன்", "அடிப்படை", "நீட்சி", "நூற்பா_இணை"}
REF = re.compile(r"(எழுத்து|சொல்|பொருள்)\.([௦-௯]+)")


def tamil_num(n):
    return "".join(TN[int(c)] for c in str(n))


def from_tamil(s):
    return int("".join(str(TN.index(c)) for c in s))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def q(s):
    return "«" + s.replace("«", "‹").replace("»", "›") + "»"


def canon(name):
    """உத்திப் பெயரின் எழுத்து வேறுபாடுகளை ஒன்றாக்கல் (இடைவெளி, _, «முட்டு இன்றி» = «முட்டின்றி»)."""
    k = re.sub(r"[\s_]+", "", name)
    return k.replace("முட்டுஇன்றி", "முட்டின்றி").replace("தலைதடுமாற்றே", "தலைதடுமாற்று")


def utti_order(vithi):
    """32 உத்தியின் பெயர், பொருள். 656 வரிசையில் (விதி மூலத்தின் உத்தி_வரையறை)."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "உத்தி_வரையறை" in o:
                found.append(o["உத்தி_வரையறை"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(vithi)
    names = [u["பெயர்"] for u in found[0]["விதிகள்"][0]["உத்திகள்"]]
    assert len(names) == 32, len(names)
    return [n.replace(" ", "_") for n in names]


# உத்தி_வரையறையின் «சொல்_அடையாளம்» தொடராக வரவேண்டியவை (தனிச் சொல் அல்ல)
PHRASES = {
    "எதிரது_போற்றல்": ["முன்னர்த் தோன்றும்"],
    "உய்த்துக்கொண்டு_உணர்த்தல்": ["உணர்ந்தனர் கொள", "நாடினர் கொளினே"],
}


def signals(vithi):
    """உத்தி_வரையறையின் சொல் அடையாளம்: உத்தி → (சொற்கள், தொடர்கள்). «எண்சொல்» போன்ற வகைப்பெயர் விலக்கு."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "உத்தி_வரையறை" in o:
                found.append(o["உத்தி_வரையறை"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(vithi)
    out = {}
    for u in found[0]["விதிகள்"][0]["உத்திகள்"]:
        name = u["பெயர்"].replace(" ", "_")
        sig = (u.get("சொல்_அடையாளம்") or "").strip()
        if not sig or sig == "எண்சொல்":
            continue
        if name in PHRASES:
            out[name] = ([], PHRASES[name])
        else:
            out[name] = (sig.split(), [])
    return out


def collect(vithi):
    """நூற்பா → (விதி இடங்கள், உத்திக் குறிகள்)."""
    places, utti, other = {}, {}, {}

    def label(o):
        for k in ("வரையறை", "பெயர்", "வகை", "அடுக்கு"):
            v = o.get(k)
            if isinstance(v, str):
                return f"{k}={v}"
        return None

    def walk(o, path):
        if isinstance(o, dict):
            if "நூற்பா" in o:
                raw = o["நூற்பா"]
                vals = raw if isinstance(raw, list) else [raw]
                refs = [(a, from_tamil(n)) for v in vals if isinstance(v, str) for a, n in REF.findall(v)]
                lab = label(o)
                where = path + (f" [{lab}]" if lab else "")
                u = o.get("உத்தி")
                tags = [x.replace(" ", "_") for x in u if isinstance(x, str)] if isinstance(u, list) else []
                kp = o.get("காண்டிகை_பொருள்")
                if isinstance(kp, str) and "உத்தி:" in kp:
                    tags += [x.strip().replace(" ", "_") for x in kp.split("உத்தி:", 1)[1].split(",") if x.strip() not in ("", "—")]
                for r in refs:
                    lst = places.setdefault(r, [])
                    if where not in lst:
                        lst.append(where)
                    utti.setdefault(r, set()).update(tags)
            for k, v in o.items():
                if k != "நூற்பா":
                    flat = v if isinstance(v, list) else [v]
                    for x in flat:
                        if isinstance(x, str) and not x.startswith(" ") and REF.fullmatch(x):
                            a, n = REF.fullmatch(x).groups()
                            where = f"{path}.{k}" if path else k
                            dest = other if k in CROSS else places
                            lst = dest.setdefault((a, from_tamil(n)), [])
                            if where not in lst:
                                lst.append(where)
                if isinstance(v, Pala):
                    for x in v:
                        walk(x, f"{path}.{k}" if path else k)
                else:
                    walk(v, f"{path}.{k}" if path else k)
        elif isinstance(o, list):
            for v in o:
                walk(v, path)

    walk(vithi, "")
    return places, utti, other


def build():
    vithi = parse(VITHI.read_text(encoding="utf-8"))
    order = utti_order(vithi)
    places, utti, other = collect(vithi)
    sigs = signals(vithi)
    moolam = json.loads(MOOLAM.read_text(encoding="utf-8"))
    othu_names = json.loads(OTHU.read_text(encoding="utf-8"))
    adai = json.loads(ADAIYALAM.read_text(encoding="utf-8"))["நூற்பாக்கள்"]

    L = [
        "# © 2026 Thanushanthan Varnakulasingam — செந்தமிழ் மரபு (One World One Language). அனைத்து உரிமைகளும் காக்கப்பட்டவை.",
        "# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI / இயந்திரக் கற்றல் பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.",
        "# All rights reserved. No copying, redistribution, modification, commercial use, or use in training or building any AI / machine-learning system without the owner's written permission.",
        "# உருவாக்கியது: scripts/build_vithi_noolmurai.py — நேரடியாகத் திருத்தக் கூடாது; மூலம் விதிகள்.விதி.",
        "{",
        "  பெயர்: «செந்தமிழ் மரபு — விதிகள், மூல நூல் முறையில்»",
        "  மூலம்: விதிகள்.விதி",
        f"  மூலக்_கைச்சாத்து: {sha(VITHI)}",
        f"  நூற்பா_மூலக்_கைச்சாத்து: {sha(MOOLAM)}",
        f"  உத்தி_அடையாளக்_கைச்சாத்து: {sha(ADAIYALAM)}",
        f"  உத்திகள்: ( {' '.join(order)} )",
        "  படலங்கள்: (",
    ]
    stats = {"நூற்பா": 0, "விதியுடன்": 0, "உத்தியுடன்": 0}
    for adhi, prefix, tname in ADHI:
        L.append("    {")
        L.append(f"      படலம்: {q(othu_names[adhi]['_'])}")
        L.append("      ஓத்துகள்: (")
        for f in sorted((SUTRAS / adhi).glob("othu-*.jsonl")):
            rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
            rows.sort(key=lambda r: r["sutra"])
            othu = rows[0]["othu"]
            L.append("        {")
            L.append(f"          ஓத்து: {q(othu_names[adhi][str(othu)])}")
            L.append(f"          எல்லை: ( {tname}.{tamil_num(rows[0]['sutra'])} {tname}.{tamil_num(rows[-1]['sutra'])} )")
            L.append("          நூற்பாக்கள்: (")
            for r in rows:
                n = r["sutra"]
                key = (tname, n)
                sid = f"{prefix}.{n}"
                stats["நூற்பா"] += 1
                src_tags = utti.get(key, set())
                book = adai.get(sid, [])
                book_tags = {b["உத்தி"].replace(" ", "_") for b in book}
                sig_hits = []
                if not src_tags and not book_tags:
                    text = " ".join(moolam[sid].split())
                    words = text.split()
                    for name, (ws, ps) in sigs.items():
                        hit = [w for w in ws if w in words] + [x for x in ps if x in text]
                        if hit:
                            sig_hits.append((name, hit))
                sig_tags = {n for n, _ in sig_hits}
                keys = {canon(t) for t in src_tags | book_tags | sig_tags}
                all_tags = [u for u in order if canon(u) in keys]
                unknown = keys - {canon(u) for u in order}
                assert not unknown, (sid, unknown)
                L.append("            {")
                L.append(f"              நூற்பா: {tname}.{tamil_num(n)}")
                L.append(f"              பாடம்: {q(' / '.join(moolam[sid].split(chr(10))))}")
                pl = places.get(key, [])
                if pl:
                    stats["விதியுடன்"] += 1
                L.append(f"              விதிகள்: ( {' '.join(q(p) for p in pl)} )")
                if not pl:
                    L.append(f"              பிற_சுட்டு: ( {' '.join(q(p) for p in other.get(key, []))} )")
                L.append(f"              உத்தி: ( {' '.join(all_tags)} )")
                if book:
                    items = " ".join(
                        "{ உத்தி: " + next(u for u in order if canon(u) == canon(b["உத்தி"])) + "  சொல்: ( " + " ".join(q(w) for w in b["சொல்"]) + " ) }"
                        for b in book
                    )
                    L.append(f"              உத்தி_அடையாளம்: ( {items} )")
                if sig_hits:
                    items = " ".join("{ உத்தி: " + n + "  சொல்: ( " + " ".join(q(w) for w in h) + " ) }" for n, h in sig_hits)
                    L.append(f"              உத்தி_அடையாளம்: ( {items} )")
                if src_tags and book_tags:
                    nilai = "விதி மூலம் + சூத்திரச் சொல் அடையாளம்"
                elif src_tags:
                    nilai = "விதி மூலம் (32 உத்தி வாசிப்பு)"
                elif book_tags:
                    nilai = "சூத்திரச் சொல் அடையாளம் — நூலில் நேரடியாக"
                elif sig_tags:
                    nilai = "உத்தி வரையறையின் சொல் அடையாளம் (விதி மூலம்) — நூலில் நேரடியாக"
                else:
                    nilai = "பொருளால் அறிய வேண்டியது — ஒருதலை அன்மை (பொருள்.௬௫௬)"
                if all_tags:
                    stats["உத்தியுடன்"] += 1
                L.append(f"              உத்தி_நிலை: {q(nilai)}")
                L.append("            }")
            L.append("          )")
            L.append("        }")
        L.append("      )")
        L.append("    }")
    L.append("  )")
    L.append(
        f"  தொகை: {{ நூற்பா: {tamil_num(stats['நூற்பா'])}  விதியுடன்: {tamil_num(stats['விதியுடன்'])}  உத்தியுடன்: {tamil_num(stats['உத்தியுடன்'])} }}"
    )
    L.append("}")
    return "\n".join(L) + "\n", stats


def main():
    text, stats = build()
    parse(text)
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("விதிகள்_நூல்முறை.விதி பழையது — scripts/build_vithi_noolmurai.py இயக்குக")
        print("சரி", stats)
        return
    OUT.write_text(text, encoding="utf-8")
    print(OUT.name, stats)


if __name__ == "__main__":
    main()
