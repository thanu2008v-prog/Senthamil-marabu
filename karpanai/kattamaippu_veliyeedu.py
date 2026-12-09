import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""கற்பனை அமைப்பு — முழுக் கட்டமைப்பு வெளியீடு (ஒரே HTML பக்கம்). எல்லாச் சோதனையும் இங்கே மீண்டும் ஓடும்; எண்கள் கற்பனை உருவில்."""
import collections, html, io, contextlib, json, re, sys
import os; _D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _D)
with contextlib.redirect_stdout(io.StringIO()):
    import meel_sothanai as MS
    import karpanai_ezhuthu as KE
from karpanai_amaippu import (en_sol_k, SAARBU, SIGMA_FULL, utthi, sithaivu, render, en_uru, en_peyar, en_sol, units, sym, tamil, M, mudhal, eeru, SIGMA, ADI, RECT, E,
                              STEM10, STEM100, STEM1000, en_uru_mathi)
import senthamil_marabu as sm

esc = html.escape
U = en_uru
PFX = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}

def uref(text):
    """«எழு. 23–30, 74» போன்ற நூற்பாச் சுட்டுகளை கற்பனை எண்ணுக்கு மாற்றுதல் (மதிப்பு title-இல்)."""
    def rep(m):
        body = re.sub(r"\d+", lambda n: f"<span class='u' title='{n.group(0)}'>{U(int(n.group(0)))}</span>" if 0 < int(n.group(0)) <= 100000 else n.group(0), m.group(2))
        return m.group(1) + body
    t = re.sub(r"((?:எழு|சொல்|பொருள்)\.\s*)([\d][\d–,\s/]*\d|\d)", rep, esc(text))
    return re.sub(r"\{(\d+)\}", lambda n: f"<span class='u' title='{n.group(1)}'>{U(int(n.group(1)))}</span>", t)

def gl(u, w=22):
    return KE.G[u].replace('width="46" height="48"', f'width="{w}" height="{int(w * 1.04)}"')

def word_glyphs(units_list, w=20): return "".join(gl(u, w) for u in units_list)

RES = MS.RES; ok = sum(r[2] for r in RES); kt = KE.T; okk = sum(b for _, b in kt)
TOTAL, PASS = len(RES) + len(kt), ok + okk
sut = sm.sutras(); cnt = collections.Counter((r["padalam"], r["othu"]) for r in sut)
NAMES = json.load(open(os.path.join(os.path.dirname(_D), "sources", "othu_names.json"), encoding="utf-8"))

H = []
H.append(f"""<!DOCTYPE html><html lang="ta"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>கற்பனை அமைப்பு — முழுக் கட்டமைப்பு</title>
<meta name="claude:search" content="ஒரு கற்பனை எழுத்து, எண் அமைப்பின் முழு மாதிரிப் பக்கம் (script specimen). 261 வரிவடிவங்கள் (247 + 14 சார்பு), அடிப்படை எண்கள், நூல் அமைப்பு, விதிகள், சோதனை முடிவுகள் அட்டவணைகளாக. எண்கள் எல்லாம் கற்பனை உருவில்; கருப்பு வெள்ளைத் தாளில் சிவப்புப் புள்ளி.">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Tamil:wght@500;700&family=Noto+Sans+Tamil:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE: அச்சுக்கூட எழுத்து மாதிரி நூல் — அமைதி, துல்லியம்
   IDEA: புதிய வரிவடிவத்தின் specimen sheet — ஒவ்வொரு கோடும் ஒரு நூற்பா
   PICTURE: மேலே பெரிய எழுத்து வரிசை: 12 உயிர், ஆய்தம், 18 மெய்
   COLOUR and TYPE: வெள்ளைத் தாள், கருமை மை, புள்ளிச் சிவப்பு; Noto Serif Tamil + Noto Sans Tamil
   LAYOUT: முழு அகலப் பட்டைகள், ஒரு வாசிப்பு நிரல், அகல அட்டவணைகள் உருளலில் */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#121212);--ink:light-dark(#141414,#ececec);--mute:light-dark(#5c5c5c,#a8a8a8);--rule:light-dark(#dedede,#333);--red:#c0392b;--soft:light-dark(#f6f4f0,#1b1b1b)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Noto Sans Tamil",system-ui,sans-serif;overflow-x:clip}}
h1,h2{{font-family:"Noto Serif Tamil",serif;line-height:1.1;text-wrap:balance;margin:0 0 .4em}}h1{{font-size:clamp(30px,4.6vw,48px)}}h2{{font-size:clamp(22px,2.6vw,30px);margin-top:.2em}}
.band{{padding:clamp(28px,4vw,56px) max(5vw,16px)}}.in{{max-width:1240px;margin:auto}}.alt{{background:var(--soft)}}
p{{max-width:70ch}}.mute{{color:var(--mute);font-size:14px}}.u{{white-space:nowrap}}.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;font-size:14px}}td,th{{border-bottom:1px solid var(--rule);padding:6px 8px;text-align:start;vertical-align:top}}th{{font-weight:600}}
svg [stroke="#1d1d1f"]{{stroke:var(--ink)}}svg [fill="#1d1d1f"]{{fill:var(--ink)}}
nav.scroll{{display:flex;gap:18px;padding:10px max(5vw,16px);border-bottom:1px solid var(--rule);font-size:14px}}nav a{{color:var(--ink);flex:none}}
@media (min-width:900px){{nav.scroll{{position:sticky;top:0;background:var(--bg);z-index:2}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
@media(max-width:600px){{table{{font-size:13px}}}}
</style></head><body>""")

# ── 1. தலைப்பு + முதல் திரை
row1 = "".join(gl(("x", 0, j), 48) for j in range(1, 13)) + gl(("a", 0, 0), 48)
row2 = "".join(gl(("y", i, 0), 48) for i in range(1, 19))
H.append(f"""<header class="band"><div class="in">
<h1>கற்பனை அமைப்பு — முழுக் கட்டமைப்பு</h1>
<p>செந்தமிழ் மரபு நூற்பாக்களைக் கோள்களாகக் கொண்டு உருவான கற்பனை எழுத்தும் கற்பனை எண்ணும். ஒவ்வொரு கோடும் ஒரு நூற்பாவின் பண்பு; ஒவ்வோர் எண்ணும் கற்பனை உருவில்.
மீள் பரிசோதனை: <b>{U(PASS)} / {U(TOTAL)}</b> <span class="mute">({PASS} / {TOTAL})</span>.</p>
<div class="scroll" style="padding:8px 0">{row1}</div><div class="scroll" style="padding:8px 0">{row2}</div>
<p class="mute">எண்கள் கற்பனை உருவில்: ε₁…ε₉ அலகு, Π பத்து, Ν நூறு, Α ஆயிரம்; ⊕ கூட்டு, · அடுக்கு. சுட்டியை எண்ணின் மேல் வைத்தால் வழக்கு எண் தெரியும்.</p>
</div></header>
<nav class="scroll"><a href="#ezhuthu">எழுத்து</a><a href="#en">எண்</a><a href="#amaippu">நூல் அமைப்பு</a><a href="#kol">கோள்கள்</a><a href="#pouthigam">பௌதீகம்</a><a href="#suzharchi">சுழற்சி</a><a href="#sothanai">சோதனை</a><a href="#mudivu">முடிவுகள்</a></nav>""")

# ── 2. எழுத்து
def cell(u):
    return (f"<td style='text-align:center'>{gl(u, 40)}<div>{esc(sym(u))}</div><div class='mute'>{M(u):g}k"
            f"{' · முதல்' if mudhal(u) else ''}{' · ஈறு' if eeru(u) else ''}</div></td>")
H.append("<section class='band' id='ezhuthu'><div class='in'><h2>1. கற்பனை எழுத்துப் பட்டியல் — "
         f"{U(247)} ⊕ {U(14)} சார்பு எழுத்து</h2><p>{uref('உயிர் {12} (எழு. 8), மெய் {18} (எழு. 9), உயிர்மெய் {216} = {18} × {12} (எழு. 17, 18), ஆய்தம் {1} (எழு. 2). வடிவக் கூறுகள்: வகை → சட்டகம் (எழு. 19–21); இடம் → உள்கோட்டுச் சாய்வு (எழு. 89–99); ஒற்றல்/வருடல் (எழு. 94–96); மூக்கு வளி (எழு. 100); புள்ளி (எழு. 15); உயிர்க் குறி (எழு. 85–87, 3, 4); திரிபு (எழு. 88); ஐ = அ + இ (எழு. 54), ஔ = அ + உ (எழு. 55); இடையின நிரல் குறி (எழு. 19–21; சொல். 405).')}</p>")
H.append("<h3>தேற்ற வழி அட்டவணை (பிறப்பு × இனம்; உயிர்ப் பிறப்பு; சார்பு மூலத்தோடு)</h3><div class='scroll'>" + KE.theorem_table()[0].replace('class="g"', 'class="g" style="text-align:center"') + "</div><h3 class='mute'>நூல் வரிசை அட்டவணை</h3>")
H.append("<h3>உயிர் · ஆய்தம்</h3><div class='scroll'><table><tr>" + "".join(cell(("x", 0, j)) for j in range(1, 13)) + cell(("a", 0, 0)) + "</tr></table></div>")
H.append("<h3>மெய்</h3><div class='scroll'><table><tr><th></th><th>வல்லினம்</th><th>மெல்லினம்</th><th>இடையினம்</th></tr>" +
         "".join(f"<tr><th>{U(r)}</th>" + "".join(cell(("y", r + 6 * c, 0)) for c in range(3)) + "</tr>" for r in range(1, 7)) + "</table></div>")
H.append("<h3>உயிர்மெய்</h3><div class='scroll'><table><tr><th></th>" + "".join(f"<th>{esc(sym(('x', 0, j)))}</th>" for j in range(1, 13)) + "</tr>" +
         "".join(f"<tr><th>{esc(sym(('y', i, 0)))}</th>" + "".join(f"<td style='text-align:center'>{gl(('yx', i, j), 30)}<div class='mute'>{esc(sym(('yx', i, j)))}</div></td>" for j in range(1, 13)) + "</tr>" for i in range(1, 19)) +
         "</table></div>"
         "<h3>சார்பெழுத்து (குறுகிய உயிர் — இடைவெட்டுக் கோடு)</h3>"
         f"<p>{uref('குற்றியலிகரம்: மியா உரையசை (எழு. 34), புணர்ச்சியில் குற்றியலுகரம் + யகரம் (எழு. 35); குற்றியலுகரம்: வல்லின ஈறு, நெடிலின் பின் அல்லது தொடர்மொழி ஈறு (எழு. 36); மகரக் குறுக்கம் (எழு. 13). அளவு: அரை (எழு. 12), மகரக் குறுக்கம் கால் (எழு. 13).')}</p>"
         "<div class='scroll'><table><tr>" + "".join(cell(u) for u in SAARBU) + "</tr></table></div></div></section>")

# ── 3. எண்
BASE = [(n, f"ε{n}".translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))) for n in range(1, 10)] + [(10, "Π"), (100, "Ν"), (1000, "Α"), (100000, "Ν·Α")]
SRC = {1: "அலகு", 2: "அலகு", 3: "அலகு", 4: "அலகு", 5: "அலகு", 6: "அலகு", 7: "அலகு", 8: "அலகு", 9: "அலகு", 10: "அடிப்படை", 100: "அடிப்படை", 1000: "அடிப்படை", 100000: "எழு. 471: நூறு ⊕ₚ ஆயிரம்"}
def nrow(n, u):
    ws = en_sol_k(n)                                     # எழு. 36: ஈற்றுக் குற்றியலுகரம்
    return (f"<tr><td><b>{esc(u)}</b></td><td>{esc(en_peyar(n))}</td><td>{''.join(word_glyphs(w) + ' ' for w in ws)}</td>"
            f"<td class='mute'>{esc(' '.join(''.join(sym(x) for x in w) for w in ws))}</td><td>{sum(M(x) for w in ws for x in w):g}k</td><td class='mute'>{uref(SRC.get(n, ''))}</td></tr>")
EX = [(11, "எழு. 433"), (12, "எழு. 434"), (14, "எழு. 433, 149"), (19, "எழு. 105"), (20, "எழு. 438, 437"), (21, "எழு. 475, 105"), (30, "எழு. 440, 441, 437"),
      (40, "எழு. 442, 437"), (50, "எழு. 443, 437"), (80, "எழு. 444, 437"), (90, "எழு. 445 (படிகள்)"), (91, "U: எழு. 475 ஒப்பு, 105"), (300, "எழு. 460, 461"),
      (400, "எழு. 462, 149"), (500, "எழு. 462"), (800, "எழு. 460, 150"), (900, "எழு. 463 (படிகள்)"), (625, "எழு. 460, 472, 438, 475; பொருள். 357"),
      (2000, "எழு. 464, 465"), (3000, "எழு. 466"), (4000, "எழு. 467"), (5000, "எழு. 468"), (6000, "எழு. 469, 458"), (9000, "எழு. 470"),
      (10000, "எழு. 435"), (20000, "எழு. 476"), (1602, "எழு. 317, 460, 472"), (91000, "J")]
for n, s_ in EX: SRC[n] = s_
H.append(f"<section class='band alt' id='en'><div class='in'><h2>2. கற்பனை எண் பட்டியல்</h2>"
         f"<p>{uref('மூன்று அடுக்கு: உரு (ε, Π, Ν, Α; ⊕, ·), பெயர் (நூற்பா அடிச் சொல் ⊕ₚ அடிப்படைச் சொல்), வரிவடிவம் (கற்பனை எழுத்தில்). ⊕ₚ = எழு. 149, 150, 105, 138, 109, 108. சொல் ஈற்று வல்லின உகரம் குற்றியலுகரம் x̆₈ (எழு. 36; அளவு அரை, எழு. 12). U: பத்தூர் கிளவி + அலகு ஒரு சொல் (எழு. 475). J: ஆயிரப் பெருக்கி ஒரு சொல்.')}</p>"
         "<h3>அடிப்படை எண்கள்</h3><div class='scroll'><table><tr><th>உரு</th><th>பெயர்</th><th>கற்பனை எழுத்தில்</th><th>குறியீடு</th><th>மாத்திரை</th><th>மூலம்</th></tr>" +
         "".join(nrow(n, u) for n, u in BASE) + "</table></div>"
         "<h3>நூற்பா வழி உருவாகும் எண்கள்</h3><div class='scroll'><table><tr><th>உரு</th><th>பெயர்</th><th>கற்பனை எழுத்தில்</th><th>குறியீடு</th><th>மாத்திரை</th><th>நூற்பா</th></tr>" +
         "".join(nrow(n, U(n)) for n, _ in EX) + "</table></div>")
H.append("<h3>அடிச் சொற்கள் (நூற்பா தரும் திரிபு)</h3><div class='scroll'><table><tr><th>அலகு</th><th>பத்தின் முன்</th><th>நூறின் முன்</th><th>ஆயிரத்தின் முன்</th></tr>" +
         "".join(f"<tr><td>{U(k)}</td>" + "".join(f"<td>{word_glyphs(T[k][0], 18) if k in T else ''} <span class='mute'>{esc(''.join(tamil(x) for x in T[k][0])) if k in T else '—'} {uref('எழு. ' + T[k][1]) if k in T else ''}</span></td>" for T in (STEM10, STEM100, STEM1000)) + "</tr>" for k in range(2, 11)) +
         "</table></div></div></section>")

# ── 4. நூல் அமைப்பு
PAD = ["ezhuthu", "sol", "porul"]
rng = {}
for r in sut: rng.setdefault((r["padalam"], r["othu"]), [r["sutra"], r["sutra"]])[1] = r["sutra"]
tot = {p: sum(cnt[(p, o)] for o in range(1, 10)) for p in PAD}
H.append(f"<section class='band' id='amaippu'><div class='in'><h2>3. நூல் அமைப்பு — பிண்டம் {U(1602)}</h2>"
         f"<p>{uref('பொருள். 470–474: சூத்திரம் ⊂ ஓத்து ⊂ படலம் ⊂ பிண்டம்.')} {U(tot['ezhuthu'])} ⊕ {U(tot['sol'])} ⊕ {U(tot['porul'])} = {U(1602)}; ஓத்து ε₃·ε₉ = {U(27)}.</p>"
         "<div class='scroll'><table><tr><th>படலம்</th><th>ஓத்து</th><th>பெயர்</th><th>நூற்பா</th><th>எண்ணிக்கை</th><th>பெயர்</th></tr>")
for p in PAD:
    for o in range(1, 10):
        a, b = rng[(p, o)]
        H.append(f"<tr><td>{esc(NAMES[p]['_']) if o == 1 else ''}</td><td>{U(o)}</td><td>{esc(NAMES[p][str(o)])}</td><td><span class='u'>{U(a)}</span> – <span class='u'>{U(b)}</span></td><td class='u'>{U(cnt[(p, o)])}</td><td>{esc(en_peyar(cnt[(p, o)]))}</td></tr>")
    H.append(f"<tr><th></th><th colspan='3'>{esc(NAMES[p]['_'])} — கூட்டு</th><th class='u'>{U(tot[p])}</th><th>{esc(en_peyar(tot[p]))}</th></tr>")
H.append("</table></div></div></section>")

# ── 5. கோள்கள்
KOLS = [("எழுத்துக்கணம்", "Σ = X ∪ Y ∪ YX ∪ {∴}; |Σ| = " + U(247) + "; Σ' = Σ ∪ {yᵢx̆₃, yᵢx̆₈, y̆₁₁}; |Σ'| = " + U(261), "எழு. 2, 8, 9, 12, 13, 17, 18, 34–36"),
        ("சார்பு", "x̆₈: வல்லின ஈறு ∧ (நெடில் பின் ∨ தொடர்மொழி); x̆₃: குறி உண்டு, இடம் வடிவால் உறுதியாகாது (34: நூலில் மியா இல்லை; 35: புணர்ந்த இ முழு இகரத்தோடு ஒன்றே); சார்பு மொழிமுதல் ஆகா; y̆₁₁: ன் பின் (52), வ முன் (330)", "எழு. 34, 35, 36, 52, 101, 330"),
        ("நிறுத்தம்", "'.' நூற்பா ஈறு; '?' வினாச் சொல் → முதல் y₁₃x₂ | x₅; ',' என வடிவு, அடுத்தடுத்த …உம்; '!' இடவில்லை", "பொருள். 471; சொல். 31, 32, 257, 259, 438"),
        ("அளவு", "M(xⱼ) = k (குறில்) | 2k (நெடில்); M(y) = M(∴) = k/2; M(yx) = M(x); ஐ: 2k (அஇ) | 3k/2 (அய்)", "எழு. 3, 4, 10, 11, 12, 54, 56"),
        ("மெய்ம்மயக்கம்", "E = மூலைவிட்டம் ∪ நகர்வு ∪ செவ்வகம்; |E| = " + U(86), "எழு. 23–30"),
        ("மொழிமுதல்", f"|முதல்| = {U(93)}", "எழு. 59–65"), ("மொழியீறு", f"|ஈறு| = {U(183)}; 74 நிரனிறை: {{y₁₀x₈, y₁₆x₉}} ஈறாகா", "எழு. 69–74, 78; சொல். 405"),
        ("அளபெடை, ஆய்தம்", "சொல்லுள் தனி உயிர் = κ(முன் உயிர்); ∴: குறில் முன், வல்லின உயிர்மெய் பின்", "எழு. 6, 38, 41, 42"),
        ("அசை, சீர்", "நேர் = (k | 2k) y*; நிரை = k (k | 2k) y*; சீர் 2 | 3 அசை; வாய்பாடு " + U(12), "பொருள். 312, 320, 335"),
        ("அடி", f"[{U(4)}, {U(20)}] ஐந்து வகை, {U(17)} நிலம்; குறைந்த அடி = சொற்சீர் அடி", "பொருள். 344–348, 351, 357, 470, 471, 515, 428"),
        ("கூன்", f"சீர் கூன் k ∈ {{{U(3)}, {U(4)}}} நேரடியில் மட்டும் வகை மாறாது; அசை கூன் எல்லா அடியிலும்", "பொருள். 355, 356"),
        ("புணர்ச்சி ⊕ₚ", "149 → 150 → 105 → 138 → 109 குன்றல் → 108 இயல்பு", "எழு. 105, 108, 109, 138, 149, 150"),
        ("நூல் அமைப்பு", "ஓத்து = இடைவிடாத ஓர் இனத் தொடர்; படலம் = விரவிய பொது மொழி; பிண்டம் = அடுத்த உறுப்புகளின் சங்கிலி", "பொருள். 470–474")]
H.append("<section class='band alt' id='kol'><div class='in'><h2>4. கோள்கள்</h2><div class='scroll'><table><tr><th>கோள்</th><th>குறியீட்டில்</th><th>நூற்பா</th></tr>" +
         "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{uref(c)}</td></tr>" for a, b, c in KOLS) + "</table></div></div></section>")

# ── 5ஆ. பௌதீக இயல்பு
from karpanai_amaippu import pouthigam
NAVINAM = {"அங்காத்தல் (85)": "வாய் திறப்பு அதிகம் → முதல் ஒத்திசைவு (F1) உயர்வு",
           "அண்பல் முதல் நாவிளிம்பு உறல் (86)": "நா முன் நிலை → இரண்டாம் ஒத்திசைவு (F2) உயர்வு",
           "இதழ் குவிதல் (87)": "இதழ் குவிதல் → ஒத்திசைவுகள் எல்லாம் தாழ்வு"}
FIELDS = ["வளி மூலம்", "வளி வழி", "உறுப்பு", "முயற்சி", "இசை", "உயிர் இசை", "வாய் நிலை", "திரிபு", "இயக்கம்", "நேரம்"]
def prow(u):
    d = pouthigam(u)
    return f"<tr><td>{gl(u, 26)}</td><td>{esc(sym(u))}</td>" + "".join(f"<td>{uref(d.get(f, ''))}</td>" for f in FIELDS) + f"<td class='mute'>{esc(NAVINAM.get(d.get('வாய் நிலை', ''), ''))}</td></tr>"
H.append("<section class='band' id='pouthigam'><div class='in'><h2>5. பௌதீக இயல்பு</h2>"
         f"<p>{uref('வளி உந்தியில் தோன்றி (எழு. 83), உயிர் மிடற்று வளியால் தந்நிலை திரியாது ஒலிக்கும் (எழு. 84); மெல்லினம் மூக்கு வளி (எழு. 100); உறுப்பும் முயற்சியும் (எழு. 85–99); நேரம் τ = கண்ணிமை / நொடி (எழு. 7). உயிர்மெய்: மெய் முன், உயிர் பின் (எழு. 18); நேரம் உயிரின் நேரம் (எழு. 10).')}</p>"
         f"<p>{uref('நிறுவல்: பௌதீகத்தில் தனி வடிவம் {234} = {247} − {13}; ஒன்றாவது ர்/ழ் குடும்பம் மட்டும் (எழு. 95). மெல்லினம் = அதே இட வல்லினம் + மூக்கு வளி (எழு. 100). புணர்ச்சியின் நேர விதி: இயல்பு, மெய்ப்பிறிதாதல் 0τ; மெய் + உயிர் −½τ; உகரம் கெடல் −1τ (எழு. 105).')}</p>"
         "<p class='mute'>இறுதி நிரல் «இன்றைய அறிவியல்» பிறன் கோள் — நூலுக்கு வெளியே: வாய் திறப்பு F1-ஐயும், நா முன் நிலை F2-ஐயும் உயர்த்தும்; இதழ் குவிதல் ஒத்திசைவுகளைத் தாழ்த்தும் (Carignan 2019, UCL; USC General Phonetics).</p>"
         "<div class='scroll'><table><tr><th></th><th>குறி</th>" + "".join(f"<th>{esc(f)}</th>" for f in FIELDS) + "<th>இன்றைய அறிவியல்</th></tr>" +
         "".join(prow(("x", 0, j)) for j in range(1, 13)) + "".join(prow(("y", i, 0)) for i in range(1, 19)) + prow(("a", 0, 0)) + "</table></div></div></section>")

# ── 5இ. கற்பனை நூல் — சுழற்சி, தொடர்பு, குறியீட்டுக் கணக்கு
cyc = [r for r in RES if r[0] == "சு சுழற்சி"]
bk = MS.generate(MS.SUT)
rows = [b for b in bk if b["தொடர்பு"]["முன் இணைப்பு"] or b["தொடர்பு"]["தொகை–விரி"]][:24]
H.append("<section class='band alt' id='suzharchi'><div class='in'><h2>கற்பனை நூல் — சுழற்சி, தொடர்பு, குறியீட்டுக் கணக்கு</h2>"
         f"<p>{uref('விதைகள் {1602}, {656}, {470}, {472}, {473}, {474}, {515} — ஏழு சுழற்சியிலும் கற்பனை நூல் புதிதாக உருவாகி, ஒவ்வொரு சீரும் எல்லாக் கோளாலும் மீண்டும் நிறுவப்பட்டது; அடி வகைப் பகிர்வு எல்லாச் சுழற்சியிலும் ஒன்றே. கற்பனை நூலின் உடலில் Σ\' குறியீடு (x, y, கீழெண், ∴, ˘) + நிறுத்தம் (? , .) மட்டும் — emoji, பிற எழுத்து, பிற குறி {0}.')}</p>"
         "<div class='scroll'><table><tr><th>சோதனை</th><th>முடிவு</th></tr>" + "".join(f"<tr><td>{uref(n)}</td><td>{'நிறுவு' if o else 'மறு'}</td></tr>" for g, n, o, d in cyc) + "</table></div>"
         "<h3>தொடர்புகள் (குறியீட்டில்) — முதல் இருபத்து நான்கு</h3><div class='scroll'><table><tr><th>நூற்பா</th><th>முன் இணைப்பு</th><th>நிலை</th><th>தொகை – விரி</th></tr>" +
         "".join(f"<tr><td class='u'>{esc(b['தொடர்பு']['குறி'])}</td><td class='u'>{esc(b['தொடர்பு']['முன் இணைப்பு'] or '')}</td><td>{esc(b['தொடர்பு']['நிலை'])}</td><td>{esc(' · '.join(b['தொடர்பு']['தொகை–விரி']))}</td></tr>" for b in rows) +
         "</table></div></div></section>")

# ── 5ஈ. மரபியல் தேற்றம்: 32 உத்தி, 10 சிதைவு; கற்பனை நூல் மாதிரி
UT = utthi(MS.SUT, bk); SI = sithaivu(MS.SUT, bk, render)
samp = render([b for b in bk if b["id"] in ("க.ezhu.1", "க.ezhu.34", "க.ezhu.36", "க.sol.31", "க.porul.656")])
H.append("<section class='band' id='utthi'><div class='in'><h2>மரபியல் தேற்றம் — 32 உத்தி (பொருள். 656), 10 சிதைவு (பொருள். 654)</h2>"
         f"<p>{uref('வகை: நேர் = கற்பனை அமைப்பின் கட்டமைப்பில் அளக்கப்படுவது; அடையாளம் = நூற்பாச் சொல் அடையாளம் (களஞ்சியக் குறிப்பு ∪ என் அடையாளம்); இயலாது = பொருள் உணர்வு தேவை.')}</p>"
         "<div class='scroll'><table><tr><th>குறி</th><th>உத்தி</th><th>வகை</th><th>அளவு</th><th>நிறுவல்</th></tr>" +
         "".join(f"<tr><td class='u'>{esc(c)}</td><td>{esc(nm)}</td><td>{esc(k)}</td><td class='u'>{U(cn) if cn else '—'}</td><td>{uref(pr)}</td></tr>" for n, nm, c, k, cn, pr in UT) +
         "</table></div><h3>பத்துச் சிதைவு — கற்பனை நூலில்</h3><div class='scroll'><table><tr><th></th><th>சிதைவு</th><th>முடிவு</th><th>நிறுவல்</th></tr>" +
         "".join(f"<tr><td class='u'>{U(n)}</td><td>{esc(nm)}</td><td>{'நிறுவு' if ok else ('மறு' if ok is False else 'ஒருதலை அன்று')}</td><td>{uref(d)}</td></tr>" for n, nm, ok, d in SI) +
         f"</table></div><h3>கற்பனை நூல் மாதிரி (நிறுத்தத்துடன்)</h3><pre style='white-space:pre-wrap'>{esc(samp)}</pre></div></section>")

# ── 6. சோதனை
H.append(f"<section class='band' id='sothanai'><div class='in'><h2>6. மீள் பரிசோதனை — {U(PASS)} / {U(TOTAL)}</h2><div class='scroll'><table><tr><th>பிரிவு</th><th>சோதனை</th><th>முடிவு</th></tr>" +
         "".join(f"<tr><td>{esc(g)}</td><td>{uref(n)}</td><td>{'நிறுவு' if o else 'மறு'}</td></tr>" for g, n, o, d in RES) +
         "".join(f"<tr><td>எழுத்து வரிவடிவம்</td><td>{uref(n)}</td><td>{'நிறுவு' if b else 'மறு'}</td></tr>" for n, b in kt) + "</table></div></div></section>")

# ── 7. முடிவுகள்
DEC = ["எழு. 74 நிரனிறை (சொல். 405): ஈறாகாதவை நு, வூ மட்டும்.",
       "குறைந்த அடி = சொற்சீர் அடி (பொருள். 470, 471, 515, 428).",
       "பொருள். 356: அகலம் ஐந்து உள்ள நேரடியே மூன்று, நான்கு அளவுச் சீர் கூனைத் தாங்கும் (தேற்றம்).",
       "சொல். 79: பற்றுவிடுதல் ஒரு சொல். ஐ இரு வடிவம்: அஇ (எழு. 54), அய் (எழு. 56).",
       "வேற்றுமை: சொல். 65 = சொல். 63 + விளி (சொல். 64) = எழு. 113 + பெயர் + விளி.",
       "ர், ழ்: எல்லாக் கோளிலும் ஒன்று; மூன்று இன நிரலால் (எழு. 19–21; சொல். 405) பிரிவு.",
       "எண்: அணுக்கள் நூற்பாப் படிகளிலிருந்து; எழு. 149 + 109 குன்றல் (ன் கெடல், பயனர் முடிவு): பதின் ⊕ₚ நான்கு = பதினான்கு, நான் ⊕ₚ நூறு = நானூறு; பொன் ⊕ₚ நன்மை = பொன்னன்மை.",
       "எண் U, J விதிகள்: 91–99 பெயர் ஒரு சொல்; 91,000–91,999 இரு மதிப்பு நீங்கியது.",
       "மகரக் குறுக்கம்: மகரம் = மகாரம் = மஃகான் (எழு. 134 எழுத்தின் சாரியை); இடம் எழு. 52 (னகாரை முன்னர்), எழு. 330 (வகார மிசை) — நூலின் 315 இடமும் கற்பனையில்.",
       "ஔ சொல் முதலில் மட்டும் (நன். 36 ஆறுமுகநாவலர் உரை ஒப்பீடு).",
       "ஈரொற்று விதி நி-8 (எழு. 48, 51) சேர்க்கப்பட்டது: முன் பதிப்பில் 378 கற்பனைச் சொல் மீறின; இப்போது 0.",
       "கற்பனை நூல் பதிப்பு 2: நூலின் ஏற்புச் சொல் எலும்புக்கூட்டு வழி — ஆய்தம் (38), அளபெடை (41, 42) நூலின் இடத்திலேயே; சார்பு வகைப்பாடு (36); பிரிந்த சொல் இணைத்து உருவாக்கி மீண்டும் பிரிப்பு; ஐ இரு அளவு அசையை மாற்றாது."]
LIM = ["குற்றியலிகரம் (34, 35): குறி உண்டு; நூலில் மியா இல்லை, 35-இன் இ வடிவில் முழு இகரத்தோடு ஒன்றே — கற்பனை நூலில் இடப்படவில்லை.",
              "'!' விளி: விளி ஈறுகள் (சொல். 120–150) பிற சொல்லோடு வடிவில் மயங்கும் — நிறுத்தம் இடவில்லை. ஆ / ஏ / ஓ இடைச்சொல் பல பொருள் (சொல். 258, 259) — '?' இடவில்லை.",
       "சிதைவு 5 «பொருள் இல கூறல்»: கற்பனைச் சொல் வடிவம் மட்டும்; பொருள் தேவையா என்பது உங்கள் முடிவு.",
       "உத்தி இயலாதவை (6, 15, 24, 26, 31): பொருள் உணர்வு தேவை; வடிவ அமைப்பு கண்டறியாது.",
       "90-இன் சேர் வடிவம் «தொண்ணூற்று»: எழு. 472 (நூறு) ஒப்பால் — நூல் 90-க்குக் கூறவில்லை.",
       "900 தொள்ளாயிரம்: எழு. 463 பதிப்புகளில் «ளகாரம் இரட்டும்» (Project Madurai, tamilvu, wikisource); களஞ்சிய உரையில் «னகாரம்» — பாட ஐயம், மூலச்சுவடி / 1847 பதிப்போடு சரிபார்க்க வேண்டும். 9000: எழு. 470 ஒன்பதினாயிரம்; பயனர் முடிவால் ஒன்பதாயிரம்.",
       "ஆயிரம் முன் பெருக்கி ஒரு சொல்லாகப் புணரும் (J + எழு. 105, 138): பதினான்காயிரம், பத்தொன்பதாயிரம், தொண்ணூறாயிரம் — பயனர் முடிவு 2026-12-09.",
       "14 பதினான்கு: எழு. 433 (பத்து + 1–8 → இன் சாரியை) + 149 (ன் முன் ந → ன) + 109 குன்றல் (தனிக்குறில் சாராத ன் கெடும் — தொல்காப்பியத்தில் நேரடி நூற்பா இல்லை; இலக்கண விளக்கம் வழி, பயனர் முடிவு 2026-12-09).",
       "எழு. 149 பதினான்குக்கும் பொருந்துமா என்பது: நூல் 433-இல் பதின் + அலகு என்று மட்டுமே கூறுகிறது.",
       "ர், ழ் பிரிவு வடிவம் மட்டுமே; ஒலியில் இரண்டும் எழு. 95-இன்படி ஒன்றே."]
H.append(f"<section class='band alt' id='mudivu'><div class='in'><h2>7. முடிவுகளும் ஒருதலை அன்மையும்</h2><h3>முடிவுகள்</h3><ul>" + "".join(f"<li>{uref(x)}</li>" for x in DEC) +
         "</ul><h3>ஒருதலை அன்மை (உங்கள் முடிவுக்கு)</h3><ul>" + "".join(f"<li>{uref(x)}</li>" for x in LIM) + "</ul>"
         "<p class='mute'>© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic). "
         "உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.</p></div></section></body></html>")
open(os.path.join(_D, "veliyeedu", "karpanai_kattamaippu.html"), "w", encoding="utf-8").write("".join(H))
print(PASS, TOTAL, len("".join(H)))
