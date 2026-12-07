# © 2026 Thanushanthan Varnakulasingam — செந்தமிழ் மரபு. அனைத்து உரிமைகளும் காக்கப்பட்டவை.
"""விதி மொழி (.விதி) பகுப்பி.

வடிவம்: { விசை: மதிப்பு } அகராதி, ( … ) பட்டியல், «…» சரம், பிற சொல் அணு,
«…»-க்கு வெளியே # முதல் வரி இறுதி வரை குறிப்பு.
ஒரே அகராதியில் ஒரு விசை பலமுறை வந்தால் அதன் மதிப்புகள் `Pala` பட்டியலாகும்.

நூலின் சொல்லை மாற்றாது வாசிக்க மட்டும்.
    python3 tamizh_kuriyiyal/vithi_parser.py tamizh_kuriyiyal/விதிகள்.விதி
"""
import re
import sys

_TOK = re.compile(r"«[^«»]*»|[{}()]|[^\s{}()«»]+")


class Pala(list):
    """ஒரே விசைக்குப் பல மதிப்பு."""


def _strip_comment(line):
    depth = 0
    for j, c in enumerate(line):
        if c == "«":
            depth += 1
        elif c == "»":
            depth -= 1
        elif c == "#" and depth == 0:
            return line[:j]
    return line


def tokens(text):
    return _TOK.findall("\n".join(_strip_comment(l) for l in text.split("\n")))


def parse(text):
    toks = tokens(text)
    i = 0

    def val():
        nonlocal i
        t = toks[i]
        if t == "{":
            i += 1
            d = {}
            while toks[i] != "}":
                k = toks[i]
                if not k.endswith(":"):
                    raise SyntaxError(f"விசை எதிர்பார்ப்பு, கிடைத்தது {k!r} (குறி {i})")
                i += 1
                k = k[:-1]
                v = val()
                if k in d:
                    if not isinstance(d[k], Pala):
                        d[k] = Pala([d[k]])
                    d[k].append(v)
                else:
                    d[k] = v
            i += 1
            return d
        if t == "(":
            i += 1
            out = []
            while toks[i] != ")":
                out.append(val())
            i += 1
            return out
        if t in "})":
            raise SyntaxError(f"எதிர்பாராத {t!r} (குறி {i})")
        i += 1
        return t[1:-1] if t.startswith("«") else t

    v = val()
    if i != len(toks):
        raise SyntaxError(f"மீதி குறிகள்: {len(toks) - i}")
    return v


if __name__ == "__main__":
    d = parse(open(sys.argv[1], encoding="utf-8").read())
    print(" ".join(d))
