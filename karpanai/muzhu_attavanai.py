import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
"""கற்பனை அமைப்பு — முழு அட்டவணை: Σ' 261 எழுத்தும் எண்ணும், உள்ளடக்கமும் விதிகளும் (ஒரே HTML பக்கம்).
மூலம்: karpanai_ezhuthu_oppeedu.csv (ezhuthu_oppeedu.py), en_sol_k / en_uru (karpanai_amaippu.py), tamil_en (ezhuthu_oppeedu.py)."""
import csv, html, os, collections
from fractions import Fraction
import karpanai_amaippu as K
import ezhuthu_oppeedu as EO

D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "veliyeedu")
rows = list(csv.DictReader(open(os.path.join(OUT, "karpanai_ezhuthu_oppeedu.csv"), encoding="utf-8-sig")))
assert len(rows) == 261, len(rows)
def _m(v):
    v = v.split("/")[0].strip().replace("½", "1/2").replace("¼", "1/4")      # ஐ «2 / 1.5» → 2
    try: return Fraction(v)
    except ValueError: return None
MATH = {r["குறி"]: _m(r["மாத்திரை"]) for r in rows if _m(r["மாத்திரை"]) is not None}

def wsym(w): return "".join(K.sym(u) for u in w)
def wmath(w): return sum(MATH.get(K.sym(u), Fraction(0)) for u in w)
def fmt(f): return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

def rules(n):
    """en_sol கிளைகளின் விதித் தொடர் (karpanai_amaippu.py upto99 / hundred / thousand ஒப்ப)."""
    R = []
    def u99(m):
        t, u = divmod(m, 10)
        if t == 0: R.append("அலகு (பொருள். 513; ஏழ் 391)"); return
        if t == 1:
            if u == 0: R.append("பத்து"); return
            if u == 2: R.append("434 பன்னிரண்டு"); return
            if u == 9: R.append("105 பத்து + ஒன்பது"); return
            R.append("433 பதின்")
            if u == 4: R.append("109 குன்றல் (பதினான்கு)")
            return
        if u == 0: R.append("445 தொண்ணூறு" if t == 9 else f"437 பஃது; {K.STEM10[t][1]}")
        else: R.append("475 பத்தூர் கிளவி" + ("; 472 தொண்ணூற்று" if t == 9 else f"; {K.STEM10[t][1]}") + "; U (உகரப் புணர்ச்சி)")
    a, r = divmod(n, 1000); h, r2 = divmod(r, 100)
    if n == 100000: return "471 நூறாயிரம்"
    if a:
        if a == 1: R.append("ஆயிரம்")
        elif a in K.STEM1000: R.append(f"ஆயிர முன் {K.STEM1000[a][1]}")
        elif a % 10 == 0 and 20 <= a <= 80: R.append("476 இன்")
        else: R.append("J ஆயிரப் பெருக்கி ஒரு சொல் (105, 138)"); u99(a)
        if r: R.append("317 ஆயிரத்து")
    if h:
        R.append("463 தொள்ளாயிரம் (ளகாரம் இரட்டும்)" if h == 9 else ("நூறு" if h == 1 else f"நூறின் முன் {K.STEM100[h][1]}; 149/150"))
        if r2: R.append("472 நூற்று" if h != 9 else "317 தொள்ளாயிரத்து")
    if r2: u99(r2)
    return "; ".join(R)

NUMS = sorted(set(range(1, 101)) | set(range(100, 1001, 100)) | set(range(1000, 10001, 1000)) | set(range(10000, 100001, 10000))
              | {14000, 19000, 90000, 999, 1602, 1914, 4018, 17237})

kinds = collections.Counter(r["வகை"] for r in rows)
H = []
H.append("""<!DOCTYPE html><html lang="ta"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>கற்பனை அமைப்பு — 261 எழுத்தும் எண்ணும் (முழு அட்டவணை)</title><style>
body{font-family:"Noto Sans Tamil","Latha",system-ui,sans-serif;margin:0;padding:16px;background:#fbfaf6;color:#222;line-height:1.5}
h1{font-size:1.4em}h2{font-size:1.15em;margin-top:28px;border-bottom:2px solid #c9b98a}
table{border-collapse:collapse;width:100%;font-size:.86em;margin:8px 0}th,td{border:1px solid #ddd5c0;padding:4px 6px;vertical-align:top}
th{background:#efe7d2;position:sticky;top:0}td.s{font-family:"Cambria Math","STIX Two Math",serif;white-space:nowrap}
.wrap{overflow-x:auto}input{padding:6px;width:min(420px,100%);margin:6px 0}.n{color:#666;font-size:.9em}
</style></head><body>
<h1>கற்பனை அமைப்பு — Σ' 261 எழுத்தும் எண்ணும்</h1>
<p class="n">எழுத்து 261 = 247 (உயிர் 12, மெய் 18, உயிர்மெய் 216, ஆய்தம் 1) + சார்பு 14 (குற்றியலுகரம் x̆₈, குற்றியலிகரம் x̆₃, மகரக் குறுக்கம் y̆₁₁).
அளவு: குறில் 1, நெடில் 2, ஐ 2 / 1.5, மெய் · ஆய்தம் · குற்றியலுகரம் · குற்றியலிகரம் ½, மகரக் குறுக்கம் ¼. எழு. 463 பாடம் «ளகாரம்» (2026-12-09).</p>
<p class="n">வகை எண்ணிக்கை: """ + " · ".join(f"{html.escape(k)} {v}" for k, v in kinds.items()) + "</p>")
H.append('<h2>1. எழுத்து அட்டவணை (261)</h2><input id="q" placeholder="தேடு: குறி, எழுத்து, நூற்பா…" oninput="f()"><div class="wrap"><table id="t1"><thead><tr><th>#</th>'
         + "".join(f"<th>{html.escape(c)}</th>" for c in rows[0].keys()) + "</tr></thead><tbody>")
for i, r in enumerate(rows, 1):
    H.append(f"<tr><td>{i}</td>" + "".join(f'<td{" class=s" if c == "குறி" else ""}>{html.escape(v)}</td>' for c, v in r.items()) + "</tr>")
H.append("</tbody></table></div>")
H.append("""<h2>2. எண் அடிப்படைக் குறிகள்</h2><div class="wrap"><table><tr><th>குறி</th><th>மதிப்பு</th><th>தமிழ் எண்</th><th>கற்பனைச் சொல்</th><th>தமிழ் வாசிப்பு</th><th>விதி</th></tr>""")
for k, v in [(f"ε{i}".translate(K.SUBN), i) for i in range(1, 10)] + [("Π", 10), ("Ν", 100), ("Α", 1000)]:
    w = K.en_sol_k(v)
    H.append(f"<tr><td class=s>{k}</td><td>{v}</td><td>{EO.tamil_en(v)}</td><td class=s>{' '.join(wsym(x) for x in w)}</td><td>{K.en_peyar(v)}</td><td>{html.escape(rules(v))}</td></tr>")
H.append("</table></div><p class=n>கூட்டு ⊕, அடுக்கு · (பொருள். 513, 644); நூறாயிரம் Ν·Α (எழு. 471). Π ↔ ௰, Ν ↔ ௱, Α ↔ ௲.</p>")
H.append('<h2>3. எண் முழு அட்டவணை</h2><div class="wrap"><table><tr><th>எண்</th><th>தமிழ் எண்</th><th>கற்பனை எண் உரு</th><th>கற்பனைச் சொல் (சார்புடன்)</th><th>தமிழ் வாசிப்பு</th><th>மாத்திரை</th><th>விதித் தொடர் (எழு.)</th></tr>')
bad = 0
for n in NUMS:
    w = K.en_sol_k(n); uru = K.en_uru(n)
    if K.en_uru_mathi(uru) != n or EO.tamil_en_mathi(EO.tamil_en(n)) != n: bad += 1
    H.append(f"<tr><td>{n}</td><td>{EO.tamil_en(n)}</td><td class=s>{html.escape(uru)}</td><td class=s>{' '.join(wsym(x) for x in w)}</td>"
             f"<td>{K.en_peyar(n)}</td><td>{fmt(sum((wmath(x) for x in w), Fraction(0)))}</td><td>{html.escape(rules(n))}</td></tr>")
H.append("</table></div>")
H.append(f"<p class=n>சுற்றுச் சோதனை: {len(NUMS)} எண்ணில் உரு ↔ மதிப்பு, தமிழ் எண் ↔ மதிப்பு பிழை {bad}.</p>")
H.append("""<script>function f(){var q=document.getElementById('q').value.trim();for(const r of document.querySelectorAll('#t1 tbody tr'))r.style.display=!q||r.textContent.includes(q)?'':'none'}</script>
<p class=n>© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).</p></body></html>""")
open(os.path.join(OUT, "karpanai_muzhu_attavanai.html"), "w", encoding="utf-8").write("\n".join(H))
print(f"எழுத்து {len(rows)} | எண் வரிசை {len(NUMS)} | சுற்றுப் பிழை {bad} | அளவு கண்ட குறி {len(MATH)}")
