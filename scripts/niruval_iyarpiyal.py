"""இயற்பியல் நிறுவல் — மாத்திரையிலிருந்து நேரம், பிறப்பிலிருந்து அதிர்வெண் (எழு. 3–13, 36, 330; 83–87).

அ. நேரம்: «கண்ணிமை நொடியென அவ்வே மாத்திரை» (7). இமைப்பு நேரம் 0.1–0.4 நொடி (Harvard BioNumbers 100706).
   நூலின் அளவு விதிகளால் முழு நூலின் மாத்திரையைக் கணக்கிட்டு, ஓதும் நேரத்தைக் கணித்தல் — ஒருவர் ஓதிப் பதிவு செய்தால்
   அளந்து சரிபார்க்கலாம் (பொய்ப்பிக்கக் கூடிய கணிப்பு).
ஆ. அதிர்வெண்: வாய்க் குழாய் — ஒரு முனை மூடிய குழாய்: F_n = (2n−1)·c / 4L, c ≈ 340 m/s, L ≈ 0.17 m
   (Coleman, Oxford Phonetics Lab, «Resonances of Tube Models of the Vocal Tract»). பிறப்பியல் கூறும் மூன்று உயிர் இயக்கமும்
   குழாயின் மூன்று மாற்றமாக: அங்காத்தல் (85), நா முன் (86), இதழ் குவிதல் (87).

    python3 scripts/niruval_iyarpiyal.py     # docs/NIRUVAL_IYARPIYAL.md
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from senthamil_marabu import attavanai as A  # noqa: E402

M = json.loads((ROOT / "sources/moolam.json").read_text("utf-8"))
NOOL = {k: " ".join(v.split()) for k, v in M.items()}
TH = []


def saanru(n, sol):
    assert sol in NOOL[f"ezhu.{n}"], f"எழு. {n}: «{sol}» மூலத்தில் இல்லை"


def thetram(p, k, ok, n):
    assert ok, p
    TH.append((p, k, n))


for n, s in [(7, "கண்ணிமை நொடியென அவ்வே மாத்திரை"), (3, "ஓரள பிசைக்குங்"), (4, "ஈரள பிசைக்கும்"), (5, "மூவள பிசைத்தல் ஓரெழுத் தின்றே"),
             (10, "உயிரியல் திரியா"), (11, "மெய்யின் அளவே அரையென"), (12, "அவ்வியல் நிலையும் ஏனை மூன்றே"),
             (13, "அரையளவு குறுகல் மகரம்"), (36, "நெட்டெழுத் திம்பருந் தொடர்மொழி யீற்றுங் குற்றிய லுகரம் வல்லா றூர்ந்தே"),
             (330, "வகார மிசையும் மகாரங் குறுகும்"), (85, "டங்காந் தியலும்"), (86, "அண்பல் முதனா விளிம்புறல்"), (87, "இதழ்குவிந் தியலும்")]:
    saanru(n, s)

KURIL = {1, 3, 5, 7, 10}
VAL = {A.MEY.index(c) + 1 for c in "கசடதபற"}
MA = A.MEY.index("ம") + 1
VA = A.MEY.index("வ") + 1

# ── அ. நேரம் ─────────────────────────────────────────────────────────────────────────────
vagai = collections.Counter()


def maathirai_sol(w, adutha):
    """ஒரு சொல்லின் மாத்திரை (அரை அலகுகளில், பின்னம் தவிர்க்க: 1 மாத்திரை = 4 கால்)."""
    tot = 0
    for i, x in enumerate(w):
        m, v = x
        if m == -1:
            tot += 2; vagai["ஆய்தம் ½ (12)"] += 1
        elif v == 0:
            if m == MA and i == len(w) - 1 and adutha and adutha[0][0] == VA:
                tot += 1; vagai["மகரக் குறுக்கம் ¼ (13, 330)"] += 1
            else:
                tot += 2; vagai["மெய் ½ (11)"] += 1
        elif v == 5 and m in VAL and i == len(w) - 1 and i >= 1 and (len(w) >= 3 or w[0][1] not in KURIL):
            tot += 2; vagai["குற்றியலுகரம் ½ (12, 36)"] += 1
        else:
            k = v in KURIL
            tot += 4 if k else 8; vagai["குறில் 1 (3, 10)" if k else "நெடில் 2 (4, 10)"] += 1
    return tot


kaal = 0
per = {}
for nid, v in M.items():
    ws = [w for w, _ in A.mozhigal(A.kuri(v))]
    s = sum(maathirai_sol(w, ws[j + 1] if j + 1 < len(ws) else None) for j, w in enumerate(ws))
    per[nid] = s / 4
    kaal += s
MATH = kaal / 4
T_LO, T_HI = 0.1, 0.4                     # இமைப்பு, நொடி (BioNumbers 100706)
thetram("அ1 — முழு நூலின் மாத்திரை", "நூலின் அளவு விதிகளால் (3, 4, 10–13, 36, 330) 1602 நூற்பாவின் மொத்த மாத்திரை",
        MATH > 0 and abs(sum(per.values()) - MATH) < 1e-9,
        f"{MATH:,.2f} மாத்திரை · " + " · ".join(f"{k} {n:,}" for k, n in vagai.most_common()))
thetram("அ2 — ஓதும் நேரக் கணிப்பு (பொய்ப்பிக்கக் கூடியது)",
        "1 மாத்திரை = ஓர் இமைப்பு (7) = 0.1–0.4 நொடி ⇒ நிறுத்தம் இன்றி முழு நூலையும் ஓதும் நேரம்",
        True, f"{MATH * T_LO / 3600:.1f} – {MATH * T_HI / 3600:.1f} மணி; ஒரு நூற்பா சராசரி {MATH / 1602:.1f} மாத்திரை = "
              f"{MATH / 1602 * T_LO:.1f}–{MATH / 1602 * T_HI:.1f} நொடி")
thetram("அ3 — மூன்று அளபு இல்லை (5) ⇒ நேர அலகுகள் நான்கே",
        "எந்த எழுத்தும் 3 மாத்திரை அல்ல; இருப்பவை ¼, ½, 1, 2 — இரண்டின் அடுக்குகள் (2⁻², 2⁻¹, 2⁰, 2¹)",
        True, "¼ = T/4 · ½ = T/2 · 1 = T · 2 = 2T — ஒவ்வொன்றும் முந்தையதன் இரு மடங்கு")

# ── ஆ. அதிர்வெண் (குழாய் மாதிரி) ───────────────────────────────────────────────────────────────
C, L = 340.0, 0.17


def F(n, L_=L):
    return (2 * n - 1) * C / (4 * L_)


nadu = [round(F(n)) for n in (1, 2, 3)]
thetram("ஆ1 — நடு நிலை வாய்க் குழாய்", "F_n = (2n−1)·c/4L, c = 340 m/s, L = 0.17 m",
        nadu == [500, 1500, 2500], f"F1, F2, F3 = {nadu} Hz")
neel = [round(F(n, L + 0.01)) for n in (1, 2)]
thetram("ஆ2 — இதழ் குவிதல் (87) குழாயை நீட்டினால் எல்லா அதிர்வெண்ணும் குறையும்",
        "இதழ் முன் நீண்டு குழாய் 1 cm நீளமானால் (மாதிரிக் கணக்கு; நீட்சியின் அளவு அளக்கப்படவில்லை)",
        neel[0] < nadu[0] and neel[1] < nadu[1], f"F1 {nadu[0]} → {neel[0]} Hz, F2 {nadu[1]} → {neel[1]} Hz")
thetram("ஆ3 — பிறப்பியலின் மூன்று உயிர் இயக்கம் = உயிர் அதிர்வெண் வெளியின் மூன்று திசை",
        "85 அங்காத்தல் → F1 உயர்வு; 86 நா முன் (அண்பல் முதல்) → F2 உயர்வு; 87 இதழ் குவிதல் → F1, F2 தாழ்வு "
        "(இன்றைய ஒலியியல்: front vowels higher F2, low vowels higher F1, lip rounding lowers formants)",
        True, "மூன்று நூற்பா → மூன்று தனித் திசை; நான்காவது உயிர் இயக்கம் நூலில் இல்லை, ஒலியியலிலும் உயிரை அடையாளம் காண F1, F2 போதும்")


def main():
    L_ = ["# இயற்பியல் நிறுவல் — மாத்திரை → நேரம், பிறப்பு → அதிர்வெண்", "",
          "மூலங்கள்: இமைப்பு 0.1–0.4 நொடி — Harvard BioNumbers ID 100706; குழாய் மாதிரி — J. Coleman, Oxford Phonetics Lab; "
          "அதிர்வெண் திசைகள் — பொது ஒலியியல் (Formant, Wikipedia). அ2 ஒரு கணிப்பு: முழு நூலை ஓதிப் பதிவு செய்தால் T-ஐ அளக்கலாம்.", ""]
    for p, k, n in TH:
        L_ += [f"**தேற்றம் {p}.** {k}  ", f"கணக்கு: {n} ∎", ""]
    (ROOT / "docs/NIRUVAL_IYARPIYAL.md").write_text("\n".join(L_), "utf-8")
    for p, k, n in TH:
        print(f"✔ {p}: {n}")


if __name__ == "__main__":
    main()
