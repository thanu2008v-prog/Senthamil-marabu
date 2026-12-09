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
VARI_EZHUTHU, PAKKA_VARI = 60, 7          # வரிக்கு எழுத்து, பக்கத்துக்கு வரி (அ / ஆ இரு பக்கம்) — அளவுகள் கருதுகோள்
NOOL = "செந்தமிழ் மரபு"; PADALAM = {"ezhu": "எழுத்ததிகாரம்", "sol": "சொல்லதிகாரம்", "porul": "பொருளதிகாரம்"}
THUNAI = "உ"                              # படியெழுதியோர் துணைத் தொடர் — மூலம் அல்ல (§1)


def olai_of(t):                            # §3: புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று
    return OT.chuvadi(t)


def build():
    S = sm.sutras(); recs, edu = [], 0
    for a in ("ezhu", "sol", "porul"):
        units = []                                          # (எழுத்து, நூற்பா id)
        for n, r in enumerate([r for r in S if r["id"].startswith(a + ".")], 1):
            for w in unicodedata.normalize("NFC", r["moolam"]).split():
                units += [(K.tamil(u), r["id"]) for u in K.units(w)]
            units.append((OT.tamil_en(n), r["id"]))
        lines = [units[i:i + VARI_EZHUTHU] for i in range(0, len(units), VARI_EZHUTHU)]
        per_edu = 2 * PAKKA_VARI
        for e0 in range(0, len(lines), per_edu):
            edu += 1
            for k, ln in enumerate(lines[e0:e0 + per_edu]):
                vas = "".join(t for t, _ in ln); ol = olai_of(vas)
                ids = list(dict.fromkeys(i for _, i in ln))
                tir = []
                if vas.count("்"): tir.append({"vagai": "புள்ளி", "ennikkai": vas.count("்"), "kaaranam": "எழு. 15 «மெய்யின் இயற்கை புள்ளியொடு நிலையல்»"})
                ne = len(re.findall("[ேோஏஓ]", vas))
                if ne: tir.append({"vagai": "எ/ஏ, ஒ/ஓ", "ennikkai": ne, "kaaranam": "எழு. 16 «எகர ஒகரத்து இயற்கையும் அற்றே»"})
                recs.append({"edu": edu, "pakkam": "அ" if k < PAKKA_VARI else "ஆ", "vari": k % PAKKA_VARI + 1, "padalam": PADALAM[a],
                             "olai": ol, "vasippu": vas, "nurpa": ids, "theermanam": tir, "aiyam": []})
    return S, recs


def tests(S, recs):
    T = []
    eds = [r["edu"] for r in recs]
    T.append((f"ஏட்டெண் 1 … {eds[-1]} தொடர்ச்சி; ஏடு பிறழ்ச்சி இல்லை", sorted(set(eds)) == list(range(1, eds[-1] + 1)) and eds == sorted(eds)))
    nums = []
    for a in ("ezhu", "sol", "porul"):
        ids = [i for r in recs if r["padalam"] == PADALAM[a] for i in r["nurpa"]]
        nums.append([int(i.split(".")[1]) for i in dict.fromkeys(ids)])
    T.append(("நூற்பா எண் தொடர்ச்சி: எழு. 483, சொல். 463, பொருள். 656", [len(n) for n in nums] == [483, 463, 656] and all(n == list(range(1, len(n) + 1)) for n in nums)))
    vas = re.sub("[௧-௲]", "", "".join(r["vasippu"] for r in recs))
    src = "".join(unicodedata.normalize("NFC", r["moolam"]).replace("\n", "").replace(" ", "") for r in S)
    T.append(("வாசிப்பு நிலை = மூலம் (இடைவெளி நீக்கி; ஒரு எழுத்தும் மாறவில்லை)", vas == src))
    T.append(("ஓலை நிலை = வாசிப்பு நிலையின் சுவடி வடிவு (சுவடியைத் திருத்தவில்லை; தீர்மானம் வாசிப்பில் மட்டும்)", all(r["olai"] == olai_of(r["vasippu"]) for r in recs)))
    T.append(("ஓலை நிலையில் புள்ளி இல்லை; எ/ஏ, ஒ/ஓ ஒன்று", not any(re.search("[்ேோஏஓ]", r["olai"]) for r in recs)))
    T.append((f"துணைத் தொடர் «{THUNAI}» மூலத்தில் கலக்கவில்லை (முன்சட்டத்தில் மட்டும்)", not recs[0]["vasippu"].startswith(THUNAI) and src.startswith("எழுத்தெனப்")))
    T.append(("எழு. 463: «முந்தை யொற்றே ளகாரம் இரட்டும்»", "முந்தையொற்றேளகாரம்இரட்டும்" in vas))
    T.append((f"பக்கம் அ / ஆ; பக்கத்துக்கு வரி ≤ {PAKKA_VARI}; வரிக்கு எழுத்து ≤ {VARI_EZHUTHU}", all(r["pakkam"] in "அஆ" and 1 <= r["vari"] <= PAKKA_VARI for r in recs)))
    return T


def kaichaathu(sha_src, n_edu):
    return (f"# கைச்சாத்து (பின்சட்டம்)\n\n- நூற்பெயர்: {NOOL} (மூலம்)\n- அளவு: 1602 நூற்பா — எழுத்ததிகாரம் 483, சொல்லதிகாரம் 463, பொருளதிகாரம் 656; ஏடு {n_edu}\n"
            f"- நாள்: 2026-12-09\n- எழுதுவித்தவர்: தனுசாந்தன் வர்ணகுலசிங்கம்\n- எழுதியது (மின்படி): Claude (Anthropic) — தொழில்நுட்ப உதவி\n"
            f"- பார்த்தெழுதிய மூலச்சுவடி: senthamil-marabu sources/moolam.json (எழு. 463 «ளகாரம்», 2026-12-09), SHA-256 {sha_src}\n"
            f"- படியெடுப்பு: olai (உள்ளபடியே) / vasippu (தீர்மானம்: எழு. 15, 16); சுவடி திருத்தப்படவில்லை.\n\n"
            "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).\n")


README = """# {nool} — மூலம், ஓலைச்சுவடிப் பதிப்பு (முன்சட்டம்)

உ  ← படியெழுதியோர் துணைத் தொடர்; மூலம் அல்ல.

- `moolam_ola.jsonl` — வரிக்கு ஒரு பதிவு: {{"edu","pakkam":"அ/ஆ","vari","olai","vasippu","nurpa":[…],"theermanam":[…],"aiyam":[]}}
- `moolam_olai.html` — ஏடுகள்: இடது ஓரம் ஏட்டெண், வலது ஓரம் தலைப்பு / அதிகாரம்; «ஓலை» / «வாசிப்பு» மாற்று.
- `கைச்சாத்து.md` — பின்சட்டம். `moolam_olai_SHA256SUMS` — படியெடுப்புப் பிழை ஒப்பீடு.
- அளவு: பக்கத்துக்கு {pv} வரி, வரிக்கு {ve} எழுத்து (கருதுகோள் — சுவடியை அளந்து மாற்றலாம்).
- கால் / ரகர மயக்கம், கொம்பு / சுழி மங்கல், எழுத்து மாறி எழுதல் (§3.4–6) Unicode-இல் காட்ட இயலாதவை; இப் பதிப்பில் இல்லை.
"""


def page(recs, T, sha):
    by = {}
    for r in recs: by.setdefault(r["edu"], []).append(r)
    def side(rs, p):
        return "".join(f"<div class='ln' data-o='{html.escape(r['olai'])}' data-v='{html.escape(r['vasippu'])}'>{html.escape(r['olai'])}</div>" for r in rs if r["pakkam"] == p)
    leaves = []
    for e, rs in by.items():
        title = f"{NOOL} · {rs[0]['padalam']}"
        for p in "அஆ":
            body = side(rs, p)
            if not body: continue
            leaves.append(f"<div class='leaf'><span class='hole l'></span><span class='hole r'></span><div class='mg L'>{OT.tamil_en(e)} {p}</div>"
                          f"<div class='mg R'>{html.escape(title)}</div><div class='txt'>{body}</div></div>")
    css = """body{margin:0;background:#2b2118;font-family:'Noto Serif Tamil','Noto Sans Tamil','Latha',serif;color:#3a2a14}
.wrap{max-width:1300px;margin:0 auto;padding:18px 10px}.head{color:#e9d6a4;font-size:14px;line-height:1.6}.head b{font-size:18px}
.bar{position:sticky;top:0;z-index:2;background:#2b2118;padding:8px 0}button{background:#e9d6a4;border:0;border-radius:6px;padding:6px 12px;margin-right:6px;font:inherit;cursor:pointer}button.on{background:#b98b3a;color:#fff}
.board{background:linear-gradient(90deg,#5a3b1e,#7a5230,#5a3b1e);color:#f0dfb8;border-radius:10px;padding:16px 24px;margin:12px 0;box-shadow:0 2px 8px #000;font-size:14px;line-height:1.7}
.leaf{position:relative;background:linear-gradient(180deg,#e9d6a4,#dcc48a 50%,#e9d6a4);border-radius:14px/40px;margin:0 0 12px;padding:10px 120px 10px 70px;box-shadow:0 2px 6px rgba(0,0,0,.5)}
.hole{position:absolute;top:50%;width:13px;height:13px;margin-top:-6px;border-radius:50%;background:#2b2118}.hole.l{left:30%}.hole.r{right:30%}
.mg{position:absolute;top:10px;font-size:12px;opacity:.8;writing-mode:vertical-rl}.mg.L{left:16px}.mg.R{right:14px;max-height:90%}
.ln{font-size:15.5px;line-height:1.85;white-space:nowrap;overflow-x:auto}.t{color:#cdbb92;font-size:12px;margin-top:10px}"""
    js = """function md(v){document.querySelectorAll('.ln').forEach(function(e){e.textContent=e.getAttribute(v?'data-v':'data-o')});
document.getElementById('b0').className=v?'':'on';document.getElementById('b1').className=v?'on':''}"""
    kc = kaichaathu(sha["src"], max(by))
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{NOOL} — மூலம், ஓலைச்சுவடிப் பதிப்பு</title><style>{css}</style></head><body><div class='wrap'>"
            "<div class='head'><b>செந்தமிழ் மரபு — மூலம், ஓலைச்சுவடிப் பதிப்பு</b><br>உரியவரின் «ஓலைச்சுவடி விதிகள்» படி: ஏடு, அ / ஆ பக்கம், இடது ஓரம் ஏட்டெண், வலது ஓரம் தலைப்பு; "
            "அடி பிரிக்காத தொடர் எழுத்து; நூற்பா முடிவில் தமிழ் எண். «ஓலை» = உள்ளபடியே (புள்ளி இல்லை, எ/ஏ, ஒ/ஓ ஒன்று); «வாசிப்பு» = தீர்மானம் (எழு. 15, 16).</div>"
            "<div class='board'><b>மேல் சட்டம்</b><br>உ <span style='opacity:.7'>(படியெழுதியோர் துணைத் தொடர் — மூலம் அல்ல)</span><br>" + NOOL + " — மூலம் · 1602 நூற்பா</div>"
            "<div class='bar'><button id='b0' class='on' onclick='md(0)'>ஓலை (உள்ளபடியே)</button><button id='b1' onclick='md(1)'>வாசிப்பு</button></div>"
            + "".join(leaves)
            + "<div class='board'><b>கீழ் சட்டம் — கைச்சாத்து</b><br>" + html.escape(kc).replace("\n", "<br>").replace("# ", "") + "</div>"
            + "<div class='t'>" + "".join(("✓ " if ok else "✗ ") + html.escape(n) + "<br>" for n, ok in T)
            + f"<br>SHA-256 (moolam_ola.jsonl): {sha['ola']}</div></div><script>{js}</script></body></html>")


def main():
    S, recs = build(); T = tests(S, recs)
    os.makedirs(OUT, exist_ok=True)
    src = "".join(json.dumps([r["id"], unicodedata.normalize("NFC", r["moolam"])], ensure_ascii=False) for r in S)
    sha = {"src": hashlib.sha256(src.encode()).hexdigest()}
    jl = "\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n"
    sha["ola"] = hashlib.sha256(jl.encode()).hexdigest()
    n_edu = recs[-1]["edu"]
    files = {"moolam_ola.jsonl": jl, "கைச்சாத்து.md": kaichaathu(sha["src"], n_edu),
             "moolam_olai_README.md": README.format(nool=NOOL, pv=PAKKA_VARI, ve=VARI_EZHUTHU),
             "moolam_olai.txt": "\n".join(f"{r['edu']}{r['pakkam']}{r['vari']}\t{r['olai']}" for r in recs) + "\n",
             "moolam_olai.html": page(recs, T, sha)}
    for f, c in files.items(): open(os.path.join(OUT, f), "w", encoding="utf-8").write(c)
    sums = "".join(f"{hashlib.sha256(files[f].encode()).hexdigest()}  {f}\n" for f in sorted(files))
    open(os.path.join(OUT, "moolam_olai_SHA256SUMS"), "w", encoding="utf-8").write(sums)
    for n, ok in T: print("நிறுவு" if ok else "மறு", n)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | ஏடு {n_edu} | வரி {len(recs)} | SHA {sha['ola'][:12]}")


if __name__ == "__main__":
    main()
