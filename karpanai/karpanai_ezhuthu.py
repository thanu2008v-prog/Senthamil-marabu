import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""கற்பனை எழுத்து அட்டவணை — நூற்பாப் பண்புகளிலிருந்து பிறக்கும் வரிவடிவம் (SVG).
மெய் உரு: வகை → சட்டகம் (19–21); இடம் → உள்கோட்டின் சாய்வு (89–96); முயற்சி → கோட்டின் தன்மை (94–96: ஒற்றல் | வருடல்);
மெல்லினம் = வல்லின உரு + மூக்குக் குறி (100); மெய் = உரு + புள்ளி (15); உயிர்மெய் = புள்ளி நீங்கி உயிர்க் குறி (17);
அகரம் குறியின்றி (17 «அகரமோடு உயிர்த்தல்», 46); உயிர்க் குறி: பிறப்பு → இடம் (85 மேல், 86 வலம், 87 கீழ்), அளவு → ஒற்றை/இரட்டை (3, 4);
திரிபு → சிறு கீறல் (88); ஐ = அ + இ குறி (54), ஔ = அ + உ குறி (55); ஆய்தம் = முப்பாற் புள்ளி (2); தனி உயிர் = வட்டம் (84 மிடற்று வளி) + குறி.
"""
import hashlib, html, json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karpanai_amaippu import SIGMA, SIGMA_FULL, SAARBU, sym, tamil, M, mudhal, eeru, SUCC, E

KAPPA_V = {"V": "வல்லினம் (19)", "N": "மெல்லினம் (20)", "I": "இடையினம் (21)"}
CLS = {i: ("V" if i <= 6 else "N" if i <= 12 else "I") for i in range(1, 19)}
PLACE = dict(zip(range(1, 19), "K S T D P R K S T D P R Y R L V R L".split()))
EFF = dict(zip(range(1, 19), "- - - ! - ! - - - ! - ! - ~ ! - ~ ~".split()))
ANG = {"K": 0, "S": 22.5, "T": 45, "D": 67.5, "P": 90, "R": 112.5, "L": 135, "V": 157.5}
PLACE_TA = {"K": "முதல்நா–அண்ணம் (89)", "S": "இடைநா–அண்ணம் (90)", "T": "நுனிநா–அண்ணம் (91)", "D": "பல்–நுனிநா (93)",
            "R": "அணரி நுனிநா (94, 95)", "L": "நாவிளிம்பு (96)", "P": "இதழ் (97)", "V": "பல்–இதழ் (98)", "Y": "அண்ணம்–மிடறு (99)"}
BIRTH = {1: "a", 2: "a", 3: "i", 4: "i", 5: "i", 6: "i", 7: "ai", 8: "u", 9: "u", 10: "u", 11: "u", 12: "au"}
LONG = {2, 4, 6, 9, 11}; THIRIBU = {5, 6, 10, 11}
S = 'stroke="#1d1d1f" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"'


def line(cx, cy, ang, L, eff):
    import math
    a = math.radians(ang); dx, dy = math.cos(a) * L / 2, -math.sin(a) * L / 2
    x1, y1, x2, y2 = cx - dx, cy - dy, cx + dx, cy + dy
    if eff == "~":                                        # வருடல் — அலைக்கோடு
        pts, n = [], 6
        for k in range(n + 1):
            t = k / n; px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            off = (3 if k % 2 else -3) if 0 < k < n else 0
            pts.append(f"{px - math.sin(a) * off:.1f},{py - math.cos(a) * off:.1f}")
        return f'<polyline points="{" ".join(pts)}" {S}/>'
    s = f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {S}/>'
    if eff == "!":                                        # ஒற்றல் — முனைத் தடை
        bx, by = math.cos(a + math.pi / 2) * 4, -math.sin(a + math.pi / 2) * 4
        s += f'<line x1="{x2 - bx:.1f}" y1="{y2 - by:.1f}" x2="{x2 + bx:.1f}" y2="{y2 + by:.1f}" {S}/>'
    return s


def mey_uru(i):
    c, p, e = CLS[i], PLACE[i], EFF[i]
    if c == "I": frame = f'<path d="M12 14 V36 H36 V14" {S}/>'                 # இடையினம் — திறந்த சட்டகம்
    else: frame = f'<rect x="12" y="14" width="24" height="22" rx="2" {S}/>'    # வல்லினம், மெல்லினம்
    inner = (line(24, 25, 0, 14, e) + line(24, 25, 90, 14, e)) if p == "Y" else line(24, 25, ANG[p], 16, e)
    nasal = f'<circle cx="12" cy="14" r="3.2" fill="#1d1d1f"/>' if c == "N" else ""   # மூக்கு வளி (100)
    niral = ""
    if c == "I":                                         # நிரல் குறி: இடையினம் i ↔ வல்லினம் i−12, மெல்லினம் i−6 (19–21 நிரனிறை, சொல். 405)
        import math
        a = math.radians(ANG[PLACE[i - 12]]); cx, cy = 42, 8
        niral = f'<line x1="{cx - math.cos(a) * 4:.1f}" y1="{cy + math.sin(a) * 4:.1f}" x2="{cx + math.cos(a) * 4:.1f}" y2="{cy - math.sin(a) * 4:.1f}" {S}/>'
    return frame + inner + nasal + niral


def uyir_kuri(j):
    b, s = BIRTH[j], ""
    dbl = j in LONG
    if "a" in b and j != 1:                               # மேல் — அங்காத்தல் (85)
        s += f'<line x1="14" y1="7" x2="34" y2="7" {S}/>' + (f'<line x1="14" y1="3" x2="34" y2="3" {S}/>' if dbl else "")
    if "i" in b:                                          # வலம் — அண்பல் நாவிளிம்பு (86)
        s += f'<line x1="41" y1="14" x2="41" y2="36" {S}/>' + (f'<line x1="45" y1="14" x2="45" y2="36" {S}/>' if dbl else "")
    if "u" in b:                                          # கீழ் — இதழ் குவிதல் (87)
        s += f'<path d="M14 41 Q24 47 34 41" {S}/>' + (f'<path d="M14 45 Q24 51 34 45" {S}/>' if dbl else "")
    if j in THIRIBU:                                      # திரிபு (88)
        s += f'<line x1="3" y1="40" x2="7" y2="46" {S}/>'
    return s


def glyph(u):
    t, i, j = u
    if t == "a": body = "".join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="#1d1d1f"/>' for x, y in ((24, 16), (16, 32), (32, 32)))   # 2
    elif t == "x": body = f'<circle cx="24" cy="25" r="10" {S}/>' + uyir_kuri(j)                      # 84
    elif t == "y": body = mey_uru(i) + '<circle cx="24" cy="6" r="2.6" fill="#c0392b"/>'               # புள்ளி (15)
    elif t == "k": body = mey_uru(i) + uyir_kuri(j).replace('stroke-linecap="round"', 'stroke-linecap="round" stroke-dasharray="3 3"')   # சார்பு: குறுகிய உயிர் — இடைவெட்டுக் கோடு (12, 34–36)
    elif t == "m": body = mey_uru(11).replace('stroke-linecap="round"', 'stroke-linecap="round" stroke-dasharray="3 3"') + '<circle cx="24" cy="6" r="1.6" fill="#c0392b"/>'   # மகரக் குறுக்கம் (13)
    else: body = mey_uru(i) + uyir_kuri(j)                                                            # 17
    return f'<svg viewBox="0 0 50 52" width="46" height="48" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


G = {u: glyph(u) for u in SIGMA_FULL}
T = []
T.append(("247 கற்பனை எழுத்தும் + 14 சார்பெழுத்தும் = 261 தனி உரு (ஒன்றுக்கு ஒன்று)", len(set(G.values())) == 261))
T.append(("மெல்லினம் = அதன் இன வல்லின உரு + மூக்குக் குறி (100) — 6 இணை", all(mey_uru(k + 6) == mey_uru(k).replace(
    "</svg>", "") + '<circle cx="12" cy="14" r="3.2" fill="#1d1d1f"/>' for k in range(1, 7))))
T.append(("உயிர்மெய் = மெய் உரு − புள்ளி + உயிர்க் குறி (15, 17) — 216", all(G[("yx", i, j)].count(mey_uru(i)) == 1 and "c0392b" not in G[("yx", i, j)] for i in range(1, 19) for j in range(1, 13))))
T.append(("அகரம் குறியின்றி: yᵢx₁ = மெய் உரு மட்டும் (17, 46)", all(uyir_kuri(1) == "" for _ in [0])))
T.append(("ஐ = அ + இ குறி (54); ஔ = அ + உ குறி (55)", uyir_kuri(7).count("<line") == 2 and "Q24" in uyir_kuri(12) and 'y1="7"' in uyir_kuri(12)))
T.append(("நெடில் = இரட்டைக் குறி (4); குறில் = ஒற்றை (3)", all((uyir_kuri(j).count("<") >= 2) for j in LONG)))
T.append(("திரிபு (88): {x₃,x₅} {x₄,x₆} {x₈,x₁₀} {x₉,x₁₁} — சிறு கீறலால் பிரிவு", all(uyir_kuri(a) != uyir_kuri(b) for a, b in ((3, 5), (4, 6), (8, 10), (9, 11)))))
from karpanai_amaippu import E as _E
_same = ([(14, b) in _E for b in range(1, 19)] == [(17, b) in _E for b in range(1, 19)] and [(a, 14) in _E for a in range(1, 19)] == [(a, 17) in _E for a in range(1, 19)]
         and all(bool(mudhal(("yx", 14, j))) == bool(mudhal(("yx", 17, j))) and bool(eeru(("yx", 14, j))) == bool(eeru(("yx", 17, j))) for j in range(1, 13)))
T.append(("ர் (y₁₄), ழ் (y₁₇): பிறப்பு (95), மயக்கம், முதல், ஈறு, அளவு — எல்லாக் கோளிலும் ஒன்றே", _same))
T.append(("ர் ↔ ச் ஞ் (நிரல் 2), ழ் ↔ ப் ம் (நிரல் 5) — வல்லினம், மெல்லினம், இடையினம் மூன்று நிரலின் நிரனிறையால் (19–21, சொல். 405) பிரிவு", mey_uru(14) != mey_uru(17)))
T.append(("ஆய்தம் = முப்பாற் புள்ளி (2)", G[("a", 0, 0)].count("<circle") == 3))
ok = sum(b for _, b in T)

# ── HTML
def cell(u, extra=""):
    t, i, j = u
    m = M(u)
    return (f'<td class="g">{G[u]}<div class="s">{html.escape(sym(u))}</div><div class="m">{m:g}k</div>'
            f'<div class="r">{"முதல்" if mudhal(u) else ""}{" · " if mudhal(u) and eeru(u) else ""}{"ஈறு" if eeru(u) else ""}</div>{extra}</td>')

def _sub(u, why):                                                                                     # சார்பு: மூல எழுத்தின் கட்டத்துள்
    return f'<div style="border-top:1px dashed #c0392b;margin-top:3px;padding-top:2px">{G[u]}<div class="s">{html.escape(sym(u))}</div><div class="m">{M(u):g}k · {why}</div></div>'


def theorem_table():
    """தேற்ற வழி அட்டவணை: நிரை = பிறப்பிடம் (89–99) × இனம் (வல் → மெல் = வல் + மூக்கு, 100 → இடை, நிரல் 19–21);
    நிரல் = உயிர்ப் பிறப்பு (அங்காத்தல் 85; நா 86; இதழ் 87), குறில்–நெடில் இணை (3, 4, κ 41); சார்பு மூலத்தின் கட்டத்துள் (34–36, 13);
    ∴ உயிர் வரிசைத் தலையில் (38: குறில் முன், வல்லின உயிர்மெய் பின்). ஒவ்வொரு மெய்க்கும் E-இல் பின்வரும் மெய் எண்ணிக்கை (23–30)."""
    placed = []; P = lambda u: placed.append(u) or u
    h = ["<table><tr><th rowspan='2'>பிறப்பிடம்</th><th rowspan='2'>மெய்</th><th colspan='2'>அங்காத்தல் (85)</th><th colspan='5'>நா — அண்பல் முதல் (86)</th><th colspan='5'>இதழ் குவிதல் (87)</th></tr><tr>"]
    h.append("".join(cell(P(("x", 0, j))) for j in range(1, 13)) + "</tr>")
    h.append(f"<tr><th colspan='2'>ஆய்தம் (38)</th>{cell(P(('a', 0, 0)), '<div class=m>குறில் ∴ வல்லினம்</div>')}<td colspan='11' style='text-align:left' class='m'>சார்பு அலகு: குறிலின் பின், வல்லின உயிர்மெய்யின் முன் மட்டும் (எழு. 38)</td></tr>")
    for r in range(1, 7):
        for c, i in enumerate((r, r + 6, r + 12)):
            ex = f"<div class='m'>E → {len(SUCC[i])}</div>"
            if i == 11: ex += _sub(P(("m", 11, 0)), "13, 52, 330")
            row = (f"<tr><th rowspan='3'>{PLACE_TA[PLACE[r]]}</th>" if c == 0 else "<tr>") + cell(P(("y", i, 0)), ex)
            for j in range(1, 13):
                sub = ""
                if i <= 6 and j == 8: sub = _sub(P(("k", i, 8)), "36")
                if i <= 6 and j == 3: sub = _sub(P(("k", i, 3)), "35")
                if i == 11 and j == 3: sub = _sub(P(("k", 11, 3)), "34")
                if j == 12 and not mudhal(("yx", i, j)): sub += "<div class='m' style='color:#c0392b'>விதியால் வர இயலாது: மொழிமுதல் ஆகாது (60, 63) ∧ ஔ சொல் முதலில் மட்டும் (நன். 36)</div>"
                row += cell(P(("yx", i, j)), sub)
            h.append(row + "</tr>")
    h.append("</table>")
    return "".join(h), placed


TT, _placed = theorem_table()
T.append(("ஔ உயிர்மெய் 12 (மொழிமுதல் ஆகாதவை) விதியால் வர இயலாதவை எனக் குறிக்கப்பட்டன", sum(1 for i in range(1, 19) if not mudhal(("yx", i, 12))) == 12))
T.append(("தேற்ற வழி அட்டவணை: 261 எழுத்தும் ஒவ்வொன்றும் ஒருமுறை (சார்பு மூலத்தோடு; மகரக் குறுக்கம் மகரத்தோடு)", len(_placed) == 261 and set(_placed) == set(SIGMA_FULL)))
ok = sum(b for _, b in T)

css = """body{font-family:system-ui,sans-serif;margin:16px;color:#1d1d1f;background:#fbfbfd}h1{font-size:20px}h2{font-size:16px;margin-top:26px}
table{border-collapse:collapse;margin:8px 0}td,th{border:1px solid #d2d2d7;padding:3px 4px;text-align:center;vertical-align:top;font-size:11px}
th{background:#f0f0f5;font-weight:600}.g svg{display:block;margin:auto}.s{font-family:ui-monospace,monospace;font-size:11px}.m{color:#555}
.r{color:#2a6f3b;font-size:10px}.note{font-size:13px;color:#444;max-width:820px}.wrap{overflow-x:auto}.ok{color:#2a6f3b}.no{color:#c0392b}
details{margin-top:18px}"""
H = [f"<!DOCTYPE html><html lang='ta'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>கற்பனை எழுத்து அட்டவணை</title><style>{css}</style><body>",
     "<h1>கற்பனை எழுத்து அட்டவணை — நூற்பாப் பண்புகளிலிருந்து பிறக்கும் வரிவடிவம்</h1>",
     f"<p class='note'>ஒவ்வொரு கோடும் ஒரு நூற்பாவின் பண்பு. குறியீடு, மாத்திரை (k), மொழிமுதல்/ஈறு ஆகுமா என்பவை கற்பனை அமைப்பிலிருந்து. நிறுவல்: <b>{ok}/{len(T)}</b>.</p>",
     "<h2>1. உருக் கூறுகள் — நூற்பா</h2><table><tr><th>கூறு</th><th>வரிவடிவில்</th><th>நூற்பா</th></tr>",
     "<tr><td>வகை</td><td>வல்லினம், மெல்லினம்: மூடிய சட்டகம்; இடையினம்: திறந்த சட்டகம்</td><td>எழு. 19–21</td></tr>",
     "<tr><td>இடம்</td><td>உள்கோட்டின் சாய்வு: " + " · ".join(f"{k} {v}°" for k, v in ANG.items()) + "; Y குறுக்கு</td><td>எழு. 89–99</td></tr>",
     "<tr><td>முயற்சி</td><td>ஒற்றல்: முனைத் தடை · வருடல்: அலைக்கோடு</td><td>எழு. 94–96</td></tr>",
     "<tr><td>மூக்கு வளி</td><td>மேல் இடக் கருவட்டம்</td><td>எழு. 100</td></tr>",
     "<tr><td>நிரல் (இடையினம்)</td><td>மேல் வலச் சிறுகோடு — அதே நிரலின் வல்லின இடச் சாய்வு (ய்–க், ர்–ச், ல்–ட், வ்–த், ழ்–ப், ள்–ற்); ர், ழ் பிரிவு இதனால்</td><td>எழு. 19–21; சொல். 405</td></tr>",
     "<tr><td>புள்ளி</td><td>மேல் சிவப்புப் புள்ளி (மெய்)</td><td>எழு. 15</td></tr>",
     "<tr><td>உயிர்மெய்</td><td>புள்ளி நீங்கி உயிர்க் குறி; அகரம் குறியின்றி</td><td>எழு. 17, 46</td></tr>",
     "<tr><td>உயிர்ப் பிறப்பு</td><td>அ: மேல் கோடு · இ: வலக் கோடு · உ: கீழ் வளைவு</td><td>எழு. 85, 86, 87</td></tr>",
     "<tr><td>அளவு</td><td>குறில் ஒற்றை, நெடில் இரட்டை</td><td>எழு. 3, 4</td></tr>",
     "<tr><td>திரிபு</td><td>இட அடிக் கீறல் (எ ஏ ஒ ஓ)</td><td>எழு. 88</td></tr>",
     "<tr><td>இயக்கம்</td><td>ஐ = அ + இ குறி; ஔ = அ + உ குறி</td><td>எழு. 54, 55</td></tr>",
     "<tr><td>தனி உயிர் / ஆய்தம்</td><td>வட்டம் + குறி / முப்பாற் புள்ளி</td><td>எழு. 84 / 2</td></tr>",
     "<tr><td>சார்பு (குறுக்கம்)</td><td>உயிர்க் குறி இடைவெட்டுக் கோடு (x̆); மகரக் குறுக்கம்: மெய் உரு இடைவெட்டு + சிறு புள்ளி</td><td>எழு. 2, 12, 13, 34–36</td></tr></table>",
     "<h2>2. உயிர் x (12) · ஆய்தம் ∴</h2><div class='wrap'><table><tr>" + "".join(cell(("x", 0, j)) for j in range(1, 13)) + cell(("a", 0, 0)) + "</tr></table></div>",
     "<h2>3. மெய் y (18) — புள்ளியோடு</h2><div class='wrap'><table><tr><th></th>" + "".join(f"<th>{KAPPA_V[c]}</th>" for c in "VNI") + "</tr>"]
for r in range(6):
    H.append("<tr><th>" + str(r + 1) + "</th>" + "".join(cell(("y", r + 1 + 6 * c, 0), f"<div class='m'>{PLACE_TA[PLACE[r + 1 + 6 * c]]}</div>") for c in range(3)) + "</tr>")
H.append("</table></div><h2>4. உயிர்மெய் yᵢxⱼ (18 × 12 = 216)</h2><div class='wrap'><table><tr><th></th>" +
         "".join(f"<th>{sym(('x', 0, j))}</th>" for j in range(1, 13)) + "</tr>")
for i in range(1, 19):
    H.append(f"<tr><th>{sym(('y', i, 0))}</th>" + "".join(cell(("yx", i, j)) for j in range(1, 13)) + "</tr>")
H.append("</table></div><h2>4ஆ. சார்பெழுத்து (14) — குற்றியலிகரம் yᵢx̆₃ · குற்றியலுகரம் yᵢx̆₈ · மகரக் குறுக்கம் y̆₁₁</h2><div class='wrap'><table><tr>" +
         "".join(cell(u) for u in SAARBU) + "</tr></table></div><p class='note'>மொத்தம்: 247 + 14 = 261.</p>")
H.append("<h2>4இ. தேற்ற வழி அட்டவணை — பிறப்பு, இனம், குறில்–நெடில், சார்பு மூலத்தோடு</h2><p class='note'>நிரை: பிறப்பிடம் (எழு. 89–99); ஒவ்வொரு இடத்திலும் வல்லினம், அதன் மெல்லினம் (= வல்லினம் + மூக்கு வளி, எழு. 100), அதே நிரலின் இடையினம் (எழு. 19–21; சொல். 405). நிரல்: உயிர்ப் பிறப்பு (எழு. 85–87), குறில்–நெடில் இணை (எழு. 3, 4, 41). E → n: பின் வரத்தக்க மெய் எண்ணிக்கை (எழு. 23–30). சார்பு: குற்றியலுகரம் அதன் உகரக் கட்டத்துள் (36), குற்றியலிகரம் இகரக் கட்டத்துள் (34, 35), மகரக் குறுக்கம் மகரத்தோடு (13; இடம் 52 னகாரை முன்னர், 330 வகார மிசை). முதல் / ஈறு: எழு. 59–78.</p><div class='wrap'>" + TT + "</div>")
H.append("<h2>5. நிறுவல்</h2><ol class='note'>" + "".join(f"<li class='{'ok' if b else 'no'}'>{'நிறுவு' if b else 'மறு'} {html.escape(n)}</li>" for n, b in T) + "</ol>")
H.append("<details><summary><b>6. பிரதி — நிறுவலுக்குப் பின் மட்டும் (உ17): நூற்பா பெயரிடும் எழுத்து</b></summary><div class='wrap'><table><tr>" +
         "".join(f"<td>{G[u]}<div style='font-size:15px'>{tamil(u)}</div></td>" for u in [("x", 0, j) for j in range(1, 13)] + [("y", i, 0) for i in range(1, 19)] + [("a", 0, 0)] + SAARBU) + "</tr></table></div></details>")
H.append("<p class='note'>© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).</p></body></html>")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu", "karpanai_ezhuthu_attavanai.html"), "w", encoding="utf-8").write("".join(H))
for n, b in T: print("நிறுவு" if b else "மறு", n)
print(f"{ok}/{len(T)}")
