# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் (Thanushanthan Varnakulasingam) — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.
"""12 × 18 கணிதக் கட்டம் — `TamilUyirmei.lean` பகுதி C-இன் Python நிறுவல்.

எழுத்தை எண் இணையாக (m, v) மாற்றியபின்னும் நூல் விதிகள் அப்படியே பொருந்துகின்றனவா என்று முடிவுள்ள களம் முழுவதும் சோதிக்கும்.
மூலம் மாறாது: மூலம் → எண் → மூலம் எழுத்துக்கு எழுத்து ஒன்றாக வர வேண்டும் (க1).
கட்டம்: m = 0..18 (0 = மெய் இல்லை; 1..18 = க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன — எழு. 9, 19–21 வரிசை)
        v = 0..12 (0 = புள்ளி; 1..12 = அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ — எழு. 8 வரிசை)
        (0, v) உயிர் · (m, 0) மெய் · (m, v) உயிர்மெய் · (0, 0) ஆய்தம் — 247 புள்ளி.
கீழே உள்ள விதிகள் எண்ணால் மட்டும் எழுதப்பட்டவை. அவற்றின் தீர்ப்பை ரிப்போவின் தனி அமைப்புகளோடு ஒப்பிடுகிறது:
  karpanai_amaippu (வேறு எண் வரிசை: கசடதபற…) — மொழிமுதல், புள்ளியீறு, மெய்ம்மயக்கம்;
  senthamil_marabu.kuri — குற்றியலுகரக் குறி (saarbu_kuri, எழு. 36), மாத்திரை; senthamil_marabu.oli — பிறப்பிடம்.
இயல்பியல்: மாத்திரை = காலம் (எழு. 7), பிறப்பிடம் = இடம் (எழு. 83–101).
  இ1 காலம் காக்கப்படுதல்: கட்டவழி மாத்திரை = குறியாக்கவழி மாத்திரை (குற்றியலுகரம், குற்றியலிகரம் ½ — எழு. 12, 34, 36).
  இ2 இட அச்சு: வல்லினம் m, மெல்லினம் m + 1 ஒரே பிறப்பிடம் (எழு. 89–97, 100).
பயன்: python lean/kattam.py   → build/kattam.json; எல்லாம் பொருந்தினால் வெளியேற்றக் குறி 0.
"""
import collections, contextlib, io, json, os, sys
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "karpanai")]
import senthamil_marabu as sm
from senthamil_marabu import kuri as K
from senthamil_marabu.oli import F as OLI
with contextlib.redirect_stdout(io.StringIO()):
    import karpanai_amaippu as KA

MEI = "கஙசஞடணதநபமயரலவழளறன"; UYIR = "அஆஇஈஉஊஎஏஐஒஓஔ"; SIGN = "ாிீுூெேைொோௌ"; PULLI = "்"; AY = "ஃ"

# ---------- எண்ணால் மட்டும் எழுதிய விதிகள் ----------
VAL = {1, 3, 5, 7, 9, 17}; MEL = {2, 4, 6, 8, 10, 18}; IDAI = set(range(11, 17))      # எழு. 19–21
KURIL = {1, 3, 5, 7, 10}                                                                # எழு. 3


def maatrai(m, v):                                                                      # எழு. 3, 4, 10, 11
    return Fr(1, 2) if v == 0 else Fr(1) if v in KURIL else Fr(2)


def kutriyal(w):                                                                        # எழு. 36: நெடிலின் பின்னும் தொடர்மொழி ஈற்றும் வல்லின உகரம்
    return len(w) >= 2 and w[-1][0] in VAL and w[-1][1] == 5 and not (len(w) == 2 and w[0][1] in KURIL)


def kutriyalikaram(w):                                                                  # எழு. 34: மியா — மகர இகரம் (இடங்களின் எண்ணிக்கை)
    return sum(1 for a, b in zip(w, w[1:]) if (a, b) == ((10, 3), (11, 2)))


def sol_maatrai(w):                                                                     # எழு. 12 «அவ்வியல் நிலையும் ஏனை மூன்றே»
    return sum(maatrai(*x) for x in w) - (Fr(1, 2) if kutriyal(w) else 0) - Fr(kutriyalikaram(w), 2)


def muthal(m, v):                                                                       # எழு. 59–65
    if v == 0: return False                    # மெய், ஆய்தம் மொழிமுதல் ஆகா (60)
    if m == 0: return True                     # உயிர் பன்னிரண்டும் (59)
    if m in (1, 7, 8, 9, 10): return True      # க த ந ப ம — எல்லா உயிரோடும் (61)
    if m == 3: return v not in (1, 9, 12)      # ச — அ ஐ ஔ அல்லாதவை (62)
    if m == 14: return v not in (5, 6, 10, 11) # வ — உ ஊ ஒ ஓ அல்லாதவை (63)
    if m == 4: return v in (2, 7, 10)          # ஞ — ஆ எ ஒ (64)
    if m == 11: return v == 2                  # ய — ஆ (65)
    return False


def eeru_mei(m):                                                                        # எழு. 78
    return m not in VAL and m != 2             # ஞ ண ந ம ன ய ர ல வ ழ ள — வல்லினமும் ஙகரமும் அல்லாத பதினொன்று


FOLLOW = {5: {1, 3, 9}, 17: {1, 3, 9}, 13: {1, 3, 9, 11, 14}, 16: {1, 3, 9, 11, 14}, 2: {1}, 4: {3, 11},
          6: {5, 1, 3, 4, 9, 10, 11, 14}, 8: {7, 11}, 10: {9, 11, 14}, 18: {17, 1, 3, 4, 9, 10, 11, 14},
          11: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 12: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 15: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 14: {11}}


def mayakkam(a, b):                                                                     # எழு. 22–30
    if a == b: return a not in (12, 15)        # ர ழ இரட்டிக்கா
    return b in FOLLOW.get(a, set())


# ---------- மாற்றம்: எழுத்து ↔ (m, v) ----------
def encode(s):
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c in MEI:
            m = MEI.index(c) + 1; n = s[i + 1] if i + 1 < len(s) else ""
            if n == PULLI: out.append((m, 0)); i += 2
            elif n and n in SIGN: out.append((m, SIGN.index(n) + 2)); i += 2
            else: out.append((m, 1)); i += 1
        elif c in UYIR: out.append((0, UYIR.index(c) + 1)); i += 1
        elif c == AY: out.append((0, 0)); i += 1
        else: out.append(c); i += 1
    return out


def decode(t):
    s = []
    for x in t:
        if isinstance(x, str): s.append(x); continue
        m, v = x
        if m == 0: s.append(AY if v == 0 else UYIR[v - 1])
        else: s.append(MEI[m - 1] + (PULLI if v == 0 else "" if v == 1 else SIGN[v - 2]))
    return "".join(s)


def words(t):
    w = []; cur = []
    for x in t:
        if isinstance(x, str):
            if cur: w.append(cur); cur = []
        else: cur.append(x)
    if cur: w.append(cur)
    return w


# karpanai_amaippu-இன் தனி எண் வரிசைக்கு மாற்றம் (மெய்: கசடதபற ஙஞணநமன யரலவழள; உயிர்: அஆஇஈஎஏஐஉஊஒஓஔ)
def _km(m): return KA.YA.index(MEI[m - 1]) + 1
def _kv(v): return KA.XA.index(UYIR[v - 1]) + 1


def nirul():
    R = {}
    S = list(sm.sutras()); T = encode("\n".join(r["moolam"] for r in S)); W = words(T)
    # க1 மூலம் மாறாமை
    bad = [r["id"] for r in S if decode(encode(r["moolam"])) != r["moolam"]]
    R["க1_மூலம்_மாறாமை"] = {"நூற்பா": len(S), "திரும்ப_ஒன்றா": not bad, "வேறுபட்டவை": bad[:10]}
    # க2 புள்ளிகள்
    P = [(0, 0)] + [(0, v) for v in range(1, 13)] + [(m, 0) for m in range(1, 19)] + [(m, v) for m in range(1, 19) for v in range(1, 13)]
    R["க2_புள்ளிகள்"] = {"எண்ணிக்கை": len(P), "247": len(P) == 247, "எழுத்தாக_ஒன்றா": len({decode([p]) for p in P}) == 247}
    # க3 மொழிமுதல் — karpanai அமைப்போடு
    d3 = [decode([(m, v)]) for m in range(0, 19) for v in range(1, 13)
          if muthal(m, v) != bool(KA.mudhal(("x", 0, _kv(v)) if m == 0 else ("yx", _km(m), _kv(v))))]
    R["க3_மொழிமுதல்"] = {"முதலாகும்_புள்ளி": sum(muthal(*p) for p in P), "உயிர்மெய்": sum(muthal(m, v) for m in range(1, 19) for v in range(1, 13)),
                        "வேறுபாடு": d3}
    # க4 புள்ளியீறு
    d4 = [MEI[m - 1] for m in range(1, 19) if eeru_mei(m) != bool(KA.eeru(("y", _km(m), 0)))]
    R["க4_புள்ளியீறு"] = {"ஈறாகும்": "".join(MEI[m - 1] for m in range(1, 19) if eeru_mei(m)), "வேறுபாடு": d4}
    # க5 மெய்ம்மயக்கம் 18 × 18
    d5 = [MEI[a - 1] + MEI[b - 1] for a in range(1, 19) for b in range(1, 19) if mayakkam(a, b) != ((_km(a), _km(b)) in KA.E)]
    R["க5_மெய்ம்மயக்கம்"] = {"இணைகள்": 324, "மயங்குவன": sum(mayakkam(a, b) for a in range(1, 19) for b in range(1, 19)), "வேறுபாடு": d5}
    # க6 மூலச் சொல்லுக்குள் மயக்கம் (பாடம் சார்ந்தது — எண்ணிக்கை மட்டும்)
    m6 = collections.Counter()
    for w in W:
        for a, b in zip(w, w[1:]):
            if a[0] and a[1] == 0 and b[0] and not mayakkam(a[0], b[0]): m6[MEI[a[0] - 1] + MEI[b[0] - 1]] += 1
    R["க6_மூலச்சொல்_மயக்கம்"] = {"சொற்கள்": len(W), "விதிக்கு_வெளியே": dict(m6.most_common(10))}
    # க7 குற்றியலுகரம் — kuri.saarbu_kuri-யோடு (எழு. 36)
    def _k(w):
        c = K.saarbu_kuri(K.encode(decode(w)))
        return K.fields(c[-1])["saarbu"] == 1
    d7 = sorted({decode(w) for w in W if kutriyal(w) != _k(w)})
    R["க7_குற்றியலுகரம்"] = {"ஈறு": sum(kutriyal(w) for w in W), "வேறுபாடு": d7[:10], "வேறுபாடு_எண்ணிக்கை": len(d7)}
    # இ1 காலம் — கட்டவழி = குறியாக்கவழி (kuri.saarbu_kuri + maathirai)
    g = sum((sol_maatrai(w) for w in W), Fr(0))
    k = sum((K.maathirai(c) or Fr(0) for r in S for c in K.saarbu_kuri(K.encode(r["moolam"])) if K.is_ezhuthu(c)), Fr(0))
    R["இ1_காலம்"] = {"கட்டவழி": float(g), "குறியாக்கவழி": float(k), "குற்றியலுகரம்": sum(kutriyal(w) for w in W),
                    "குற்றியலிகரம்": sum(kutriyalikaram(w) for w in W), "காக்கப்படுகிறது": g == k}
    # இ2 இட அச்சு
    pair = {MEI[m - 1] + MEI[m]: OLI[MEI[m - 1]][1] == OLI[MEI[m]][1] for m in sorted(VAL)}
    order = [int(OLI[MEI[m - 1]][5].split(",")[0]) for m in sorted(VAL)]
    R["இ2_இட_அச்சு"] = {"இன_இணை_ஒரே_பிறப்பிடம்": pair, "வல்லின_நூற்பா_வரிசை": order, "m1_9_ஏறுமுகம்": order[:5] == sorted(order[:5])}
    ok = (R["க1_மூலம்_மாறாமை"]["திரும்ப_ஒன்றா"] and R["க2_புள்ளிகள்"]["247"] and R["க2_புள்ளிகள்"]["எழுத்தாக_ஒன்றா"]
          and not d3 and not d4 and not d5 and not d7 and R["இ1_காலம்"]["காக்கப்படுகிறது"] and all(pair.values()))
    R["முடிவு"] = "பொருந்துகிறது" if ok else "பொருந்தவில்லை"
    return R


def main():
    R = nirul()
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    json.dump(R, open(os.path.join(ROOT, "build", "kattam.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in R.items():
        print(k, v if not isinstance(v, dict) else {a: b for a, b in v.items() if not isinstance(b, (list, dict)) or b})
    return 0 if R["முடிவு"] == "பொருந்துகிறது" else 1


if __name__ == "__main__":
    sys.exit(main())
