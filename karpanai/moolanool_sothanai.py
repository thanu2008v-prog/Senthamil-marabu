import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# கற்பனை மூலநூல் தனிச் சோதனை — karpanai_moolanool.txt-ஐ மட்டும் படித்து (உருவாக்கியின் தரவு இன்றி) என் கற்பனை அமைப்பின் எல்லா விதியாலும் சோதித்தல்.
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K

PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu")), "karpanai_moolanool.txt")
EN = lambda n: K.en_uru(n).replace(" ", "")


def parse(text):
    """→ [(அதிகாரம், ஓத்து, எண், [அடி: [சீர்: (குறிச்சரம், இணைப்பு, நிறுத்தம்)]])]"""
    out, a, o, cur = [], None, None, None
    for ln in text.split("\n"):
        if not ln.strip(): continue
        if ln.startswith("‖"): a = ln.strip("‖"); continue
        if ln.startswith("§"): o = ln[1:]; continue
        tag, body = ln.split("\t", 1)
        if tag: cur = [a, o, tag, []]; out.append(cur)
        seer = []
        for t in body.split(" "):
            m = t[-1] if t[-1] in "?,." else ""
            t = t[:-1] if m else t
            j = t.endswith("‿"); t = t.rstrip("‿")
            seer.append((t, j, m))
        cur[3].append(seer)
    return out


def main():
    text = open(PATH, encoding="utf-8").read()
    T = []
    allowed = set("xy∴‖§\t\n ‿?,.ΠΝΑ⊕·ε") | set("₀₁₂₃₄₅₆₇₈₉") | {"̆"}
    T.append(("குறித் தொகுதி: Σ' + எண் உரு + ‖ § ‿ . ? , மட்டும் — பிற எழுத்து / emoji 0", set(text) <= allowed))
    P = parse(text)
    T.append((f"நூற்பா {len(P)}", len(P) == 1602))
    adh = collections.OrderedDict()
    for a, o, n, _ in P: adh.setdefault(a, []).append(n)
    T.append(("அதிகாரம் ε₁ ε₂ ε₃; நூற்பா எண் ஒவ்வொன்றிலும் ε₁ முதல் இடையறாது (483, 463, 656)",
              list(adh) == [EN(1), EN(2), EN(3)] and [len(v) for v in adh.values()] == [483, 463, 656]
              and all(v == [EN(i) for i in range(1, len(v) + 1)] for v in adh.values())))
    oth = collections.Counter((a, o) for a, o, _, _ in P)
    T.append((f"ஓத்து {len(oth)} (9 × 3)", len(oth) == 27))
    dec = {}
    bad_dec = 0
    for *_, adis in P:
        for ad in adis:
            for t, _, _ in ad:
                d = K.decode(t)
                if d is None: bad_dec += 1
                dec[t] = d
    T.append(("ஒவ்வொரு சீரும் Σ' அலகுகளாக ஒரே வழியில் பிரிகிறது", bad_dec == 0))
    # சொல் = ‿ இணைப்பு வழி
    words, seers, lines = [], 0, []
    for *_, adis in P:
        buf = []
        for ad in adis:
            vc = 0
            for t, j, m in ad:
                us = dec[t]; seers += 1; vc += K.vcount(us)
                if not K.asai(us): words.append(None)
                buf += us
                if not j: words.append((buf, m)); buf = []
            lines.append(vc)
        if buf: words.append(None)
    T.append(("‿ இணைப்பு நூற்பாவுக்குள் முடிகிறது; ஒவ்வொரு சீரும் அசை உடையது", None not in words))
    W = [w for w in words if w]
    F = collections.Counter(f for w, _ in W for f in K.faults(w))
    T.append((f"சொல் {len(W)} (சீர் {seers}): மொழிமுதல், ஈறு, மெய்ம்மயக்கம், ஆய்தம், அளபெடை, ஈரொற்று (நி-3…8) — மீறல் 0", not F))
    T.append(("ஔ சொல் முதலில் மட்டும்", all(not any(u[2] == 12 for u in w[1:] if u[0] in ("x", "yx", "k")) for w, _ in W)))
    T.append(("குற்றியலுகரம் சொல் ஈற்றில், வல்லின மெய்மேல், நெடிலின் பின் அல்லது தொடர்மொழி (36)",
              all(p == len(w) - 1 and u[1] in K.V and (len(w) > 2 or w[0][2] not in K.KURIL) for w, _ in W for p, u in enumerate(w) if u[0] == "k" and u[2] == 8)))
    T.append(("வல்லின ஈற்று உகரம் எல்லாம் குற்றியலுகரமாக (விடுபட்டது 0)",
              not any(w[-1][0] == "yx" and w[-1][2] == 8 and w[-1][1] in K.V and (len(w) > 2 or w[0][2] not in K.KURIL) for w, _ in W)))
    U = [u for w, _ in W for u in w]
    T.append(("மகரக் குறுக்கம்: ன் பின் (52) அல்லது வ முன் (330) மட்டும்",
              all((p + 1 < len(U) and U[p + 1][0] in ("y", "yx", "k") and U[p + 1][1] == 16) or (p > 0 and U[p - 1] == ("y", 12, 0)) for p, u in enumerate(U) if u[0] == "m")))
    ki = [p for p, u in enumerate(U) if u[0] == "k" and u[2] == 3]
    T.append((f"குற்றியலிகரம் {len(ki)}: «மியா» உரையசையில் மட்டும் — y₁₁x̆₃ y₁₃x₂ (34)", all(U[p] == ("k", 11, 3) and p + 1 < len(U) and U[p + 1] == ("yx", 13, 2) for p in ki)))
    cls = collections.Counter(K.adi(v)[0] for v in lines)
    T.append((f"அடி {len(lines)}: ஒவ்வொன்றும் [4, 20] ஐந்து வகையுள் அல்லது சொற்சீர் அடி (344–348, 515) — {dict(cls)}", all(K.adi(v)[0] for v in lines)))
    ends = [ad[-1][2] for *_, adis in P for ad in adis[-1:]]
    T.append(("'.' ஒவ்வொரு நூற்பாவின் இறுதிச் சீரில் மட்டும் (பொருள். 471)",
              all(e == "." for e in ends) and sum(1 for *_, adis in P for ad in adis for _, _, m in ad if m == ".") == 1602))
    q = [w for w, m in W if m == "?"]
    T.append((f"'?' {len(q)}: வினாச் சொல் முதல் y₁₃x₂ அல்லது x₅", all(w[0] in (("yx", 13, 2), ("x", 0, 5)) for w in q)))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | நூற்பா {len(P)} | அடி {len(lines)} | சீர் {seers} | சொல் {len(W)}")


if __name__ == "__main__":
    main()
