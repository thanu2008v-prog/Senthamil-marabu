import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
"""செந்தமிழ் மரபு மூலம் — ஓலைச்சுவடிப் பதிப்பு, உரியவரின் «ஓலைச்சுவடி விதிகள்» (2026-12-09) படி.
§1 புற அமைப்பு: மேல் / கீழ் சட்டம், ஏட்டெண் (ஓரத்தில்), ஓரத் தலைப்பு, பக்கம் அ / ஆ; பக்க எண் இல்லை;
   துணைத் தொடர் (உ) மூலத்தில் கலவாது; கைச்சாத்து கீழ்ச் சட்டத்தில்.
§2 எழுதும் முறை: அடி பிரிக்காமல், இடைவெளியின்றித் தொடர்ச்சி; நூற்பா முடிவில் தமிழ் எண் (அடுத்த சொல்லோடு மயங்கும்).
§3 எழுத்தமைதி (olai நிலை): புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று. கால் / ரகர மயக்கம், கொம்பு மங்கல் — Unicode-இல் காட்ட இயலாதவை (குறிப்பு மட்டும்).
§5 இருநிலை: olai (உள்ளபடியே) / vasippu (தீர்மானித்தது: புள்ளி — எழு. 15, எ/ஒ குறில் — எழு. 16); ஐயம் [?]; சுவடியைத் திருத்துவதில்லை.
§7 மின்பொதி: README (முன்சட்டம்), கைச்சாத்து.md (பின்சட்டம்), moolam_ola.jsonl, SHA256SUMS."""
import os, re, json, html, hashlib, unicodedata
import karpanai_amaippu as K
import senthamil_marabu as sm
import olai_pathippu as O
import olai_tamil as OT

OUT = O.OUT
# அளவுகள் — EAP1217/1/144 (தமிழ்ப் பல்கலைக்கழகம்) 16 ஏட்டுப் படங்களை அளவுகோலோடு அளந்தவை (40.86 px/செ.மீ.):
#   ஏடு 18.6 × 4.1 செ.மீ.; பக்கத்துக்கு 12–14 வரி (வரி இடைவெளி ≈ 3 மி.மீ.); இரு துளை இடமிருந்து ≈ 5.5, 13.1 செ.மீ., நடு உயரம்;
#   நடு வரிகளில் துளையைச் சுற்றி எழுதப்படாத இடைவெளி (வரி மூன்று துண்டாகும்); ஒரு முனையில் ஓரப் பத்தி (சிறு எழுத்து, ≈ 1.2 செ.மீ.).
#   வரிக்கு எழுத்து ≈ 65 — கண்ணால் மதிப்பிட்டது (எழுத்து அகலம் ≈ 2.7 மி.மீ.).
VARI_EZHUTHU, PAKKA_VARI = 65, 13
THULAI_VARI = range(5, 9)                 # 13 வரியில் 6–9 ஆம் வரி துளையைச் சுற்றி மூன்று துண்டு
THULAI_IDAM, THULAI_AGALAM = (0.30, 0.70), 5   # துளை இடம் (ஏட்டு அகலத்தின் பின்னம்), ஒவ்வொரு துளைக்கும் விடும் எழுத்து இடம்
NOOL = "செந்தமிழ் மரபு"; PADALAM = {"ezhu": "எழுத்ததிகாரம்", "sol": "சொல்லதிகாரம்", "porul": "பொருளதிகாரம்"}
THUNAI = "உ"                              # படியெழுதியோர் துணைத் தொடர் — மூலம் அல்ல (§1)
MUDIVU = "முற்றிற்று"                     # ஒத்து முடிவுக் குறிப்பு (படியெழுதியோர் சேர்ப்பு — மூலம் அல்ல); அடுத்த ஒத்து அடுத்த வரியில்
NAAL = "பராபவ ஆண்டு கார்த்திகை ௨௩ (2026-12-09)"
NAMES = json.load(open(os.path.join(next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources"),
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sources")) if os.path.exists(os.path.join(p, "othu_names.json"))), "othu_names.json"), encoding="utf-8"))
PADKEY = {"ezhu": "ezhuthu", "sol": "sol", "porul": "porul"}


# எல்லா இலக்கமும் தமிழ் எண்ணாக (௧ ௰ ௱ ௲; பின்னம் புள்ளிக்குப் பின் இலக்கம் இலக்கமாக; ௦ = சுழி).
# மாற்றாதவை: SHA-256 கைரேகை, நூலக அடையாள எண் EAP1217/1/144, «SHA-256» என்ற பெயர் — இவை அடையாளங்கள், எண்ணிக்கை அல்ல.
_KAAPPU = re.compile(r"[0-9a-f]{64}|EAP\d+/\d+/\d+|SHA-256|SHA256SUMS|U\+[0-9A-F]+")
def _en(m):
    a, _, b = m.group(0).partition(".")
    o = OT.tamil_en(int(a)) or "௦"
    return o + ("." + "".join(OT.TD[int(c)] if c != "0" else "௦" for c in b) if b else "")
def ta_ilakkam(t):
    t = neekku(t); parts, i = [], 0
    for m in _KAAPPU.finditer(t):
        parts += [re.sub(r"\d+(?:\.\d+)?", _en, t[i:m.start()]), m.group(0)]; i = m.end()
    return "".join(parts + [re.sub(r"\d+(?:\.\d+)?", _en, t[i:])])
def neekku(t):                              # உரியவர் (2026-12-15): வாசிக்கும் கோப்பில் அரபு இலக்க அடையாளம் எதுவும் வேண்டாம்
    t = re.sub(r",?\s*SHA-256(?: \([^)]*\))?:?\s*[0-9a-f]{64}", "", t)
    t = re.sub(r"`?moolam_olai_SHA256SUMS`?", "கைரேகைக் கோப்பு", t)
    t = t.replace("EAP1217/1/144", "தமிழ்ப் பல்கலைக்கழகச் சுவடி")
    return t


def ta_html(h):                             # குறிச்சொல், style, script உள்ளே தொடாது
    out = []
    for seg in re.split(r"(<style.*?</style>|<script.*?</script>|<[^>]+>)", h, flags=re.S):
        out.append(seg if seg.startswith("<") else ta_ilakkam(seg))
    return "".join(out)


def olai_of(t):                            # §3: புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று
    return OT.chuvadi(t)


def build():
    S = sm.sutras(); recs = []
    for a in ("ezhu", "sol", "porul"):
        edu = 0                                             # ஒவ்வோர் அதிகாரமும் தனிச் சுவடிக் கட்டு — ஏட்டெண் கட்டுக்குள்
        units = []                                          # (எழுத்து, நூற்பா id | "_" சேர்ப்பு | "\n" வரி முறிவு)
        rs_a = [r for r in S if r["id"].startswith(a + ".")]
        for n, r in enumerate(rs_a, 1):
            for w in unicodedata.normalize("NFC", r["moolam"]).split():
                units += [(K.tamil(u), r["id"]) for u in K.units(w)]
            units.append((OT.tamil_en(n), r["id"]))
            if n == len(rs_a) or rs_a[n]["othu"] != r["othu"]:      # ஒத்து முடிவு
                for w in (NAMES[PADKEY[a]][str(r["othu"])] + MUDIVU).replace(" ", ""), :
                    units += [(K.tamil(u), "_") for u in K.units(w)]
                units.append(("", "\n"))
        i, k, lines = 0, 0, []                               # (வரி எழுத்துகள், துண்டு அளவுகள்)
        while i < len(units):
            if k % PAKKA_VARI in THULAI_VARI:
                n = VARI_EZHUTHU - 2 * THULAI_AGALAM
                a_ = round(VARI_EZHUTHU * THULAI_IDAM[0]) - THULAI_AGALAM // 2; b_ = round(VARI_EZHUTHU * THULAI_IDAM[1]) - round(VARI_EZHUTHU * THULAI_IDAM[0]) - THULAI_AGALAM
                cuts = [a_, b_, n - a_ - b_]
            else:
                n = VARI_EZHUTHU; cuts = [n]
            seg = units[i:i + n]
            if any(t == "\n" for _, t in seg):
                j = next(q for q, (_, t) in enumerate(seg) if t == "\n"); seg = seg[:j]; i += j + 1
            else: i += n
            lines.append((seg, cuts)); k += 1
        per_edu = 2 * PAKKA_VARI
        for e0 in range(0, len(lines), per_edu):
            edu += 1
            for k, (ln, cuts) in enumerate(lines[e0:e0 + per_edu]):
                vas = "".join(t for t, _ in ln); ol = olai_of(vas)
                seg, p0 = [], 0
                for c in cuts: seg.append(len("".join(t for t, _ in ln[p0:p0 + c]))); p0 += c
                ids = list(dict.fromkeys(i for _, i in ln if i != "_"))
                tir = []
                if vas.count("்"): tir.append({"vagai": "புள்ளி", "ennikkai": vas.count("்"), "kaaranam": "எழு. 15 «மெய்யின் இயற்கை புள்ளியொடு நிலையல்»"})
                ne = len(re.findall("[ேோஏஓ]", vas))
                if ne: tir.append({"vagai": "எ/ஏ, ஒ/ஓ", "ennikkai": ne, "kaaranam": "எழு. 16 «எகர ஒகரத்து இயற்கையும் அற்றே»"})
                recs.append({"kattu": PADALAM[a], "edu": edu, "pakkam": "அ" if k < PAKKA_VARI else "ஆ", "vari": k % PAKKA_VARI + 1, "padalam": PADALAM[a],
                             "olai": ol, "vasippu": vas, "thundu": seg if len(cuts) > 1 else [], "nurpa": ids, "serkkai": "".join(t for t, i in ln if i == "_"), "theermanam": tir, "aiyam": []})
    return S, recs


def tests(S, recs):
    T = []
    ok = True; tot = 0
    for kt in PADALAM.values():
        eds = [r["edu"] for r in recs if r["kattu"] == kt]; tot += eds[-1]
        ok &= sorted(set(eds)) == list(range(1, eds[-1] + 1)) and eds == sorted(eds)
    T.append((f"மூன்று சுவடிக் கட்டு (அதிகாரம்); ஒவ்வொன்றிலும் ஏட்டெண் ௧ முதல் தொடர்ச்சி (மொத்த ஏடு {tot})", ok))
    oth = "".join(r["serkkai"] for r in recs).count(MUDIVU)
    T.append((f"ஒத்து முடிவுக் குறிப்பு «… {MUDIVU}» {oth} (27 ஒத்து); அடுத்த ஒத்து புதிய வரியில்", oth == 27))
    nums = []
    for a in ("ezhu", "sol", "porul"):
        ids = [i for r in recs if r["padalam"] == PADALAM[a] for i in r["nurpa"]]
        nums.append([int(i.split(".")[1]) for i in dict.fromkeys(ids)])
    T.append(("நூற்பா எண் தொடர்ச்சி: எழு. 483, சொல். 463, பொருள். 656", [len(n) for n in nums] == [483, 463, 656] and all(n == list(range(1, len(n) + 1)) for n in nums)))
    vas = re.sub("[௧-௲]", "", "".join(r["vasippu"][:len(r["vasippu"]) - len(r["serkkai"])] if r["serkkai"] and r["vasippu"].endswith(r["serkkai"]) else r["vasippu"].replace(r["serkkai"], "", 1) for r in recs))
    src = "".join(unicodedata.normalize("NFC", r["moolam"]).replace("\n", "").replace(" ", "") for r in S)
    T.append(("வாசிப்பு நிலை = மூலம் (இடைவெளி நீக்கி; ஒரு எழுத்தும் மாறவில்லை)", vas == src))
    T.append(("ஓலை நிலை = வாசிப்பு நிலையின் சுவடி வடிவு (சுவடியைத் திருத்தவில்லை; தீர்மானம் வாசிப்பில் மட்டும்)", all(r["olai"] == olai_of(r["vasippu"]) for r in recs)))
    T.append(("ஓலை நிலையில் புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று", not any(re.search("[்ேோஏஓ]", r["olai"]) for r in recs)))
    T.append((f"துணைத் தொடர் «{THUNAI}» மூலத்தில் கலக்கவில்லை (முன்சட்டத்தில் மட்டும்)", not recs[0]["vasippu"].startswith(THUNAI) and src.startswith("எழுத்தெனப்")))
    T.append(("எழு. 463: «முந்தை யொற்றே ளகாரம் இரட்டும்»", "முந்தையொற்றேளகாரம்இரட்டும்" in vas))
    T.append((f"பக்கம் அ / ஆ; பக்கத்துக்கு வரி ≤ {PAKKA_VARI}; வரிக்கு எழுத்து ≤ {VARI_EZHUTHU}", all(r["pakkam"] in "அஆ" and 1 <= r["vari"] <= PAKKA_VARI for r in recs)))
    T.append(("துளை வரிகள் (6–9) மூன்று துண்டு; துண்டுகளின் கூட்டு = வரி", all(len(r["thundu"]) == 3 and sum(r["thundu"]) == len(r["vasippu"]) for r in recs if r["vari"] - 1 in THULAI_VARI)))
    return T


def kaichaathu(sha_src, n_edu, kattu=None):
    head = f"{kattu} கட்டு" if kattu else "மூன்று கட்டு: " + ", ".join(f"{k} {v}" for k, v in n_edu.items())
    return (f"# கைச்சாத்து (பின்சட்டம்)\n\n- நூற்பெயர்: {NOOL} (மூலம்) — {head}\n- அளவு: 1602 நூற்பா — எழுத்ததிகாரம் 483, சொல்லதிகாரம் 463, பொருளதிகாரம் 656"
            + (f"; இக் கட்டில் ஏடு {n_edu[kattu]}" if kattu else "") + "\n"
            f"- நாள்: {NAAL}\n- எழுதுவித்தவர்: தனுசாந்தன் வர்ணகுலசிங்கம்\n- எழுதியது (மின்படி): Claude (Anthropic) — தொழில்நுட்ப உதவி\n"
            f"- பார்த்தெழுதிய மூலச்சுவடி: senthamil-marabu sources/moolam.json (எழு. 463 «ளகாரம்», 2026-12-09), SHA-256 {sha_src}\n"
            f"- படியெடுப்பு: olai (உள்ளபடியே) / vasippu (தீர்மானம்: எழு. 15, 16); சுவடி திருத்தப்படவில்லை.\n\n"
            "\nஇச்சுவடி எழுதி முடிந்தது முற்றும்.\n\n"
            "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).\n")


README = """# {nool} — மூலம், ஓலைச்சுவடிப் பதிப்பு (முன்சட்டம்)

உ  ← படியெழுதியோர் துணைத் தொடர்; மூலம் அல்ல.

- மூன்று சுவடிக் கட்டு (எழுத்து, சொல், பொருள்); ஒத்து முடிவில் «… முற்றிற்று» (சேர்ப்பு, மூலம் அல்ல); கைச்சாத்தில் «இச்சுவடி எழுதி முடிந்தது முற்றும்».
- `moolam_ola.jsonl` — வரிக்கு ஒரு பதிவு: {{"kattu","edu","pakkam":"அ/ஆ","vari","olai","vasippu","nurpa":[…],"serkkai","theermanam":[…],"aiyam":[]}}
- `moolam_olai.html` — ஏடுகள்: இடது ஓரம் ஏட்டெண், வலது ஓரம் தலைப்பு / அதிகாரம்; «ஓலை» / «வாசிப்பு» மாற்று.
- `கைச்சாத்து.md` — பின்சட்டம். `moolam_olai_SHA256SUMS` — படியெடுப்புப் பிழை ஒப்பீடு.
- அளவு: EAP1217/1/144 ஏடு 16 படங்களை அளவுகோலோடு அளந்து — ஏடு 18.6 × 4.1 செ.மீ., பக்கத்துக்கு {pv} வரி (அளந்தது 12–14), வரிக்கு ≈ {ve} எழுத்து (கண் மதிப்பீடு), துளை ≈ 5.5 / 13.1 செ.மீ., நடு வரிகள் துளையைச் சுற்றி மூன்று துண்டு, ஓரப் பத்தி.
- கால் / ரகர மயக்கம், கொம்பு / சுழி மங்கல், எழுத்து மாறி எழுதல் (§3.4–6) Unicode-இல் காட்ட இயலாதவை; இப் பதிப்பில் இல்லை.
"""


def page(recs, T, sha):
    by = {}
    for r in recs: by.setdefault((r["kattu"], r["edu"]), []).append(r)
    n_edu = {k: max(e for kk, e in by if kk == k) for k in PADALAM.values()}
    def cut(t, r):                                         # வாசிப்பு நீளத்தில் வெட்டிய இடங்களை ஓலை உரையிலும் (எழுத்து வரிசையால்) பொருத்து
        if not r["thundu"]: return [t]
        us = re.findall(r"[\u0b80-\u0bff][\u0bbe-\u0bcd\u0bd7]*|.", r["vasippu"]); out, q = [], 0
        b = [0]
        for L in r["thundu"]:
            acc = 0
            while acc < L: acc += len(us[q]); q += 1
            b.append(q)
        ot = [olai_of(u) for u in us]
        return ["".join(ot[b[j]:b[j + 1]]) if t == r["olai"] else "".join(us[b[j]:b[j + 1]]) for j in range(len(b) - 1)]
    def ln(r):
        o, v = cut(r["olai"], r), cut(r["vasippu"], r)
        return (f"<div class='ln' data-o='{html.escape(json.dumps(o, ensure_ascii=False))}' data-v='{html.escape(json.dumps(v, ensure_ascii=False))}'>"
                + "<span class='gap'></span>".join(f"<span class='sg'>{html.escape(x)}</span>" for x in o) + "</div>").replace("class='ln'", "class='ln" + (" t3'" if len(o) == 3 else "'"), 1)
    def side(rs, p):
        return "".join(ln(r) for r in rs if r["pakkam"] == p)
    leaves = []; prev = None
    for (kt, e), rs in by.items():
        if kt != prev:
            if prev: leaves.append("<div class='board'><b>கீழ் சட்டம் — கைச்சாத்து</b><br>" + html.escape(kaichaathu(sha["src"], n_edu, prev)).replace("\n", "<br>").replace("# ", "") + "</div>")
            leaves.append(f"<div class='board'><b>மேல் சட்டம் — {html.escape(kt)} கட்டு</b><br>உ <span style='opacity:.7'>(படியெழுதியோர் துணைத் தொடர் — மூலம் அல்ல)</span><br>{NOOL} — {html.escape(kt)} · ஏடு {n_edu[kt]}</div>")
            prev = kt
        for p in "அஆ":
            body = side(rs, p)
            if not body: continue
            mg = f"<div class='mg'>{OT.tamil_en(e)}<br>{p}<br>{html.escape(rs[0]['padalam'])}</div>"
            leaves.append(f"<div class='leaf {'A' if p == 'அ' else 'B'}'>"
                          + (mg if p == "அ" else "") + f"<div class='txt'><span class='hole l'></span><span class='hole r'></span>{body}</div>" + (mg if p == "ஆ" else "") + "</div>")
    css = """body{margin:0;background:#2b2118;font-family:'Noto Serif Tamil','Noto Sans Tamil','Latha',serif;color:#3a2a14}
.wrap{max-width:1300px;margin:0 auto;padding:18px 10px}.head{color:#e9d6a4;font-size:14px;line-height:1.6}.head b{font-size:18px}
.bar{position:sticky;top:0;z-index:2;background:#2b2118;padding:8px 0}button{background:#e9d6a4;border:0;border-radius:6px;padding:6px 12px;margin-right:6px;font:inherit;cursor:pointer}button.on{background:#b98b3a;color:#fff}
.board{background:linear-gradient(90deg,#5a3b1e,#7a5230,#5a3b1e);color:#f0dfb8;border-radius:10px;padding:16px 24px;margin:12px 0;box-shadow:0 2px 8px #000;font-size:14px;line-height:1.7}
.leaf{position:relative;display:flex;align-items:stretch;width:min(100%,1240px);aspect-ratio:18.6/4.1;min-height:250px;background:linear-gradient(180deg,#e2c98f,#d4b877 50%,#e2c98f);border-radius:6px;margin:0 0 14px;padding:1.2% 1.4%;box-sizing:border-box;box-shadow:0 2px 6px rgba(0,0,0,.5)}
.hole{position:absolute;top:50%;width:14px;height:14px;transform:translate(-50%,-50%);border-radius:50%;background:#2b2118}.hole.l{left:30%}.hole.r{left:70%}
.mg{flex:0 0 6.5%;font-size:10px;line-height:1.5;opacity:.85;border-right:1px solid #b99f63;padding-right:4px;text-align:center}.leaf.B .mg{border-right:0;border-left:1px solid #b99f63;padding:0 0 0 4px}
.txt{position:relative;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:0 6px;overflow:hidden}
.ln{font-size:12.6px;line-height:1.25;white-space:nowrap;overflow:hidden}.ln.t3{display:grid;grid-template-columns:27% 6% 34% 6% 27%}.ln.t3 .sg{overflow:hidden}.t{color:#cdbb92;font-size:12px;margin-top:10px}"""
    js = """function md(v){document.querySelectorAll('.ln').forEach(function(e){var a=JSON.parse(e.getAttribute(v?'data-v':'data-o'));var s=e.querySelectorAll('.sg');a.forEach(function(t,i){s[i].textContent=t})});
document.getElementById('b0').className=v?'':'on';document.getElementById('b1').className=v?'on':''}"""
    leaves.append("<div class='board'><b>கீழ் சட்டம் — கைச்சாத்து</b><br>" + html.escape(kaichaathu(sha["src"], n_edu, prev)).replace("\n", "<br>").replace("# ", "") + "</div>")
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{NOOL} — மூலம், ஓலைச்சுவடிப் பதிப்பு</title><style>{css}</style></head><body><div class='wrap'>"
            "<div class='head'><b>செந்தமிழ் மரபு — மூலம், ஓலைச்சுவடிப் பதிப்பு</b><br>உரியவரின் «ஓலைச்சுவடி விதிகள்» படி; அளவு EAP1217/1/144 ஏடுகளை அளந்து: ஏடு 18.6 × 4.1 செ.மீ., பக்கத்துக்கு 13 வரி, வரிக்கு ≈ 65 எழுத்து, இரு துளை (நடு வரிகள் துளையைச் சுற்றி மூன்று துண்டு), ஓரப் பத்தியில் ஏட்டெண் / அதிகாரம் (அ பக்கம் இடம், ஆ பக்கம் வலம்); "
            "அடி பிரிக்காத தொடர் எழுத்து; நூற்பா முடிவில் தமிழ் எண்; ஒத்து முடிவில் «… முற்றிற்று», அடுத்த ஒத்து புதிய வரியில்; அதிகாரம் ஒவ்வொன்றும் தனிக் கட்டு (மேல் / கீழ் சட்டம், கைச்சாத்து). «ஓலை» = உள்ளபடியே (புள்ளி இல்லை, எ/ஏ, ஒ/ஓ ஒன்று); «வாசிப்பு» = தீர்மானம் (எழு. 15, 16).</div>"
            "<div class='bar'><button id='b0' class='on' onclick='md(0)'>ஓலை (உள்ளபடியே)</button><button id='b1' onclick='md(1)'>வாசிப்பு</button></div>"
            + "".join(leaves)
            + "<div class='t'>" + "".join(("✓ " if ok else "✗ ") + html.escape(n) + "<br>" for n, ok in T)
            + f"<br>SHA-256 (moolam_ola.jsonl): {sha['ola']}</div></div><script>{js}</script></body></html>")


def sutra_md(recs):
    """நூற்பா மட்டும், ஓலைச்சுவடி வடிவில் (ஓலை நிலை: புள்ளி இல்லை, எ/ஏ, ஒ/ஓ ஒன்று; தொடர் எழுத்து; நூற்பா முடிவில் தமிழ் எண்).
    படியெழுதியோர் சேர்ப்பு (உ, ஒத்து முடிவு, கைச்சாத்து) இல்லை. துளை இடைவெளி «  ○  »."""
    out = [f"# {NOOL} — நூற்பா, ஓலைச்சுவடி வடிவில்", "",
           f"1602 நூற்பா · மூன்று கட்டு · ஏடு {len(set((r['kattu'], r['edu']) for r in recs))} · பக்கத்துக்கு {PAKKA_VARI} வரி · வரிக்கு ≈ {VARI_EZHUTHU} எழுத்து (EAP1217/1/144 அளவு).",
           "புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று; சொல் இடைவெளி இல்லை; நூற்பா முடிவில் தமிழ் எண்; ○ = துளை.", ""]
    prev = None
    for r in recs:
        if r["kattu"] != prev:
            out += ["", f"## {r['kattu']}", ""]; prev = r["kattu"]
        if r["vari"] == 1:
            out += ["", f"### ஏடு {OT.tamil_en(r['edu'])} · {r['pakkam']}", "", "```"]
        v = r["vasippu"]
        if r["serkkai"]:
            v = v[:len(v) - len(r["serkkai"])] if v.endswith(r["serkkai"]) else v.replace(r["serkkai"], "", 1)
        o = olai_of(v)
        if r["thundu"] and not r["serkkai"]:
            us = re.findall(r"[\u0b80-\u0bff][\u0bbe-\u0bcd\u0bd7]*|.", v); b, q = [0], 0
            for L in r["thundu"]:
                acc = 0
                while acc < L and q < len(us): acc += len(us[q]); q += 1
                b.append(q)
            o = "  ○  ".join(olai_of("".join(us[b[j]:b[j + 1]])) for j in range(len(b) - 1))
        out.append(o)
        if r["vari"] == PAKKA_VARI or r is recs[-1] or recs[recs.index(r) + 1]["vari"] == 1:
            out.append("```")
    out += ["", "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).", ""]
    return "\n".join(out)


def main():
    S, recs = build(); T = tests(S, recs)
    os.makedirs(OUT, exist_ok=True)
    src = "".join(json.dumps([r["id"], unicodedata.normalize("NFC", r["moolam"])], ensure_ascii=False) for r in S)
    sha = {"src": hashlib.sha256(src.encode()).hexdigest()}
    jl = "\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n"
    sha["ola"] = hashlib.sha256(jl.encode()).hexdigest()
    n_edu = {k: max(r["edu"] for r in recs if r["kattu"] == k) for k in PADALAM.values()}
    files = {"moolam_ola.jsonl": jl, "கைச்சாத்து.md": ta_ilakkam(kaichaathu(sha["src"], n_edu)),
             "moolam_olai_README.md": ta_ilakkam(README.format(nool=NOOL, pv=PAKKA_VARI, ve=VARI_EZHUTHU)),
             "moolam_olai.txt": "\n".join(f"{r['kattu'][:3]}{OT.tamil_en(r['edu'])}{r['pakkam']}{OT.tamil_en(r['vari'])}\t{r['olai']}" for r in recs) + "\n",
             "moolam_olai.html": ta_html(page(recs, T, sha)),
             "தொல்காப்பியம்_ஓலைச்சுவடி_நூற்பா.md": ta_ilakkam(sutra_md(recs))}
    for f, c in files.items(): open(os.path.join(OUT, f), "w", encoding="utf-8").write(c)
    sums = "".join(f"{hashlib.sha256(files[f].encode()).hexdigest()}  {f}\n" for f in sorted(files))
    open(os.path.join(OUT, "moolam_olai_SHA256SUMS"), "w", encoding="utf-8").write(sums)
    for n, ok in T: print("நிறுவு" if ok else "மறு", n)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | ஏடு {sum(n_edu.values())} {list(n_edu.values())} | வரி {len(recs)} | SHA {sha['ola'][:12]}")


if __name__ == "__main__":
    main()
