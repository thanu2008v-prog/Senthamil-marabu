import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# ஓலைப் பதிப்பு — கற்பனை நூல்: சூத்திரங்கள் மட்டும், உரை / விளக்கம் இன்றி, ஓலைச்சுவடி முறையில் தொடர் எழுத்து.
# நூல் கூறும் எழுத்து முறை:
#   எழு. 15 மெய்யின் இயற்கை புள்ளியொடு நிலையல் → தனி மெய் ẏᵢ (புள்ளி)
#   எழு. 17, 18 புள்ளியில்லா மெய் உயிரொடு, மெய்யின் வழியது உயிர் → yᵢxⱼ (மெய் முன், உயிர் பின்)
#   எழு. 2 முப்பாற் புள்ளி → ∴ ; சார்பு x̆, y̆₁₁
#   சொல்லிடை இடைவெளியும் நிறுத்தக் குறியும் இல்லை; நூற்பா ஈற்றில் கற்பனை எண் |εₙ|; அதிகாரம் புது ஓலையில், எண் மீண்டும் ε₁.
import hashlib, html, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
import senthamil_marabu as sm

OUT = os.environ.get("OLAI_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
VARI, OLAI_VARI = 36, 8                                    # ஒரு வரியில் 36 அலகு, ஓர் ஓலையில் 8 வரி
DOT, BREVE = "̇", "̆"


def osym(u):
    if u[0] == "y": return ("y" + DOT + str(u[1]).translate(K.SUB)) if False else "y" + DOT + "".join("₀₁₂₃₄₅₆₇₈₉"[int(c)] for c in str(u[1]))
    return K.sym(u)


def num(n): return "|" + K.en_uru(n).replace(" ", "") + "|"


TOK = re.compile("y" + DOT + "[₀-₉]+|y" + BREVE + "₁₁|y[₀-₉]+x" + BREVE + "?[₀-₉]+|x[₀-₉]+|∴|\\|[^|]+\\|")


def odecode(s):
    sub = lambda t: int(t.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")))
    out = []
    for m in TOK.finditer(s):
        t = m.group()
        if t.startswith("|"): out.append(("N", t)); continue
        if t == "∴": out.append(("a", 0, 0)); continue
        if t.startswith("y" + DOT): out.append(("y", sub(t[2:]), 0)); continue
        if t.startswith("y" + BREVE): out.append(("m", 11, 0)); continue
        if t.startswith("y"):
            i, j = re.match("y([₀-₉]+)x" + BREVE + "?([₀-₉]+)", t).groups()
            out.append(("k" if BREVE in t else "yx", sub(i), sub(j))); continue
        out.append(("x", 0, sub(t[1:])))
    return out, "".join(m.group() for m in TOK.finditer(s)) == s


def build():
    S = sm.sutras()
    for r in S: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
    book = K.generate(S)
    adhi = {}
    for b in book:
        a = b["id"].split(".")[1]
        adhi.setdefault(a, []).append(b)
    leaves, units_ref, count = [], [], 0
    for a in ("ezhu", "sol", "porul"):
        stream = []                                         # (குறி, அலகு?) வரிசை
        for n, b in enumerate(adhi[a], 1):
            us = [u for ad in b["அடி"] for w in ad["சீர்"] for u in w]
            units_ref += us
            stream += [osym(u) for u in us] + [num(n)]
            count += 1
        lines = [stream[i:i + VARI] for i in range(0, len(stream), VARI)]
        for i in range(0, len(lines), OLAI_VARI):
            leaves.append(("".join(l) for l in lines[i:i + OLAI_VARI]))
    leaves = [list(l) for l in leaves]
    return S, book, leaves, units_ref, count


def tests(S, leaves, units_ref):
    T = []
    text = "\n\n".join("\n".join(l) for l in leaves)
    dec, whole = odecode(text.replace("\n", ""))
    us = [u for u in dec if u[0] != "N"]; ns = [u[1] for u in dec if u[0] == "N"]
    T.append(("ஓலை உரை முழுதும் குறிகளாக ஒரே வழியில் பிரிகிறது (எஞ்சல் 0)", whole))
    T.append(("பிரித்த அலகு வரிசை = கற்பனை நூலின் அலகு வரிசை (" + str(len(units_ref)) + ")", us == units_ref))
    seq = []
    for a, cnt in (("ezhu", 483), ("sol", 463), ("porul", 656)): seq += [num(n) for n in range(1, cnt + 1)]
    T.append(("நூற்பா எண் 1602; அதிகாரந்தோறும் ε₁ முதல் இடையறாது", ns == seq))
    allowed = set("yx∴|ΠΝΑ⊕·ε\n") | set("₀₁₂₃₄₅₆₇₈₉") | {DOT, BREVE}
    T.append(("இடைவெளி, ? , . , பிற குறி இல்லை — Σ'' + எண் மட்டும்", set(text) <= allowed))
    T.append(("தனி மெய் எல்லாம் புள்ளியோடு (எழு. 15): புள்ளியில்லா y எப்போதும் உயிரோடு (எழு. 17, 18)", not re.search("y[₀-₉]+(?![₀-₉]*x)", text.replace("\n", "").replace("y" + DOT, "Ẏ"))))
    T.append(("ஒவ்வொரு ஓலையும் ≤ 8 வரி, ஒவ்வொரு வரியும் ≤ 36 அலகு", all(len(l) <= OLAI_VARI for l in leaves)))
    return T, text


def page(leaves, sha):
    def leaf(i, ls):
        return ("<div class='leaf'><span class='hole l'></span><span class='hole r'></span><div class='fol'>" + html.escape(K.en_uru(i).replace(" ", "")) + "</div><div class='txt'>"
                + "".join("<div class='ln'>" + html.escape(l) + "</div>" for l in ls) + "</div></div>")
    css = """body{margin:0;background:#2b2118;font-family:'Noto Sans Mono','DejaVu Sans Mono',monospace}
.wrap{max-width:1200px;margin:0 auto;padding:24px 12px}
.leaf{position:relative;background:linear-gradient(180deg,#e9d6a4,#dcc48a 50%,#e9d6a4);border-radius:14px/40px;margin:0 0 18px;padding:14px 70px 14px 86px;
box-shadow:0 2px 6px rgba(0,0,0,.5);color:#3a2a14}
.hole{position:absolute;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;background:#2b2118}
.hole.l{left:28%}.hole.r{right:28%}
.fol{position:absolute;left:14px;top:14px;font-size:11px;writing-mode:vertical-rl;opacity:.7}
.ln{font-size:13px;line-height:1.75;white-space:nowrap;overflow-x:auto;letter-spacing:.2px}
.sha{color:#8a7a5a;font-size:10px;text-align:center;margin-top:8px}"""
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>கற்பனை நூல் — ஓலைப் பதிப்பு</title><style>" + css + "</style></head><body><div class='wrap'>"
            + "".join(leaf(i, ls) for i, ls in enumerate(leaves, 1))
            + "<div class='sha'>" + sha + "</div></div></body></html>")


if __name__ == "__main__":
    S, book, leaves, units_ref, count = build()
    T, text = tests(S, leaves, units_ref)
    sha = hashlib.sha256(text.encode()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "karpanai_nool_olai.txt"), "w", encoding="utf-8").write(text + "\n")
    open(os.path.join(OUT, "karpanai_nool_olai.html"), "w", encoding="utf-8").write(__import__("olai_tamil").ta_html(page(leaves, sha)))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | நூற்பா {count} | ஓலை {len(leaves)} | SHA {sha[:12]}")
