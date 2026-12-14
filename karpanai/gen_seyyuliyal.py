import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]
"""செய்யுளியல் (ஓத்து 8, இயல்பு) / மரபியல் (ஓத்து 9: `python3 gen_seyyuliyal.py 9`) — முழு நூற்பா, காண்டிகை (பொருள், ஏது), உரை (இயைபு, வகை, துணிவு), உத்தி — ஒப்பீடு → docs/SEYYULIYAL_OPPEEDU.md
எல்லாம் களஞ்சியத் தரவிலிருந்தே (senthamil_marabu.sutras(), sources/urai_live.json); புதிதாக எழுதிய பொருள் இல்லை."""
import os, json, re, collections, unicodedata
import senthamil_marabu as sm

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = {r["id"]: r for r in sm.sutras()}
OTHU = {"8": ("செய்யுளியல்", "SEYYULIYAL_OPPEEDU.md"), "9": ("மரபியல்", "MARABIYAL_OPPEEDU.md")}
ON = _s.argv[1] if len(_s.argv) > 1 else "8"
PEYAR, KOPPU = OTHU[ON]
SEY = [r for r in sm.sutras() if r["id"].startswith("porul.") and str(r["othu"]) == ON]
LO, HI = int(SEY[0]["id"].split(".")[1]), int(SEY[-1]["id"].split(".")[1])
UL = json.load(open(os.path.join(R, "sources", "urai_live.json"), encoding="utf-8"))
NUM = lambda sid: int(sid.split(".")[1])
AB = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}
lab = lambda sid: f"{AB[sid.split('.')[0]]} {sid.split('.')[1]}"


def checks(r):
    """நூற்பா ஒன்றுக்கு ஒப்பீட்டுச் சோதனைகள்: (பெயர், சரி?, குறிப்பு)"""
    k, u = r.get("kaandigai") or {}, r.get("urai") or {}
    out = []
    th = u.get("thunivu")
    out.append(("காண்டிகை நிலை ↔ உரைத் துணிவு", th is None or r["nilai"] in th, f"{r['nilai']} / {th or '—'}"))
    bad = [x for x in u.get("iyaipu", []) if x not in ALL]
    out.append(("உரை இயைபு நூற்பாக்கள் நூலில் உள்ளன", not bad, ", ".join(bad) or "எல்லாம் உள"))
    # உரை உரையில் சுட்டும் எண்கள் இயைபுப் பட்டியலிலும் உள்ளனவா (அந்த ஓத்தின் வரம்புக்குள்; «இயைபு (649)» தலைப்பு எண் நீங்கலாக)
    txt = u.get("text", ""); iy = {NUM(x) for x in u.get("iyaipu", []) if x.startswith("porul.")}
    nums = {int(n) for n in re.findall(r"(?<![\d.])(\d{3})(?![\d])", re.sub(r"இயைபு \(649\)", "", txt)) if LO <= int(n) <= HI}
    miss = sorted(nums - iy - {NUM(r["id"])})
    out.append(("உரையில் சுட்டிய எண் ⊂ இயைபு", not miss, ", ".join(map(str, miss)) or "ஒத்தன"))
    out.append(("காண்டிகை ஏது உண்டு", bool(k.get("ethu")), "உண்டு" if k.get("ethu") else "இல்லை"))
    out.append(("உத்தி குறிப்பு (தகவல்)", True, str(len(r.get("utthi") or []))))
    if r["id"] in UL:
        lt = UL[r["id"]] if isinstance(UL[r["id"]], str) else json.dumps(UL[r["id"]], ensure_ascii=False)
        nz = lambda x: re.sub(r"\s+", " ", re.sub(r"^\s*இயைபு \(649\):\s*(பொருள்\.\s*[\d,\s]+\s*[·—]\s*)?", "", x.strip()))
        A, B = nz(txt), nz(lt)
        same = A in B or B in A or A[:150] == B[:150]
        out.append(("urai_live உரை = பதிவு உரை (இயைபுத் தலைப்பு நீங்கலாக)", same, "ஒன்று" if same else "வேறுபடும்"))
    return out


def main():
    rows, tot = [], collections.Counter()
    body = []
    for r in SEY:
        k, u = r.get("kaandigai") or {}, r.get("urai") or {}
        ch = checks(r); bad = [c for c in ch if not c[1]]
        for c in ch: tot[(c[0], c[1])] += 1
        rows.append((r["id"], r["nilai"], u.get("vagai", "—"), len(u.get("iyaipu", [])), len(r.get("utthi") or []), "✓" if not bad else "⚠ " + "; ".join(c[0] for c in bad)))
        mo = unicodedata.normalize("NFC", r["moolam"]).split("\n")
        body += [f"### {lab(r['id'])}", "", "```", *mo, "```", "",
                 f"**நிலை:** {r['nilai']} · **உரை வகை:** {u.get('vagai', '—')} · **துணிவு:** {u.get('thunivu', '—')}", ""]
        if k.get("porul"): body += [f"**காண்டிகை (பொருள்):** {k['porul'].strip()}", ""]
        if k.get("ethu"): body += [f"**ஏது:** {k['ethu'].strip()}", ""]
        ex = k.get("eduthukkaattu") or []
        if ex: body += ["**எடுத்துக்காட்டு:** " + " · ".join(f"«{e.get('text', '')}» ({lab(e['from']) if e.get('from') in ALL else e.get('from', '')})" for e in ex), ""]
        if u.get("text"): body += [f"**உரை:** {u['text'].strip()}", ""]
        if u.get("iyaipu"): body += ["**இயைபு:** " + ", ".join(lab(x) for x in u["iyaipu"] if x in ALL), ""]
        if r.get("utthi"): body += ["**உத்தி:** " + " · ".join(f"{t.get('peyar')} («{t.get('saanru', '')}»)" for t in r["utthi"]), ""]
        body += ["| ஒப்பீடு | முடிவு | குறிப்பு |", "|---|---|---|"] + [f"| {c[0]} | {'✓' if c[1] else '⚠'} | {c[2]} |" for c in ch] + [""]
    nil = collections.Counter(r["nilai"] for r in SEY)
    vag = collections.Counter((r.get("urai") or {}).get("vagai", "—") for r in SEY)
    ut = collections.Counter(t.get("peyar") for r in SEY for t in (r.get("utthi") or []))
    lines = sum(len(r["moolam"].split("\n")) for r in SEY)
    H = [f"# {PEYAR} — முழு நூற்பா, காண்டிகை, உரை ஒப்பீடு", "",
         "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic). அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.", "",
         f"பொருளதிகாரம், ஓத்து {ON} — பொருள். {LO}–{HI}: **{len(SEY)} நூற்பா, {lines} அடி**. மூலம், காண்டிகை, ஏது, எடுத்துக்காட்டு, உரை, இயைபு, உத்தி எல்லாம் களஞ்சியத் தரவிலிருந்தே (`karpanai/gen_seyyuliyal.py {ON}`). ஒப்பீடு: காண்டிகை ↔ உரை, இயைபு ↔ நூல், உரை ↔ urai_live.", "",
         "## சுருக்கம்", "",
         "| அளவு | எண்ணிக்கை |", "|---|---|",
         *[f"| நிலை: {a} | {b} |" for a, b in nil.most_common()],
         *[f"| உரை வகை: {a} | {b} |" for a, b in vag.most_common()],
         f"| urai_live-இலும் உரை உள்ளவை | {sum(1 for r in SEY if r['id'] in UL)} |", "",
         "### ஒப்பீட்டுச் சோதனை முடிவு", "", "| சோதனை | ✓ | ⚠ |", "|---|---|---|"]
    names = list(dict.fromkeys(n for n, _ in tot))
    H += [f"| {n} | {tot[(n, True)]} | {tot[(n, False)]} |" for n in names] + [""]
    H += ["### உத்தி (அதிகம் வந்தவை)", "", "| உத்தி | நூற்பா |", "|---|---|"] + [f"| {a} | {b} |" for a, b in ut.most_common(12)] + [""]
    warn = [x for x in rows if x[5] != "✓"]
    H += [f"### ⚠ கவனிக்க வேண்டியவை ({len(warn)})", "", "| நூற்பா | நிலை | உரை வகை | இயைபு | உத்தி | குறிப்பு |", "|---|---|---|---|---|---|"]
    H += [f"| {lab(a)} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in warn] + ["", "## நூற்பா வாரியாக", ""]
    out = os.path.join(R, "docs", KOPPU)
    open(out, "w", encoding="utf-8").write("\n".join(H + body) + "\n")
    print(len(SEY), "நூற்பா;", lines, "அடி; ⚠", len(warn)); [print(" ", n, tot[(n, True)], tot[(n, False)]) for n in names]


if __name__ == "__main__":
    main()
