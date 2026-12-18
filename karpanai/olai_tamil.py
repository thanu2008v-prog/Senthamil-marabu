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


# எல்லா இலக்கமும் தமிழ் எண்ணாக (௧ ௰ ௱ ௲; பின்னம் புள்ளிக்குப் பின் இலக்கம் இலக்கமாக; ௦ = சுழி).
# மாற்றாதவை: SHA-256 கைரேகை, நூலக அடையாள எண் EAP1217/1/144, «SHA-256» என்ற பெயர் — இவை அடையாளங்கள், எண்ணிக்கை அல்ல.
_KAAPPU = re.compile(r"SHA-256|SHA256SUMS|U\+[0-9A-F]+")
def _en(m):
    a, _, b = m.group(0).partition(".")
    o = tamil_en(int(a)) or "௦"
    return o + ("." + "".join(TD[int(c)] if c != "0" else "௦" for c in b) if b else "")
def ta_ilakkam(t):
    t = neekku(t); parts, i = [], 0
    for m in _KAAPPU.finditer(t):
        parts += [re.sub(r"\d+(?:\.\d+)?", _en, t[i:m.start()]), m.group(0)]; i = m.end()
    return "".join(parts + [re.sub(r"\d+(?:\.\d+)?", _en, t[i:])])
def neekku(t):                              # உரியவர் (2026-12-15): வாசிக்கும் கோப்பில் அரபு இலக்க அடையாளம் எதுவும் வேண்டாம்
    t = re.sub(r",?\s*SHA-256(?: \([^)]*\))?:?\s*[0-9a-f]{40,64}", "", t)
    t = re.sub(r"\s*\b[0-9a-f]{40,64}\b", "", t)                     # மற்ற கைரேகைகள்
    t = re.sub(r"`?\w*SHA256SUMS`?", "கைரேகைக் கோப்பு", t)
    t = re.sub(r"https?://\S+|\b[\w.-]+\.(?:uk|org|com)/\S*", "இணைப்பு", t)  # இணைப்பு முகவரி (href மாறாது)
    t = re.sub(r"EAP\d+(?:[/-]\d+)*", "தமிழ்ப் பல்கலைக்கழகச் சுவடி", t)
    t = t.replace("U+0B80–U+0BFF", "தமிழ் Unicode அடைவு")
    return t


def ta_html(h):                             # குறிச்சொல், style, script உள்ளே தொடாது
    out = []
    for seg in re.split(r"(<style.*?</style>|<script.*?</script>|<[^>]+>)", h, flags=re.S):
        out.append(seg if seg.startswith("<") else ta_ilakkam(seg))
    return "".join(out)


def en_vasippu():
    """தமிழ் எண் வாசிக்கும் முறை — பொருள், உரை (உரியவர் 2026-12-15). சொல் வடிவும் விதியும் senthamil_marabu.en இலிருந்தே;
    இங்கே புதிதாக எழுதிய வடிவு எதுவும் இல்லை. எண்கள் அரபு இலக்கத்தில் எழுதப்பட்டு ta_ilakkam மூலம் தமிழ் எண்ணாகும்."""
    from senthamil_marabu import en as EN
    pe = lambda n: EN.peyar(n)["peyar"]
    sut = lambda n: ", ".join(dict.fromkeys(v["sutra"] for v in EN.peyar(n)["vithi"])) or "இயல்பு"
    L = ["## எண் வாசிக்கும் முறை", "",
         "### குறிகள்", "", "| குறி | பெயர் | மதிப்பு |", "|---|---|---|"]
    L += [f"| {TD[d]} | {pe(d)} | {d} |" for d in range(1, 10)]
    L += [f"| {g} | {pe(v)} | {v} |" for g, v in (("௰", 10), ("௱", 100), ("௲", 1000))]
    L += ["", "### பொருள்", "",
          "தமிழ் எண் இடமதிப்பு எண் அல்ல; சொல்லைப் போல எழுதப்படுகிறது. பெரியது முதலில் வரும். "
          "௰ ௱ ௲ என்னும் மூன்று குறிக்கு முன் நிற்கும் இலக்கம் அதைப் பெருக்கும்; பின் நிற்பது கூட்டப்படும். "
          "ஒன்று பெருக்குவதாயின் எழுதப்படாது (௰௩, ௲௬௱௨); சுழிக் குறி தேவையில்லை — இல்லாத இடம் வெறுமனே விடப்படும் "
          "(நாள் போன்ற இடங்களில் மட்டும் ௦ = சுழி).", "",
          "### உரை", "",
          "இம்முறை நூலின் எண் கூற்றையே ஒத்தது: அடுக்கி வருதல் பெருக்கல் — «ஈர் ஐங் குற்றம்» = 2 × 5 = 10 (பொருள். 644); "
          "«தலை இட்ட» கூட்டல் — «மூன்றுதலை யிட்ட முப்பது» = 30 + 3 (எழு. 103); «குறை» கழித்தல் (பொருள். 406). "
          "௪௰ என்பது «நான்கு பத்து» (பெருக்கல்), ௪௰௪ என்பது «நான்கு பத்துத் தலை இட்ட நான்கு» (கூட்டல்). "
          "குறியை அப்படியே சொல்லாகப் படிப்பதில்லை: சொற்கள் புணரும்போது எண்ணுப்பெயர் விதிகள் (எழு. 433–480) இயங்கும். "
          "கீழே ஒவ்வொரு வாசிப்பும் எண் பொறியின் (senthamil_marabu/en.py) வெளியீடு; அதன் விதிச் சூத்திரங்கள் உடன்.", "",
          "### இப்பதிப்பில் வரும் எண்கள் — வாசிப்பு", "", "| எழுத்து | வாசிப்பு | விதி | வரும் இடம் |", "|---|---|---|---|"]
    for n, where in ((13, "பக்கத்துக்கு வரி"), (23, "நூற்பா எண் (எ.கா.)"), (44, "ஏட்டுத் தொகை"), (65, "வரிக்கு எழுத்து"),
                     (483, "எழுத்ததிகாரம்"), (463, "சொல்லதிகாரம்"), (656, "பொருளதிகாரம்"), (1602, "நூற்பாத் தொகை"), (2026, "ஆண்டு")):
        L.append(f"| {tamil_en(n)} | {pe(n)} | {sut(n)} | {where} |")
    L += ["", "நூற்பா எண்: ஒவ்வொரு நூற்பாவின் முடிவில் அடுத்த சொல்லோடு ஒட்டி வரும் எண் அந்நூற்பாவின் எண் — "
          f"«…தெரியுஙகாலை{tamil_en(21)}» = நூற்பா {pe(21)}. ஒவ்வோர் அதிகாரத்திலும் ௧ முதல் புதிதாக எண்ணப்படும்.", "",
          "பின்னமும் நாளும் (நூலில் விதி இல்லை — ஒருதலை அன்மை): ௰௮.௬ = பதினெட்டும் பத்தில் ஆறும்; "
          "நாள் ௨௲௨௰௬-௰௨-௯ = ஆண்டு, திங்கள், நாள் என்ற வரிசை.", ""]
    for n in range(1, 2027):                # சரிபார்ப்பு: இப்பதிப்பின் எல்லா எண்ணும் (௧–௨௲௨௰௬) எழுத்து ↔ மதிப்பு ↔ பெயர்
        assert en_mathi(tamil_en(n)) == n and pe(n)
    return "\n".join(L)


def en_mathi(t):                            # தமிழ் எண் எழுத்து → மதிப்பு (வாசிப்பு முறையின் சரிபார்ப்பு)
    V = {v: k for k, v in TD.items()}; tot = acc = pend = 0
    for ch in t:
        if ch in V: pend = V[ch]
        elif ch in "௰௱": acc += (pend or 1) * (10 if ch == "௰" else 100); pend = 0
        elif ch == "௲": tot += ((acc + pend) or 1) * 1000; acc = pend = 0
    return tot + acc + pend


def md_html(md):                           # en_vasippu பகுதியை HTML ஆக்க (தலைப்பு, அட்டவணை, பத்தி மட்டும்)
    out, rows = [], []
    def flush():
        if rows:
            out.append("<table class='ev'>" + "".join("<tr>" + "".join(f"<td>{html.escape(c.strip())}</td>" for c in r) + "</tr>" for r in rows) + "</table>"); rows.clear()
    for ln in md.split("\n"):
        if ln.startswith("|"):
            if not set(ln) <= set("|-"): rows.append(ln.strip("|").split("|"))
            continue
        flush()
        if ln.startswith("### "): out.append(f"<h4>{html.escape(ln[4:])}</h4>")
        elif ln.startswith("## "): out.append(f"<h3>{html.escape(ln[3:])}</h3>")
        elif ln.strip(): out.append(f"<p>{html.escape(ln)}</p>")
    flush()
    return "<div class='ev'>" + "".join(out) + "</div>"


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
    open(os.path.join(OUT, "karpanai_nool_olai_tamil.html"), "w", encoding="utf-8").write(ta_html(page(TL, sha, T).replace("<div class='t'>", md_html(en_vasippu()) + "<div class='t'>", 1)))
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
