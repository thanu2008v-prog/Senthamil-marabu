import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# கற்பனை நூல் அமைப்பு — ஓலைப் பதிப்பும் பிரதி வழி மூலநூலும், கற்பனை அமைப்பின் கட்டமைப்பில்:
# பிண்டம் → அதிகாரம் (‖εₐ‖) → ஓத்து (§εₒ) → நூற்பா (εₙ) → அடி → சீர் → அசை → எழுத்து; ஓலை → வரி.
# இரண்டு உரைக் கோப்புகளை மட்டும் படிக்கிறது (உருவாக்கியின் தரவு இன்றி).
import collections, hashlib, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
from moolanool_sothanai import parse
from olai_pathippu import odecode

D = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
EN = lambda n: K.en_uru(n).replace(" ", "")


def main():
    mt = open(os.path.join(D, "karpanai_moolanool.txt"), encoding="utf-8").read()
    ot = open(os.path.join(D, "karpanai_nool_olai.txt"), encoding="utf-8").read()
    P = parse(mt)
    # ஓலை: ஒவ்வொரு நூற்பாவும் தொடங்கும் ஓலை / வரி
    start, leaf, line, cur = [], 1, 0, None
    for blk in ot.strip("\n").split("\n\n"):
        for li, ln in enumerate(blk.split("\n"), 1):
            for u in odecode(ln)[0]:
                if cur is None: start.append((leaf, li)); cur = True
                if u[0] == "N": cur = None
        leaf += 1
    olai_units = [u for u in odecode(ot.replace("\n", ""))[0] if u[0] != "N"]
    moola_units = [u for *_, adis in P for ad in adis for t, _, _ in ad for u in K.decode(t)]
    T = [("ஓலைப் பதிப்பின் அலகு வரிசை = பிரதி வழி மூலநூலின் அலகு வரிசை (" + str(len(moola_units)) + ")", olai_units == moola_units),
         ("நூற்பா எண்ணிக்கை இரண்டிலும் 1602; ஓலையில் ஒவ்வொரு நூற்பாவின் தொடக்க இடம் அறியப்பட்டது", len(P) == 1602 and len(start) == 1602)]
    tree = collections.OrderedDict()
    for k, (a, o, n, adis) in enumerate(P):
        units = [u for ad in adis for t, _, _ in ad for u in K.decode(t)]
        vc = [sum(K.vcount(K.decode(t)) for t, _, _ in ad) for ad in adis]
        node = tree.setdefault(a, collections.OrderedDict()).setdefault(o, {"நூற்பா": [], "அடி": 0, "சீர்": 0, "அலகு": 0, "மாத்திரை": 0.0,
                                                                            "அடி வகை": collections.Counter(), "∴": 0, "x̆": 0, "y̆": 0, "ஓலை": []})
        node["நூற்பா"].append(n); node["அடி"] += len(adis); node["சீர்"] += sum(len(ad) for ad in adis); node["அலகு"] += len(units)
        node["மாத்திரை"] += sum(K.M(u) for u in units)
        for v in vc: node["அடி வகை"][K.adi(v)[0]] += 1
        node["∴"] += sum(u[0] == "a" for u in units); node["x̆"] += sum(u[0] == "k" for u in units); node["y̆"] += sum(u[0] == "m" for u in units)
        node["ஓலை"].append(start[k][0])
    tot = collections.Counter()
    for a in tree:
        for o, nd in tree[a].items():
            for key in ("அடி", "சீர்", "அலகு", "∴", "x̆", "y̆"): tot[key] += nd[key]
            tot["மாத்திரை"] += nd["மாத்திரை"]
    T.append((f"அதிகாரம் {len(tree)}, ஓத்து {sum(len(v) for v in tree.values())} (பொருள். 470–474)", len(tree) == 3 and all(len(v) == 9 for v in tree.values())))
    T.append(("அலகு மொத்தம் = மூலநூல் அலகு", tot["அலகு"] == len(moola_units)))
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | அடி {tot['அடி']} | சீர் {tot['சீர்']} | அலகு {tot['அலகு']} | மாத்திரை {tot['மாத்திரை']}")
    # வெளியீடு
    out = {a: {o: {**{k: v for k, v in nd.items() if k not in ("நூற்பா", "அடி வகை", "ஓலை")},
                   "நூற்பா": f"{nd['நூற்பா'][0]} – {nd['நூற்பா'][-1]}", "எண்ணிக்கை": len(nd["நூற்பா"]),
                   "அடி வகை": dict(nd["அடி வகை"]), "ஓலை": f"{EN(min(nd['ஓலை']))} – {EN(max(nd['ஓலை']))}"} for o, nd in v.items()} for a, v in tree.items()}
    json.dump(out, open(os.path.join(D, "karpanai_nool_amaippu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rows = []
    for a, v in tree.items():
        rows.append(f"<tr class='a'><td colspan='11'>‖{html.escape(a)}‖</td></tr>")
        for o, nd in v.items():
            ac = nd["அடி வகை"]
            rows.append("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in (
                "§" + o, f"{nd['நூற்பா'][0]} – {nd['நூற்பா'][-1]}", EN(len(nd["நூற்பா"])), EN(nd["அடி"]), EN(nd["சீர்"]), EN(nd["அலகு"]),
                f"{nd['மாத்திரை']:g}", " ".join(f"{k[:3]} {EN(c)}" for k, c in ac.most_common()), EN(nd["x̆"]) if nd["x̆"] else "—",
                EN(nd["y̆"]) if nd["y̆"] else "—", f"{EN(min(nd['ஓலை']))} – {EN(max(nd['ஓலை']))}")) + "</tr>")
    head = "".join(f"<th>{h}</th>" for h in ("ஓத்து", "நூற்பா", "எண்", "அடி", "சீர்", "அலகு", "மாத்திரை (k)", "அடி வகை", "x̆", "y̆", "ஓலை"))
    tests = "".join(f"<li>{'நிறுவு' if ok else 'மறு'} — {html.escape(n)}</li>" for n, ok in T)
    page = ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>கற்பனை நூல் அமைப்பு</title><style>body{margin:0;background:#faf7f0;color:#222;font-family:system-ui,'Noto Sans Tamil',sans-serif}"
            ".w{max-width:1200px;margin:0 auto;padding:24px 14px}h1{font-size:22px}table{border-collapse:collapse;width:100%;font-size:13px}"
            "td,th{border-bottom:1px solid #e4dccb;padding:6px 8px;text-align:left;white-space:nowrap}th{background:#efe6d2;position:sticky;top:0}"
            ".a td{background:#3a2a14;color:#f4e6c4;font-weight:600;letter-spacing:2px}.s{overflow-x:auto}.m{font-family:'Noto Sans Mono',monospace}"
            "ul{font-size:13px}.n{color:#7a6a4a;font-size:12px}</style></head><body><div class='w'><h1>கற்பனை நூல் அமைப்பு</h1>"
            f"<p class='n'>பிண்டம் → அதிகாரம் → ஓத்து → நூற்பா → அடி → சீர் → அசை → எழுத்து; ஓலைப் பதிப்பு ↔ பிரதி வழி மூலநூல் (அலகு வரிசை ஒன்றே). "
            f"மொத்தம்: நூற்பா 1602 · அடி {tot['அடி']} · சீர் {tot['சீர்']} · அலகு {tot['அலகு']} · மாத்திரை {tot['மாத்திரை']:g}k · ∴ {tot['∴']} · x̆ {tot['x̆']} · y̆ {tot['y̆']} · ஓலை 232</p>"
            f"<div class='s'><table class='m'><tr>{head}</tr>{''.join(rows)}</table></div><h2>நிறுவல்</h2><ul>{tests}</ul>"
            f"<p class='n'>மூலநூல் SHA {hashlib.sha256(mt.encode()).hexdigest()[:12]} · ஓலை SHA {hashlib.sha256(ot.encode()).hexdigest()[:12]}</p></div></body></html>")
    open(os.path.join(D, "karpanai_nool_amaippu.html"), "w", encoding="utf-8").write(page)


if __name__ == "__main__":
    main()
