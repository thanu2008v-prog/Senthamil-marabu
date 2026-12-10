import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]
"""Lean நிறுவிய தேற்றங்கள் — மூல நூற்பா, காண்டிகையோடு கட்டுரை → lean/THETTRANGAL.md
தேற்றக் கூற்று Lean கோப்பிலிருந்தே எடுக்கப்படுகிறது; நூற்பா மூலமும் காண்டிகையும் senthamil_marabu.sutras()-இலிருந்து."""
import os, re, unicodedata
import senthamil_marabu as sm

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = {r["id"]: r for r in sm.sutras()}
AB = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}
NE, OA, NI = "நூலில் நேரடியாக", "ஒருதலை அன்மை", "நூலில் இல்லை — பிறன் கோள் (நூலுக்கு வெளியே)"

# தேற்றம் → (நிலை, நூற்பாக்கள், விளக்கம்)
MAP = {
 # SenthamilMarabu.lean
 "sigma_card": (OA, ["ezhu.1", "ezhu.2", "ezhu.13"], "முதலெழுத்து 30-இலிருந்து உயிர்மெய் 216, ஆய்தம் சேர்ந்து 247; சார்பு உயிர்மெய் 14 சேர்த்து கற்பனை அமைப்பின் Σ' = 261. 247 நூலின் எண்ணிக்கையிலிருந்து; 14 என்பது கற்பனை அமைப்பின் குறியீட்டு முடிவு."),
 "sigma247_card": (NE, ["ezhu.1", "ezhu.2", "ezhu.17"], "முப்பது முதலெழுத்து, ஆய்தம், 18 × 12 உயிர்மெய் — மொத்தம் 247."),
 "uyir_12": (NE, ["ezhu.8"], "ஔகார இறுவாய்ப் பன்னிரண்டு உயிர்."),
 "mey_18": (NE, ["ezhu.9"], "னகார இறுவாய்ப் பதினெட்டு மெய்."),
 "uyirmei_216": (NE, ["ezhu.17", "ezhu.18"], "புள்ளியில்லா மெய் உயிரோடு உயிர்க்கும்: 18 × 12 = 216."),
 "saarbu_14": (OA, ["ezhu.2", "ezhu.13", "ezhu.36", "ezhu.34", "ezhu.52", "ezhu.330"], "சார்பு உயிர்மெய் — குற்றியலுகரம் 6, குற்றியலிகரம் 7, மகரக் குறுக்கம் 1. நூல் மூன்று சார்பெழுத்தும் மகரக் குறுக்கமும் கூறும்; 14 என்ற குறிப் பிரிவு கற்பனை அமைப்பினது."),
 "kutriyalugaram_vallinam": (NE, ["ezhu.36"], "குற்றியலுகரம் வல்லின மெய்யின் மேல் மட்டும் («வல்லா றூர்ந்தே»)."),
 "maathirai_247": (NE, ["ezhu.3", "ezhu.4", "ezhu.10", "ezhu.11", "ezhu.12"], "குறில் 1, நெடில் 2, மெய் அரை, ஆய்தம் அரை; உயிர்மெய் உயிரின் அளவு. கால் அலகில் 247 எழுத்தின் கூட்டு 1482 (= 370½ மாத்திரை)."),
 "ezhu59": (NE, ["ezhu.59"], "பன்னீருயிரும் மொழிமுதல்."),
 "ezhu60": (NE, ["ezhu.60"], "உயிர்மெய் அல்லது மெய் மொழிமுதல் ஆகாது."),
 "ezhu62": (NE, ["ezhu.62"], "சகரம் அ ஐ ஔ உடன் மொழிமுதல் ஆகாது; பிற உயிரோடு ஆகும்."),
 "mudhal_count": (NE, ["ezhu.59", "ezhu.60", "ezhu.61", "ezhu.62", "ezhu.63", "ezhu.64", "ezhu.65"], "எழு. 59–65 சேர்ந்து மொழிமுதல் ஆகும் எழுத்து 93."),
 "eeru_count": (NE, ["ezhu.69", "ezhu.70", "ezhu.71", "ezhu.72", "ezhu.73", "ezhu.74", "ezhu.78"], "எழு. 69–74, 78 சேர்ந்து மொழியீறு ஆகும் எழுத்து 183 (247-இல்)."),
 "ezhu78": (NE, ["ezhu.78"], "புள்ளியிறுதி பதினொன்று: ஞ ண ந ம ன ய ர ல வ ழ ள."),
 "ezhu74_niranirai": (OA, ["ezhu.74", "sol.405"], "«உ ஊ காரம் நவவொடு நவிலா» — நிரனிறைப் பொருளில் (சொல். 405): உ ந-வோடு, ஊ வ-வோடு. ஆகவே நு, வூ ஈறாகா; நூ, வு ஈறாகும். நிரனிறையாகக் கொள்வது வாசிப்புத் தேர்வு."),
 "mayakkam_86": (NE, ["ezhu.22", "ezhu.23", "ezhu.24", "ezhu.25", "ezhu.26", "ezhu.27", "ezhu.28", "ezhu.29", "ezhu.30"], "மெய்ம்மயக்கம் — வேற்றுநிலை மெய் இணை 86."),
 "eerorru_count": (NE, ["ezhu.48", "ezhu.51"], "ஈரொற்று: ய ர ழ முன் க ச த ப ங ஞ ந ம (3 × 8 = 24), செய்யுள் இறுதியில் ன் ம் (1) — 25."),
 "eerorru_in_mayakkam": (NE, ["ezhu.48", "ezhu.29", "ezhu.30"], "ஈரொற்றின் முதல் இணை (ய ர ழ + க ச த ப ங ஞ ந ம) மெய்ம்மயக்கத்துள் அடங்கும்."),
 "punar_1": (NE, ["ezhu.104", "ezhu.105"], "காடு + அழகு = காடழகு: குற்றியலுகரம் புள்ளியீறு போல்; உயிர் வர உகரம் கெட்டு மெய் உயிரோடு புணரும்."),
 "punar_2": (OA, ["ezhu.104", "ezhu.105", "ezhu.433", "ezhu.109"], "பதினான்கு + ஆயிரம் = பதினான்காயிரம் — அதே விதி; ஆயிரத்தோடு ஒரு சொல்லாகப் புணர்த்தல் உரியவர் முடிவு (J)."),
 "punar_3": (NE, ["ezhu.104", "ezhu.105"], "நாடு + அரசு = நாடரசு."),
 "punar_4": (OA, ["ezhu.104", "ezhu.105"], "எட்டு + ஆயிரம் = எட்டாயிரம்."),
 "tamilEn_1602": (NI, [], "தமிழ் எண் குறியீடு ௧–௯ ௰ ௱ ௲ — 1602 = ௲௬௱௨. குறியீடு நூலுக்கு வெளியே (கருவி)."),
 "tamilEn_roundtrip": (NI, [], "1–9999 ஒவ்வோர் எண்ணையும் தமிழ் எண்ணாக எழுதி மீண்டும் படித்தால் அதே எண்."),
 # TamilUyirmei.lean
 "uyir_kuril_nedil": (NE, ["ezhu.3", "ezhu.4", "ezhu.8"], "உயிர் 12 = குறில் 5 + நெடில் 7."),
 "TamilUyirmei.uyirmei_216": (NE, ["ezhu.17"], "18 மெய் × 12 உயிர் = 216 உயிர்மெய்."),
 "maathirai_342": (NE, ["ezhu.10"], "உயிர்மெய்யின் அளவு உயிரின் அளவே («உயிரியல் திரியா»): 216-இன் கூட்டு 342."),
 "maathirai_450_108": (OA, ["ezhu.10", "ezhu.11"], "மெய் அரையையும் கூட்டினால் 450; வேறுபாடு 108 (216 × ½). மெய் அரை கூட்டுவது ஒரு கணக்கு முறை."),
 "pairs_eq_product": (NI, ["ezhu.17"], "உயிர்மெய் இணைக் கணம் = மெய் × உயிர் (கணிதக் கூற்று)."),
 "num_bijective": (NI, [], "உயிர்மெய்க்கு 1–216 எண்ணிடல் ஒன்றுக்கொன்று."),
 "num_recover": (NI, [], "எண்ணிலிருந்து மெய், உயிர் மீட்பு."),
 "sd_injective": (NI, [], "s = m + v, d = m + 12 − v — 216 இணையும் தனித்தனி."),
 "sd_range": (NI, [], "s, d வீச்சு."),
 "sd_recover": (NI, [], "s, d-இலிருந்து மெய், உயிர் மீட்பு."),
 "rank_levels": (NI, [], "m + v − 2 அணித் தரவரிசை: 29 நிலை."),
 "betti_187": (NI, [], "வரைபட முதல் Betti எண் 187 = 17 × 11."),
 "area_374": (NI, [], "(s, d) தளப் பரப்பு 374."),
 "four_cycles": (NI, [], "நாற்கரச் சுற்றுகள் 10,098."),
 "pairs_435": (NI, [], "30 எழுத்தின் இணைகள் 435 = 66 + 153 + 216."),
 "symmetry_order": (NI, ["ezhu.19", "ezhu.20", "ezhu.21", "ezhu.3", "ezhu.4"], "இனம் (வல்லினம், மெல்லினம், இடையினம் — ஆறு ஆறு), குறில் 5, நெடில் 7 காக்கும் சமச்சீர்க் குழுவின் வரிசை."),
}


def theorems(path):
    t = open(path, encoding="utf-8").read(); out = []
    for m in re.finditer(r"(?:/--(.*?)-/\s*\n)?theorem (\w+)(.*?):= by (\w+)", t, re.S):
        doc, name, stmt, tac = (m.group(1) or "").strip(), m.group(2), " ".join(m.group(3).split()), m.group(4)
        out.append((name, doc, stmt.lstrip(": ").strip(), tac))
    return out


def sutra_block(sid):
    r = S[sid]; p, n = sid.split(".")
    mo = unicodedata.normalize("NFC", r["moolam"]).replace("\n", " / ")
    k = r.get("kaandigai") or {}
    k = k if isinstance(k, dict) else {"porul": str(k)}
    out = f"> **{AB[p]} {n}** — {mo}"
    if k.get("porul"): out += f"\n>\n> காண்டிகை: {k['porul'].strip()}"
    if k.get("ethu"): out += f"\n>\n> ஏது: {k['ethu'].strip()}"
    if r.get("nilai"): out += f"\n>\n> நூற்பா நிலை (களஞ்சியம்): {r['nilai']}"
    return out


def main():
    files = [("SenthamilMarabu.lean", "கற்பனை அமைப்பின் எழுத்ததிகார விதிகள்"), ("TamilUyirmei.lean", "உயிர்மெய்க் கட்டமைப்பு")]
    H = ["# Lean 4 நிறுவிய தேற்றங்கள் — மூல நூற்பா, காண்டிகையோடு", "",
         "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic). அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.", "",
         "ஒவ்வொரு தேற்றமும் Lean 4 கணினியால் நிறுவப்பட்டது (GitHub Actions «lean»: Lean v4.15.0, v4.35.0). கூற்று Lean கோப்பிலிருந்தே எடுக்கப்பட்டது; நூற்பா மூலமும் காண்டிகையும் `senthamil_marabu`-இலிருந்து (எழு. 463 «ளகாரம்» பதிப்பு).",
         f"நிலைக் குறி: **{NE}** · **{OA}** · **{NI}**.", ""]
    tot, cnt = 0, {NE: 0, OA: 0, NI: 0}
    rows = []
    for f, title in files:
        th = theorems(os.path.join(R, "lean", f))
        H += [f"## {f} — {title} ({len(th)} தேற்றம்)", ""]
        for name, doc, stmt, tac in th:
            key = name if not (f == "TamilUyirmei.lean" and name == "uyirmei_216") else "TamilUyirmei.uyirmei_216"
            nilai, ids, vil = MAP[key]; cnt[nilai] += 1; tot += 1
            rows.append((f.replace(".lean", ""), name, nilai, ", ".join(f"{AB[i.split('.')[0]]} {i.split('.')[1]}" for i in ids) or "—"))
            H += [f"### `{name}`", "", f"**நிலை:** {nilai}", "", vil, "", "```lean", f"theorem {name} : {stmt} := by {tac}", "```", ""]
            if doc and doc not in vil: H += [f"*Lean குறிப்பு:* {doc}", ""]
            for sid in ids: H += [sutra_block(sid), ""]
    H[6:6] = [f"**மொத்தம் {tot} தேற்றம்** — {NE} {cnt[NE]}, {OA} {cnt[OA]}, {NI} {cnt[NI]}.", "",
              "| கோப்பு | தேற்றம் | நிலை | நூற்பா |", "|---|---|---|---|"] + [f"| {a} | `{b}` | {c} | {d} |" for a, b, c, d in rows] + [""]
    open(os.path.join(R, "lean", "THETTRANGAL.md"), "w", encoding="utf-8").write("\n".join(H) + "\n")
    print("தேற்றம்", tot, cnt)


if __name__ == "__main__":
    main()
