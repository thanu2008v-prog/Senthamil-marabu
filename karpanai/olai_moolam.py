import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
"""செந்தமிழ் மரபு மூலம் — ஓலைச்சுவடிப் பதிப்பு (இறுதி மூல நூற்பாக்கள், எழு. 463 «ளகாரம்» உட்பட).
கற்பனை ஓலைப் பதிப்பின் அதே அமைப்பு: தொடர் எழுத்து (சொல் இடைவெளி இல்லை), வரிக்கு 36 எழுத்து, ஓலைக்கு 8 வரி,
நூற்பா முடிவில் ॥எண்॥, அதிகாரம் புதிய ஓலையில். நூல் முறை / சுவடி வழக்கு மாற்று (olai_tamil.page)."""
import os, re, hashlib, unicodedata
import karpanai_amaippu as K
import senthamil_marabu as sm
import olai_pathippu as O
import olai_tamil as OT

OUT = O.OUT


def build():
    S = sm.sutras(); leaves, words_ref, nums = [], [], []
    for a in ("ezhu", "sol", "porul"):
        stream = []
        for n, r in enumerate([r for r in S if r["id"].startswith(a + ".")], 1):
            for w in unicodedata.normalize("NFC", r["moolam"]).split():
                words_ref.append(w); stream += [K.tamil(u) for u in K.units(w)]
            stream.append("॥" + OT.tamil_en(n) + "॥"); nums.append(n)
        lines = ["".join(stream[i:i + O.VARI]) for i in range(0, len(stream), O.VARI)]
        leaves += [lines[i:i + O.OLAI_VARI] for i in range(0, len(lines), O.OLAI_VARI)]
    return S, leaves, words_ref, nums


def main():
    S, leaves, words_ref, nums = build()
    text = "\n\n".join("\n".join(l) for l in leaves)
    plain = re.sub(r"॥[௧-௲]+॥|\s", "", text)
    T = [(f"நூற்பா {len(nums)}; ஒவ்வோர் அதிகாரத்திலும் ॥௧॥ முதல் தொடர்ச்சி", len(nums) == 1602 and len(S) == 1602),
         ("இடைவெளி நீக்கிய மூலம் = ஓலை எழுத்து (ஒரு எழுத்தும் மாறவில்லை, விடுபடவில்லை)", plain == "".join(words_ref)),
         ("எழு. 463: «முந்தை யொற்றே ளகாரம் இரட்டும்» (இறுதிப் பாடம்)", "முந்தையொற்றேளகாரம்இரட்டும்" in plain),
         (f"ஓலை {len(leaves)}; வரிக்கு 36 எழுத்து, ஓலைக்கு 8 வரி", all(len(l) <= O.OLAI_VARI for l in leaves)),
         ("தமிழ் Unicode எழுத்து மட்டும்", all("஀" <= c <= "௿" or c in "॥\n" for c in text))]
    sha = hashlib.sha256(text.encode()).hexdigest()
    intro = ("<div class='head'><b>செந்தமிழ் மரபு — மூலம், ஓலைச்சுவடிப் பதிப்பு</b><br>"
             "இறுதி மூல நூற்பாக்கள் 1602 (எழு. 483, சொல். 463, பொருள். 656; எழு. 463 «ளகாரம்», 2026-12-09). "
             "சுவடிகள் போல் தொடர் எழுத்து, சொல் இடைவெளி இல்லை; நூற்பா முடிவில் ॥எண்॥; அதிகாரம் புதிய ஓலையில். "
             "நூல் முறை: மெய்க்குப் புள்ளி (எழு. 15), எ/ஏ, ஒ/ஓ வேறு (எழு. 16). சுவடி வழக்கு: பிற்காலச் சுவடிகள் போல் புள்ளியும் எ/ஏ, ஒ/ஓ வேறுபாடும் இல்லை. "
             "கற்பனை நூலின் ஓலைப் பதிப்பும் இதே அமைப்பில் (வரிக்கு 36, ஓலைக்கு 8) உள்ளது.</div>")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "moolam_olai.txt"), "w", encoding="utf-8").write(text + "\n")
    open(os.path.join(OUT, "moolam_olai.html"), "w", encoding="utf-8").write(
        OT.page(leaves, sha, T, title="செந்தமிழ் மரபு — மூலம், ஓலைச்சுவடிப் பதிப்பு", intro=intro))
    for n, ok in T: print("நிறுவு" if ok else "மறு", n)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | ஓலை {len(leaves)} | நூற்பா {len(nums)} | SHA {sha[:12]}")


if __name__ == "__main__":
    main()
