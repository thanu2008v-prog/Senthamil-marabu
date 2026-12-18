import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# ஓலைச் சோதனை — கற்பனை நூலின் ஓலைப் பதிப்பை (karpanai_nool_olai.txt) மட்டும் படித்து, உருவாக்கியின் தரவு எதுவுமின்றிச் சோதித்தல்.
# ஓலையில் சொல் இடைவெளி இல்லை: வாசகன் போல, ஒவ்வொரு நூற்பாவையும் விதி ஏற்கும் சொற்களாகப் பிரிக்க ஒரு வழியாவது உண்டா எனத் தேடல் (இயக்க நிரலாக்கம்).
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
from olai_pathippu import odecode, num

PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("OLAI_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu")), "karpanai_nool_olai.txt")
MAXW = 18


def word_ok(w):
    if K.faults(w) or not K.asai(w): return False
    if any(u[0] in ("x", "yx", "k") and u[2] == 12 for u in w[1:]): return False      # ஔ சொல் முதலில் மட்டும்
    if any(u[0] == "k" and u[2] == 8 for u in w[:-1]): return False                    # குற்றியலுகரம் சொல் ஈற்றில் (36)
    return True


def segment(us):
    n = len(us); prev = [None] * (n + 1); prev[0] = -1
    for i in range(n):
        if prev[i] is None: continue
        for j in range(i + 1, min(n, i + MAXW) + 1):
            if prev[j] is None and word_ok(us[i:j]): prev[j] = i
    if prev[n] is None: return None
    out, j = [], n
    while j > 0: i = prev[j]; out.append(us[i:j]); j = i
    return out[::-1]


def main():
    text = open(PATH, encoding="utf-8").read()
    T = []
    flat = text.replace("\n", "")
    dec, whole = odecode(flat)
    T.append(("உரை முழுதும் குறிகளாகப் பிரிகிறது — அறியாக் குறி 0", whole))
    allowed = set("yx∴|ΠΝΑ⊕·ε\n") | set("₀₁₂₃₄₅₆₇₈₉") | {"̇", "̆"}
    T.append(("இடைவெளி, நிறுத்தக் குறி, பிற எழுத்து இல்லை", set(text) <= allowed))
    sut, cur = [], []
    for u in dec:
        if u[0] == "N": sut.append((u[1], cur)); cur = []
        else: cur.append(u)
    T.append(("இறுதி எண்ணுக்குப் பின் எஞ்சிய எழுத்து இல்லை", not cur))
    seq = [num(n) for c in (483, 463, 656) for n in range(1, c + 1)]
    T.append((f"நூற்பா {len(sut)}; எண் அதிகாரந்தோறும் ε₁ முதல் இடையறாது (483 + 463 + 656)", [s[0] for s in sut] == seq))
    U = [u for _, s in sut for u in s]
    C = collections.Counter(u[0] for u in U)
    # உள்ளூர் விதிகள் (சொல் எல்லை தேவையில்லை)
    pairs = list(zip(U, U[1:]))
    T.append(("ஈரொற்று (எழு. 48, 51): இரு புள்ளி அடுத்தடுத்து ய ர ழ + க ச த ப ங ஞ ந ம அல்லது ன்ம் மட்டும்",
              all(K.EERORRU(a[1], b[1]) for a, b in pairs if a[0] in ("y", "m") and b[0] in ("y", "m"))))
    T.append((f"மகரக் குறுக்கம் {C['m']}: ன் பின் (52) அல்லது வ முன் (330) மட்டும்",
              all((p + 1 < len(U) and U[p + 1][0] in ("y", "yx", "k") and U[p + 1][1] == 16) or (p > 0 and U[p - 1] == ("y", 12, 0)) for p, u in enumerate(U) if u[0] == "m")))
    T.append((f"ஆய்தம் ∴ {C['a']}: குறில் பின், வல்லின உயிர்மெய் முன் (38)",
              all(0 < p < len(U) - 1 and U[p - 1][0] in K.VOWELY and U[p - 1][2] in K.KURIL and U[p + 1][0] in ("yx", "k") and U[p + 1][1] in K.V for p, u in enumerate(U) if u[0] == "a")))
    T.append((f"சார்பு உயிர்மெய் {sum(1 for u in U if u[0] == 'k')}: குற்றியலுகரம் வல்லின மெய்மேல் (36); குற்றியலிகரம் மியா-வில் (34)",
              all((u[2] == 8 and u[1] in K.V) or (u == ("k", 11, 3) and p + 1 < len(U) and U[p + 1] == ("yx", 13, 2)) for p, u in enumerate(U) if u[0] == "k")))
    # சொற்பிரிப்பு — வாசகன் முறை
    segs = [segment(s) for _, s in sut]
    okc = sum(1 for g in segs if g)
    T.append((f"ஒவ்வொரு நூற்பாவும் விதி ஏற்கும் சொற்களாகப் பிரிகிறது (நி-1…8, ஔ முதல், உ ஈறு): {okc}/{len(sut)}", okc == len(sut)))
    words = [w for g in segs if g for w in g]
    inw = [(x, y) for w in words for x, y in zip(w, w[1:]) if x[0] in ("y", "m") and y[0] in ("y", "yx", "k")]
    T.append((f"மெய்ம்மயக்கம் (எழு. 23–30), சொல்லுக்குள்: {len(inw)} கூட்டமும் E-இல்", all((x[1], y[1]) in K.E for x, y in inw)))
    T.append((f"பிரித்த சொல் {len(words)}: ஒவ்வொன்றும் மொழிமுதல் (59–65; மியா 34), ஈறு (69–78) ஏற்பவை", all((K.mudhal(w[0]) or (w[0] == ("k", 11, 3) and len(w) > 1 and w[1] == ("yx", 13, 2))) and K.eeru(w[-1]) for w in words)))
    vc = [sum(K.vcount(w) for w in g) for g in segs if g]
    T.append((f"நூற்பா அளவு: உயிர் எண்ணிக்கை {min(vc)}–{max(vc)} — அடி எல்லை ஓலையில் இல்லை", min(vc) >= 1))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | நூற்பா {len(sut)} | அலகு {len(U)} | பிரித்த சொல் {len(words)}")
    return segs


if __name__ == "__main__":
    main()
