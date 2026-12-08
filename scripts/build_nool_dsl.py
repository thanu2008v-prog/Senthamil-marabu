"""நூல் DSL உருவாக்கி — data_v2 (ஒரே மூலம்) → nool/ (பிண்டம் › படலம் › ஓத்து › நூற்பா).

நூலின் அமைப்பு நூலிலிருந்தே (பொருள். 470–474): சூத்திரம், ஓத்து, படலம், பிண்டம்.
ஒவ்வொரு ஓத்துக் கோப்பின் தலைப்பும் முப்பத்திரண்டு உத்தியின் பெயரால் (பொருள். 656) வாசிக்கப்படும்.
நூற்பாப் பாடம் மாறாது (பொருள். 652): data_v2-இன் «moolam» எழுத்துக்கு எழுத்து.
உத்திக் குறி data_v2-இன் «utthi» (scripts/utthi.py) — சான்றுச் சொல் நூற்பாவுள்ளேயே.

    python3 scripts/build_nool_dsl.py          # nool/ கோப்புகளை எழுதும்
    python3 scripts/build_nool_dsl.py --check  # எழுதாமல், மாறுபாடு இருந்தால் பிழை
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "nool"
NAMES = json.loads((ROOT / "sources/othu_names.json").read_text("utf-8"))
PADALAM = [("ezhuthu", "ezhu", "எழுத்து", "எழு."), ("sol", "sol", "சொல்", "சொல்."), ("porul", "porul", "பொருள்", "பொருள்.")]
VERSION = "1"


def load():
    recs = {}
    for key, *_ in PADALAM:
        for p in sorted((ROOT / "data_v2" / key).glob("othu-*.jsonl")):
            for line in p.open(encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    recs.setdefault(key, {}).setdefault(r["othu"], []).append(r)
    for key in recs:
        for o in recs[key]:
            recs[key][o].sort(key=lambda r: r["sutra"])
    return recs


def utthi_names():
    """பொருள். 656-இன் உத்திப் பெயர்ப் பட்டியல் — நூற்பா வரிகளாகவே (பாடம் மாறாது)."""
    rec = [json.loads(l) for l in (ROOT / "data_v2/porul/othu-09.jsonl").open(encoding="utf-8") if l.strip()]
    return next(r for r in rec if r["id"] == "porul.656")["moolam"]


def othu_path(pi, key, oi):
    return OUT / f"{pi}_{dict((k, t) for k, _, t, _ in PADALAM)[key]}" / f"{oi:02d}_{NAMES[key][str(oi)].replace(' ', '_')}.nool"


def render_othu(recs, pi, key, short, tname, abbr, oi, prev, nxt):
    rs = recs[key][oi]
    first, last = rs[0]["sutra"], rs[-1]["sutra"]
    nums = [r["sutra"] for r in rs]
    contiguous = nums == list(range(first, last + 1))
    tagged = sum(1 for r in rs if r.get("utthi"))
    oruthalai = sum(1 for r in rs for u in r.get("utthi", []) if u["peyar"] == "ஒருதலை அன்மை")
    L = [
        f"# செந்தமிழ் மரபு — நூல் DSL v{VERSION} · scripts/build_nool_dsl.py உருவாக்கியது; கையால் திருத்த வேண்டாம்.",
        "# மூலம்: data_v2/ · நூற்பாப் பாடம் மாறாது (பொருள். 652) · அமைப்பு: பொருள். 470–474",
        "",
        "பிண்டம் 1 செந்தமிழ்_மரபு",
        f"படலம் {pi} {key} {tname}",
        f"ஓத்து {oi} {NAMES[key][str(oi)].replace(' ', '_')} {abbr}{first}-{last}",
        "",
        "# முப்பத்திரண்டு உத்தி வழி வாசிப்பு (பொருள். 656) — இக்கோப்புக்கு",
        f"உத்தி நுதலியது அறிதல் = {NAMES[key][str(oi)]} — {NAMES[key]['_']}",
        f"உத்தி அதிகார முறை = பிண்டம் 1 › படலம் {pi} {tname} › ஓத்து {oi} ({abbr} {first}–{last})",
        f"உத்தி தொகுத்துக் கூறல் = {len(rs)} நூற்பா",
        f"உத்தி வகுத்து மெய்ந் நிறுத்தல் = {short}.{first} … {short}.{last}",
        f"உத்தி இறந்தது காத்தல் = {prev}",
        f"உத்தி எதிரது போற்றல் = {nxt}",
        f"உத்தி முறை பிறழாமை = {'நூற்பா எண் தொடர்ச்சி சரி' if contiguous else 'நூற்பா எண் இடைவெளி உண்டு'}",
        f"உத்தி தான் குறியிடுதல் = {short}.{first}–{short}.{last}",
        f"உத்தி ஒருதலை அன்மை = நூற்பாச் சொல்லில் அடையாளம் {oruthalai} இடம்",
        f"உத்தி பிறன் கோள் கூறல் = ஓத்துப் பெயர் நூற்பாவில் இல்லை (பிற்கால வழக்கு); உத்திக் குறி அடையாளச் சொல்லால் மட்டும் ({tagged}/{len(rs)} நூற்பா)",
        "",
    ]
    for r in rs:
        L.append(f"நூற்பா {r['id']} {abbr}{r['sutra']}")
        for line in r["moolam"].split("\n"):
            L.append(f"| {line}")
        for u in r.get("utthi", []):
            L.append(f"உத்தி {u['peyar']} «{u['saanru']}»")
        L.append("")
    L.append("முடிவு")
    return "\n".join(L) + "\n"


def build():
    recs = load()
    files = {}
    order = [(pi, key, short, tname, abbr, oi) for pi, (key, short, tname, abbr) in enumerate(PADALAM, 1)
             for oi in sorted(recs[key])]
    label = lambda i: "—" if i < 0 or i >= len(order) else f"{order[i][3]} › {order[i][5]:02d} {NAMES[order[i][1]][str(order[i][5])]}"
    for i, (pi, key, short, tname, abbr, oi) in enumerate(order):
        files[othu_path(pi, key, oi)] = render_othu(recs, pi, key, short, tname, abbr, oi, label(i - 1), label(i + 1))
    # பிண்டக் கோப்பு
    total = {key: sum(len(v) for v in recs[key].values()) for key, *_ in PADALAM}
    P = [
        f"# செந்தமிழ் மரபு — பிண்டம் (பொருள். 474) · நூல் DSL v{VERSION} · scripts/build_nool_dsl.py உருவாக்கியது",
        "",
        "பிண்டம் 1 செந்தமிழ்_மரபு",
        f"உத்தி தொகுத்துக் கூறல் = {sum(total.values())} நூற்பா · {len(PADALAM)} படலம் · {len(order)} ஓத்து",
        "",
    ]
    for pi, (key, short, tname, abbr) in enumerate(PADALAM, 1):
        P.append(f"படலம் {pi} {key} {tname} {total[key]}")
        for oi in sorted(recs[key]):
            p = othu_path(pi, key, oi)
            h = hashlib.sha256(files[p].encode("utf-8")).hexdigest()
            P.append(f"ஓத்து {oi} {p.relative_to(OUT).as_posix()} {len(recs[key][oi])} sha256:{h}")
        P.append("")
    P.append("# முப்பத்திரண்டு உத்தி — பொருள். 656, நூற்பாப் பாடமாகவே")
    for line in utthi_names().split("\n"):
        P.append(f"| {line}")
    P.append("")
    P.append("முடிவு")
    files[OUT / "செந்தமிழ்_மரபு.pindam"] = "\n".join(P) + "\n"
    return files


def main():
    files = build()
    if "--check" in sys.argv:
        bad = [str(p.relative_to(ROOT)) for p, t in files.items() if not p.exists() or p.read_text("utf-8") != t]
        if bad:
            sys.exit("nool/ data_v2-ஓடு ஒத்திசையவில்லை — python3 scripts/build_nool_dsl.py இயக்குக:\n  " + "\n  ".join(bad))
        print(f"nool/ ஒத்திசைவு சரி — {len(files)} கோப்பு")
        return
    for p, t in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8", newline="\n")
    print(f"nool/ — {len(files)} கோப்பு எழுதப்பட்டது")


if __name__ == "__main__":
    main()
