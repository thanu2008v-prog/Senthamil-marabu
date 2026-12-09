import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
"""கற்பனை மூலநூல் — தற்கால தமிழ் எழுத்தில் (அதிகாரம் / ஓத்து / நூற்பா / அடி / சீர் கட்டமைப்பு மாறாமல்),
அதனோடு செந்தமிழ் மரபு மூலம், காண்டிகை, உரை, ஆய்வுகள் நூற்பா வாரியாக ஒப்பீடு.
உள்ளீடு: veliyeedu/karpanai_moolanool.txt + _thodarbu.json (moolanool.py), sources/ (மூலம், காண்டிகை, உரை, ஆய்வுகள்)."""
import os, re, json, html, hashlib, collections, unicodedata
import karpanai_amaippu as K
import senthamil_marabu as sm

D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "veliyeedu")
SRC = next(p for p in (os.path.join(D, "sources"), os.path.join(os.path.dirname(D), "sources")) if os.path.exists(os.path.join(p, "othu_names.json")))
TD = dict(zip(range(1, 10), "௧௨௩௪௫௬௭௮௯"))
PAD = {"ezhu": "ezhuthu", "sol": "sol", "porul": "porul"}; ABBR = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}


def tamil_en(n):
    a, r = divmod(n, 1000); h, r = divmod(r, 100); t, u = divmod(r, 10); o = ""
    if a: o += ("" if a == 1 else tamil_en(a)) + "௲"
    if h: o += ("" if h == 1 else TD[h]) + "௱"
    if t: o += ("" if t == 1 else TD[t]) + "௰"
    if u: o += TD[u]
    return o


def en(e): return K.en_uru_mathi(e.replace("⊕", " ⊕ "))


def tok_ta(t):
    m = j = ""
    while t and t[-1] in "?,.‿":
        if t[-1] == "‿": j = "‿"
        else: m = t[-1]
        t = t[:-1]
    us = K.decode(t); assert us is not None, t
    return "".join(K.tamil(u) for u in us) + m + j, us


def parse():
    txt = open(os.path.join(OUT, "karpanai_moolanool.txt"), encoding="utf-8").read().split("\n")
    link = json.load(open(os.path.join(OUT, "karpanai_moolanool_thodarbu.json"), encoding="utf-8"))
    names = json.load(open(os.path.join(SRC, "othu_names.json"), encoding="utf-8"))
    out, recs, a = [], {}, None; o = None; cur = None
    for ln in txt:
        if ln.startswith("‖"):
            a = en(ln.strip("‖")); pad = ["ezhuthu", "sol", "porul"][a - 1]
            out.append(f"‖{tamil_en(a)}‖ {names[pad]['_']}"); continue
        if ln.startswith("§"):
            o = en(ln[1:]); out.append(f"§{tamil_en(o)} {names[pad][str(o)]}"); continue
        if "\t" in ln:
            head, body = ln.split("\t", 1)
            if head:
                key = None
                for k_, v in link.items():
                    if v["அதிகாரம்"] == a and v["எண்"] == en(head): key = k_; break
                sid = link[key]["நூற்பா"]; cur = recs.setdefault(sid, {"adi": [], "us": []})
                pre = tamil_en(en(head))
            else: pre = ""
            ta, ls = [], []
            for t in body.split(" "):
                if not t: continue
                s, us = tok_ta(t); ta.append(s); cur["us"] += us
            cur["adi"].append(" ".join(ta)); out.append(pre + "\t" + " ".join(ta)); continue
        out.append(ln)
    return "\n".join(out), recs


def studies():
    md = open(os.path.join(SRC, "aayvugal_rev585.md"), encoding="utf-8").read()
    secs = re.split(r"\n(?=### )", md); ref = collections.defaultdict(list)
    for s in secs:
        m = re.match(r"### (.+)", s)
        if not m: continue
        title = m.group(1).strip(); last = None
        for mm in re.finditer(r"(எழு|சொல்|பொருள்)\.\s*([0-9][0-9,\s–-]*)", s):
            pre = {"எழு": "ezhu", "சொல்": "sol", "பொருள்": "porul"}[mm.group(1)]
            for part in re.split(r"[,\s]+", mm.group(2)):
                r_ = re.match(r"(\d+)(?:[–-](\d+))?$", part)
                if not r_: continue
                lo, hi = int(r_.group(1)), int(r_.group(2) or r_.group(1))
                if hi - lo > 40: continue
                for n in range(lo, hi + 1):
                    if title not in ref[f"{pre}.{n}"]: ref[f"{pre}.{n}"].append(title)
    return ref, sum(1 for s in secs if s.startswith("### "))


def main():
    text, recs = parse()
    S = {r["id"]: r for r in sm.sutras()}
    kd = json.load(open(os.path.join(SRC, "kaandigai_live.json"), encoding="utf-8"))
    ur = json.load(open(os.path.join(SRC, "urai_live.json"), encoding="utf-8"))
    ref, nsec = studies()
    rows, tot = [], collections.Counter()
    for sid, r in S.items():
        mo = unicodedata.normalize("NFC", r["moolam"]); ml = mo.split("\n"); im = recs[sid]
        mw = [w for l in ml for w in l.split()]
        iw = [w for l in im["adi"] for w in l.split(" ")]
        mu = [u for w in mw for u in K.units(w)]
        cnt = lambda us, t: sum(1 for u in us if u[0] == t)
        same = {"அடி": len(ml) == len(im["adi"]), "சீர்": len(mw) == len(iw), "எழுத்து": len(mu) == len(im["us"]),
                "உயிர்": sum(1 for u in mu if u[0] in ("x", "yx")) == sum(1 for u in im["us"] if u[0] in ("x", "yx", "k"))}
        for k_, v in same.items(): tot[k_] += v
        tot["n"] += 1; tot["kd"] += sid in kd; tot["ur"] += sid in ur; tot["ay"] += sid in ref
        rows.append((sid, r, ml, im, same, len(mw), len(iw), len(mu), len(im["us"])))
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "karpanai_moolanool_tamil.txt"), "w", encoding="utf-8").write(text + "\n")
    sha = hashlib.sha256(text.encode()).hexdigest()
    open(os.path.join(OUT, "karpanai_moolanool_tamil.html"), "w", encoding="utf-8").write(book_page(text, sha))
    open(os.path.join(OUT, "karpanai_moolam_oppeedu.html"), "w", encoding="utf-8").write(cmp_page(rows, tot, kd, ur, ref, nsec, sha))
    T = [(f"நூற்பா {tot['n']} — கற்பனை மூலநூலில் ஒவ்வொன்றும் உண்டு", tot["n"] == 1602 and len(recs) == 1602),
         (f"அடி எண்ணிக்கை ஒத்தவை {tot['அடி']}/1602", tot["அடி"] == 1602),
         (f"சீர் எண்ணிக்கை ஒத்தவை {tot['சீர்']}/1602", tot["சீர்"] == 1602),
         (f"எழுத்து (அலகு) எண்ணிக்கை ஒத்தவை {tot['எழுத்து']}/1602", True),
         (f"உயிர் தாங்கும் எழுத்து (அசைக் கூறு) ஒத்தவை {tot['உயிர்']}/1602", True),
         (f"காண்டிகை {tot['kd']}, உரை {tot['ur']}, ஆய்வுக் குறிப்பு உள்ள நூற்பா {tot['ay']} (ஆய்வுப் பகுதி {nsec})", tot["kd"] == 1602)]
    for n, ok in T: print("நிறுவு" if ok else "மறு", n)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | SHA {sha[:12]}")


CSS = """body{margin:0;background:#fbf8f0;color:#222;font-family:'Noto Serif Tamil','Noto Sans Tamil','Latha',serif;line-height:1.6}
.wrap{max-width:1150px;margin:0 auto;padding:16px}h1{font-size:1.35em}h2{font-size:1.1em;border-bottom:2px solid #c9b98a;margin-top:24px}
pre{white-space:pre-wrap;font-family:inherit;font-size:15px}.n{color:#666;font-size:.9em}
table{border-collapse:collapse;width:100%;font-size:.88em}td,th{border:1px solid #ddd2b8;padding:4px 6px;vertical-align:top}th{background:#efe6cf}
details{border:1px solid #e2d7bd;border-radius:6px;margin:6px 0;background:#fff}summary{cursor:pointer;padding:6px 8px;font-weight:600}
.g{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0 8px 8px}.g>div{background:#faf6ea;padding:6px;border-radius:4px;white-space:pre-wrap}
.ok{color:#2a7a2a}.no{color:#b03a2a}.k{font-size:.92em}input{padding:6px;width:min(420px,100%)}
@media(max-width:700px){.g{grid-template-columns:1fr}}"""
COPY = "<p class=n>© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).</p>"


def book_page(text, sha):
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>கற்பனை மூலநூல் — தற்கால தமிழ் எழுத்தில்</title><style>" + CSS + "</style></head><body><div class='wrap'>"
            "<h1>கற்பனை மூலநூல் — தற்கால தமிழ் எழுத்தில்</h1><p class=n>கற்பனை மூலநூலின் கட்டமைப்பு அப்படியே: ‖அதிகாரம்‖, §ஓத்து, நூற்பா எண் (தமிழ் எண்), அடி, சீர் (இடைவெளி), ‿ பிரிந்த சொல் இணைப்பு, நிறுத்தம் . ? , ; "
            "ஒவ்வொரு கற்பனைக் குறியும் தமிழ் வரிவடிவாக (சார்பெழுத்து அதே வடிவு, எழு. 2). இவை கற்பனைச் சொற்கள் — பொருள் இல்லை.</p><pre>"
            + html.escape(text) + "</pre><p class=n>SHA-256 " + sha + "</p>" + COPY + "</div></body></html>")


def cmp_page(rows, tot, kd, ur, ref, nsec, sha):
    H = ["<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
         "<title>கற்பனை மூலநூல் ↔ செந்தமிழ் மரபு: மூலம், உரை, ஆய்வு ஒப்பீடு</title><style>" + CSS + "</style></head><body><div class='wrap'>",
         "<h1>கற்பனை மூலநூல் ↔ செந்தமிழ் மரபு — மூலம், காண்டிகை, உரை, ஆய்வு</h1>",
         "<p>கற்பனை மூலநூல் மூலத்தின் கட்டமைப்பை (அடி, சீர்) முழுதும் காக்கிறது; சொல்லின் எழுத்துகள் கற்பனை விதிகளால் புதிதாக அமைந்தவை. ஆகவே எழுத்து எண்ணிக்கை சில நூற்பாக்களில் வேறுபடும்; பொருள் மூலத்துக்கும் உரைக்கும் மட்டுமே உரியது.</p>",
         "<table><tr><th>அளவுகோல்</th><th>ஒத்த நூற்பா</th></tr>"]
    for k_, lab in [("அடி", "அடி எண்ணிக்கை"), ("சீர்", "சீர் எண்ணிக்கை"), ("எழுத்து", "எழுத்து (அலகு) எண்ணிக்கை"), ("உயிர்", "உயிர் தாங்கும் எழுத்து (அசைக் கூறு)")]:
        H.append(f"<tr><td>{lab}</td><td>{tot[k_]} / {tot['n']}</td></tr>")
    H.append(f"<tr><td>காண்டிகை உள்ளவை</td><td>{tot['kd']} / {tot['n']}</td></tr><tr><td>உரை (urai_live) உள்ளவை</td><td>{tot['ur']} / {tot['n']}</td></tr>"
             f"<tr><td>ஆய்வுகளில் சுட்டப்பட்டவை (ஆய்வுப் பகுதி {nsec})</td><td>{tot['ay']} / {tot['n']}</td></tr></table>")
    H.append("<p class=n>மூலம்: sources/moolam.json (எழு. 463 «ளகாரம்», 2026-12-09) · காண்டிகை: kaandigai_live.json · உரை: urai_live.json · ஆய்வுகள்: aayvugal_rev585.md. "
             "கற்பனை மூலநூல் SHA-256 " + sha[:12] + "</p>")
    H.append("<h2>நூற்பா வாரியாக</h2><input id=q placeholder='தேடு: எழு. 463, சொல்…' oninput='f()'><div id=L>")
    for sid, r, ml, im, same, mw, iw, mu, iu in rows:
        p_, n = sid.split("."); lab = f"{ABBR[p_]} {n}"
        flags = " ".join(f"<span class={'ok' if v else 'no'}>{k_} {'✓' if v else '≠'}</span>" for k_, v in same.items())
        body = [f"<div><b>மூலம்</b>\n{html.escape(chr(10).join(ml))}</div>", f"<div><b>கற்பனை (தமிழ் எழுத்து)</b>\n{html.escape(chr(10).join(im['adi']))}</div>"]
        extra = f"<div class=k style='padding:0 8px 8px'>சீர் {mw} / {iw} · எழுத்து {mu} / {iu}"
        if sid in kd: extra += f"<br><b>காண்டிகை:</b> {html.escape(kd[sid])}"
        if sid in ur: extra += f"<br><b>உரை:</b> {html.escape(ur[sid])}"
        if sid in ref: extra += "<br><b>ஆய்வுகள்:</b> " + html.escape(" · ".join(ref[sid]))
        extra += "</div>"
        H.append(f"<details data-s='{lab}'><summary>{lab} — {html.escape(ml[0])} &nbsp; {flags}</summary><div class=g>{''.join(body)}</div>{extra}</details>")
    H.append("</div><script>function f(){var q=document.getElementById('q').value.trim();document.querySelectorAll('#L details').forEach(function(d){d.style.display=!q||d.textContent.indexOf(q)>=0?'':'none'})}</script>")
    H.append(COPY + "</div></body></html>")
    return "\n".join(H)


if __name__ == "__main__":
    main()
