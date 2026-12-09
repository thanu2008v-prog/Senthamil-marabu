import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# கற்பனை மூலநூல் — சூத்திரங்கள் மட்டும் (என் கற்பனை அமைப்பு முறையில்). உரை, தேற்றம், நிறுவல் தனிக் கோப்புகளில்; இங்கு இல்லை.
# முறை:  ‖εₐ‖ அதிகாரம் · §εₒ ஓத்து · நூற்பா எண் εₙ (அதிகாரந்தோறும் ε₁ முதல்) · ஒரு வரி = ஒரு அடி · சீர் இடைவெளியால் ·
#        பிரிந்த சொல்லின் முன் துண்டு ‿ இல் முடியும் · நிறுத்தம் . ? , (என் நிறுத்த அடுக்கு) · குறி Σ' (x, y, ∴, ˘).
import hashlib, html, json, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
import senthamil_marabu as sm

OUT = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
JOIN = "‿"
EN = lambda n: K.en_uru(n).replace(" ", "")


def build():
    S = sm.sutras()
    for r in S: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
    book = K.generate(S)
    lines, index = [], {}
    adh_no, othu_no, prev_a, prev_o, n = 0, 0, None, None, 0
    for b in book:
        a = b["id"].split(".")[1]
        if a != prev_a:
            adh_no += 1; othu_no = 0; n = 0; prev_o = None
            if lines: lines.append("")
            lines.append("‖" + EN(adh_no) + "‖")
        if b["ஓத்து"] != prev_o:
            othu_no += 1; lines.append(""); lines.append("§" + EN(othu_no))
        prev_a, prev_o = a, b["ஓத்து"]
        n += 1
        flat = [(li, k) for li, ad in enumerate(b["அடி"]) for k in range(len(ad["சீர்"]))]
        joined = {flat[g[i]] for g in b["குழு"] for i in range(len(g) - 1)}          # அடுத்ததோடு இணையும் துண்டு
        tag = EN(n)
        for li, ad in enumerate(b["அடி"]):
            toks = []
            for k, (w, m) in enumerate(zip(ad["சீர்"], ad["நிறுத்தம்"])):
                toks.append("".join(K.sym(u) for u in w) + (JOIN if (li, k) in joined else "") + m)
            lines.append((tag if li == 0 else " " * 0) + ("\t" if True else "") + " ".join(toks))
        index[f"{EN(adh_no)}:{tag}"] = {"நூற்பா": b["id"][2:], "அதிகாரம்": adh_no, "ஓத்து": othu_no, "எண்": n}
    return "\n".join(lines) + "\n", index


def page(text, sha):
    out = []
    for ln in text.split("\n"):
        if ln.startswith("‖"): out.append(f"<h2>{html.escape(ln)}</h2>")
        elif ln.startswith("§"): out.append(f"<h3>{html.escape(ln)}</h3>")
        elif "\t" in ln:
            tag, body = ln.split("\t", 1)
            out.append(f"<div class='ln'><span class='n'>{html.escape(tag)}</span><span class='b'>{html.escape(body)}</span></div>")
    css = """body{margin:0;background:#faf7f0;color:#222;font-family:'Noto Sans Mono','DejaVu Sans Mono',monospace}
.w{max-width:1100px;margin:0 auto;padding:28px 16px}h2{font-size:22px;text-align:center;margin:36px 0 8px;letter-spacing:2px}
h3{font-size:15px;color:#7a5a20;margin:22px 0 6px}.ln{display:flex;gap:14px;font-size:14px;line-height:1.9}
.n{min-width:120px;text-align:right;color:#9a7a40;font-size:12px}.b{white-space:pre-wrap}.sha{color:#999;font-size:10px;text-align:center;margin:30px 0}"""
    return ("<!DOCTYPE html><html lang='ta'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>கற்பனை மூலநூல்</title><style>" + css + "</style></head><body><div class='w'>" + "".join(out)
            + f"<div class='sha'>{sha}</div></div></body></html>")


if __name__ == "__main__":
    text, index = build()
    sha = hashlib.sha256(text.encode()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "karpanai_moolanool.txt"), "w", encoding="utf-8").write(text)
    open(os.path.join(OUT, "karpanai_moolanool.html"), "w", encoding="utf-8").write(page(text, sha))
    json.dump(index, open(os.path.join(OUT, "karpanai_moolanool_thodarbu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"நூற்பா {len(index)} | SHA {sha[:12]}")
