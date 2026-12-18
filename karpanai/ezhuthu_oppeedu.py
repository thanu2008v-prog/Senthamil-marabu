import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# கற்பனை எழுத்து ↔ தற்போதைய தமிழ் எழுத்து — எல்லா வழியிலும் ஒப்பீட்டு அட்டவணை (261).
# வழிகள்: கற்பனைக் குறி · உரு · தமிழ் எழுத்து · Unicode · வகை · மாத்திரை (நூல்) · பிறப்பு (நூல் 83–101) · IPA (தற்கால ஒலியியல்)
#         · மொழிமுதல் / ஈறு · எண்ணிக்கை (மூல நூல் / பிரதி வழி / விதி வழி) · வேறுபாட்டுக் குறிப்பு.
import collections, csv, html, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
import karpanai_ezhuthu as KE
import senthamil_marabu as sm
import vidhi_moolanool as V

OUT = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
# தற்கால ஒலியன் (en.wikipedia «Tamil phonology», 2026-12): உயிர், மெய்
XA_ORDER = "அஆஇஈஉஊஎஏஐஒஓஔ"
IPA_T = dict(zip(XA_ORDER, ["ä", "äː", "i", "iː", "u", "uː", "e", "eː", "aɪ̯", "o", "oː", "aʊ̯"]))
IPA_Y = dict(zip("கசடதபறஙஞணநமனயரலவழள", ["k", "t͡ɕ", "ʈ", "t̪", "p", "r", "ŋ", "ɲ", "ɳ", "n̪", "m", "n", "j", "ɾ", "l", "ʋ", "ɻ", "ɭ"]))


def ipa(u):
    t, i, j = u
    v = IPA_T[K.XA[j - 1]] if j else ""
    c = IPA_Y[K.YA[i - 1]] if i else ""
    if t == "x": return v
    if t == "y": return c
    if t == "yx": return c + v
    if t == "k": return c + ("ɯ" if j == 8 else "ɪ̆")
    if t == "m": return "m̆"
    return "—"


def kind(u):
    t, i, j = u
    return {"x": "உயிர்" + (" குறில்" if j in K.KURIL else " நெடில்"), "y": "மெய் " + ("வல்" if i in K.V else "மெல்" if 7 <= i <= 12 else "இடை"),
            "yx": "உயிர்மெய்", "a": "ஆய்தம்", "k": "சார்பு: " + ("குற்றியலுகரம்" if j == 8 else "குற்றியலிகரம்"), "m": "சார்பு: மகரக் குறுக்கம்"}[t]


def note(u):
    t, i, j = u
    n = []
    if t == "k": n.append("தற்கால எழுத்தில் தனி வடிவம் இல்லை — " + ("கு, சு … எனவே எழுதப்படும்; ஒலியில் இதழ் குவியா [ɯ]" if j == 8 else "கி … எனவே எழுதப்படும்"))
    if t == "m": n.append("தற்கால எழுத்தில் தனி வடிவம் இல்லை — ம் எனவே எழுதப்படும்")
    if t == "a": n.append("தற்காலத்தில் பிறமொழி ஒலிக்கும் (ஃப் = f) பயன்படும்; நூலில் சார்பு, அரை மாத்திரை (12, 38)")
    if j == 12 and t == "yx" and not K.mudhal(u): n.append("விதியால் வர இயலாது (60, 63 + ஔ சொல் முதலில்)")
    if j == 7: n.append("ஐ இரு வடிவு: அஇ 2k (54) / அய் 1.5k (56)")
    if t in ("y", "yx") and i in (14, 17): n.append("நூல் 95: ர, ழ ஒரே பிறப்பு; தற்கால IPA: ர ɾ (tap), ழ ɻ (retroflex approximant)")
    if t in ("y", "yx") and i in (6, 12): n.append("ற, ன அணரி நுனிநா (94); தற்கால IPA alveolar")
    return "; ".join(n)


# ── Unicode-இல் உள்ள பிரதி எழுத்துகள் (Tamil U+0B80–0BFF, Tamil Supplement U+11FC0–11FFF) ──
TD = dict(zip(range(1, 10), "௧௨௩௪௫௬௭௮௯")); TB = {10: "௰", 100: "௱", 1000: "௲"}


def tamil_en(n):
    """மரபுத் தமிழ் எண் (Unicode): பெருக்கி முன், அடி பின்; 1 பெருக்கி எழுதப்படாது — என் உரு Π / Ν / Α ↔ ௰ / ௱ / ௲."""
    if n == 0: return ""
    a, r = divmod(n, 1000); h, r = divmod(r, 100); t, u = divmod(r, 10); o = ""
    if a: o += ("" if a == 1 else tamil_en(a)) + "௲"
    if h: o += ("" if h == 1 else TD[h]) + "௱"
    if t: o += ("" if t == 1 else TD[t]) + "௰"
    if u: o += TD[u]
    return o


def tamil_en_mathi(s):
    if "௲" in s:
        l, _, r = s.rpartition("௲") if s.count("௲") > 1 and s.endswith("௲") else s.partition("௲")
        if s.count("௲") > 1 and s.endswith("௲"): return (tamil_en_mathi(l) if l else 1) * 1000
        return (tamil_en_mathi(l) if l else 1) * 1000 + (tamil_en_mathi(r) if r else 0)
    tot = 0
    for b, v in (("௱", 100), ("௰", 10)):
        if b in s: l, _, s = s.partition(b); tot += (int(unicodedata.numeric(l)) if l else 1) * v
    return tot + (int(unicodedata.numeric(s)) if s else 0)


UNI = [("ε₁ … ε₉", "௧ … ௯", "U+0BE7 – U+0BEF", "TAMIL DIGIT ONE … NINE", "நேர் பிரதி"),
       ("Π (10)", "௰", "U+0BF0", "TAMIL NUMBER TEN", "நேர் பிரதி"), ("Ν (100)", "௱", "U+0BF1", "TAMIL NUMBER ONE HUNDRED", "நேர் பிரதி"),
       ("Α (1000)", "௲", "U+0BF2", "TAMIL NUMBER ONE THOUSAND", "நேர் பிரதி"),
       ("· பெருக்கல், ⊕ கூட்டல்", "இடம் (௪௱ = 4 × 100; ௱௮௰ = 100 + 80)", "—", "Unicode-இல் குறி இல்லை; எழுத்து வரிசையே", "அமைப்பு ஒன்றே"),
       ("ẏ புள்ளி (எழு. 15)", "்", "U+0BCD", "TAMIL SIGN VIRAMA", "நேர் பிரதி (புள்ளி)"),
       ("∴ முப்பாற் புள்ளி (எழு. 2)", "ஃ", "U+0B83", "TAMIL SIGN VISARGA", "வடிவம் ஒன்றே; Unicode பெயர் «விசர்க்கம்»"),
       ("x₁₂ / yᵢx₁₂ ஔ", "ௌ = ெ + ௗ", "U+0BCC = U+0BC6 + U+0BD7", "TAMIL AU LENGTH MARK", "Unicode-இல் ஔ இரு கூறு (எ + ள-போல் நீட்சிக் குறி); NFC ஒன்றாக்கும்"),
       ("y̆₁₁, yᵢx̆₃, yᵢx̆₈ சார்பு", "இல்லை", "—", "தனி எழுத்து / குறி Unicode-இல் இல்லை", "பிரதி இல்லை — ம், கி, கு எனவே எழுதப்படும்"),
       ("நூற்பா முடிவு '.'", "𑿿", "U+11FFF", "TAMIL PUNCTUATION END OF TEXT", "பயன்படுத்தக்கூடியது (இப்போது '.')"),
       ("மாத்திரை ½, ¼", "𑿑 / 𑿐", "U+11FD1 / U+11FD0", "TAMIL FRACTION ONE HALF / ONE QUARTER", "அளவுக் குறியாகப் பயன்படுத்தக்கூடியது")]


SIGN_J = {"AA": 2, "I": 3, "II": 4, "U": 8, "UU": 9, "E": 5, "EE": 6, "AI": 7, "O": 10, "OO": 11, "AU": 12}
LET_J = {"A": 1, "AA": 2, "I": 3, "II": 4, "E": 5, "EE": 6, "AI": 7, "U": 8, "UU": 9, "O": 10, "OO": 11, "AU": 12}


def all_unicode():
    """Tamil (U+0B80–0BFF) + Tamil Supplement (U+11FC0–11FFF) — ஒதுக்கப்பட்ட எல்லாக் குறிப்புள்ளிக்கும் என் அமைப்பில் இணை."""
    rows = []
    for rng in (range(0x0B80, 0x0C00), range(0x11FC0, 0x12000)):
        for c in rng:
            ch = chr(c); n = unicodedata.name(ch, None)
            if not n: continue
            m, how = "—", "இணை இல்லை"
            if n.startswith("TAMIL LETTER "):
                k = n[13:]
                if k in LET_J: m, how = K.sym(("x", 0, LET_J[k])), "உயிர் (நேர்)"
                elif ch in K.YA: m, how = K.sym(("yx", K.YA.index(ch) + 1, 1)) + " (ẏ" + K.sym(("y", K.YA.index(ch) + 1, 0))[1:] + " புள்ளியோடு)", "மெய் / அகர உயிர்மெய் (நேர்)"
                else: how = "இணை இல்லை — கிரந்த எழுத்து; நூலின் 30 எழுத்துள் இல்லை (எழு. 1)"
            elif "VOWEL SIGN" in n: m, how = "xⱼ (j = " + str(SIGN_J[n.split("SIGN ")[1]]) + ") உயிர்மெய்யில்", "உயிர்க் குறி (நேர், எழு. 17)"
            elif n == "TAMIL SIGN VIRAMA": m, how = "ẏ (புள்ளி)", "நேர் (எழு. 15)"
            elif n == "TAMIL SIGN VISARGA": m, how = "∴", "நேர் (எழு. 2) — பெயர் வேறு"
            elif n == "TAMIL AU LENGTH MARK": m, how = "x₁₂-இன் கூறு", "ஔ = ெ + ௗ (NFC இணைக்கும்)"
            elif n.startswith("TAMIL DIGIT ") and n != "TAMIL DIGIT ZERO": m, how = "ε" + str(int(unicodedata.numeric(ch))).translate(K.SUBN), "எண் (நேர்)"
            elif n in ("TAMIL NUMBER TEN", "TAMIL NUMBER ONE HUNDRED", "TAMIL NUMBER ONE THOUSAND"): m, how = {"TEN": "Π", "HUNDRED": "Ν", "THOUSAND": "Α"}[n.split()[-1]], "எண் அடி (நேர்)"
            elif n == "TAMIL DIGIT ZERO": how = "இணை இல்லை — என் எண் உருவில் சுழியம் இல்லை (மரபு எண்ணும் அப்படியே)"
            elif n in ("TAMIL FRACTION ONE HALF-1", "TAMIL FRACTION ONE HALF-2"): m, how = "½ மாத்திரை", "அளவுக் குறியாகப் பயன்படுத்தலாம் (மெய், சார்பு — எழு. 11, 12)"
            elif n == "TAMIL FRACTION ONE QUARTER": m, how = "¼ மாத்திரை", "அளவுக் குறியாகப் பயன்படுத்தலாம் (மகரக் குறுக்கம் — எழு. 13)"
            elif n == "TAMIL PUNCTUATION END OF TEXT": m, how = "'.' நூற்பா முடிவு", "பயன்படுத்தலாம் (பொருள். 471)"
            elif n == "TAMIL SIGN ANUSVARA": how = "இணை இல்லை — தமிழ் எழுத்து முறையில் இல்லை"
            elif n == "TAMIL OM": how = "இணை இல்லை — குறியீட்டுச் சொல்"
            elif n.startswith("TAMIL FRACTION"): how = "இணை இல்லை — பின்ன எண் (என் எண் அமைப்பு முழு எண் மட்டும்)"
            else: how = "இணை இல்லை — நாள் / பணம் / அளவை / கணக்குக் குறி"
            rows.append((f"U+{c:04X}", ch, n, m, how))
    return rows


def main():
    S = sm.sutras()
    for r in S: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
    src = collections.Counter(u for r in S for w in r["moolam"].split() for u in K.units(w))
    cp = collections.Counter(u for b in K.generate(S) for a in b["அடி"] for w in a["சீர்"] for u in w)
    _, vb = V.build()
    vd = collections.Counter(u for b in vb for a in b["அடி"] for w in a["சீர்"] for u in w)
    rows = []
    for u in KE.G:
        ta = K.tamil(u)
        p = K.pouthigam(u)
        rows.append({"குறி": K.sym(u), "தமிழ்": ta + (" (குறுகிய)" if u[0] in ("k", "m") else ""), "Unicode": " ".join(f"U+{ord(c):04X}" for c in ta),
                     "வகை": kind(u), "மாத்திரை": f"{K.M(u):g}" + ("/1.5" if u[2] == 7 and u[0] in ("x", "yx") else ""),
                     "பிறப்பு (நூல்)": " · ".join(x for x in (p.get("உறுப்பு", ""), p.get("முயற்சி", ""), p.get("வாய் நிலை", "") if u[0] != "k" else "", p.get("இயக்கம்", ""), p.get("வளி வழி", "")) if x and x != "—"),
                     "IPA (தற்காலம்)": ipa(u), "முதல்": K.mudhal(u) or "—", "ஈறு": K.eeru(u) or "—",
                     "மூல நூல்": src[u], "பிரதி வழி": cp[u], "விதி வழி": vd[u], "குறிப்பு": note(u), "_u": u})
    en_ok = all(tamil_en_mathi(tamil_en(n)) == n == K.en_uru_mathi(K.en_uru(n)) for n in range(1, 100001))
    en_struct = all(tamil_en(n).count("௲") == (1 if n >= 1000 else 0) for n in range(1, 100001))
    AU = all_unicode()
    letters_in_book = {ch for u in KE.G for ch in K.tamil(u)}
    covered = {r[1] for r in AU if r[3] != "—"}
    T0 = [(f"Unicode தமிழ் (U+0B80–0BFF, U+11FC0–11FFF) ஒதுக்கப்பட்ட {len(AU)} குறிப்புள்ளியும் வகைப்படுத்தப்பட்டன; இணை உள்ளவை {sum(r[3] != '—' for r in AU)}",
           len(AU) == len({r[0] for r in AU})),
          ("என் 261 எழுத்தின் தமிழ்ப் பிரதி வரும் ஒவ்வொரு குறிப்புள்ளிக்கும் என் அமைப்பில் இணை உண்டு", letters_in_book <= covered)]
    T = T0 + [("என் எண் உரு ↔ Unicode தமிழ் எண் (௧…௯ ௰ ௱ ௲): 1–100000 எல்லாம் ஒரே மதிப்பு, இரு வழியும் மீள்கிறது", en_ok and en_struct),
         ("261 எழுத்தும் அட்டவணையில், ஒவ்வொன்றும் ஒருமுறை", len(rows) == 261 and len({r["குறி"] for r in rows}) == 261),
         ("247 எழுத்துக்குத் தமிழ் எழுத்து ஒன்றுக்கு ஒன்று (சார்பு 14 தவிர)", len({r["தமிழ்"] for r in rows if r["_u"][0] not in ("k", "m")}) == 247),
         ("சார்பு 14-க்கும் தற்கால எழுத்தில் தனி வடிவம் இல்லை (மூல எழுத்தோடு ஒன்றும்)", all(K.tamil(r["_u"]) in {K.tamil(("yx", r["_u"][1], r["_u"][2])), K.tamil(("y", 11, 0))} for r in rows if r["_u"][0] in ("k", "m"))),
         ("Unicode: ஒவ்வொரு தமிழ் எழுத்தும் NFC வடிவம்", all(unicodedata.normalize("NFC", K.tamil(r["_u"])) == K.tamil(r["_u"]) for r in rows)),
         ("பிரதி வழி, விதி வழி நூலில் வரும் எழுத்தெல்லாம் 261-க்குள்", set(cp) | set(vd) <= set(KE.G))]
    cols = ["குறி", "தமிழ்", "Unicode", "வகை", "மாத்திரை", "பிறப்பு (நூல்)", "IPA (தற்காலம்)", "முதல்", "ஈறு", "மூல நூல்", "பிரதி வழி", "விதி வழி", "குறிப்பு"]
    with open(os.path.join(OUT, "unicode_oppeedu.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["குறிப்புள்ளி", "எழுத்து", "Unicode பெயர்", "என் அமைப்பு", "ஒப்பீடு"]); w.writerows(AU)
    with open(os.path.join(OUT, "karpanai_ezhuthu_oppeedu.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows: w.writerow([r[c] for c in cols])
    body = "".join("<tr><td class='g'>" + KE.G[r["_u"]] + "</td>" + "".join(f"<td>{html.escape(str(r[c]))}</td>" for c in cols) + "</tr>" for r in rows)
    tests = "".join(f"<li>{'நிறுவு' if ok else 'மறு'} — {html.escape(n)}</li>" for n, ok in T)
    page = ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>கற்பனை எழுத்து ↔ தற்கால எழுத்து</title>"
            "<style>body{margin:0;background:#fbf8f1;color:#222;font-family:system-ui,'Noto Sans Tamil',sans-serif}.w{max-width:1400px;margin:0 auto;padding:22px 12px}"
            "h1{font-size:21px}.s{overflow-x:auto}table{border-collapse:collapse;font-size:12.5px}td,th{border-bottom:1px solid #e6ddc8;padding:5px 7px;vertical-align:middle;text-align:left}"
            "th{background:#efe5cf;position:sticky;top:0}td.g svg{width:34px;height:34px}td:nth-child(2){font-family:'Noto Sans Mono',monospace}td:nth-child(3){font-size:17px}"
            ".n{color:#6d5d3d;font-size:12px}</style></head><body><div class='w'><h1>கற்பனை எழுத்து ↔ தற்கால எழுத்து (261)</h1>"
            "<p class='n'>மாத்திரை, பிறப்பு, முதல் / ஈறு: நூல் விதி. IPA: தற்கால ஒலியியல் (en.wikipedia «Tamil phonology»). எண்ணிக்கை: மூல நூல் / பிரதி வழி கற்பனை நூல் / விதி வழி கற்பனை நூல். மூல நூல் எண்ணிக்கையில் சார்பெழுத்து தனியாக இல்லை — தமிழ் எழுத்தில் அவை கு, ம் எனவே எழுதப்படுவதால் மூல எழுத்தோடு எண்ணப்பட்டன.</p>"
            "<h2>Unicode-இல் உள்ள பிரதி எழுத்துகள்</h2><div class='s'><table><tr><th>என் குறி</th><th>Unicode</th><th>குறிப்புள்ளி</th><th>Unicode பெயர்</th><th>ஒப்பீடு</th></tr>"
            + "".join("<tr>" + "".join(f"<td>{html.escape(x)}</td>" for x in row) + "</tr>" for row in UNI)
            + "<tr><td>எ.கா.</td><td colspan='4'>" + " · ".join(f"{n}: {K.en_uru(n)} = {tamil_en(n)}" for n in (14, 483, 1602, 21000, 100000)) + "</td></tr></table></div>"
            "<h2>முழு Unicode (தமிழ் + தமிழ்ப் பின்னிணைப்பு)</h2><div class='s'><table><tr><th>குறிப்புள்ளி</th><th>எழுத்து</th><th>Unicode பெயர்</th><th>என் அமைப்பு</th><th>ஒப்பீடு</th></tr>"
            + "".join("<tr>" + "".join(f"<td>{html.escape(x)}</td>" for x in row) + "</tr>" for row in AU) + "</table></div>"
            "<h2>261 எழுத்து</h2><div class='s'><table><tr><th>உரு</th>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>" + body + "</table></div><h2>நிறுவல்</h2><ul>" + tests + "</ul></div></body></html>")
    open(os.path.join(OUT, "karpanai_ezhuthu_oppeedu.html"), "w", encoding="utf-8").write(page)
    for n, ok in T: print("நிறுவு" if ok else "மறு", n)
    print(f"{sum(ok for _, ok in T)}/{len(T)}")


if __name__ == "__main__":
    main()
