"""எழுத்து அட்டவணை — நூலின் எழுத்து வடிவம் அல்ல, அட்டவணை இடம் (எழு. 1, 2, 8, 9, 17, 18).

நூல் எழுத்தை வரைந்து காட்டவில்லை; பெயரால் (அகரம், ஐகாரம், யஃகான், மஃகான்) சுட்டுகிறது. வடிவு பற்றி நூல் சொல்வது
புள்ளியும் உருவும் மட்டுமே:
  மெய் — புள்ளியொடு நிலையல் (எழு. 15); எகர ஒகரமும் அற்றே (16); மகரக் குறுக்கம் — உட்பெறு புள்ளி (14);
  புள்ளி இல்லா மெய் — உருவு உருவாகி அகரமோடு உயிர்த்தல்; ஏனை உயிரோடு உருவு திரிந்து உயிர்த்தல் (17).
ஆகவே இன்றைய அச்சு (அ, க, கா …) அட்டவணையின் ஒரு வரைவு மட்டும். இங்கு ஒவ்வொரு எழுத்தும் (மெய் 0–18, உயிர் 0–12) என்ற
அட்டவணை இடமாகவே நிற்கும்; ஆய்தம் «ஃ» (எழு. 2). மொழி = எழுத்துத் தொடர் (எழு. 45) — இடைவெளியும் அச்சின் வரைவு.
"""
import unicodedata

UYIR = "அஆஇஈஉஊஎஏஐஒஓஔ"                      # எழு. 8 — ஔகார இறுவாய்ப் பன்னீர் எழுத்து
MEY = "கஙசஞடணதநபமயரலவழளறன"                    # எழு. 9 — னகார இறுவாய்ப் பதினெண் எழுத்து
SIGN = "ாிீுூெேைொோௌ"   # ஆ … ஔ — «உருவு திரிந்து» (எழு. 17)
PULLI = "்"                                       # எழு. 15
AYTHAM = "ஃ"
ARAI = " \n"                                      # மொழி / அடி எல்லை — அச்சின் அடுக்கு


def kuri(text):
    """அச்சு → அட்டவணை இடங்கள்: (மெய் 1–18 | 0, உயிர் 1–12 | 0); ஆய்தம் (-1, 0); இடைவெளி/வரி அப்படியே."""
    t = unicodedata.normalize("NFC", text)
    out, i = [], 0
    while i < len(t):
        ch = t[i]
        if ch in UYIR:
            out.append((0, UYIR.index(ch) + 1)); i += 1
        elif ch == AYTHAM:
            out.append((-1, 0)); i += 1
        elif ch in MEY:
            m = MEY.index(ch) + 1
            nx = t[i + 1] if i + 1 < len(t) else ""
            if nx == PULLI:
                out.append((m, 0)); i += 2
            elif nx and nx in SIGN:
                out.append((m, SIGN.index(nx) + 2)); i += 2
            else:
                out.append((m, 1)); i += 1                   # புள்ளி இல்லா மெய் — அகரமோடு (எழு. 17)
        elif ch in ARAI:
            out.append(ch); i += 1
        else:
            raise ValueError(f"அட்டவணையில் இல்லை: {ch!r} (U+{ord(ch):04X}) — எழு. 1, 2")
    return out


def varai(codes):
    """அட்டவணை இடங்கள் → இன்றைய அச்சு (ஒரு வரைவு மட்டும்)."""
    s = []
    for c in codes:
        if isinstance(c, str):
            s.append(c)
        elif c == (-1, 0):
            s.append(AYTHAM)
        elif c[0] == 0:
            s.append(UYIR[c[1] - 1])
        elif c[1] == 0:
            s.append(MEY[c[0] - 1] + PULLI)
        elif c[1] == 1:
            s.append(MEY[c[0] - 1])
        else:
            s.append(MEY[c[0] - 1] + SIGN[c[1] - 2])
    return "".join(s)


def mozhigal(codes):
    """எழுத்துத் தொடர் → மொழிகள் (அச்சு இடைவெளி வழி); ஒவ்வொன்றின் வகை — எழு. 45."""
    out, cur = [], []
    for c in codes + [" "]:
        if isinstance(c, str):
            if cur:
                n = len(cur)
                out.append((cur, "ஓரெழுத்து ஒருமொழி" if n == 1 else "ஈரெழுத்து ஒருமொழி" if n == 2 else "தொடர்மொழி"))
            cur = []
        else:
            cur.append(c)
    return out
