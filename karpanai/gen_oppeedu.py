import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]
"""ஓத்து வாரி ஒப்பீடு: முழு நூற்பா, காண்டிகை (பொருள், ஏது), உரை (இயைபு, வகை, துணிவு), உத்தி → docs/oppeedu/*.md. `python3 gen_oppeedu.py` = 27 ஓத்தும்; `python3 gen_oppeedu.py porul 8` = ஒன்று.
எல்லாம் களஞ்சியத் தரவிலிருந்தே (senthamil_marabu.sutras(), sources/urai_live.json); புதிதாக எழுதிய பொருள் இல்லை."""
import os, json, re, collections, unicodedata
import senthamil_marabu as sm

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = {r["id"]: r for r in sm.sutras()}
PADAL = {"ezhu": "ezhuthu", "sol": "sol", "porul": "porul"}
ON_ = json.load(open(os.path.join(R, "sources", "othu_names.json"), encoding="utf-8"))
UL = json.load(open(os.path.join(R, "sources", "urai_live.json"), encoding="utf-8"))
NUM = lambda sid: int(sid.split(".")[1])
AB = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}
CUR = {}
lab = lambda sid: f"{AB[sid.split('.')[0]]} {sid.split('.')[1]}"


def checks(r):
    """நூற்பா ஒன்றுக்கு ஒப்பீட்டுச் சோதனைகள்: (பெயர், சரி?, குறிப்பு)"""
    k, u = r.get("kaandigai") or {}, r.get("urai") or {}
    out = []
    th = u.get("thunivu")
    out.append(("காண்டிகை நிலை ↔ உரைத் துணிவு", th is None or r["nilai"] in th, f"{r['nilai']} / {th or '—'}"))
    bad = [x for x in u.get("iyaipu", []) if x not in ALL]
    out.append(("உரை இயைபு நூற்பாக்கள் நூலில் உள்ளன", not bad, ", ".join(bad) or "எல்லாம் உள"))
    # உரை «எழு./சொல்./பொருள். N» எனச் சுட்டும் அதே ஓத்து எண்கள் இயைபுப் பட்டியலிலும் உள்ளனவா
    txt = u.get("text", ""); iy = {NUM(x) for x in u.get("iyaipu", []) if x.startswith(CUR["p"] + ".")}
    ab = re.escape(AB[CUR["p"]])
    nums = {int(n) for m in re.finditer(ab + r"\s*(\d+(?:\s*[,–-]\s*\d+)*)", txt) for n in re.findall(r"\d+", m.group(1))
            if CUR["lo"] <= int(n) <= CUR["hi"]}
    miss = sorted(nums - iy - {NUM(r["id"])})
    out.append(("உரையில் சுட்டிய எண் ⊂ இயைபு", not miss, ", ".join(map(str, miss)) or "ஒத்தன"))
    out.append(("காண்டிகை ஏது உண்டு", bool(k.get("ethu")), "உண்டு" if k.get("ethu") else "இல்லை"))
    out.append(("உத்தி குறிப்பு (தகவல்)", True, str(len(r.get("utthi") or []))))
    if r["id"] in UL:
        lt = UL[r["id"]] if isinstance(UL[r["id"]], str) else json.dumps(UL[r["id"]], ensure_ascii=False)
        nz = lambda x: re.sub(r"\s+", " ", re.sub(r"^\s*இயைபு \(649\):\s*((?:எழு|சொல்|பொருள்)\.\s*[\d,\s]+\s*[·—]\s*)?", "", x.strip()))
        A, B = nz(txt), nz(lt)
        same = A in B or B in A or A[:150] == B[:150]
        out.append(("urai_live உரை = பதிவு உரை (இயைபுத் தலைப்பு நீங்கலாக)", same, "ஒன்று" if same else "வேறுபடும்"))
    return out


def main(p, on):
    SEY = [r for r in sm.sutras() if r["id"].startswith(p + ".") and str(r["othu"]) == on]
    LO, HI = NUM(SEY[0]["id"]), NUM(SEY[-1]["id"])
    CUR.update(p=p, lo=LO, hi=HI)
    ADH, PEYAR = ON_[PADAL[p]]["_"], ON_[PADAL[p]][on]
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
         f"{ADH}, ஓத்து {on} — {AB[p]} {LO}–{HI}: **{len(SEY)} நூற்பா, {lines} அடி**. மூலம், காண்டிகை, ஏது, எடுத்துக்காட்டு, உரை, இயைபு, உத்தி எல்லாம் களஞ்சியத் தரவிலிருந்தே (`karpanai/gen_oppeedu.py {p} {on}`). ஒப்பீடு: காண்டிகை ↔ உரை, இயைபு ↔ நூல், உரை ↔ urai_live.", "",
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
    out = os.path.join(R, "docs", "oppeedu", f"{PADAL[p]}-{int(on):02d}-{PEYAR.replace(' ', '_')}.md")
    open(out, "w", encoding="utf-8").write("\n".join(H + body) + "\n")
    return dict(p=p, on=on, adh=ADH, peyar=PEYAR, lo=LO, hi=HI, n=len(SEY), lines=lines, warn=len(warn), tot=tot, names=names, nil=nil, f=os.path.basename(out))


def index(res):
    names = res[0]["names"]
    L = ["# ஓத்து வாரி ஒப்பீடு — முழு நூற்பா, காண்டிகை, உரை", "",
         "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic). அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.", "",
         f"மூன்று அதிகாரம், 27 ஓத்து, **{sum(x['n'] for x in res)} நூற்பா, {sum(x['lines'] for x in res)} அடி**. ஒவ்வொரு ஓத்துக்கும் தனிக் கோப்பு (`karpanai/gen_oppeedu.py`).", "",
         "| அதிகாரம் | ஓத்து | நூற்பா | எண் | அடி | நேரடி | ஒருதலை அன்மை | நூலில் இல்லை | " + " | ".join(f"⚠ {n}" for n in names if "தகவல்" not in n) + " | கோப்பு |",
         "|" + "---|" * (8 + sum(1 for n in names if "தகவல்" not in n) + 1)]
    for x in res:
        L.append(f"| {x['adh']} | {x['on']}. {x['peyar']} | {AB[x['p']]} {x['lo']}–{x['hi']} | {x['n']} | {x['lines']} | {x['nil'].get('நூலில் நேரடியாக', 0)} | {x['nil'].get('ஒருதலை அன்மை', 0)} | {x['nil'].get('நூலில் இல்லை', 0)} | "
                 + " | ".join(str(x['tot'][(n, False)]) for n in names if "தகவல்" not in n) + f" | [{x['f']}]({x['f']}) |")
    T = lambda n, ok: sum(x["tot"][(n, ok)] for x in res)
    L += ["", "## மொத்தம்", "", "| சோதனை | ✓ | ⚠ |", "|---|---|---|"] + [f"| {n} | {T(n, True)} | {T(n, False)} |" for n in names]
    open(os.path.join(R, "docs", "oppeedu", "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    a = _s.argv[1:]
    jobs = [(a[0], a[1])] if len(a) == 2 else [(p, str(o)) for p in ("ezhu", "sol", "porul") for o in range(1, 10)]
    res = []
    for p, on in jobs:
        x = main(p, on); res.append(x)
        print(f"{x['adh']} {on}. {x['peyar']}: {x['n']} நூற்பா, {x['lines']} அடி, ⚠ {x['warn']}")
    if len(jobs) == 27: index(res)
