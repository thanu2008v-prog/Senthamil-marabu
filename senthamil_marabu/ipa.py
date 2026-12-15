# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் (Thanushanthan Varnakulasingam) — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.
"""எழுத்து → ஒலி: தமிழ் உரையை நூல் விதிப்படி இரு அடுக்கில் IPA ஆக்குதல்.

அடுக்கு 1 — ஒலியன் /…/ (நூல்): எழுத்து ஒவ்வொன்றும் ஒரு ஒலியன்; மாத்திரை நூல்படி —
  குறில் 1, நெடில் 2 (எழு. 3, 4); மெய், ஆய்தம் ½ (எழு. 11, 12); குற்றியலுகரம், குற்றியலிகரம் ½ (எழு. 12);
  மகரக் குறுக்கம் ¼ (எழு. 13; னகாரத்தின் பின், வகாரத்தின் முன் — எழு. 52, 330).
  குற்றியலுகரம்: நெட்டெழுத்தின் பின்னும் தொடர்மொழி ஈற்றும் வல்லின உகரம் (எழு. 36) — kuri.saarbu_kuri அதே விதி.
  குற்றியலிகரம்: «மியா» (எழு. 34). ஒலியன் குறி Keane 2004 (scripts/build_oppeedu_oli.py அட்டவணை); ஆய்தம் ISO 15919 «ḵ».
அடுக்கு 2 — ஒலி […] (நவீன ஒலியியல்; ஒலிப்பு வேறுபாட்டை நூல் கூறவில்லை): வல்லினம் சொல்முதலிலும் இரட்டிப்பிலும் ஒலிப்பிலா,
  மெல்லினத்தின் பின் ஒலிப்புடை, உயிரிடையில் தளர்வு; ற்ற → tːr; ச்ச → t͡ɕt͡ɕ.
பயன்: python -m senthamil_marabu.ipa «உரை»   ·   from senthamil_marabu.ipa import ipa
"""
import json, re, sys, unicodedata
from fractions import Fraction as Fr

from .ezhuthu import letters

UYIR = "அஆஇஈஉஊஎஏஐஒஓஔ"
V_IPA = dict(zip(UYIR, ["ä", "äː", "i", "iː", "u", "uː", "e", "eː", "aɪ̯", "o", "oː", "aʊ̯"]))
C_IPA = dict(zip("கசடதபறஙஞணநமனயரலவழள", ["k", "t͡ɕ", "ʈ", "t̪", "p", "r", "ŋ", "ɲ", "ɳ", "n̪", "m", "n", "j", "ɾ", "l", "ʋ", "ɻ", "ɭ"]))
AYTHAM = "ḵ"
VAL = "கசடதபற"; MEL = "ஙஞணநமன"; KURIL = set("அஇஉஎஒ")
ALLO = {"க": ("k", "ɣ", "ɡ"), "ச": ("s", "s", "d͡ʑ"), "ட": ("ʈ", "ɽ", "ɖ"), "த": ("t̪", "ð", "d̪"), "ப": ("p", "β", "b"), "ற": ("r", "r", "dr")}
GEM = {"க": "k", "ச": "t͡ɕ", "ட": "ʈ", "த": "t̪", "ப": "p", "ற": "tː"}


def _kutriyal(L):
    """எழு. 36: ஈற்று வல்லின உகரம்; இரண்டு எழுத்துக்கு மேல், அல்லது இரண்டெழுத்தாய் முதல் நெடில்."""
    if len(L) < 2 or L[-1]["k"] != "உயிர்மெய்" or L[-1]["v"] != "உ" or L[-1]["c"] not in VAL:
        return False
    return len(L) > 2 or (L[0]["k"] in ("உயிர்", "உயிர்மெய்") and L[0]["v"] not in KURIL)


def segs(w):
    """சொல் → [(வகை, எழுத்து, ஒலியன், மாத்திரை, சான்று)] — வகை C / V / A"""
    L = [l for l in letters(w) if l["k"] != "பிற" and not l["vada"]]
    out = []; ku = _kutriyal(L); n = len(L)
    for i, l in enumerate(L):
        k, c, v = l["k"], l["c"], l["v"]
        if k == "ஆய்தம்": out.append(("A", "ஃ", AYTHAM, Fr(1, 2), "ஆய்தம் ½ (எழு. 2, 12)")); continue
        if k == "மெய்":
            mk = c == "ம" and ((i and L[i - 1]["k"] == "மெய்" and L[i - 1]["c"] == "ன") or (i + 1 < n and L[i + 1]["c"] == "வ"))
            out.append(("C", c, C_IPA[c] + ("̆" if mk else ""), Fr(1, 4) if mk else Fr(1, 2), "மகரக் குறுக்கம் ¼ (எழு. 13)" if mk else ""))
            continue
        if k == "உயிர்மெய்": out.append(("C", c, C_IPA[c], Fr(0), ""))
        if i == n - 1 and ku:
            out.append(("V", v, "ɯ", Fr(1, 2), "குற்றியலுகரம் ½ (எழு. 36, 12)"))
        elif (c, v) == ("ம", "இ") and i + 1 < n and (L[i + 1]["c"], L[i + 1]["v"]) == ("ய", "ஆ"):
            out.append(("V", v, "ɪ̆", Fr(1, 2), "குற்றியலிகரம் ½ (எழு. 34, 12)"))
        else:
            out.append(("V", v, V_IPA[v], Fr(1) if v in KURIL else Fr(2), ""))
    return out


def syllab(S, key=2):
    vi = [k for k, s in enumerate(S) if s[0] == "V"]; cut = set()
    for a, b in zip(vi, vi[1:]):
        cut.add(b - 1 if b - 1 > a and S[b - 1][0] in "CA" else b)
    return "".join(("." if k in cut else "") + s[key] for k, s in enumerate(S))


def allo(S):
    """அடுக்கு 2 — நவீன ஒலியியல் மாற்றொலி"""
    out = []
    for k, s in enumerate(S):
        typ, ch = s[0], s[1]
        p = S[k - 1] if k else None; nx = S[k + 1] if k + 1 < len(S) else None
        if typ == "C" and ch in ALLO:
            ini, iv, pn = ALLO[ch]
            if (p and p[0] == "C" and p[1] == ch) or (nx and nx[0] == "C" and nx[1] == ch):
                out.append("r" if ch == "ற" and p and p[1] == "ற" else GEM[ch])
            elif k == 0: out.append(ini)
            elif p and p[0] == "C" and p[1] in MEL: out.append(pn)
            elif p and p[0] == "V": out.append(iv)
            else: out.append(ini)
        else:
            out.append(s[2].replace("̆", "") if typ == "C" else s[2])
    return "".join(out)


def ipa(text):
    """உரை → [{சொல், ஒலியன், ஒலி, மாத்திரை, சான்று}]"""
    R = []
    for w in re.findall(r"[஀-௿]+", unicodedata.normalize("NFC", text)):
        S = segs(w)
        if not S: continue
        R.append({"சொல்": w, "ஒலியன்": "/" + syllab(S) + "/", "ஒலி": "[" + allo(S) + "]",
                  "மாத்திரை": str(sum((s[3] for s in S), Fr(0))), "சான்று": sorted({s[4] for s in S if s[4]})})
    return R


if __name__ == "__main__":
    for r in ipa(" ".join(sys.argv[1:]) or "தமிழ் பகல் பக்கம் பந்து பசு அது காடு பச்சை அஃது மரத்துக்கண் போலும் மன்றம் குற்றம் கேண்மியா"):
        print(json.dumps(r, ensure_ascii=False))
