import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# கற்பனை மூலநூல் — தமிழ் எழுத்துப் பிரதியும் இரும (binary) வடிவமும், விதி மாறாமல்.
#   Σ' அலகு → தமிழ் எழுத்து (K.tamil); சார்பு (x̆, y̆₁₁) → அதே எழுத்து + U+0306 (தற்கால எழுத்தில் தனி வடிவம் இல்லை — ezhuthu_oppeedu.py)
#   எண் உரு → தமிழ் எண் ௧…௯ ௰ ௱ ௲ (ezhuthu_oppeedu.tamil_en); ‖ § ‿ . ? , தத்தல், வரி அமைப்பு மாறாது.
#   இரும வடிவம்: «KMN\x01» + பைட் ஓட்டம் — விவரம் கீழே IRUMAM. Rust இணை: olaichuvadi/src/{tamil,irumam}.rs (பைட்டுக்குப் பைட் ஒன்று).
# விதி மாறாமை = மீள்தல்: தமிழ் → Σ' மற்றும் இரும → Σ' மூல உரையை எழுத்துக்கு எழுத்துத் தருகிறது; அதனால் moolanool_sothanai.py-இன் எல்லா விதியும் அப்படியே.
import hashlib, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
from moolanool_sothanai import parse

D = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
BREVE = "̆"
TD = dict(zip(range(1, 10), "௧௨௩௪௫௬௭௮௯")); TDI = {v: k for k, v in TD.items()}
TB = {"௰": 10, "௱": 100, "௲": 1000}


# ── எண் ────────────────────────────────────────────────────────────
def en_v(e): return K.en_uru_mathi(e.replace("⊕", " ⊕ "))      # உரையில் இடைவெளி இல்லை
def en_u(v): return K.en_uru(v).replace(" ", "")


def tamil_en(n):                                           # ezhuthu_oppeedu.tamil_en (1000 வரை போதும்: இந்நூலில் ≤ 656)
    h, r = divmod(n, 100); t, u = divmod(r, 10); o = ""
    if h: o += ("" if h == 1 else TD[h]) + "௱"
    if t: o += ("" if t == 1 else TD[t]) + "௰"
    if u: o += TD[u]
    return o


def tamil_en_mathi(s):
    tot, k = 0, None
    for ch in s:
        if ch in TDI: k = TDI[ch]
        elif ch in TB: tot += (k or 1) * TB[ch]; k = None
        else: raise ValueError(s)
    return tot + (k or 0)


# ── எழுத்து ────────────────────────────────────────────────────────
def tamil(u):
    return K.tamil(u) + (BREVE if u[0] in ("k", "m") else "")


def tamil_units(s):
    """தமிழ் எழுத்து → அலகு (Σ'). ஒரே வழி: மெய் + (புள்ளி | உயிர்க்குறி | இன்மை) [+ ˘]."""
    out, p, n = [], 0, len(s)
    while p < n:
        ch = s[p]
        if ch in K.YA:
            i = K.YA.index(ch) + 1; nx = s[p + 1] if p + 1 < n else ""
            if nx == "்":
                p += 2
                if p < n and s[p] == BREVE:
                    if i != 11: raise ValueError(s)
                    out.append(("m", 11, 0)); p += 1
                else: out.append(("y", i, 0))
                continue
            sg = nx if nx in K.SIGN and nx else ""
            j = K.XA.index(K.SIGN[sg]) + 1; p += 1 + len(sg)
            if p < n and s[p] == BREVE: out.append(("k", i, j)); p += 1
            else: out.append(("yx", i, j))
        elif ch in K.XA: out.append(("x", 0, K.XA.index(ch) + 1)); p += 1
        elif ch == "ஃ": out.append(("a", 0, 0)); p += 1
        else: raise ValueError(s[p:p + 8])
    for u in out:
        if u not in K.SIGMA_FULL: raise ValueError(u)
    return out


# ── உரை அமைப்பு (மூலநூல் வடிவம் — moolanool.py) ─────────────────
def render(P, letter, number):
    """P = parse() வெளியீடு → உரை. ‖ அதிகாரம் ‖, வெற்று வரி, § ஓத்து, நூற்பா எண் + தத்தல் + அடி."""
    blocks, a_cur, o_cur, lines = [], None, None, None
    for a, o, n, adis in P:
        if a != a_cur:
            blocks.append([f"‖{number(a)}‖", []]); a_cur, o_cur = a, None
        if o != o_cur:
            lines = [f"§{number(o)}"]; blocks[-1][1].append(lines); o_cur = o
        for k, ad in enumerate(adis):
            body = " ".join(letter(t) + ("‿" if j else "") + m for t, j, m in ad)
            lines.append((number(n) if k == 0 else "") + "\t" + body)
    return "\n\n".join(h + "\n\n" + "\n\n".join("\n".join(l) for l in oths) for h, oths in blocks) + "\n"


def to_tamil(P):
    return render(P, lambda t: "".join(tamil(u) for u in K.decode(t)), lambda e: tamil_en(en_v(e)))


def from_tamil(text):
    """தமிழ்ப் பிரதி → Σ' மூலநூல் உரை."""
    out = []
    for ln in text.split("\n"):
        if ln.startswith("‖"): out.append("‖" + en_u(tamil_en_mathi(ln.strip("‖"))) + "‖"); continue
        if ln.startswith("§"): out.append("§" + en_u(tamil_en_mathi(ln[1:]))); continue
        if "\t" not in ln: out.append(ln); continue
        tag, body = ln.split("\t", 1)
        seers = []
        for t in body.split(" "):
            m = t[-1] if t[-1] in "?,." else ""; t = t[:-1] if m else t
            j = t.endswith("‿"); t = t.rstrip("‿")
            seers.append("".join(K.sym(u) for u in tamil_units(t)) + ("‿" if j else "") + m)
        out.append((en_u(tamil_en_mathi(tag)) if tag else "") + "\t" + " ".join(seers))
    return "\n".join(out)


# ── இரும வடிவம் ───────────────────────────────────────────────────
IRUMAM = """KMN\\x01 தலைப்பு (4 பைட்), பின் பைட் ஓட்டம்:
  0x00–0xD7  உயிர்மெய் yᵢxⱼ   = (i−1)·12 + (j−1)
  0xD8–0xE3  உயிர் xⱼ         = 0xD8 + j−1
  0xE4–0xF5  மெய் yᵢ          = 0xE4 + i−1
  0xF6       ஆய்தம் ∴
  0xF7 c     சார்பு yᵢx̆ⱼ      c = உயிர்மெய்க் குறி (i, j)
  0xF8       மகரக் குறுக்கம் y̆₁₁
  0xF9 f     சீர் முடிவு      f: bit0 = ‿, bit1–2 = நிறுத்தம் (0 இல்லை, 1 '.', 2 '?', 3 ',')
  0xFA       புது அடி
  0xFB h l   புது நூற்பா, எண் (u16, பெரு முனை)
  0xFC n     புது ஓத்து
  0xFD n     புது அதிகாரம்
  0xFE, 0xFF ஒதுக்கப்பட்டவை"""
MARK = {"": 0, ".": 1, "?": 2, ",": 3}; MARKI = {v: k for k, v in MARK.items()}


def ucode(u):
    t, i, j = u
    if t == "yx": return [(i - 1) * 12 + j - 1]
    if t == "x": return [0xD8 + j - 1]
    if t == "y": return [0xE4 + i - 1]
    if t == "a": return [0xF6]
    if t == "k": return [0xF7, (i - 1) * 12 + j - 1]
    return [0xF8]


def to_irumam(P):
    b, a_cur, o_cur = bytearray(b"KMN\x01"), None, None
    for a, o, n, adis in P:
        if a != a_cur: b += bytes([0xFD, en_v(a)]); a_cur, o_cur = a, None
        if o != o_cur: b += bytes([0xFC, en_v(o)]); o_cur = o
        b += bytes([0xFB]) + en_v(n).to_bytes(2, "big")
        for ad in adis:
            b.append(0xFA)
            for t, j, m in ad:
                for u in K.decode(t): b += bytes(ucode(u))
                b += bytes([0xF9, int(j) | MARK[m] << 1])
    return bytes(b)


def from_irumam(b):
    """இரும → parse() வடிவம் [(அதிகாரம், ஓத்து, எண், அடிகள்)]."""
    if b[:4] != b"KMN\x01": raise ValueError("தலைப்பு")
    EN = en_u
    P, a, o, seer, p = [], None, None, [], 4
    while p < len(b):
        c = b[p]; p += 1
        if c <= 0xD7: seer.append(("yx", c // 12 + 1, c % 12 + 1))
        elif c <= 0xE3: seer.append(("x", 0, c - 0xD7))
        elif c <= 0xF5: seer.append(("y", c - 0xE3, 0))
        elif c == 0xF6: seer.append(("a", 0, 0))
        elif c == 0xF7: d = b[p]; p += 1; seer.append(("k", d // 12 + 1, d % 12 + 1))
        elif c == 0xF8: seer.append(("m", 11, 0))
        elif c == 0xF9:
            f = b[p]; p += 1
            P[-1][3][-1].append(("".join(K.sym(u) for u in seer), bool(f & 1), MARKI[f >> 1])); seer = []
        elif c == 0xFA: P[-1][3].append([])
        elif c == 0xFB: P.append((a, o, EN(int.from_bytes(b[p:p + 2], "big")), [])); p += 2
        elif c == 0xFC: o = EN(b[p]); p += 1
        elif c == 0xFD: a = EN(b[p]); p += 1
        else: raise ValueError(hex(c))
    if seer: raise ValueError("முடியாச் சீர்")
    return P


def sigma_text(P):
    return render(P, lambda t: t, lambda e: e)


def run(src, stem):
    text = unicodedata.normalize("NFC", open(src, encoding="utf-8").read())
    P = parse(text)
    ta, bi = to_tamil(P), to_irumam(P)
    T = [("Σ' உரை அமைப்பு மீளுருவாக்கம் = மூல உரை (render ∘ parse)", sigma_text(P) == text)]
    T.append(("தமிழ்ப் பிரதி → Σ' = மூல உரை, எழுத்துக்கு எழுத்து (விதி மாறாமை)", from_tamil(ta) == text))
    T.append(("இரும → Σ' = மூல உரை, எழுத்துக்கு எழுத்து", sigma_text(from_irumam(bi)) == text))
    allowed = set("".join(K.tamil(u) for u in K.SIGMA_FULL)) | set("௧௨௩௪௫௬௭௮௯௰௱௲‖§\t\n ‿?,.") | {BREVE}
    T.append(("தமிழ்ப் பிரதியில் தமிழ் எழுத்து, தமிழ் எண், ˘, ‖ § ‿ . ? , மட்டும் — x / y / ε இல்லை", set(ta) <= allowed))
    nu = sum(1 for *_, adis in P for ad in adis for t, _, _ in ad for _ in K.decode(t))
    T.append((f"நூற்பா {len(P)}; அலகு {nu}", len(P) == 1602))
    open(os.path.join(D, stem + "_tamil.txt"), "w", encoding="utf-8", newline="\n").write(ta)
    open(os.path.join(D, stem + ".bin"), "wb").write(bi)
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(f"{sum(ok for _, ok in T)}/{len(T)} | {stem} | தமிழ் SHA {hashlib.sha256(ta.encode()).hexdigest()[:12]} | இரும {len(bi)} பைட் SHA {hashlib.sha256(bi).hexdigest()[:12]}")
    return all(ok for _, ok in T)


if __name__ == "__main__":
    ok = True
    for stem in ("karpanai_moolanool", "karpanai_vidhi_moolanool"):
        ok &= run(os.path.join(D, stem + ".txt"), stem)
    sys.exit(0 if ok else 1)
