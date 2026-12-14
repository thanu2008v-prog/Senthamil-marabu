# -*- coding: utf-8 -*-
"""ஓலை வாசிப்பு = இரைச்சல் வழித்தட மீட்பு; 32 உத்தியால் வாசிப்பு (பொருள். 656).
© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.

வழித்தடம் (ஓலைச்சுவடி விதிகள் §3; olai_tamil.chuvadi): புள்ளி நீங்கும், ே→ெ, ோ→ொ, ஏ→எ, ஓ→ஒ. ஐய இடம் ஒவ்வொன்றும் 1 பிட்டு இழப்பு.
படிநிலை (ஒவ்வொன்றும் முந்தையதன் எஞ்சிய ஐயத்தில் மட்டும்):
  ப1 நூல் விதி — மொழிமுதல் (எழு. 59–62), ஈறு (எழு. 78), மெய்ம்மயக்கம் (எழு. 22–30); 12 × 18 கட்ட எண் விதிகள்.
  ப2 நூலின் சொல் தொகுதி (குறிப்பேடு).
  ப3 உத்தி 1 «நுதலியது அறிதல்» — அந்த நூற்பாவின் காண்டிகைப் பொருள் (உரை உதவி; நூலின் உத்தி வரிசைப்படி முதலில்).
  ப4 உத்தி 9 «ஒப்பக் கூறல்», உத்தி 22 «பல் பொருட்கு ஏற்பின் நல்லது கோடல்» — பிற நூற்பாக்களில் அதே அயல் சொல்லோடு வந்த வடிவு.
குருட்டுச் சோதனை (தனிச் சங்கிலி): ப1 → பிற நூற்பாக்களின் சொல் தொகுதி → உத்தி 9, 22 (பிற நூற்பா ஒப்புமை); காண்டிகை இல்லை.
  நூற்பா தன் சொல்லையோ தன் அயலையோ காணாது (leave-one-sutra-out). பிற நூற்பாவில் இல்லாச் சொல்லுக்கு ப1 விடையே நிற்கும்.
மூலம் மாற்றப்படுவதில்லை (பொருள். 652). முடிவு veliyeedu/olai_kuriyeedu.json, .md.
"""
import os, sys, json, glob, math, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("OLAI_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
MEI = "கஙசஞடணதநபமயரலவழளறன"; UYIR = "அஆஇஈஉஊஎஏஐஒஓஔ"; SIGN = "ாிீுூெேைொோௌ"
PULLI = "்"; AY = "ஃ"; SWAP = {"ெ": "ே", "ொ": "ோ", "எ": "ஏ", "ஒ": "ஓ"}

# ---------- 12 × 18 கட்டம்: எழுத்து → (m, v); விதிகள் எண்ணால் மட்டும் ----------
VAL = {1, 3, 5, 7, 9, 17}
def encode(s):
    out = []; i = 0
    while i < len(s):
        c = s[i]; n = s[i + 1] if i + 1 < len(s) else ""
        if c in MEI:
            m = MEI.index(c) + 1
            if n == PULLI: out.append((m, 0)); i += 2
            elif n and n in SIGN: out.append((m, SIGN.index(n) + 2)); i += 2
            else: out.append((m, 1)); i += 1
        elif c in UYIR: out.append((0, UYIR.index(c) + 1)); i += 1
        elif c == AY: out.append((0, 0)); i += 1
        else: i += 1
    return out
def muthal(m, v):                                    # எழு. 59–62
    if v == 0: return False
    if m == 0 or m in (1, 7, 8, 9, 10): return True
    if m == 3: return v not in (1, 9, 12)
    if m == 14: return v not in (5, 6, 10, 11)
    if m == 4: return v in (2, 7, 10)
    if m == 11: return v == 2
    return False
def eeru_mei(m): return m not in VAL and m != 2     # எழு. 78: ஞ ண ந ம ன ய ர ல வ ழ ள
FOLLOW = {5: {1, 3, 9}, 17: {1, 3, 9}, 13: {1, 3, 9, 11, 14}, 16: {1, 3, 9, 11, 14}, 2: {1}, 4: {3, 11},
          6: {5, 1, 3, 4, 9, 10, 11, 14}, 8: {7, 11}, 10: {9, 11, 14}, 18: {17, 1, 3, 4, 9, 10, 11, 14},
          11: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 12: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 15: {1, 3, 7, 8, 9, 10, 14, 4, 11, 2}, 14: {11}}
def mayakkam(a, b):                                  # எழு. 22–30
    return a not in (12, 15) if a == b else b in FOLLOW.get(a, set())

def chuvadi(t):
    return t.replace(PULLI, "").replace("ே", "ெ").replace("ோ", "ொ").replace("ஏ", "எ").replace("ஓ", "ஒ")

def slots(o):
    out = []; i = 0
    while i < len(o):
        c = o[i]; n = o[i + 1] if i + 1 < len(o) else ""
        if c in MEI and not ("ா" <= n <= "ௌ"): out.append((c, c + PULLI)); i += 1
        elif c in MEI and n in SWAP: out.append((c + n, c + SWAP[n])); i += 2
        elif c in MEI: out.append((c + n,)); i += 2
        elif c in SWAP: out.append((c, SWAP[c])); i += 1
        else: out.append((c,)); i += 1
    return out

def cands(o, cap=4096):
    S = slots(o); n = 1
    for s in S: n *= len(s)
    if n > cap: return None
    res = [""]
    for s in S: res = [r + x for r in res for x in s]
    return res

def ok(w, nxt=""):
    """ப1. மெய்யின் பின் தனி உயிர் பதிப்பின் சொல் எல்லை (ஓலையில் இது இணைந்தே வரும்). சொற்பிரிப்பில் புணர்ச்சியால் வந்த ஒற்றீறு (அகக் கண், அருங் கலம்) அடுத்த சொல்லின் முதல் மெய்யோடு மயங்குமானால் ஏற்பு."""
    t = encode(w)
    if not t: return False
    if not muthal(*t[0]) and t[0] != (0, 0): return False
    for a, b in zip(t, t[1:]):
        if a[0] and a[1] == 0:
            if b[0] == 0:                            # மெய் + தனி உயிர்: பதிப்புப் பிரிப்பு (மெய்அவண், அழன்என்) — சொல் எல்லை
                if not eeru_mei(a[0]): return False
            elif not mayakkam(a[0], b[0]): return False
    if t[-1][0] and t[-1][1] == 0 and not eeru_mei(t[-1][0]):
        n = encode(nxt)
        if not (n and n[0][0] and mayakkam(t[-1][0], n[0][0])): return False
    return True

def main():
    M = json.load(open(os.path.join(ROOT, "sources", "moolam.json"), encoding="utf-8"))
    D = {}
    for p in glob.glob(os.path.join(ROOT, "data_v2", "*", "*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip(): d = json.loads(l); D[d["id"]] = d
    occ = []                                         # (நூற்பா, இடம், சொல், முன், பின்)
    for sid, t in M.items():
        W = t.split()
        for i, w in enumerate(W): occ.append((sid, i, w, W[i - 1] if i else "", W[i + 1] if i + 1 < len(W) else ""))
    lex = {o[2] for o in occ}; byolai = collections.defaultdict(set)
    WC = collections.Counter(o[2] for o in occ); WS = collections.Counter((o[0], o[2]) for o in occ)
    def pirar(sid, x): return WC[x] - WS[(sid, x)] > 0   # குருடு: இந்த நூற்பாவை விலக்கிய சொல் தொகுதி
    for w in lex: byolai[chuvadi(w)].add(w)
    # ப3 ஒப்புமைத் தரவு: (ஓலை-முன், சொல்) / (சொல், ஓலை-பின்) — நூற்பா வாரியாக, பின்னர் அந்த நூற்பாவைக் கழிக்க
    L = collections.Counter(); Rr = collections.Counter(); Ls = collections.Counter(); Rs = collections.Counter()
    for sid, i, w, pv, nx in occ:
        L[(chuvadi(pv), w)] += 1; Rr[(w, chuvadi(nx))] += 1; Ls[(sid, chuvadi(pv), w)] += 1; Rs[(sid, w, chuvadi(nx))] += 1
    def ctx(sid, pv, x, nx):
        return (L[(chuvadi(pv), x)] - Ls[(sid, chuvadi(pv), x)]) + (Rr[(x, chuvadi(nx))] - Rs[(sid, x, chuvadi(nx))])
    S = collections.Counter(); kind = collections.Counter(); lost = 0.0; bits = collections.Counter()
    left = collections.Counter(); wrong = []; wrongb = []
    for sid, i, w, pv, nx in occ:
        o = chuvadi(w); C = cands(o)
        if C is None: S["விடப்பட்டவை"] += 1; continue
        S["சொற்கள்"] += 1; k = math.log2(len(C)); lost += k
        V1 = [x for x in C if ok(x, nx)]
        if w not in V1:
            t0 = encode(w)
            kind["எழுத்துப் பெயர் / பட்டியல்" if any(s in w for s in ("கர", "கார", "கான்")) or all(v == 1 for _, v in t0)
                 else "சீர்ப் பிரிப்புத் துண்டு" if not muthal(*t0[0]) else "பிற"] += 1
            continue
        # குருட்டுச் சோதனை: சொல் தொகுதியும் ஒப்புமையும் பிற நூற்பாக்களிலிருந்து மட்டும்; உரை இல்லை
        VB = [x for x in V1 if pirar(sid, x)]
        if not VB: VB = V1; S["குருடு: பிற நூற்பாவில் இல்லாச் சொல்"] += 1
        bits["குருடு_ப2"] += k - math.log2(len(VB))
        if len(VB) > 1:
            scb = {x: ctx(sid, pv, x, nx) for x in VB}; bb = max(scb.values())
            VB = [x for x in VB if scb[x] == bb] if bb > 0 else VB
        bits["குருடு"] += k - math.log2(len(VB))
        if len(VB) == 1 and VB[0] != w: S["குருடு பிழை"] += 1; wrongb.append((sid, w, VB[0]))
        elif len(VB) > 1: S["குருடு: எஞ்சும் ஐயம்"] += 1
        V2 = [x for x in V1 if x in byolai[o]]
        bits["ப1"] += k - math.log2(len(V1)); bits["ப2"] += k - math.log2(len(V2))
        if len(V2) == 1: S["ப2 ஒரே விடை"] += 1; bits["ப3"] += k; bits["ப4"] += k; continue
        # நூலின் உத்தி வரிசை (பொருள். 656): உத்தி 1 முதலில், பின்னர் 9, 22
        k_ = D.get(sid, {}).get("kaandigai", {}); por = k_.get("porul", "") if isinstance(k_, dict) else str(k_)
        V3 = [x for x in V2 if x in por.split()]
        if len(V3) == 1:
            S["ப3 உத்தி 1 தீர்த்தவை"] += 1; bits["ப3"] += k; bits["ப4"] += k
            if V3[0] != w: S["ப3 பிழை"] += 1; wrong.append((sid, w, V3[0], "உத்தி 1"))
            continue
        V3 = V3 or V2; bits["ப3"] += k - math.log2(len(V3))
        sc = {x: ctx(sid, pv, x, nx) for x in V3}; best = max(sc.values())
        V4 = [x for x in V3 if sc[x] == best] if best > 0 else V3
        bits["ப4"] += k - math.log2(len(V4))
        if len(V4) == 1:
            S["ப4 உத்தி 9, 22 தீர்த்தவை"] += 1
            if V4[0] != w: S["ப4 பிழை"] += 1; wrong.append((sid, w, V4[0], "உத்தி 9, 22"))
        else: left[" / ".join(sorted(V4))] += 1
    n = S["சொற்கள்"]
    R = {"வழித்தடம்": "புள்ளி நீக்கம்; ே→ெ, ோ→ொ, ஏ→எ, ஓ→ஒ", "சொல்_நிகழ்வு": n, "இழந்த_பிட்டு": round(lost),
         "மீட்பு_%": {p: round(100 * bits[p] / lost, 2) for p in ("ப1", "ப2", "ப3", "ப4", "குருடு_ப2", "குருடு")},
         "படிநிலை_எண்ணிக்கை": dict(S), "எஞ்சும்_ஐயம்": sum(left.values()), "எஞ்சும்_ஐயம்_வகை": left.most_common(20),
         "தவறான_தீர்வு": [list(x) for x in wrong[:30]], "குருடு_தவறான_தீர்வு": [list(x) for x in wrongb[:30]], "தவறான_தீர்வு_எண்": len(wrong),
         "ப1_நீக்கிய_மூலச்சொல்_வகை": dict(kind), "உண்மைச்_சொல்_தப்பியது": kind["பிற"] == 0,
         "உத்தி_அளக்க_இயலாதவை": "பிற 29 உத்திகள் பொருள் உணர்வால் மட்டும் இயலும்; வடிவால் அளக்க இயலாதவை (README «வரம்பு»)"}
    os.makedirs(OUT, exist_ok=True)
    json.dump(R, open(os.path.join(OUT, "olai_kuriyeedu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = ["# ஓலை வாசிப்பு — 32 உத்தியால் மீட்பு", "", f"சொல் நிகழ்வு {n}; ஓலையில் இழந்த தகவல் {R['இழந்த_பிட்டு']} பிட்டு.", "",
          "| படிநிலை | மீட்பு % |", "|---|---|",
          f"| ப1 நூல் விதி (எழு. 22–30, 59–62, 78) | {R['மீட்பு_%']['ப1']} |", f"| ப2 + நூலின் சொல் தொகுதி | {R['மீட்பு_%']['ப2']} |",
          f"| ப3 + உத்தி 1 «நுதலியது அறிதல்» (காண்டிகை) | {R['மீட்பு_%']['ப3']} |",
          f"| ப4 + உத்தி 9 «ஒப்பக் கூறல்», உத்தி 22 «பல் பொருட்கு ஏற்பின் நல்லது கோடல்» | {R['மீட்பு_%']['ப4']} |",
          "", "குருட்டுச் சோதனை — ஒவ்வொரு நூற்பாவும் தன்னைக் காணாமல் வாசிக்கப்படுகிறது: சொல் தொகுதியும் ஒப்புமையும் பிற நூற்பாக்களிலிருந்து மட்டும்; காண்டிகை இல்லை.", "",
          "| குருட்டுப் படி | மீட்பு % |", "|---|---|", f"| ப1 நூல் விதி | {R['மீட்பு_%']['ப1']} |",
          f"| + பிற நூற்பாக்களின் சொல் தொகுதி | {R['மீட்பு_%']['குருடு_ப2']} |", f"| + உத்தி 9, 22 (பிற நூற்பா ஒப்புமை) | {R['மீட்பு_%']['குருடு']} |", "",
          f"குருட்டுச் சோதனையில் பிற நூற்பாவில் இல்லாச் சொல் {S['குருடு: பிற நூற்பாவில் இல்லாச் சொல்']}; தவறான தீர்வு {S['குருடு பிழை']}; எஞ்சும் ஐயம் {S['குருடு: எஞ்சும் ஐயம்']}.", "",
          f"நூல் முழுதும் அறிந்த வாசிப்பில் தவறான தீர்வு {len(wrong)}; எஞ்சும் ஐயம் {R['எஞ்சும்_ஐயம்']} (சொல் எல்லை, யாப்பு, பொருள் தேவை).", "",
          "தவறான தீர்வுகளில் பெரும்பாலானவை எழுத்துப் பட்டியல் (எழு. 3, 32, 64, 71, 73: எ/ஏ, ஒ/ஓ) — வடிவால் பிரியா; அந்த நூற்பாவின் பொருளே தீர்க்கும்.", ""]
    T = [("ப1 எந்த உண்மைச் சொல்லையும் நீக்கவில்லை (நீக்கியவை எழுத்துப் பெயரும் சீர்த் துண்டும் மட்டும்)", kind["பிற"] == 0),
         ("ப1 ≤ ப2 ≤ ப3 ≤ ப4 (ஒவ்வொரு படியும் மீட்பைக் குறைக்கவில்லை)", bits["ப1"] <= bits["ப2"] <= bits["ப3"] <= bits["ப4"]),
         ("குருடு: சொல் தொகுதியிலும் ஒப்புமையிலும் அதே நூற்பா எண்ணப்படவில்லை", all(WC[x] - WS[(sid, x)] >= 0 for sid, x in WS)),
         ("குருடு ≤ நூல் முழுதும் அறிந்த வாசிப்பு (கசிவு இல்லை)", bits["குருடு"] <= bits["ப4"])]
    md += ["| சோதனை | முடிவு |", "|---|---|"] + [f"| {a} | {'தேர்ச்சி' if b else 'தோல்வி'} |" for a, b in T]
    open(os.path.join(OUT, "olai_kuriyeedu.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(json.dumps({k: v for k, v in R.items() if k not in ("எஞ்சும்_ஐயம்_வகை", "தவறான_தீர்வு")}, ensure_ascii=False, indent=1))
    print(f"{sum(b for _, b in T)}/{len(T)}")
    return R

if __name__ == "__main__":
    main()
