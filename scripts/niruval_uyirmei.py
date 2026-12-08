"""உயிர்மெய் நிறுவல் — அணுப் புணர்ச்சி / பிரிப்பு போல (எழு. 10, 14–18, 22–30, 138, 139, 160).

  ⊕ புணர்ச்சி: «புள்ளி யில்லா எல்லா மெய்யும் / உருவுரு வாகி அகரமோ டுயிர்த்தலும் / ஏனை உயிரோ டுருவுதிரிந் துயிர்த்தலும்» (17);
     «மெய்யின் வழிய துயிர்தோன்று நிலையே» (18); சொல் எல்லையில் — «புள்ளி ஈற்றுமுன் உயிர்தனித் தியலாது / மெய்யொடுஞ் சிவணும் அவ்வியல் கெடுத்தே» (138).
  ⊖ பிரிப்பு: «மெய்உயிர் நீங்கின் தன்னுரு வாகும்» (139) — புள்ளி மீளும் («மெய்யின் இயற்கை புள்ளியொடு நிலையல்», 15).
  வரிசைமாற்ற இணை: மெய் × மெய் = 18 × 18 = 324 வரிசை இணைகள்; எவற்றை நூல் அனுமதிக்கிறது (22–30), எவை நூலுள் வருகின்றன.

    python3 scripts/niruval_uyirmei.py     # docs/NIRUVAL_UYIRMEI.md
"""
import collections
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from senthamil_marabu import attavanai as A  # noqa: E402
from senthamil_marabu.punarchi import punar  # noqa: E402
import ezhuthu_vithi as EV  # noqa: E402

M = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))
NOOL = {k: " ".join(v.split()) for k, v in M.items()}
TH = []


def saanru(n, sol):
    assert sol in NOOL[f"ezhu.{n}"], f"எழு. {n}: «{sol}» மூலத்தில் இல்லை"


def thetram(p, k, ok, n):
    assert ok, p
    TH.append((p, k, n))


for n, sol in [(10, "மெய்யோ டியையினும் உயிரியல் திரியா"), (15, "புள்ளியொடு நிலையல்"), (17, "அகரமோ டுயிர்த்தலும்"),
               (17, "டுருவுதிரிந் துயிர்த்தலும்"), (18, "மெய்யின் வழிய துயிர்தோன்று"), (138, "அவ்வியல் கெடுத்தே"),
               (139, "மெய்உயிர் நீங்கின் தன்னுரு வாகும்"), (160, "குறியதன் முன்னர்த் தன்னுரு இரட்டலும்"),
               (22, "மெய்ம்மயங் குடனிலை")]:
    saanru(n, sol)

MEI = [(m, 0) for m in range(1, 19)]
UY = [(0, v) for v in range(1, 13)]


def fuse(mei, uyir):          # ⊕ (17, 18): மெய் முன், உயிர் பின்
    return (mei[0], uyir[1])


def split(um):                # ⊖ (139): மெய் தன்னுரு (புள்ளியொடு), உயிர் தனியே
    return (um[0], 0), (0, um[1])


UM = [fuse(m, u) for m, u in itertools.product(MEI, UY)]
thetram("1 — புணர்ச்சி 216, ஒன்றுக்கொன்று வேறு", "⊕ : 18 மெய் × 12 உயிர் → 216 உயிர்மெய்; எந்த இரண்டும் ஒன்றாகா",
        len(UM) == 216 == len(set(UM)), "18 × 12 = 216; injective")
thetram("2 — பிரிப்பு புணர்ச்சியின் நேர் எதிர் (138 ↔ 139)", "⊖(⊕(m, u)) = (m, u) எல்லா 216-க்கும்; ⊕(⊖(x)) = x",
        all(split(fuse(m, u)) == (m, u) for m, u in itertools.product(MEI, UY)) and all(fuse(*split(x)) == x for x in UM),
        "216 / 216 இரு திசையும்")
# 3 — 17-இன் பகுப்பு: அகரம் உருவை மாற்றாது; ஏனை 11 உருவு திரியும். இன்றைய அச்சு: உயிர்க்குறி 11, அகரத்துக்குக் குறி இல்லை.
ruvam = {v: A.varai([(1, v)])[1:] for v in range(1, 13)}
thetram("3 — «அகரமோடு» 1 + «உருவு திரிந்து» 11 = 12; இன்றைய அச்சும் அப்படியே",
        "அகர உயிர்மெய் மெய்யின் உருவே (புள்ளி நீங்கி); ஏனை 11 உயிருக்கும் தனித்தனி உருவுத் திரிபு — 11 குறியும் வேறு வேறு",
        ruvam[1] == "" and len({ruvam[v] for v in range(2, 13)}) == 11 and all(ruvam[v] for v in range(2, 13)),
        "அ → (குறி இல்லை) · " + " ".join(f"{A.UYIR[v-1]}→{ruvam[v]}" for v in range(2, 13)))
# 4 — புள்ளி: மெய்யில் உண்டு (15), புணர்ந்ததும் நீங்கும் (17 «புள்ளி யில்லா»), பிரிந்ததும் மீளும் (139)
tot = collections.Counter()
for v in M.values():
    for x in A.kuri(v):
        if not isinstance(x, str) and x[0] > 0:
            tot["உயிர்மெய்" if x[1] else "மெய்"] += 1
thetram("4 — புள்ளி: மெய்யில் நிற்கும், புணர்ச்சியில் நீங்கும், பிரிப்பில் மீளும்",
        "நூல் முழுதும்: புள்ளியொடு நிற்கும் மெய்; புள்ளி நீங்கி உயிரோடு புணர்ந்த மெய் (ஒவ்வொன்றும் ⊖ செய்தால் புள்ளி மீளும்)",
        all(A.varai([split(x)[0]]).endswith(A.PULLI) for x in UM),
        f"புள்ளியொடு {tot['மெய்']} · புணர்ந்து புள்ளி நீங்கியவை {tot['உயிர்மெய்']} · மொத்த மெய் {tot['மெய்'] + tot['உயிர்மெய்']}")

# 5 — சொல் எல்லையிலும் அதே ⊕ (138): பொறியின் விளைவில் புள்ளி-ஈற்றின் பின் உயிர் தனித்து நிற்காது; குறிலின் பின் இரட்டல் (160)
NILAI = {"கல்": "குறில்", "கால்": "நெடில்", "மரம்": "தொடர்", "பொன்": "குறில்", "வேள்": "நெடில்", "அவன்": "தொடர்"}
VARU = ["அழகு", "ஆழி", "இலை", "ஊர்", "எழில்", "ஒளி"]
seri, paarthathu, irattal = 0, 0, 0
for a, b in itertools.product(NILAI, VARU):
    for r in punar(a, b):
        paarthathu += 1
        s = r["sol"]
        c = A.kuri(s)
        thani_uyir_pin_pulli = any(isinstance(p, tuple) and isinstance(q, tuple) and p[0] > 0 and p[1] == 0 and q[0] == 0
                                   for p, q in zip(c, c[1:]))
        if not thani_uyir_pin_pulli and " " not in s:
            seri += 1
        if any(v["id"] == "160" for v in r["vithi"]):
            irattal += 1
thetram("5 — சொல் எல்லையின் புணர்ச்சியும் எழுத்து நிலையின் ⊕-வே (138 = 17 + 18)",
        "புணர்ச்சிப் பொறியின் ஒவ்வொரு விளைவிலும் புள்ளி-ஈற்றின் பின் தனி உயிர் இல்லை; குறிலின் பின் ஒற்று இரட்டல் 160-ஆல்",
        seri == paarthathu, f"{paarthathu} விளைவு, எல்லாம் ⊕ · 160 இரட்டல் {irattal}")

# 6 — வரிசைமாற்ற இணை: மெய் × மெய் (22–30)
MEYS = A.MEY
allowed = {(a, b): EV.pair_ok(a, b) for a, b in itertools.product(MEYS, MEYS)}
ok_set = {k for k, v in allowed.items() if v}
seen = collections.Counter()
for v in M.values():
    for w in v.split():
        c = A.kuri(w)
        for p, q in zip(c, c[1:]):
            if p[0] > 0 and p[1] == 0 and q[0] > 0:
                seen[(MEYS[p[0] - 1], MEYS[q[0] - 1])] += 1
veLiye = {k: n for k, n in seen.items() if k not in ok_set}
vaaraathavai = sorted(ok_set - set(seen))
by = collections.Counter(v for v in allowed.values() if v)
thetram("6 — மெய்ம்மயக்கம்: 324 வரிசை இணையில் நூல் அனுமதிப்பவை (22–30)",
        "18 × 18 = 324; ஒவ்வொரு நூற்பாவும் அனுமதிக்கும் இணை எண்ணிக்கை",
        len(allowed) == 324, f"அனுமதி {len(ok_set)} / 324 · நூற்பா வாரியாக {dict(sorted(by.items()))}")
thetram("7 — நூலுள் சொல்லுக்குள் வரும் மெய்யிணை எல்லாம் 22–30-க்குள்ளா",
        "சொல்லுக்குள் (இடைவெளி இன்றி) வரும் ஒவ்வொரு (மெய், மெய்) இணையும் 23–30-இன் அனுமதிக்குள் — விலக்கு 0",
        not veLiye,
        f"நூலுள் இணை வகை {len(seen)}, இடம் {sum(seen.values())} · அனுமதிக்கு வெளியே {dict(sorted(veLiye.items(), key=lambda x: -x[1]))} · "
        f"அனுமதித்தும் நூலுள் வாராதவை {len(vaaraathavai)}")


def main():
    L = ["# உயிர்மெய் நிறுவல் — புணர்ச்சி ⊕, பிரிப்பு ⊖, வரிசைமாற்ற இணை", "",
         "ஒவ்வொரு நூற்பாச் சொல்லும் மூலத்தோடு பிணைக்கப்பட்டது; ஒவ்வொரு தேற்றமும் இயங்கும்போது முழுத் தேடலால் சரிபார்க்கப்படுகிறது.", ""]
    for p, k, n in TH:
        L += [f"**தேற்றம் {p}.** {k}  ", f"நிறுவல்: {n} ∎", ""]
    L += ["## அனுமதித்தும் நூலுள் சொல்லுக்குள் வாராத இணைகள்", "", " · ".join(f"{a}்{b}" for a, b in vaaraathavai), ""]
    (ROOT / "docs/NIRUVAL_UYIRMEI.md").write_text("\n".join(L), "utf-8")
    for p, k, n in TH:
        print(f"✔ தேற்றம் {p}: {n}")


if __name__ == "__main__":
    main()
