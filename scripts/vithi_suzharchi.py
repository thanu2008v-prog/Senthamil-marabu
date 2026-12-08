"""விதிகளின் விதி — சுழற்சிச் சோதனை (பொருள். 656: «மனத்தின் எண்ணி மாசு அறத் தெரிந்துகொண்டு / இனத்தின் சேர்த்தி»).

இருக்கும் எல்லாச் சோதனையையும் நூலின் வரிசையில் (எழுத்து → சொல் → அடி/செய்யுள் → பொருள் → நூல்) ஒரே சுற்றாக இயக்கி,
ஒவ்வொரு நிலையின் அளவையும் பதிகிறது; முந்தைய சுற்றோடு ஒப்பிட்டு மாற்றத்தைக் காட்டுகிறது. எந்த அளவும் மாறாது, எல்லா
நிலையும் சரி எனில் «நிலைப்புள்ளி» (fixed point) — அச்சுற்றில் நூல் தன் விதிக்குக் கட்டுப்பட்டு நிற்கிறது.

விதிகளின் விதி (ஒவ்வொரு நிலைக்கும்): (1) அது சார்ந்த நூற்பா பதியப்பட்டிருக்க வேண்டும்; (2) அதன் அளவு எண்ணாக இருக்க வேண்டும்;
(3) திருத்தம் தானே நிகழாது — முன்மொழிவு (`docs/suzharchi/munmozhivu.json`) ஆசிரியர் ஒப்புதல் (`docs/suzharchi/oppudhal.json`)
பெற்றால் மட்டும் `--apply`-இல் இயங்கும்; பின் அடுத்த சுற்று.

மறு கட்டமைப்பு (reverse engineering): நூல் DSL-ஐப் படித்து (பிண்டம் › படலம் › ஓத்து › நூற்பா) data_v2 பாடத்தை மீண்டும் பெறுதல் —
இழப்பின்றி மீளும் எனில் அமைப்பு நிறுவப்பட்டது.

    python3 scripts/vithi_suzharchi.py            # ஒரு சுற்று
    python3 scripts/vithi_suzharchi.py --apply    # ஒப்புதல் பெற்ற முன்மொழிவுகளைச் செயற்படுத்தி, மீண்டும் ஒரு சுற்று
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGD = ROOT / "docs/suzharchi"
PY = sys.executable


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def nilai_uruthi():
    code, out = run([PY, "scripts/uruthi_attavanai.py"])
    m = re.search(r"உறுதி (\d+) / (\d+) · ஐயம் (\d+) \(துணிவு (\d+), எழுத்து (\d+), அடி (\d+), சீர் (\d+)\)", out)
    if code or not m:
        return {"சரி": False, "பிழை": out[-300:]}
    u, n, a, t, e, ad, s = map(int, m.groups())
    return {"உறுதி": u, "நூற்பா": n, "ஐயம்": a, "துணிவு ஐயம்": t, "எழுத்து ஐயம்": e, "அடி ஐயம்": ad, "சீர் ஐயம்": s, "சரி": True}


def nilai_pytest(files):
    code, out = run([PY, "-m", "pytest", "-q"] + files)
    m = re.search(r"(\d+) passed", out); f = re.search(r"(\d+) failed", out)
    return {"சரி": code == 0, "வெற்றி": int(m.group(1)) if m else 0, "தோல்வி": int(f.group(1)) if f else 0}


def nilai_check_nool():
    code, out = run([PY, "scripts/check_nool.py"])
    return {"சரி": code == 0 and "பிழை: இல்லை" in out}


def nilai_meelkattu():
    """நூல் DSL → பாடம்: இழப்பின்றி மீள்கிறதா (மறு கட்டமைப்பு)."""
    code, out = run([PY, "scripts/build_nool_dsl.py", "--check"])
    if code:
        return {"சரி": False, "பிழை": out[-300:]}
    sys.path.insert(0, str(ROOT))
    from senthamil_marabu import nool
    import senthamil_marabu as sm
    p = nool.load(ROOT / "nool")
    same = sum(1 for n in p.noorpakkal() if sm.get(n.id)["moolam"] == n.moolam)
    return {"சரி": same == 1602, "மீண்டது": same}


# (நிலை, சார்ந்த நூற்பா, இயக்கி) — நூலின் வரிசை (பொருள். 656 «அதிகார முறை»)
NILAIGAL = [
    ("எழுத்து", "எழு. 1–102", lambda: nilai_pytest(["tests/test_mozhimarabu.py", "tests/test_adimaanam.py"])),
    ("சொல் — புணர்ச்சி", "எழு. 103–483", lambda: nilai_pytest(["tests/test_punarchi.py", "tests/test_thanisol.py", "tests/test_urupu.py", "tests/test_en.py", "tests/test_en_adai.py"])),
    ("சொல் — பெயர், வினை, விளி", "சொல். 1–463", lambda: nilai_pytest(["tests/test_vinai.py", "tests/test_vili.py"])),
    ("பொருள் — பொது வடிவம், தருக்கம்", "பொருள். 1–656", lambda: nilai_pytest(["tests/test_pothu.py"])),
    ("நூல் — அமைப்பு, மூலம், சிதைவு", "பொருள். 470–474, 640–656", nilai_check_nool),
    ("மறு கட்டமைப்பு — DSL ↔ பாடம்", "பொருள். 470–474, 652", nilai_meelkattu),
    ("உறுதி — எழுத்து, அடி, சீர், துணிவு", "எழு. 22–78; பொருள். 320, 342–351, 650", nilai_uruthi),
]


def munmozhivu():
    """தானியங்கி முன்மொழிவு: 4 எழுத்துக்குக் குறைந்த அடி அடுத்த அடியோடு (பொருள். 342, 344) — சொல் மாறாது."""
    sys.path.insert(0, str(ROOT))
    import senthamil_marabu as sm
    from senthamil_marabu.yappu import check
    out = []
    for r in sm.sutras():
        L = r["moolam"].split("\n")
        new, i = [], 0
        while i < len(L):
            if i + 1 < len(L) and "குறைவு" in check(L[i])["lines"][0]["vagai"]:
                new.append(L[i] + " " + L[i + 1]); i += 2
            else:
                new.append(L[i]); i += 1
        if new != L and all("நூல் கூறும்" not in l["vagai"] for l in check("\n".join(new))["lines"]):
            out.append({"id": r["id"], "vagai": "அடிப் பிரிப்பு", "sutra": "பொருள். 342, 344", "pazhaiyathu": r["moolam"], "puthiyathu": "\n".join(new)})
    return out


def apply(approved, props):
    """ஒப்புதல் பெற்றதை data_v2, sources/moolam.json-இல் செயற்படுத்தல் (வரிப் பிரிப்பு மட்டும் — சொல் மாறவில்லை என உறுதிசெய்து)."""
    todo = {p["id"]: p for p in props if p["id"] in approved}
    if not todo:
        return 0
    for p in todo.values():
        assert p["pazhaiyathu"].split() == p["puthiyathu"].split(), p["id"]
    for f in sorted((ROOT / "data_v2").glob("*/*.jsonl")):
        lines = f.read_text("utf-8").splitlines(); ch = False
        for i, l in enumerate(lines):
            r = json.loads(l)
            if r["id"] in todo:
                r["moolam"] = todo[r["id"]]["puthiyathu"]
                lines[i] = json.dumps(r, ensure_ascii=False, separators=(",", ":")); ch = True
        if ch:
            f.write_text("\n".join(lines) + "\n", "utf-8")
    mp = ROOT / "sources/moolam.json"
    m = json.loads(mp.read_text("utf-8"))
    for k, p in todo.items():
        m[k] = p["puthiyathu"]
    mp.write_text(json.dumps(m, ensure_ascii=False), "utf-8")
    for cmd in (["scripts/pack_data.py"], ["scripts/build_nool_dsl.py"]):
        run([PY] + cmd)
    return len(todo)


def main():
    LOGD.mkdir(parents=True, exist_ok=True)
    props = munmozhivu()
    (LOGD / "munmozhivu.json").write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", "utf-8")
    opp = LOGD / "oppudhal.json"
    if not opp.exists():
        opp.write_text("[]\n", "utf-8")
    if "--apply" in sys.argv:
        n = apply(set(json.loads(opp.read_text("utf-8"))), props)
        print(f"ஒப்புதல் பெற்ற {n} முன்மொழிவு செயற்படுத்தப்பட்டது")
    commit = run(["git", "rev-parse", "--short", "HEAD"])[1].strip()
    t0 = time.time()
    res = []
    for name, sutra, fn in NILAIGAL:
        r = fn(); r.update({"நிலை": name, "நூற்பா": sutra} if "நூற்பா" not in r else {"நிலை": name, "சார்பு": sutra})
        res.append(r)
        print(("✔ " if r.get("சரி") else "✘ ") + name + " — " + ", ".join(f"{k} {v}" for k, v in r.items() if k not in ("சரி", "நிலை", "சார்பு", "நூற்பா", "பிழை")))
    log = LOGD / "log.jsonl"
    prev = [json.loads(l) for l in log.read_text("utf-8").splitlines()] if log.exists() else []
    entry = {"commit": commit, "nodi": round(time.time() - t0, 1), "nilaigal": res, "munmozhivu": len(props)}
    same = bool(prev) and prev[-1]["nilaigal"] == res
    fixed = same and all(r.get("சரி") for r in res) and not props
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if prev:
        old = {r["நிலை"]: r for r in prev[-1]["nilaigal"]}
        for r in res:
            d = {k: (old[r["நிலை"]].get(k), v) for k, v in r.items() if isinstance(v, int) and not isinstance(v, bool)
                 and r["நிலை"] in old and old[r["நிலை"]].get(k) != v}
            if d:
                print("  Δ " + r["நிலை"] + ": " + ", ".join(f"{k} {a}→{b}" for k, (a, b) in d.items()))
    print(f"சுற்று {len(prev) + 1}: முன்மொழிவு {len(props)} (ஒப்புதலுக்கு: docs/suzharchi/oppudhal.json) · "
          + ("நிலைப்புள்ளி — மாற்றம் இல்லை, முன்மொழிவு இல்லை" if fixed else
             ("மாற்றம் இல்லை — ஆசிரியர் ஒப்புதல் காத்திருக்கிறது" if same else "தொடர வேண்டும்")))
    sys.exit(0 if all(r.get("சரி") for r in res if r["நிலை"] != "உறுதி — எழுத்து, அடி, சீர், துணிவு") else 1)


if __name__ == "__main__":
    main()
