import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# கற்பனை மூலநூல் ↔ எல்லாச் சோதனையும்: மூலநூல் உரையிலிருந்து நூல் அமைப்பை மீட்டு, முதன்மைச் சோதனைகள் இயங்கிய நூலோடு ஒப்பிட்டு,
# உத்தி (பொருள். 656), சிதைவு (654) சோதனைகளை மீட்ட நூல் மீதே மீண்டும் ஓட்டுதல்.
import json, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
import senthamil_marabu as sm
from moolanool_sothanai import parse

D = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))


def rebuild(S):
    text = open(os.path.join(D, "karpanai_moolanool.txt"), encoding="utf-8").read()
    key = json.load(open(os.path.join(D, "karpanai_moolanool_thodarbu.json"), encoding="utf-8"))
    R = {r["id"]: r for r in S}; T = K.thodarbu(S); book = []
    for a, o, n, adis in parse(text):
        sid = key[f"{a}:{n}"]["நூற்பா"]; r = R[sid]
        flat = [(li, k) for li, ad in enumerate(adis) for k in range(len(ad))]
        grp, cur = [], []
        for idx, (li, k) in enumerate(flat):
            cur.append(idx)
            if not adis[li][k][1]: grp.append(cur); cur = []
        A = []
        for ad in adis:
            ws = [K.decode(t) for t, _, _ in ad]; v = sum(map(K.vcount, ws)); c = K.adi(v)
            A.append({"வகை": c[0], "நூற்பா": c[1], "அளவு": v, "சீர்": ws, "நிறுத்தம்": [m for _, _, m in ad]})
        book.append({"id": "க." + sid, "படலம்": r["padalam"], "ஓத்து": r["othu"], "கோள்": K.kol(r), "அடி": A, "தொடர்பு": T[sid], "குழு": grp})
    return book


def main():
    S = sm.sutras()
    for r in S: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
    G = K.generate(S); M = rebuild(S); T = []
    T.append(("நூற்பா வரிசை, அடையாளம் ஒன்றே (1602)", [b["id"] for b in G] == [b["id"] for b in M]))
    T.append(("ஒவ்வொரு அடியின் சீர் அலகுகளும் ஒன்றே", all([a["சீர்"] for a in g["அடி"]] == [a["சீர்"] for a in m["அடி"]] for g, m in zip(G, M))))
    T.append(("அடி வகை, அளவு ஒன்றே", all([(a["வகை"], a["அளவு"]) for a in g["அடி"]] == [(a["வகை"], a["அளவு"]) for a in m["அடி"]] for g, m in zip(G, M))))
    T.append(("நிறுத்தம் ஒன்றே", all([a["நிறுத்தம்"] for a in g["அடி"]] == [a["நிறுத்தம்"] for a in m["அடி"]] for g, m in zip(G, M))))
    T.append(("பிரிந்த சொல் குழு (‿) ஒன்றே", all(g["குழு"] == m["குழு"] for g, m in zip(G, M))))
    T.append(("இணைந்த சொற்கள் (sorkal) ஒன்றே", all(K.sorkal(g) == K.sorkal(m) for g, m in zip(G, M))))
    T.append(("படலம், ஓத்து, கோள், தொடர்பு ஒன்றே", all((g["படலம்"], g["ஓத்து"], g["கோள்"], g["தொடர்பு"]) == (m["படலம்"], m["ஓத்து"], m["கோள்"], m["தொடர்பு"]) for g, m in zip(G, M))))
    UG, UM = K.utthi(S, G), K.utthi(S, M)
    T.append((f"32 உத்தி முடிவு ஒன்றே (நேர் {sum(x[3] == 'நேர்' for x in UM)}, அடையாளம் {sum(x[3] == 'அடையாளம்' for x in UM)}, இயலாது {sum(x[3] == 'இயலாது' for x in UM)})",
              [x[:5] for x in UG] == [x[:5] for x in UM]))
    SM = K.sithaivu(S, M, K.render)
    T.append((f"10 சிதைவு: மீட்ட நூலில் {sum(1 for x in SM if x[2])} இல்லை என நிறுவல்; ஒருதலை அன்று {sum(1 for x in SM if x[2] is None)}",
              all(x[2] in (True, None) for x in SM)))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)}")
    for x in SM: print("   சிதைவு", x[0], x[1], "→", {True: "இல்லை", False: "உண்டு", None: "ஒருதலை அன்று"}[x[2]], "|", x[3])


if __name__ == "__main__":
    main()
