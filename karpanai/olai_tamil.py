import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
"""கற்பனை நூல் — ஓலைப் பதிப்பு, தற்கால தமிழ் எழுத்தில் பிரதி.
ஓலைப் பதிப்பின் (olai_pathippu.py) ஓலை, வரி அமைப்பு அப்படியே; ஒவ்வொரு கற்பனைக் குறியும் தமிழ் வரிவடிவாக (K.tamil, உ17).
நூல் முறை: மெய்க்குப் புள்ளி (எழு. 15), சார்பெழுத்து அதே வடிவு (எழு. 2 «எழுத்தோ ரன்ன»), ஆய்தம் ஃ, நூற்பா எண் தமிழ் எண்ணில்.
சுவடி வழக்கு (பக்கத்தில் மாற்றுப் பொத்தான்): புள்ளி இல்லை, எ/ஏ, ஒ/ஓ ஒரே வடிவு — பிற்காலச் சுவடி எழுத்து முறை."""
import os, re, html, hashlib, collections
import karpanai_amaippu as K
import olai_pathippu as O

OUT = O.OUT
TD = dict(zip(range(1, 10), "௧௨௩௪௫௬௭௮௯"))


def tamil_en(n):                                           # ezhuthu_oppeedu.tamil_en படி (௰ ௱ ௲)
    a, r = divmod(n, 1000); h, r = divmod(r, 100); t, u = divmod(r, 10); o = ""
    if a: o += ("" if a == 1 else tamil_en(a)) + "௲"
    if h: o += ("" if h == 1 else TD[h]) + "௱"
    if t: o += ("" if t == 1 else TD[t]) + "௰"
    if u: o += TD[u]
    return o


def line_ta(s):
    us, ok = O.odecode(s)
    assert ok, s[:40]
    out, nums, units = [], [], []
    for u in us:
        if u[0] == "N":
            n = K.en_uru_mathi(u[1].strip("|").replace("⊕", " ⊕ ")); nums.append(n)
            out.append("॥" + tamil_en(n) + "॥")
        else:
            units.append(u); out.append(K.tamil(u))
    return "".join(out), nums, units


def chuvadi(t):                                            # சுவடி வழக்கு: புள்ளி நீக்கம், நெடில் எ/ஒ குறி ஒன்றாதல்
    return t.replace("்", "").replace("ே", "ெ").replace("ோ", "ொ").replace("ஏ", "எ").replace("ஓ", "ஒ")


def main():
    S, book, leaves, units_ref, count = O.build()
    TL, nums, units = [], [], []
    for lf in leaves:
        tl = []
        for ln in lf:
            t, n, u = line_ta(ln); tl.append(t); nums += n; units += u
        TL.append(tl)
    text = "\n\n".join("\n".join(l) for l in TL)
    T = []
    T.append((f"ஓலை {len(TL)} = குறிப் பதிப்பின் ஓலை {len(leaves)}; வரி ஒவ்வொன்றும் ஒன்றுக்கொன்று", len(TL) == len(leaves) and all(len(a) == len(b) for a, b in zip(TL, leaves))))
    T.append((f"அலகு {len(units)} = கற்பனை நூல் அலகு {len(units_ref)}, வரிசை மாறாமல்", units == [u if u[0] != "a" else u for u in units_ref] or [K.sym(u) for u in units] == [K.sym(u) for u in units_ref]))
    T.append((f"நூற்பா எண் {len(nums)}: ஒவ்வோர் அதிகாரத்திலும் ௧ முதல் தொடர்ச்சி", len(nums) == count and all(b == a + 1 or b == 1 for a, b in zip(nums, nums[1:]))))
    ta_chars = set(re.sub("[॥௧-௲]", "", text)) - {"\n"}
    T.append(("தமிழ் Unicode எழுத்து மட்டும் (அடைவு U+0B80–U+0BFF)", all("஀" <= c <= "௿" for c in ta_chars)))
    # மீள் மாற்றம்: தமிழ் → அலகு (சார்பு, மகரக் குறுக்கம் வடிவால் பிரியா — எழு. 2, 13)
    back = collections.Counter(u[0] for u in units)
    T.append((f"வடிவால் பிரியாதவை: சார்பு உயிர்மெய் {back['k']}, மகரக் குறுக்கம் {back['m']} — தமிழில் அதே எழுத்து (எழு. 2); பிற எல்லாம் ஒன்றுக்கு ஒன்று",
              all(K.tamil(u) == K.tamil(("yx", u[1], u[2])) for u in units if u[0] == "k")))
    norm = lambda u: ("yx",) + u[1:] if u[0] == "k" else (("y", 11, 0) if u[0] == "m" else u)
    rev = {}
    for u in set(map(norm, units)): rev.setdefault(K.tamil(u), set()).add(u)
    T.append((f"தமிழ் வரிவடிவு ↔ அலகு ஒன்றுக்கு ஒன்று ({len(rev)} வடிவு)", all(len(v) == 1 for v in rev.values())))
    cv = chuvadi(text)
    T.append((f"சுவடி வழக்கு: புள்ளி {text.count('்')} நீக்கம்; எ/ஏ, ஒ/ஓ ஒன்றிய வடிவு", "்" not in cv and not re.search("[ேோஏஓ]", cv)))
    sha = hashlib.sha256(text.encode()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "karpanai_nool_olai_tamil.txt"), "w", encoding="utf-8").write(text + "\n")
    open(os.path.join(OUT, "karpanai_nool_olai_tamil.html"), "w", encoding="utf-8").write(page(TL, sha, T))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | ஓலை {len(TL)} | நூற்பா {len(nums)} | SHA {sha[:12]}")


CMP = """<div class='src'>நிலை: இப் பதிப்பு சுவடி மீளுருவாக்கம்; குறிப்பிட்ட பழைய சுவடியின் படியெடுப்பு அல்லது நடப்புப் பிரதியல்ல.</div>
<table class='cmp'><tr><th>கூறு</th><th>தமிழ்ச்/உலக சுவடி மரபு</th><th>இப் பதிப்பு</th></tr>
<tr><td>ஓலை அளவு</td><td>சுவடி மரபு/பண்டகப்பொருள்/காலத்துக்கேற்ப அளவு மாறும்; மையத் துளை, ஓரப் பத்தி பொதுவான இயல் உறுப்புகள்</td><td>கணினி முன்மாதிரி; வரிக்கு 36 அலகு, ஓலைக்கு 8 வரி; மூலம் மட்டும், உரை இல்லை</td></tr>
<tr><td>சொல் இடைவெளி</td><td>இல்லை — தொடர் எழுத்து, புணர்ந்த வடிவு</td><td>இல்லை — தொடர் எழுத்து</td></tr>
<tr><td>மெய்ப் புள்ளி</td><td>பெரும்பாலும் இடப்படாது</td><td>நூல் முறையில் உண்டு (எழு. 15); சுவடி வழக்கில் இல்லை</td></tr>
<tr><td>எ/ஏ, ஒ/ஓ</td><td>வேறுபடுத்தப்படாது (எழு. 16 புள்ளியால் குறில் காட்டும்)</td><td>நூல் முறையில் வேறு; சுவடி வழக்கில் ஒன்று</td></tr>
<tr><td>ா / ர</td><td>ஒரே கீறல்போல் — வாசிப்பில் தீர்வு</td><td>தற்கால வடிவு (Unicode ா, ர வேறு)</td></tr>
<tr><td>சார்பெழுத்து</td><td>தனி வடிவு இல்லை</td><td>தனி வடிவு இல்லை (எழு. 2); கற்பனைக் குறியில் மட்டும் x̆ / y̆</td></tr>
<tr><td>எண்</td><td>தமிழ் எண் ௧ ௰ ௱ ௲</td><td>நூற்பா எண் ॥௧॥ … ; ஓலை எண் இடப்புறம்</td></tr></table>
<div class='src'>ஒப்பீட்டு மூலம்: eap.bl.uk/archive-file/EAP1217-1-1839 · tamilex.uni-hamburg.de (critical editing) · en.wikipedia.org/wiki/Tamil_script</div>"""


def page(TL, sha, T, title=None, intro=None, cmp=None):
    def leaf(i, ls):
        return ("<div class='leaf'><span class='hole l'></span><span class='hole r'></span><div class='fol'>" + tamil_en(i) + "</div><div class='txt'>"
                + "".join("<div class='ln' data-n='" + html.escape(l) + "'>" + html.escape(l) + "</div>" for l in ls) + "</div></div>")
    css = """body{margin:0;background:#2b2118;font-family:'Noto Serif Tamil','Noto Sans Tamil','Latha',serif;color:#3a2a14}
.wrap{max-width:1250px;margin:0 auto;padding:20px 12px}
.head{color:#e9d6a4;font-size:14px;line-height:1.6;margin:0 0 14px}.head b{font-size:18px}
.bar{position:sticky;top:0;z-index:2;background:#2b2118;padding:8px 0;margin-bottom:10px}
button{background:#e9d6a4;border:0;border-radius:6px;padding:6px 12px;margin-right:6px;font:inherit;cursor:pointer}button.on{background:#b98b3a;color:#fff}
.leaf{position:relative;background:linear-gradient(180deg,#e9d6a4,#dcc48a 50%,#e9d6a4);border-radius:14px/40px;margin:0 0 16px;padding:12px 64px 12px 80px;box-shadow:0 2px 6px rgba(0,0,0,.5)}
.hole{position:absolute;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;background:#2b2118}.hole.l{left:28%}.hole.r{right:28%}
.fol{position:absolute;left:16px;top:12px;font-size:13px;opacity:.75}
.ln{font-size:16px;line-height:1.9;white-space:nowrap;overflow-x:auto;letter-spacing:.3px}
.cmp{border-collapse:collapse;background:#e9d6a4;font-size:13px;margin:6px 0}.cmp td,.cmp th{border:1px solid #b99f63;padding:4px 6px;vertical-align:top}.src{color:#cdbb92;font-size:11px;margin-bottom:8px}
.t{color:#cdbb92;font-size:12px;margin-top:10px}.sha{color:#8a7a5a;font-size:10px;text-align:center;margin-top:8px}"""
    js = """function md(m){document.querySelectorAll('.ln').forEach(function(e){var t=e.getAttribute('data-n');
if(m)t=t.replace(/்/g,'').replace(/ே/g,'ெ').replace(/ோ/g,'ொ').replace(/ஏ/g,'எ').replace(/ஓ/g,'ஒ');e.textContent=t});
document.getElementById('b0').className=m?'':'on';document.getElementById('b1').className=m?'on':''}"""
    tests = "".join(("✓ " if ok else "✗ ") + html.escape(n) + "<br>" for n, ok in T)
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>" + (title or "கற்பனை நூல் — ஓலைப் பதிப்பு (தமிழ் எழுத்து)") + "</title><style>" + css + "</style></head><body><div class='wrap'>"
            + (intro or ("<div class='head'><b>கற்பனை நூல் — ஓலைப் பதிப்பு, தற்கால தமிழ் எழுத்தில்</b><br>"
            "குறிப் பதிப்பின் ஒவ்வொரு ஓலையும் வரியும் அப்படியே; ஒவ்வொரு கற்பனைக் குறியும் தமிழ் வரிவடிவாக. "
            "நூல் முறை: மெய்க்குப் புள்ளி (எழு. 15), சார்பெழுத்து அதே வடிவு (எழு. 2), ஆய்தம் ஃ, ॥௧॥ நூற்பா எண். "
            "சுவடி வழக்கு: பிற்காலச் சுவடிகள் போல் புள்ளியும் எ/ஏ, ஒ/ஓ வேறுபாடும் இல்லை. இவை கற்பனைச் சொற்கள்; பொருள் இல்லை.</div>"))
            + (CMP if cmp is None else cmp) +
            "<div class='bar'><button id='b0' class='on' onclick='md(0)'>நூல் முறை</button><button id='b1' onclick='md(1)'>சுவடி வழக்கு</button></div>"
            + "".join(leaf(i, ls) for i, ls in enumerate(TL, 1))
            + "<div class='t'>" + tests + "</div><div class='sha'>" + sha + "<br>© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).</div></div>"
            "<script>" + js + "</script></body></html>")


if __name__ == "__main__":
    main()
