"""v2 தரவு → வாசிக்கும் நூல் (build/senthamil_marabu.md).

கணினி வடிவமே மூலம்; இந்த ஆவணம் அதிலிருந்து உருவாகிறது. அமைப்பு பொருள். 470:
படலம் → ஓத்து → சூத்திரம். ஒவ்வொரு சூத்திரத்தின் கீழும் காண்டிகை (பொருள், ஏது,
எடுத்துக்காட்டு — 647, 648), உரை (விதி/விலக்கு, இயைபு, மறுதலைக் கடாஅ — 645, 649, 650),
ஒரே துணிவு (650). இறுதியில் «ஆய்வுகள்» பிற்சேர்க்கை (scripts/aayvugal.py).
இறுதியில் round-trip: உருவான கோப்பிலிருந்து 1602 மூலத்தையும் மீண்டும் படித்து ஆவணப் பாடத்தோடு ஒப்பிடும்.
python3 scripts/build_nool.py
"""
import json, glob, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from aayvugal import appendix, remap  # noqa: E402
import sithaivu  # noqa: E402
from senthamil_marabu.number_format import preserve_sutra_moolam, reader_enn  # noqa: E402

OUT = ROOT / "build/senthamil_marabu.md"
TA = {"ezhuthu": "எழு", "sol": "சொல்", "porul": "பொருள்"}
PAD_NO = {"ezhuthu": 1, "sol": 2, "porul": 3}
N = lambda s: re.sub(r"[\s/]+", "", s or "")


def ref_ta(x):
    a, n = x.split(".")
    return f"{ {'ezhu': 'எழு', 'sol': 'சொல்', 'porul': 'பொருள்'}[a] }. {n}"


AB = {'ezhu': 'எழு', 'sol': 'சொல்', 'porul': 'பொருள்'}
# பொருள். 645–650 எண்கள் «நூல் மரபு» பகுதியில் ஒருமுறை; சூத்திரந்தோறும் மீண்டும் இல்லை
LAB = re.compile(r"(இயைபு|மறுதலைக் கடாஅ|கடாஅ|எடுத்துக்காட்டு|ஏது|வகை|விதி|விலக்கு|துணிவு) \((?:64[5-9]|650)\)")


def clean(t):
    t = LAB.sub(r"\1", t or "")
    t = re.sub(r"(?<!மறுதலைக் )கடாஅ:", "மறுதலைக் கடாஅ:", t)
    t = re.sub(r"ஏது, எடுத்துக்காட்டு:\s*", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def reader_number(value):
    """வாசகருக்கான சாதாரண இலக்க வடிவம்; நூல்விதிச் சூத்திரத்தின் மூலப்பாடம் அல்ல."""
    return reader_enn(value)


def main():
    global APPX, A2N
    APPX, A2N, left = appendix()
    if left:
        raise SystemExit(f"பிற்சேர்க்கையில் ஆங்கிலம்: {left}")
    names = json.loads((ROOT / "sources/othu_names.json").read_text("utf-8"))
    recs = [json.loads(l) for p in sorted(glob.glob(str(ROOT / "data_v2/*/*.jsonl")))
            for l in open(p, encoding="utf-8")]
    recs.sort(key=lambda r: (PAD_NO[r["padalam"]], r["sutra"]))
    out = ["# செந்தமிழ் மரபு", "",
           f"{reader_number(1602)} நூற்பா · வழிநூல்: தனுசாந்தன் வர்ணகுலசிங்கம் · தொழில்நுட்ப உதவி: Claude",
           ""]
    cur_p = cur_o = None
    for r in recs:
        p, o = r["padalam"], r["othu"]
        if p != cur_p:
            out += [f"## படலம் {PAD_NO[p]}: {names[p]['_']}", ""]
            cur_p, cur_o = p, None
        if o != cur_o:
            grp = [x["sutra"] for x in recs if x["padalam"] == p and x["othu"] == o]
            out += [f"### ஓத்து {reader_number(o)}: {names[p][str(o)]}", "",
                    f"{reader_number(len(grp))} சூத்திரங்கள் · {TA[p]}. "
                    f"{reader_number(min(grp))}–{reader_number(max(grp))}", ""]
            cur_o, k_in = o, 0
        k_in += 1
        lines = preserve_sutra_moolam(r["moolam"]).split("\n")
        out.append(
            f"**{reader_number(k_in)}** · {TA[p]}. {reader_number(r['sutra'])}\\"
        )
        out += [ln + "\\" for ln in lines[:-1]] + [lines[-1], ""]
        k = r["kaandigai"]
        kt = clean(k["porul"])
        if k.get("ethu"):
            kt += f" **ஏது:** {clean(k['ethu'])}"
        out += [f"**காண்டிகை.** {kt}", ""]
        u = r.get("urai") or {}
        head = ""
        if u.get("vagai"):
            vl = u.get("vilakkukkuriyathu") or []
            vs = ""
            if vl and u["vagai"] != "விதி":
                g = {}
                for x in vl:
                    a, n = x.split(".")
                    g.setdefault(a, []).append(n)
                vs = " (" + "; ".join(f"{AB[a]}. {', '.join(ns)}" for a, ns in g.items()) + "-க்கு)"
            head = f"{u['vagai']}{vs}. "
        out += [f"**உரை.** {head}{clean(u.get('text', ''))}", ""]
        if r.get("utthi"):
            out += ["**உத்தி.** " + "; ".join(f"{x['peyar']} («{x['saanru']}»)" for x in r["utthi"]) + ".", ""]
        out += [f"**துணிவு.** {(u.get('thunivu') or r['nilai']).rstrip('.')}.", ""]
    out += ["", sithaivu.report_md(sithaivu.run()), "", APPX]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(out), encoding="utf-8")

    # round-trip — உருவான நூலிலிருந்தே மூலத்தை மீண்டும் படித்தல்
    moolam = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))
    L = OUT.read_text("utf-8").split("\n")
    hdr = re.compile(r"^\*\*(\d+)\*\* · (எழு|சொல்|பொருள்)\. (\d+)\\$")
    back = {}
    i = 0
    while i < len(L):
        m = hdr.match(L[i])
        if m:
            vid = f"{ {'எழு': 'ezhu', 'சொல்': 'sol', 'பொருள்': 'porul'}[m[2]] }.{m[3]}"
            v = []; i += 1
            while i < len(L) and L[i].strip():
                v.append(L[i].rstrip("\\")); i += 1
            back[vid] = "\n".join(v)
        i += 1
    bad = [k for k in moolam if N(back.get(k)) != N(moolam[k])]
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB); "
          f"round-trip: {len(back)} சூத்திரம், ஆவணப் பாடத்தோடு வேறுபாடு {len(bad)}")
    if bad:
        raise SystemExit(f"round-trip வேறுபாடு: {bad[:10]}")


if __name__ == "__main__":
    main()
