# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் (Thanushanthan Varnakulasingam) — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.
"""நூல் உணர்வு — உரையின் மெய்ப்பாடு, சூழல் தேடல், வினாவிடை: நூல் விதி மட்டும்; வெளி AI, வெளி மாதிரி இல்லை.

«நேர்மறை / எதிர்மறை» என்ற நவீனப் பகுப்பு நூலில் இல்லை. நூல் தரும் பகுப்பு —
  எட்டு மெய்ப்பாடு (பொருள். 247), ஒவ்வொன்றுக்கும் நான்கு நிலைக்களன் (பொருள். 248–255, மூலச் சொல்லே);
  அவற்றின் புறத்தே முப்பத்திரண்டு (பொருள். 256 «இவையும் உளவே»).
  ஒரு வாக்கியத்தில் பல மெய்ப்பாடு வரின் «கலப்பு»; இன்மைச் சொல் (இல்லை, அல்ல, அன்று, இன்மை) வரின் «இன்மைக் குறிப்பு».
  சொல் ஒட்டுநிலை: நிலைக்களச் சொல்லின் அடி (ஈற்று மை / தல் / ல் / உ / ம் நீக்கி) சொல்லின் தொடக்கமானால் பொருத்தம்.
வினாவிடை: வினாவின் சொல்லடிகள் உரை வாக்கியங்களில் எத்தனை என்று தரவரிசை; நூலில் தொடர்புடைய நூற்பா sm.kel வழி.
பயன்: python scripts/nool_unarvu.py --urai உரை.txt [--vina «கேள்வி»] [--csv build/nool_unarvu.csv]
"""
import argparse, csv, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import senthamil_marabu as sm
from senthamil_marabu.ezhuthu import letters

# பொருள். 248–255 — மூலத்தில் உள்ளபடி (ஏகார, ஒடு அசை நீக்கிய சொல்); சோதனை: tests/test_karuvigal.py
EZHU = {"நகை": (["எள்ளல்", "இளமை", "பேதைமை", "மடன்"], 248), "அழுகை": (["இளிவு", "இழவு", "அசைவு", "வறுமை"], 249),
        "இளிவரல்": (["மூப்பு", "பிணி", "வருத்தம்", "மென்மை"], 250), "மருட்கை": (["புதுமை", "பெருமை", "சிறுமை", "ஆக்கம்"], 251),
        "அச்சம்": (["அணங்கு", "விலங்கு", "கள்வர்", "இறை"], 252), "பெருமிதம்": (["கல்வி", "தறுகண்", "புகழ்மை", "கொடை"], 253),
        "வெகுளி": (["உறுப்பறை", "குடிகோள்", "அலை", "கொலை"], 254), "உவகை": (["செல்வம்", "புலன்", "புணர்வு", "விளையாட்டு"], 255)}
PURAM32 = ["உடைமை", "இன்புறல்", "நடுவுநிலை", "அருளல்", "தன்மை", "அடக்கம்", "வரைதல்", "அன்பு", "கைம்மிகல்", "நலிதல்", "சூழ்ச்சி",
           "வாழ்த்தல்", "நாணுதல்", "துஞ்சல்", "அரற்று", "கனவு", "முனிதல்", "நினைதல்", "வெரூஉதல்", "மடிமை", "கருதல்", "ஆராய்ச்சி",
           "விரைவு", "உயிர்ப்பு", "கையாறு", "இடுக்கண்", "பொச்சாப்பு", "பொறாமை", "வியர்த்தல்", "ஐயம்", "மிகை", "நடுக்கு"]   # பொருள். 256
INMAI = ("இல்லை", "அல்ல", "அன்று", "இன்மை", "இலர்", "இலது", "இல")


def _n(t): return len([l for l in letters(t) if l["k"] != "பிற"])


def adi(w):
    """நிலைக்களச் சொல்லின் அடி: ஈற்று மை, தல், ல், உகரம், மகரம் நீக்கம்"""
    for e in ("மை", "தல்", "ல்", "ு", "ம்"):
        if w.endswith(e) and _n(w[:-len(e)]) >= 3: return w[:-len(e)]   # இளமை → இள எனின் இளிவு-வோடு மயங்கும்
    return w


def sorkal(t): return re.findall(r"[஀-௿]+", unicodedata.normalize("NFC", t))


def vakkiyam(text):
    return [s.strip() for s in re.split(r"[.!?;\n।]+", text) if len(sorkal(s)) >= 2]


def meyppaadu(s):
    W = sorkal(s); out = {}
    for name, (causes, n) in EZHU.items():
        hit = [c for c in causes + [name] if any(w.startswith(adi(c)) for w in W)]
        if hit: out[name] = {"நிலைக்களன்": hit, "நூற்பா": f"பொருள். {n}"}
    puram = [p for p in PURAM32 if any(w.startswith(adi(p)) for w in W)]
    inmai = [w for w in W if w in INMAI or w.endswith("வில்லை") or w.endswith("இல்லை")]
    nilai = "கலப்பு" if len(out) > 1 else (next(iter(out)) if out else ("புறத்தே: " + ", ".join(puram) if puram else "நூல் கூறும் மெய்ப்பாடு காணவில்லை"))
    return {"வாக்கியம்": s, "மெய்ப்பாடு": out, "புறத்து_முப்பத்திரண்டு": puram, "இன்மைக்_குறிப்பு": inmai, "நிலை": nilai}


def vina_vidai(q, sents, k=3):
    Q = {adi(w)[:4] for w in sorkal(q) if _n(w) >= 3}
    sc = [(sum(1 for w in sorkal(s) if any(w.startswith(x) for x in Q)), i) for i, s in enumerate(sents)]
    return [{"வாக்கியம்": sents[i], "பொருத்தம்": n} for n, i in sorted(sc, reverse=True)[:k] if n]


def main(argv=None):
    ap = argparse.ArgumentParser(description="நூல் உணர்வு — பொருள். 247–256")
    ap.add_argument("--urai", required=True); ap.add_argument("--vina")
    ap.add_argument("--csv", default=os.path.join(ROOT, "build", "nool_unarvu.csv"))
    a = ap.parse_args(argv)
    S = vakkiyam(open(a.urai, encoding="utf-8").read()); R = [meyppaadu(s) for s in S]
    os.makedirs(os.path.dirname(a.csv) or ".", exist_ok=True)
    with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["எண்", "வாக்கியம்", "நிலை", "மெய்ப்பாடு (நிலைக்களன்; நூற்பா)", "புறத்து முப்பத்திரண்டு", "இன்மைக் குறிப்பு"])
        for i, r in enumerate(R, 1):
            w.writerow([i, r["வாக்கியம்"], r["நிலை"], "; ".join(f"{k}: {', '.join(v['நிலைக்களன்'])} ({v['நூற்பா']})" for k, v in r["மெய்ப்பாடு"].items()),
                        ", ".join(r["புறத்து_முப்பத்திரண்டு"]), ", ".join(r["இன்மைக்_குறிப்பு"])])
    for i, r in enumerate(R, 1): print(f"[{i}] {r['நிலை']} — {r['வாக்கியம்'][:60]}")
    if a.vina:
        print("\nவினா:", a.vina)
        for x in vina_vidai(a.vina, S): print(f"  ({x['பொருத்தம்']}) {x['வாக்கியம்']}")
        r = sm.kel(a.vina)
        res = r.get("results") if isinstance(r, dict) else None
        if res: print("நூலில் தொடர்புடையவை:", ", ".join(str(x.get("id", x)) if isinstance(x, dict) else str(x) for x in res[:3]))
    print("CSV:", a.csv)
    return R


if __name__ == "__main__":
    main()
