import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""கற்பனை அமைப்பு — ஒரே மூலம் (பூரண வடிவம்).

குறியீடு: xⱼ உயிர் (எழு. 85–87 வரிசை), yᵢ மெய் (19–21 வரிசை), yᵢxⱼ உயிர்மெய் (17, 18), ∴ ஆய்தம் (2); k = ஓரளபு (3).
கோள்கள் = நூற்பாக்கள். தேற்றங்கள் = கோள்களிலிருந்து வருவது. இங்குள்ள ஒவ்வொரு விதியும் ஒருமுறை மட்டும் வரையறுக்கப்படுகிறது.
திருத்தங்கள் (2026-12-09): எழு. 74 நிரனிறை (சொல். 405); குறைந்த அடி = சொற்சீர் அடி (பொருள். 470, 471, 515, 428);
356 / 355 கூன் தேற்றம்; மெய்ம்மயக்கம் மூன்று கூறு நூற்பா (எழு. 23–30).
"""
import collections, hashlib
import random, re

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
XA = "அஆஇஈஎஏஐஉஊஒஓஔ"
YA = "கசடதபறஙஞணநமனயரலவழள"
SIGN = {"": "அ", "ா": "ஆ", "ி": "இ", "ீ": "ஈ", "ு": "உ", "ூ": "ஊ", "ெ": "எ", "ே": "ஏ", "ை": "ஐ", "ொ": "ஒ", "ோ": "ஓ", "ௌ": "ஔ"}
SIGN_OF = {v: k for k, v in SIGN.items()}
N, X = range(1, 19), range(1, 13)
KURIL = {1, 3, 5, 8, 10}                                   # எழு. 3
V, M_, I_ = set(range(1, 7)), set(range(7, 13)), set(range(13, 19))   # எழு. 19, 20, 21

# ── 1. எழுத்து அலகு ────────────────────────────────────────────────
def units(word):
    """சொல் → அலகுகள் (t, i, j); t ∈ {x, y, yx, a}. Σ-க்கு வெளியே எனில் ValueError."""
    out, k, n = [], 0, len(word)
    while k < n:
        ch = word[k]
        if ch in YA:
            nx = word[k + 1] if k + 1 < n else ""
            if nx == "்":
                out.append(("y", YA.index(ch) + 1, 0)); k += 2
            else:
                s = nx if nx in SIGN and nx else ""
                out.append(("yx", YA.index(ch) + 1, XA.index(SIGN[s]) + 1)); k += 1 + len(s)
        elif ch in XA:
            out.append(("x", 0, XA.index(ch) + 1)); k += 1
        elif ch == "ஃ":
            out.append(("a", 0, 0)); k += 1
        else:
            raise ValueError(ch)
    return out


def sym(u):
    t, i, j = u
    if t == "a": return "∴"
    if t == "k": return f"y{i}x\u0306{j}".translate(SUB)          # சார்பு: குறுகிய இ / உ (எழு. 2, 34–37)
    if t == "m": return "y\u0306₁₁"                                 # மகரக் குறுக்கம் (எழு. 13)
    return {"x": f"x{j}", "y": f"y{i}", "yx": f"y{i}x{j}"}[t].translate(SUB)


def tamil(u):                                              # பிரதி (உ17) — நிறுவலுக்குப் பின் மட்டும்
    t, i, j = u
    if t == "k": t = "yx"                                  # சார்பு எழுத்துக்குத் தமிழில் தனி வரிவடிவம் இல்லை — அதே எழுத்து
    if t == "m": t, i = "y", 11
    return {"x": lambda: XA[j - 1], "y": lambda: YA[i - 1] + "்", "a": lambda: "ஃ",
            "yx": lambda: YA[i - 1] + SIGN_OF[XA[j - 1]]}[t]()


SIGMA = [("x", 0, j) for j in X] + [("y", i, 0) for i in N] + [("yx", i, j) for i in N for j in X] + [("a", 0, 0)]
# சார்பெழுத்து (எழு. 2, 12, 13, 34–37): குற்றியலிகரம் — மியா (34, மகரம்), புணர்ச்சி (35, வல்லினம்); குற்றியலுகரம் — வல்லினம் (36); மகரக் குறுக்கம் (13)
SAARBU = [("k", 11, 3)] + [("k", i, 3) for i in range(1, 7)] + [("k", i, 8) for i in range(1, 7)] + [("m", 11, 0)]
SIGMA_FULL = SIGMA + SAARBU
VOWELY = ("x", "yx", "k")
# ஈரொற்று (இரண்டு புள்ளி அடுத்தடுத்து): ய ர ழ ஒற்றக் க ச த ப ங ஞ ந ம (எழு. 48); னகார மகாரம் (எழு. 51)
EERORRU = lambda a, b: (a in (13, 14, 17) and b in (1, 2, 4, 5, 7, 8, 10, 11)) or (a == 12 and b == 11)


def M(u, ai=54):                                           # எழு. 3, 4, 10, 11, 12; ஐ இரு வடிவம்: 54 அஇ → 2k, 56 அய் → 3k/2 — இரண்டும் ஏற்பு
    t, i, j = u
    if t in ("y", "a", "k"): return 0.5                    # எழு. 11, 12 (சார்பு மூன்றும் அரை)
    if t == "m": return 0.25                               # எழு. 13
    if j == 7 and ai == 56: return 1.5
    return 1 if j in KURIL else 2


# ── 2. மெய்ம்மயக்கம் — மூன்று கூறு நூற்பா ─────────────────────────────
RECT = {23: ({3, 6, 15, 18}, {1, 2, 5}), 24: ({15, 18}, {13, 16}), 26: ({9, 12}, {1, 2, 5, 8, 11, 13, 16}),
        27: ({8, 10, 11, 16}, {13}), 28: ({11}, {16}), 29: ({13, 14, 17}, {1, 2, 4, 5, 7, 8, 10, 11, 13, 16})}


def E_why(a, b):
    if a == b and a not in (14, 17): return "மூலைவிட்டம் (எழு. 30)"
    if a - b == 6 and b in V: return "நகர்வு (எழு. 25)"
    for n, (L, R) in RECT.items():
        if a in L and b in R: return f"செவ்வகம் (எழு. {n})"
    return None


E = {(a, b) for a in N for b in N if E_why(a, b)}
SUCC = {a: [b for b in N if (a, b) in E] for a in N}


# ── 3. மொழிமுதல், மொழியீறு ─────────────────────────────────────────
def mudhal(u):                                             # எழு. 59–65
    t, i, j = u
    if t in ("k", "m", "a"): return None                   # சார்பு மொழிமுதல் ஆகா (101: சார்ந்து வரின் அல்லது)
    if t == "x": return "எழு. 59"
    if t != "yx": return None
    if i in {1, 4, 5, 10, 11}: return "எழு. 60"
    if i == 2 and j not in {1, 7, 12}: return "எழு. 62"
    if i == 16 and j not in {8, 9, 10, 11}: return "எழு. 63"
    if i == 8 and j in {2, 5, 10}: return "எழு. 64"
    if i == 13 and j == 2: return "எழு. 65"
    return None


def eeru(u):                                               # எழு. 69–74 (74 நிரனிறை — சொல். 405), 78
    t, i, j = u
    if t == "y": return "எழு. 78" if i >= 8 else None
    if t == "a": return None
    if t == "k": return "எழு. 36" if j == 8 else "எழு. 35"   # குற்றியலுகர ஈறு; குற்றியலிகரம் வருமொழி யகரம் முன்
    if t == "m": return "எழு. 78"                                # மகரக் குறுக்கமும் மகர ஈறே
    if j == 12: return "எழு. 70" if t == "yx" and i in {1, 16} else None
    if t == "yx":
        if j == 5: return None                             # 71
        if j == 10 and i != 10: return None                # 72
        if i == 8 and j in {6, 11}: return None            # 73
        if (i, j) in {(10, 8), (16, 9)}: return None       # 74 — நிரனிறை
    return "எழு. 69"


KAPPA = {2: 1, 4: 3, 6: 5, 9: 8, 11: 10, 7: 3, 12: 8}      # அளபெடை — எழு. 6, 41, 42


def inner(us):
    """சொல்லுக்குள்: நி-5 மயக்கம், நி-6 தனி உயிர், நி-7 ஆய்தம். பிழையெனில் அதன் பெயர்."""
    for a, b in zip(us, us[1:]):
        if a[0] in ("y", "m") and b[0] in ("y", "yx", "k") and (a[1], b[1]) not in E: return "நி-5"
        if a[0] in ("y", "m") and b[0] in ("y", "m") and not EERORRU(a[1], b[1]): return "நி-8"      # ஈரொற்று: எழு. 48, 51
        if b[0] == "x" and not (a[0] in VOWELY and KAPPA.get(a[2]) == b[2]): return "நி-6"
    for p, u in enumerate(us):
        if u[0] == "a" and not (p > 0 and us[p - 1][0] in VOWELY and us[p - 1][2] in KURIL and p + 1 < len(us)
                                and us[p + 1][0] in ("yx", "k") and us[p + 1][1] in V): return "நி-7"
    return None


def faults(us):
    f = []
    if not mudhal(us[0]) and not (us[0] == ("k", 11, 3) and len(us) > 1 and us[1] == ("yx", 13, 2)): f.append("நி-3")   # மியா (எழு. 34)
    if not eeru(us[-1]): f.append("நி-4")
    r = inner(us)
    if r: f.append(r)
    return f


# ── 4. அசை, சீர், அடி ───────────────────────────────────────────────
def asai(us):                                              # பொருள். 312
    out, k = [], 0
    while k < len(us):
        if us[k][0] in ("y", "a", "m"): k += 1; continue
        nx = us[k + 1] if k + 1 < len(us) else None
        if us[k][2] in KURIL and nx and nx[0] in VOWELY:
            out.append("நிரை"); k += 2
        else:
            out.append("நேர்"); k += 1
    return out


def vcount(us): return sum(1 for u in us if u[0] in VOWELY)          # பொருள். 351

ADI = [("குறளடி", 4, 6, "பொருள். 344"), ("சிந்தடி", 7, 9, "பொருள். 345"), ("நேரடி", 10, 14, "பொருள். 346"),
       ("நெடிலடி", 15, 17, "பொருள். 347"), ("கழிநெடிலடி", 18, 20, "பொருள். 348")]


def adi(n):
    """அடி வகை; 4-க்குக் குறைவெனில் சொற்சீர் அடி (470, 471 → 515 → 428); 20-க்கு மேல் எனில் None."""
    for name, lo, hi, nu in ADI:
        if lo <= n <= hi: return name, nu
    if n < 4: return "சொற்சீர் அடி", "பொருள். 515, 428"
    return None


def thaangum(lo, hi, k): return k <= hi - lo          # 356 தேற்றம்: வகை [lo,hi] k அளவுக் கூனை வகை மாறாமல் தாங்கும்


# ── 5. மூல நூல் விலக்குத் தீர்வு (பாடம் மாற்றாமல்) ───────────────────────
NAME = re.compile(r"(கர|கார|ஃகான்|கான்|னஃகான்)")


def groups(toks):
    """பிரிந்த சொல் இணைப்பு (சீர்ப் பிரிப்பு): தனியே பிழைபடும் அடுத்தடுத்த துண்டுகள் இணைந்து கோள் ஏற்றால் ஒரே குழு. ⟶ [[k…]]"""
    U = [units(w) for w in toks]
    grp = [[k] for k in range(len(toks))]
    gU = lambda g: [u for k in g for u in U[k]]
    changed = True
    while changed:
        changed = False
        for gi in range(len(grp)):
            f = faults(gU(grp[gi]))
            if not f: continue
            for a, b in ([(gi - 1, gi), (gi, gi + 1)] if "நி-3" in f else [(gi, gi + 1), (gi - 1, gi)]) + [(gi - 1, gi + 1)]:
                if 0 <= a and b < len(grp):
                    m = [k for g in grp[a:b + 1] for k in g]
                    if len(m) <= 4 and not faults(gU(m)):
                        grp[a:b + 1] = [m]; changed = True; break
            if changed: break
    return grp


def resolve(text):
    """ஒரு நூற்பா → [(வகை, சொல்)]; பிழையில்லாச் சொற்கள் தவிர. 'தீராதவை' வெறுமையாக இருக்க வேண்டும்."""
    toks = [w for ln in text.split("\n") for w in ln.split()]
    U = [units(w) for w in toks]
    grp = groups(toks)
    gU = lambda g: [u for k in g for u in U[k]]
    out = []
    for g in grp:
        w = " + ".join(toks[k] for k in g); us = gU(g); f = faults(us); k = g[0]
        if len(g) > 1 and not f: out.append(("பிரிந்த சொல் (சீர்ப் பிரிப்பு)", w)); continue
        if not f: continue
        cut = [p for p in range(1, len(us)) if us[p][0] == "x"]
        if cut and all(not faults(p) or all(u[0] in ("x", "yx") for u in p) for p in (us[:cut[0]], us[cut[0]:])):
            out.append(("சேர்த்து எழுதிய இரு சொல் (எழு. 107)", w)); continue
        lead = 0
        while lead < len(us) and us[lead][0] == "yx" and us[lead][2] == 1: lead += 1
        single = len(us) == 1 and any(0 <= j < len(toks) and len(U[j]) == 1 for j in (g[0] - 1, g[-1] + 1))
        if single or all(u[0] in ("x", "a") for u in us) or (len(us) <= 3 and lead == len(us)) or (lead >= 2 and "நி-3" in f):
            out.append(("எழுத்தைச் சுட்டல் (எழு. 46, 66)", w)); continue
        if NAME.search(w) or (f == ["நி-3"] and k > 0 and NAME.search(toks[k - 1] + w)):
            out.append(("தம்பெயர் (எழு. 66)", w)); continue
        if f == ["நி-4"] and us[-1][0] == "y" and g[-1] + 1 < len(toks) and U[g[-1] + 1][0][0] in ("y", "yx") \
                and (us[-1][1], U[g[-1] + 1][0][1]) in E:
            out.append(("புணர்ச்சி ஒற்று (எழு. 107, 109)", w)); continue
        out.append(("தீராதவை", w + " " + ",".join(f)))
    return out


# ── 6. கற்பனை நூல் உருவாக்கம் ─────────────────────────────────────────
INI = [u for u in SIGMA if u[0] in ("x", "yx") and mudhal(u)]


def make_word(pattern, rnd):
    for _ in range(20000):
        us = []
        for p, a in enumerate(pattern):
            last = p == len(pattern) - 1
            after = us[-1][1] if us and us[-1][0] == "y" else None
            def v(short):
                js = [j for j in X if short is None or (j in KURIL) == short]
                if not us: return rnd.choice([u for u in INI if u[2] in js])
                return ("yx", rnd.choice(SUCC[after] if after else list(N)), rnd.choice(js))
            if a == "நிரை":
                us.append(v(True)); us.append(("yx", rnd.choice(list(N)), rnd.choice(list(X))))
            else:
                us.append(v(None))
            if (a == "நேர்" and us[-1][2] in KURIL and not last) or rnd.random() < 0.25:
                us.append(("y", rnd.choice([y for y in N if (y >= 8 if last else SUCC[y])]), 0))
        if not faults(us) and asai(us) == pattern and not any(u[2] == 12 for u in us[1:]):   # ஔ சொல் முதலில் மட்டும்
            return us
    raise RuntimeError(pattern)


def generate(sutras, seed=1602):
    """நூலின் அமைப்பு (படலம், ஓத்து, அடி, சீரின் அசை முறை) மட்டும் கொண்டு கற்பனை நூல்."""
    rnd = random.Random(seed); book = []
    for r in sutras:
        adis = []
        for ln in r["moolam"].split("\n"):
            ws = [make_word(p, rnd) for p in (asai(units(w)) for w in ln.split()) if p]
            n = sum(map(vcount, ws)); cls = adi(n)
            adis.append({"வகை": cls[0], "நூற்பா": cls[1], "அளவு": n, "சீர்": ws})
        book.append({"id": "க." + r["id"], "படலம்": r["padalam"], "ஓத்து": r["othu"], "கோள்": kol(r), "அடி": adis})
    T = thodarbu(sutras)
    for b in book: b["தொடர்பு"] = T[b["id"][2:]]
    return book


def render(book):
    return "".join(f"[{b['id']}]\n" + "\n".join(("(சொற்சீர்) " if a["வகை"] == "சொற்சீர் அடி" else "")
                   + " ".join("".join(sym(u) for u in w) for w in a["சீர்"]) for a in b["அடி"]) + "\n" for b in book)


# ── 7. பொருள் நிலைக் கோள் — ஒவ்வொரு நூற்பாவுக்கும் (மூலம்: ரிப்போ kanini; என் அமைப்பில் திருத்தங்களுடன்) ──
# ரிப்போவில் ஒரே பெயர் பெற்ற வேறு கணங்கள் — நூற்பாப் பாடத்தால் பிரிப்பு (ரிப்போ மாற்றப்படவில்லை)
CLASS_FIX = {"ezhu.113": "வேற்றுமை_உருபு", "sol.65": "வேற்றுமை", "ezhu.210": "இயல்பு_விலக்கு_210", "ezhu.224": "இயல்பு_விலக்கு_224",
             "sol.1": "சொல்_திணை", "porul.1": "அகத்திணை", "porul.44": "கிழவோன்_கூற்று_44", "porul.144": "கிழவோன்_கூற்று_144",
             "porul.422": "செந்தூக்கு", "porul.423": "வெண்பா_யாப்பு", "porul.442": "ஒத்தாழிசைக்கலி_ஏனை",
             "porul.469": "நால்வகை_469", "porul.639": "நூல்_வகை", "porul.475": "உரை_நடை", "porul.645": "உரை_புணர்ப்பு"}
COUNT_FIX = {"porul.643": 4}                               # 643: தொகுத்தல், விரித்தல், தொகைவிரி, மொழிபெயர்த்தல்
PART_OF = {"porul.442": ("porul.436", 1), "ezhu.113": ("sol.65", 6), "sol.65": ("sol.63", 1)}  # கூட்டு: 436 = 1 + 442; 65 = 113 + பெயர் + விளி; 65 = 63 + விளி (64)
NO_NUMBER = {"ezhu.81", "porul.44", "porul.63", "porul.75", "porul.109", "porul.112", "porul.144", "porul.175"}  # எண் நூற்பாவில் இல்லை
TEXT_PROVED = {"porul.310": "6 + 4·5 + 8 = 34", "porul.491": "6 + 6 = 12", "porul.545": "8 + 1 = 9",
               "porul.282": "6 × 6 = 36", "sol.73": "4 × 7 = 28", "sol.79": "4 × 7 = 28 (பற்றுவிடுதல்)"}
TPL = {"definition": "{c} ≝ D", "classification": "{c} = ⊔ₖ Pₖ, |{{Pₖ}}| = {k}", "enumeration": "|{c}| = {k}",
       "rule": "P({c}) ⇒ Q", "exception": "P ⇒ Q; ¬Q ∀ {c}", "meta": "M: அமைப்பு({c})"}


def kol(r):
    k = r["kanini"]
    c = CLASS_FIX.get(r["id"]) or str(k.get("class") or k.get("entity") or k.get("context") or k["kind"])
    n = COUNT_FIX.get(r["id"], k.get("count") if isinstance(k.get("count"), int) else None)
    return {"வகை": k["kind"], "கணம்": c, "எண்": n, "குறியீடு": TPL[k["kind"]].format(c=c, k=n if n is not None else "—")}


# ── 8. கற்பனை எண் அமைப்பு — நூற்பாப் படிகளிலிருந்து, என் குறியீட்டில் ─────────────────
# அடிச் சொல் (நூற்பா தரும் திரிபு) ⊕ₚ அடிப்படைச் சொல் (பஃது, பத்து, நூறு, ஆயிரம்); ⊕ₚ = 149, 150, 105, 138, 109, 108.
# U: பத்தூர் கிளவி ⊕ₚ அலகு ஒரு சொல் (475; 90-க்கும்) · J: ஆயிரப் பெருக்கி ஒரு சொல்.
def punar(A, B):
    """⊕ₚ — வரிசையாக: எழு. 149 (ல், ன் முன் த → ற, ந → ன), 150 (ண், ள் முன் த → ட, ந → ண), எழு. 105 (குற்றியலுகரம்
    உயிர் வரக் கெட்டு உயிர் ஏறும்), எழு. 138 (மெய் + உயிர் → உயிர்மெய்), எழு. 109 குன்றல் (E-க்கு வெளியே மயக்கம் எனில்
    வருமொழி மெய் கெடும்); பிற இயல்பு (108)."""
    A, B = list(A), list(B)
    if A[-1][0] == "y" and B[0][0] in ("y", "yx"):
        sub = {12: {4: 6, 10: 12}, 15: {4: 6, 10: 12}, 9: {4: 3, 10: 9}, 18: {4: 3, 10: 9}}.get(A[-1][1], {})
        nk = B[0][1] == 10 and A[-1][1] == 12                       # ன் + ந
        if B[0][1] in sub: B[0] = (B[0][0], sub[B[0][1]], B[0][2])
        if (A[-1][1], B[0][1]) not in E: B[0] = ("x", 0, B[0][2])
        # எழு. 109 குன்றல் (இரண்டாம் நிபந்தனை, பயனர் முடிவு 2026-12-09): தனிக்குறில் சாராத ஈற்று ன், வருமொழி ந னகரமாகத் திரிந்த இடத்துத் தான் கெடும்
        #   (கோன் + நல்லன் → கோனல்லன்; பதின் + நான்கு → பதினான்கு; நான் + நூறு → நானூறு)
        elif nk and not (len(A) == 2 and A[0][0] in ("x", "yx") and A[0][2] in KURIL): A = A[:-1]
    if B[0][0] == "x":
        if A[-1][0] == "yx" and A[-1][2] == 8: A[-1] = ("y", A[-1][1], 0)
        if A[-1][0] == "y": return A[:-1] + [("yx", A[-1][1], B[0][2])] + B[1:]
    return A + B


W = lambda s: units(s)
def _r(ws): return " ".join("".join(tamil(u) for u in w) for w in ws)
ALAKU = {1: W("ஒன்று"), 2: W("இரண்டு"), 3: W("மூன்று"), 4: W("நான்கு"), 5: W("ஐந்து"), 6: W("ஆறு"), 7: W("ஏழ்"), 8: W("எட்டு"), 9: W("ஒன்பது")}
PATTU, PAHTU, NURU, AYIRAM = W("பத்து"), W("பஃது"), W("நூறு"), W("ஆயிரம்")
# பத்தின் முன் அடி — 438 இரு, 440 மு/அறு, 441 முப், 442 நாற், 443 ஐம், 389 எழு, 444 எண்
STEM10 = {2: (W("இரு"), "438"), 3: (W("முப்"), "440, 441"), 4: (W("நாற்"), "442"), 5: (W("ஐம்"), "443"),
          6: (W("அறு"), "440"), 7: (W("எழு"), "389"), 8: (W("எண்"), "444")}
# நூறின் முன் அடி — 460 (பத்தின் இயல்பே), 461 முந், 462 நான் / ஐந், 389 எழு
STEM100 = {2: (W("இரு"), "460"), 3: (W("முந்"), "460, 461"), 4: (W("நான்"), "462"), 5: (W("ஐந்"), "462"),
           6: (W("அறு"), "460"), 7: (W("எழு"), "389"), 8: (W("எண்"), "460")}
# ஆயிரத்தின் முன் அடி — 464, 465 ஈர்; 466 மூவ்; 467 நால்; 468 ஐய்; 469, 458 ஆற்; ஏழ்; 105 எட்டு; 470 ஒன்பதின்; 435 பதின்
STEM1000 = {2: (W("ஈர்"), "464, 465"), 3: (W("மூவ்"), "466"), 4: (W("நால்"), "467"), 5: (W("ஐய்"), "468"), 6: (W("ஆற்"), "469, 458"),
            7: (W("ஏழ்"), "391"), 8: (W("எட்டு"), "105"), 9: (W("ஒன்பது"), "பயனர் முடிவு 2026-12-09 (எழு. 470: ஒன்பதின்)"), 10: (W("பதின்"), "435")}
# 445 படிகள்: ஒன்பான் → ஒகரமிசைத் தகரம் ஒற்றும் (தொ); முந்தை ஒற்று ணகாரம் இரட்டும் (ண்ண); பஃது ஆய்தமும் பகரமும் கெட
#   ஊகாரம் நிற்கும்; ஒற்றிய தகரம் றகரமாகும் (று) ⇒ தொ ண் ணூ று
NINETY = [("yx", 4, 10), ("y", 9, 0), ("yx", 9, 9), ("yx", 6, 8)]
# 463 படிகள்: ஒன்பான் முதனிலை (தொ); முந்தை ஒற்று னகாரம் இரட்டும் (ன்ன); நூறின் நகர மெய் கெட ஊ ஆ ஆகும்;
#   இடையில் இகர ரகரம் (யி ர); ஈறுமெய் கெடுத்து மகரம் ஒற்றும் ⇒ தொ ன் னா யி ர ம்  (இ உயிர் வரல் — உடம்படுமெய் ய், 140)
NINEHUNDRED_463 = [("yx", 4, 10), ("y", 12, 0), ("yx", 12, 2), ("yx", 13, 3), ("yx", 14, 1), ("y", 11, 0)]   # தொன்னாயிரம் (எழு. 463)
# எழு. 463 — பதிப்புகள் (Project Madurai, tamilvu, wikisource): «முந்தை யொற்றே ளகாரம் இரட்டும்» ⇒ தொள்ளாயிரம்; களஞ்சிய உரை «னகாரம்» (பாட ஐயம்). நன். 194 ஒப்பு. பயனர் முடிவு 2026-12-09.
NINEHUNDRED = [("yx", 4, 10), ("y", 18, 0), ("yx", 18, 2), ("yx", 13, 3), ("yx", 14, 1), ("y", 11, 0)]


def athu(w):                                               # 317 ஆயிர ஈறு அத்தொடு சிவணும்: …ம் → …த்து
    assert w[-1] == ("y", 11, 0); return w[:-1] + [("y", 4, 0), ("yx", 4, 8)]

def nurru(w):                                              # 472 நூறு: ஈற்றுச் சினை ஒழிய இன ஒற்று மிகும்: …று → …ற்று
    assert w[-1] == ("yx", 6, 8); return w[:-1] + [("y", 6, 0), ("yx", 6, 8)]

def ten_pure(t):
    if t == 1: return PATTU
    if t == 9: return NINETY
    return punar(STEM10[t][0], PAHTU)                    # 437

def ten_comb(t):                                           # 475: பத்தூர் கிளவி — ஆய்தம் கெட ஒற்றிடை மிகும்: …பத்து
    return nurru(NINETY) if t == 9 else punar(STEM10[t][0], PATTU)

def upto99(n):
    t, u = divmod(n, 10)
    if t == 0: return ALAKU[u]
    if t == 1:
        if u == 0: return PATTU
        if u == 2: return punar(W("பன்ன்"), ALAKU[2])    # 434
        if u == 9: return punar(PATTU, ALAKU[9])        # 105
        return punar(W("பதின்"), ALAKU[u])              # 433
    return ten_pure(t) if u == 0 else punar(ten_comb(t), ALAKU[u])   # U

def hundred(h, comb):
    if h == 1: w = NURU
    elif h == 9: return [athu(NINEHUNDRED)] if comb else [NINEHUNDRED]
    else: w = punar(STEM100[h][0], NURU)
    return [nurru(w) if comb else w]

def thousand(a, comb):
    if a == 1: ws = [AYIRAM]
    elif a in STEM1000: ws = [punar(STEM1000[a][0], AYIRAM)]
    elif a % 10 == 0 and 20 <= a <= 80: ws = [punar(punar(STEM10[a // 10][0], W("பதின்")), AYIRAM)]   # 476 இன்
    elif a == 100: ws = [punar(NURU, AYIRAM)]            # 471
    else: ws = [punar(upto99(a), AYIRAM)]                  # J + எழு. 105, 138 (உயிர்வரின் உக்குறள் மெய்விட்டோடும்): பதினான்காயிரம் — பயனர் முடிவு 2026-12-09
    if comb: ws = ws[:-1] + [athu(ws[-1])]
    return ws


def en_sol(n):
    if n == 100000: return thousand(100, False)
    a, r = divmod(n, 1000); h, r2 = divmod(r, 100); out = []
    if a: out += thousand(a, r > 0)
    if h: out += hundred(h, r2 > 0)
    if r2: out.append(upto99(r2))
    return out


def en_peyar(n): return _r(en_sol(n))


SUBN = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"); UNSUBN = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
def en_uru(n):
    """எண் உரு: ε₁…ε₉, Π, Ν, Α; ⊕ கூட்டு, · அடுக்கு; நூறாயிரம் = Ν·Α (எழு. 471)."""
    if n == 100000: return "Ν·Α"
    a, r = divmod(n, 1000); h, r = divmod(r, 100); t, u = divmod(r, 10); part = []
    if a: part.append("Α" if a == 1 else f"Α·({en_uru(a)})" if " ⊕ " in en_uru(a) else f"Α·{en_uru(a)}")
    if h: part.append("Ν" if h == 1 else f"Ν·ε{h}".translate(SUBN))
    if t: part.append("Π" if t == 1 else f"Π·ε{t}".translate(SUBN))
    if u: part.append(f"ε{u}".translate(SUBN))
    return " ⊕ ".join(part)


def en_uru_mathi(term):
    if term == "Ν·Α": return 100000
    B = {"Α": 1000, "Ν": 100, "Π": 10}; tot, d, buf, parts = 0, 0, "", []
    for ch in term + " ⊕ ":
        d += (ch == "(") - (ch == ")"); buf += ch
        if d == 0 and buf.endswith(" ⊕ "): parts.append(buf[:-3]); buf = ""
    for p in filter(None, parts):
        if p[0] == "ε": tot += int(p[1:].translate(UNSUBN)); continue
        b, _, k = p.partition("·")
        tot += B[b] * (en_uru_mathi(k[1:-1] if k.startswith("(") else k) if k else 1)
    return tot


def en_kovai(e):
    """நூலின் எண் கூற்று (குறியீட்டில்): · (அடுக்கு) முன், ⊕ (கூட்டு) பின் — பொருள். 513, 644."""
    tot = 0
    for t in e.split(" ⊕ "):
        v = 1
        for f in t.split("·"): v *= int(f[1:].translate(UNSUBN))
        tot += v
    return tot


def en_tokens(n):
    """பெயர்ச் சொற்கள் + பொருள்: ('மதிப்பு', v) அல்லது ('ஆயிரம்', 1000) — பின்னது முன் சொல்லைப் பெருக்கும்."""
    if n == 100000: return [("".join(sym(u) for u in thousand(100, False)[0]), ("மதிப்பு", 100000))]
    a, r = divmod(n, 1000); h, r2 = divmod(r, 100); out = []
    if a:
        ws = thousand(a, r > 0)
        if len(ws) == 1: out.append((ws[0], ("ஆயிரம்", 1000) if a == 1 else ("மதிப்பு", 1000 * a)))
        else: out += [(ws[0], ("மதிப்பு", a)), (ws[1], ("ஆயிரம்", 1000))]
    if h: out.append((hundred(h, r2 > 0)[0], ("மதிப்பு", 100 * h)))
    if r2: out.append((upto99(r2), ("மதிப்பு", r2)))
    return [("".join(sym(u) for u in w), m) for w, m in out]


# ── 9. பௌதீக அடுக்கு — ஒவ்வொரு குறியீட்டின் பௌதீக இயல்பு (நூற்பாவிலிருந்து) ─────────────
# வளி மூலம் உந்தி (83); உயிர் மிடற்று வளி இசை (84); மூக்கு வளி (100); உறுப்பும் முயற்சியும் (85–99); நேரம் τ = கண்ணிமை / நொடி (7).
UYIR_VAI = {1: "அங்காத்தல் (85)", 2: "அங்காத்தல் (85)", **{j: "அண்பல் முதல் நாவிளிம்பு உறல் (86)" for j in (3, 4, 5, 6, 7)},
            **{j: "இதழ் குவிதல் (87)" for j in (8, 9, 10, 11, 12)}}
IDAM_URUPPU = {"K": ("முதல்நா", "அண்ணம்", "89"), "S": ("இடைநா", "அண்ணம்", "90"), "T": ("நுனிநா", "அண்ணம்", "91"),
               "D": ("நாநுனி", "அண்ணம் நண்ணிய பல்முதல்", "93"), "R": ("நுனிநா", "அணரி அண்ணம்", "94, 95"),
               "L": ("நாவிளிம்பு", "அண்பல் முதல்", "96"), "P": ("இதழ்", "இதழ்", "97"), "V": ("பல்", "இதழ்", "98"), "Y": ("மிடற்று வளி", "அண்ணம்", "99")}
PLACE_OF = dict(zip(range(1, 19), "K S T D P R K S T D P R Y R L V R L".split()))
MUYARCHI = {4: "ஒற்றல் (93)", 10: "ஒற்றல் (93)", 6: "ஒற்றல் (94)", 12: "ஒற்றல் (94)", 14: "வருடல் (95)", 17: "வருடல் (95)",
            15: "ஒற்றல் (96, நிரனிறை)", 18: "வருடல் (96, நிரனிறை)", 5: "இயைதல் (97)", 11: "இயைதல் (97)", 16: "இயைதல் (98)",
            13: "அடைதல் (99)", 1: "உறல் — இடம் மட்டும் (89)", 7: "உறல் — இடம் மட்டும் (89)", 2: "உறல் — இடம் மட்டும் (90)",
            8: "உறல் — இடம் மட்டும் (90)", 3: "உறல் — இடம் மட்டும் (91)", 9: "உறல் — இடம் மட்டும் (91)"}


def pouthigam(u):
    """குறியீடு → பௌதீக இயல்புகள் (நூற்பாச் சுட்டுடன்)."""
    t, i, j = u
    d = {"வளி மூலம்": "உந்தி (83)", "நேரம்": f"{M(u):g}τ (7)"}
    if t == "a": d.update({"இசை": "சார்பு — சார்ந்த எழுத்தின் பிறப்பு (101)", "வளி வழி": "வாய்", "உறுப்பு": "சார்பு (101)", "முயற்சி": "—"}); return d
    if t == "m": d.update({"இசை": "மகரக் குறுக்கம் — இசையிடன் அருகும் (13)", "வளி வழி": "மூக்கு (100)", "உறுப்பு": "இதழ் → இதழ் (97)", "முயற்சி": "இயைதல் (97)"}); return d
    if t == "k":
        a, b, n = IDAM_URUPPU[PLACE_OF[i]]
        d.update({"இசை": "சார்பு — சார்ந்த மெய்யின் பிறப்பு (101); அரை (12)", "வளி வழி": "மூக்கு (100)" if 7 <= i <= 12 else "வாய்",
                  "உறுப்பு": f"{a} → {b} ({n})", "முயற்சி": MUYARCHI[i], "உயிர் இசை": "குறுகிய " + ("இ (34, 35)" if j == 3 else "உ (36)"),
                  "வாய் நிலை": UYIR_VAI[j], "திரிபு": "—", "இயக்கம்": "—", "வரிசை": "மெய் முன், குறுகிய உயிர் பின் (18, 101)"}); return d
    if t in ("y", "yx"):
        a, b, n = IDAM_URUPPU[PLACE_OF[i]]
        d.update({"இசை": "மெய் — அரை (11)", "வளி வழி": "மூக்கு (100)" if 7 <= i <= 12 else ("மிடறு → அண்ணம் (99)" if i == 13 else "வாய்"),
                  "உறுப்பு": f"{a} → {b} ({n})", "முயற்சி": MUYARCHI[i]})
    if t in ("x", "yx"):
        d.update({"உயிர் இசை": "மிடற்றுப் பிறந்த வளி, தந்நிலை திரியா (84)", "வாய் நிலை": UYIR_VAI[j],
                  "திரிபு": "சிறிது (88)" if j in (5, 6, 10, 11) else "—", "இயக்கம்": {7: "அ → இ (54)", 12: "அ → உ (55)"}.get(j, "—")})
        if t == "yx": d["வரிசை"] = "மெய் முன், உயிர் பின் (18); நேரம் உயிரின் நேரம் (10)"
    return d


def pou_vector(u):
    d = pouthigam(u); d.pop("நேரம்", None)
    return tuple(sorted(d.items())) + ((("நேரம்", M(u)),) if u[0] != "yx" else (("நேரம்", M(u)),))


# ── 10. கற்பனை நூலின் தொடர்புகள் — குறியீட்டில் ─────────────────────────────
SUTTU_W = ("அவற்றுள்", "அவைதாம்", "அவைதாங்", "அவ்வழி", "அவ்வழிப்", "அதுவே", "அவ்வே")
TOGAI_VIRI = [("porul.513", "porul.514"), ("porul.642", "porul.643"), ("sol.63", "sol.65"), ("sol.64", "sol.65"),
              ("porul.436", "porul.442"), ("ezhu.113", "sol.65"), ("porul.310", "porul.311")]
PFXN = {"ezhu": "எழு.", "sol": "சொல்.", "porul": "பொருள்."}
def kid(rid):                                              # நூற்பாச் சுட்டு — கற்பனை எண்ணில்
    p, n = rid.split("."); return f"{PFXN[p]} {en_uru(int(n))}"


def thodarbu(sutras):
    """ஒவ்வொரு நூற்பாவுக்கும்: முன் இணைப்பு (சுட்டு, 472 நிரல்), கண நிலை (470–474), தொகை–விரி / கூட்டு இணைப்பு."""
    gen = {"rule", "enumeration", "definition", "classification", "exception", "meta"}
    by = {}
    for r in sutras:
        c = kol(r)["கணம்"]
        if c not in gen: by.setdefault(c, []).append((r["padalam"], r["othu"]))
    lvl = {}
    for c, v in by.items():
        lvl[c] = ("தனி" if len(v) == 1 else "ஓத்து (472)" if len(set(v)) == 1 else "படலம் (473)" if len({p for p, _ in v}) == 1 else "பிண்டம் (474)")
    T = {}
    for k, r in enumerate(sutras):
        prev = sutras[k - 1] if k and (sutras[k - 1]["padalam"], sutras[k - 1]["othu"]) == (r["padalam"], r["othu"]) else None
        c = kol(r)["கணம்"]
        T[r["id"]] = {"குறி": kid(r["id"]), "முன் இணைப்பு": kid(prev["id"]) if prev and r["moolam"].split()[0] in SUTTU_W else None,
                      "நிலை": lvl.get(c, "பொது வகை"),
                      "தொகை–விரி": [kid(b) for a, b in TOGAI_VIRI if a == r["id"]] + [("← " + kid(a)) for a, b in TOGAI_VIRI if b == r["id"]]}
    return T


# ── 11. சார்பெழுத்து வகைப்பாடு, நிறுத்த அடுக்கு, எலும்புக்கூட்டு உருவாக்கம் ─────────────────
def saarbu(line):
    """சொற்கள் (அலகுப் பட்டியல்) → சார்பெழுத்து வகைப்பாடு.
    36: வல்லின ஈற்று உகரம் — நெடிலின் பின் (ஈரெழுத்து) அல்லது தொடர்மொழி ஈற்றில் → குற்றியலுகரம் (k, i, 8).
    குற்றியலிகரம் இடப்படுவதில்லை: 34 (மியா) நூலில் இல்லை; 35 புணர்ச்சியில் எழுதப்பட்ட இ முழு இகரத்தோடு வடிவில் ஒன்றே —
    வடிவால் உறுதிசெய்ய இயலாது (சீரற்ற இடல் நூலுக்கு மாறானது)."""
    out = [list(w) for w in line]
    for w in out:
        if len(w) >= 2 and w[-1][0] == "yx" and w[-1][1] in V and w[-1][2] == 8:
            if len(w) > 2 or (w[0][0] in ("x", "yx") and w[0][2] not in KURIL):
                w[-1] = ("k", w[-1][1], 8)
    return out


ECHCHAM_W = ("என", "என்று", "எனா", "எனாஅ", "என்றா", "எனவும்", "என்றும்")
VINA_W = ("யா", "யாவ", "யாது", "யாஅர்", "யார்", "எவன்", "எவ்")
def niruththam(words, last_line):
    """நிறுத்த அடுக்கு (நூல் சொல்லிலிருந்து):
    '?' வினாச் சொல் — யா, யாவ…, யாது, யாஅர், எவன் (எழு. 172, 175; சொல். 32, 212, 221); யகர முதல் எல்லாம் அல்ல (எழு. 65: யாப்பு …).
    ',' எச்சம் — என வடிவு (சொல். 438); எண்ணும்மை: அடுத்தடுத்து இரண்டு மேல் …உம் (சொல். 257 எண், 436).
    '.' நூற்பா முடிவு (பொருள். 471; ஈற்றசை ஏ — சொல். 259). ஆ / ஏ / ஓ இடைச்சொல் பல பொருள் (சொல். 258, 259) — குறிக்கவில்லை."""
    um = [len(units(w)) >= 3 and units(w)[-1] == ("y", 11, 0) and units(w)[-2][0] == "yx" and units(w)[-2][2] == 8 for w in words]
    run = [um[k] and ((k > 0 and um[k - 1]) or (k + 1 < len(um) and um[k + 1])) for k in range(len(words))]
    m = []
    for k, w in enumerate(words):
        if last_line and k == len(words) - 1: m.append("."); continue
        if (w == "யா" or w.startswith(VINA_W[1:])) and not w.startswith("யாவும்") and not faults(units(w)): m.append("?"); continue   # யாவும் = எல்லாம்
        if w in ECHCHAM_W or run[k]: m.append(","); continue
        m.append("")
    return m


def skeleton_word(bu, rnd, mark="", tries=4000):
    """நூல் சொல்லின் எழுத்து-வகை எலும்புக்கூடு (x / y / yx / ∴, குறில் / நெடில், அளபெடை) → கற்பனைச் சொல்; எல்லாக் கோளும் ஏற்க வேண்டும்.
    ஆய்தம் (38), அளபெடை (41, 42) நூலின் அதே இடத்தில் தோன்றும். நிறுத்தம்: '?' யா முதல்; '.' ஈற்றசை ஏ எனில் ஏ; ',' உம் எனில் …உம்."""
    for _ in range(tries):
        out = []
        for p, u in enumerate(bu):
            t, i, j = u
            nxt = bu[p + 1] if p + 1 < len(bu) else None
            short = (j in KURIL)
            if t == "a": out.append(("a", 0, 0)); continue
            if t == "x":
                if p == 0: out.append(("x", 0, 12 if j == 12 else rnd.choice([q for q in X if (q in KURIL) == short and q != 12])))
                else: out.append(("x", 0, KAPPA.get(out[-1][2], 1)))
                continue
            if t in ("y", "m"):
                prev = out[-1] if out else None
                pool = [c for c in N if (c >= 8 if nxt is None else True)]
                if prev and prev[0] == "y": pool = [c for c in pool if (prev[1], c) in E and EERORRU(prev[1], c)]
                if nxt and nxt[0] in ("y", "m"): pool = [c for c in pool if c in (12, 13, 14, 17)]
                if nxt and nxt[0] in ("y", "yx", "k"): pool = [c for c in pool if SUCC[c]]
                if not pool: break
                out.append(("y", rnd.choice(pool), 0)); continue
            # yx / k
            prev = out[-1] if out else None
            if p == 0: cons = [c for c in N if any(mudhal(("yx", c, q)) for q in X)]
            elif prev[0] == "y": cons = SUCC[prev[1]]
            elif prev[0] == "a": cons = list(V)
            else: cons = list(N)
            js = [12] if j == 12 else [q for q in X if (q in KURIL) == short and q != 12]   # ஔ மூலத்தின் இடத்தில் மட்டும்
            if nxt and nxt[0] == "x": js = [q for q in js if q in KAPPA]                   # அளபெடைக்கு முன் நெடில்
            if t == "k": js = [8]
            c, q = rnd.choice(cons), rnd.choice(js)
            if p == 0 and not mudhal(("yx", c, q)): continue_flag = True
            out.append(("yx", c, q))
        else:
            if mark == "?": out[0] = ("x", 0, 5) if bu[0][0] == "x" else ("yx", 13, 2)     # எ… / யா… (சொல். 31, 32)
            if mark == "." and bu[-1][0] in ("yx", "x") and bu[-1][2] == 6: out[-1] = (out[-1][0], out[-1][1], 6)
            if mark == "," and len(out) >= 2 and bu[-1] == ("y", 11, 0) and bu[-2][2] == 8: out[-2] = ("yx", out[-2][1], 8); out[-1] = ("y", 11, 0)
            if not faults(out) and asai(out) == asai(bu) and [u[0] for u in out] == [("yx" if u[0] == "k" else "y" if u[0] == "m" else u[0]) for u in bu]:
                return out
    return None


def generate2(sutras, seed=1602):
    """கற்பனை நூல் (பதிப்பு 3): பிரிந்த சொல் குழுவாக இணைத்து (groups) — குழு கோள் ஏற்றால் எலும்புக்கூட்டு வழி உருவாக்கி,
    மூலத் துண்டு எல்லையிலேயே மீண்டும் பிரிப்பு; ஏற்காதவை (எழுத்துச் சுட்டு, தம்பெயர்) அசை முறை + நிறுத்த ஈறு கட்டாயம்.
    சார்பு வகைப்பாடு (34–36) இணைந்த சொல் மீது; நிறுத்த அடுக்கு நூலிலிருந்து."""
    rnd = random.Random(seed); book = []
    T = thodarbu(sutras)
    for r in sutras:
        lines = r["moolam"].split("\n"); flat = []                 # (அடி, சொல், நிறுத்தம்)
        for li, ln in enumerate(lines):
            ws = [w for w in ln.split() if asai(units(w))]
            for w, m in zip(ws, niruththam(ws, li == len(lines) - 1)): flat.append((li, w, m))
        toks = [w for _, w, _ in flat]; grp = groups(toks)
        gen, how = [None] * len(toks), [None] * len(toks)
        for g in grp:
            bu = [u for k in g for u in units(toks[k])]; mark = flat[g[-1]][2]
            out = skeleton_word(bu, rnd, mark) if not faults(bu) else None
            if out and len(g) > 1 and flat[g[0]][2] == "?":          # வினா முதல் துண்டில் (யா…): முதல் எழுத்து y₁₃x₂ / x₅
                tgt = ("yx", 13, 2) if toks[g[0]].startswith("யா") else ("x", 0, 5)
                for _ in range(200):
                    if out and out[0] == tgt: break
                    out = skeleton_word(bu, rnd, mark)
                if not out or out[0] != tgt: out = None
            if out:
                p = 0
                for k in g:
                    n = len(units(toks[k])); gen[k] = out[p:p + n]; p += n
                    how[k] = "எலும்புக்கூடு" if len(g) == 1 else "எலும்புக்கூடு (இணைந்த சொல்)"
                continue
            for k in g:
                w, m = toks[k], flat[k][2]; su = units(w); pat = asai(su)
                if len(g) > 1 or not faults(su):
                    o = skeleton_word(su, rnd, m) if not faults(su) else None
                    if o: gen[k], how[k] = o, "எலும்புக்கூடு"; continue
                tgt = None                                     # நிறுத்த ஈறு / முதல் கட்டாயம் (சொல். 31, 32, 257, 259)
                if m == "?": tgt = lambda x: x[0] == (("yx", 13, 2) if w.startswith("யா") else ("x", 0, 5))
                elif m == "." and su[-1][0] in ("x", "yx") and su[-1][2] == 6: tgt = lambda x: x[-1][0] in ("x", "yx") and x[-1][2] == 6
                elif m == "," and len(su) >= 2 and su[-1] == ("y", 11, 0) and su[-2][2] == 8: tgt = lambda x: len(x) >= 2 and x[-1] == ("y", 11, 0) and x[-2][2] == 8
                ok_ = lambda x: (tgt(x) if tgt else True) and ((x[-1][0] == "y") == (su[-1][0] == "y"))   # ஈற்று ஒற்று உண்டா இல்லையா — மூலப்படி
                g_ = make_word(pat, rnd)
                for _ in range(5000):
                    if ok_(g_): break
                    g_ = make_word(pat, rnd)
                if tgt and not tgt(g_) and m == "?": flat[k] = (flat[k][0], w, "")
                gen[k], how[k] = g_, "அசை முறை"
        # சார்பு: இணைந்த சொல் வரிசையில் (36: சொல் ஈறு உண்மையான ஈறு; 35: வருமொழி)
        G = [g if all(gen[k] for k in g) else g for g in grp]
        joined = saarbu([[u for k in g for u in gen[k]] for g in G])
        for g, jw in zip(G, joined):
            p = 0
            for k in g: n = len(gen[k]); gen[k] = jw[p:p + n]; p += n
        # குற்றியலிகரம் (எழு. 34): நூலின் «மியா» உரையசைக் கிளவி இருக்கும் இடத்தில் — மி → y₁₁x̆₃, யா → y₁₃x₂
        for k in range(len(toks)):
            su = units(toks[k])
            if len(gen[k]) != len(su): continue
            for p in range(len(su) - 1):
                if su[p] == ("yx", 11, 3) and su[p + 1] == ("yx", 13, 2):
                    trial = gen[k][:p] + [("k", 11, 3), ("yx", 13, 2)] + gen[k][p + 2:]
                    g = next(g for g in grp if k in g); old = gen[k]; gen[k] = trial
                    if faults([u for kk in g for u in gen[kk]]): gen[k] = old
        # மகரக் குறுக்கம் (எழு. 52: னகாரை முன்னர்; எழு. 330: வகார மிசை) — மூல அலகு வரிசையில், சொல் எல்லை கடந்தும்
        seq = [(k, p) for k in range(len(toks)) for p in range(len(units(toks[k])))]
        SU = {k: units(toks[k]) for k in range(len(toks))}
        for (k1, p1), (k2, p2) in zip(seq, seq[1:]):
            a, b = SU[k1][p1], SU[k2][p2]
            hit = (a == ("y", 11, 0) and b[0] in ("y", "yx") and b[1] == 16) or (a == ("y", 12, 0) and b == ("y", 11, 0))
            if not hit: continue
            km, pm = (k1, p1) if a == ("y", 11, 0) else (k2, p2)
            same = lambda k: len(gen[k]) == len(SU[k]) and [x[0] if x[0] != "k" else "yx" for x in gen[k]] == [x[0] for x in SU[k]]
            edge = k1 != k2 and p1 == len(SU[k1]) - 1 and p2 == 0 and a == ("y", 11, 0) and gen[k1][-1][0] == "y" and gen[k2][0][0] in ("y", "yx")
            if not (edge or all(same(k) for k in {k1, k2})): continue
            if edge: pm, p2 = len(gen[k1]) - 1, 0
            save = {k: list(gen[k]) for k in {k1, k2}}
            gen[km] = gen[km][:pm] + [("m", 11, 0)] + gen[km][pm + 1:]
            if a == ("y", 11, 0):
                t2, _, j2 = gen[k2][p2]; gen[k2] = gen[k2][:p2] + [(t2, 16, j2)] + gen[k2][p2 + 1:]
                if p2 == 0 and not mudhal(("yx", 16, j2)): gen[k2][0] = (t2, 16, b[2])
            else:
                gen[k1] = gen[k1][:p1] + [("y", 12, 0)] + gen[k1][p1 + 1:]
            if any(faults([u for k in g for u in gen[k]]) for g in grp if set(g) & {k1, k2}):
                for k, v in save.items(): gen[k] = v
        adis = []
        for li in range(len(lines)):
            ks = [k for k in range(len(flat)) if flat[k][0] == li]
            ws = [gen[k] for k in ks]; n = sum(map(vcount, ws)); cls = adi(n)
            adis.append({"வகை": cls[0], "நூற்பா": cls[1], "அளவு": n, "சீர்": ws, "நிறுத்தம்": [flat[k][2] for k in ks], "வழி": [how[k] for k in ks]})
        book.append({"id": "க." + r["id"], "படலம்": r["padalam"], "ஓத்து": r["othu"], "கோள்": kol(r), "அடி": adis, "தொடர்பு": T[r["id"]], "குழு": grp})
    return book


def sorkal(b):
    """கற்பனை நூற்பா → இணைந்த சொற்கள் (குழு வழி): [(அலகுகள், குழு அளவு)]."""
    flat = [w for a in b["அடி"] for w in a["சீர்"]]
    return [([u for k in g for u in flat[k]], len(g)) for g in b["குழு"]]


def render2(book):
    return "".join(f"[{b['id']}]\n" + "\n".join(("(சொற்சீர்) " if a["வகை"] == "சொற்சீர் அடி" else "")
                   + " ".join("".join(sym(u) for u in w) + m for w, m in zip(a["சீர்"], a["நிறுத்தம்"])) for a in b["அடி"]) + "\n" for b in book)


generate_v1, render_v1 = generate, render
generate, render = generate2, render2                     # பதிப்பு 2: எலும்புக்கூடு + சார்பு + நிறுத்தம்


# ── 12. மரபியல் தேற்றங்கள்: 32 உத்தி (பொருள். 656), 10 சிதைவு (பொருள். 654) ─────────────────
# வகை: "நேர்" = கற்பனை அமைப்பின் கட்டமைப்பிலேயே அளக்கப்படும்; "அடையாளம்" = நூற்பாவின் சொல் அடையாளம் (தொடர்ந்து கற்பனைக் குறியாக);
#      "இயலாது" = பொருள் உணர்வு தேவை — வடிவ அமைப்பு கண்டறியாது (ஒருதலை அல்ல; வரம்பு).
import re as _re
UTTHI = ["நுதலியது அறிதல்", "அதிகார முறை", "தொகுத்துக் கூறல்", "வகுத்து மெய்ந் நிறுத்தல்", "மொழியாததனை முட்டு இன்றி முடித்தல்",
         "வாராததனான் வந்தது முடித்தல்", "வந்தது கொண்டு வாராதது உணர்த்தல்", "முந்து மொழிந்ததன் தலைதடுமாற்று", "ஒப்பக் கூறல்",
         "ஒருதலை மொழிதல்", "தன் கோள் கூறல்", "முறை பிறழாமை", "பிறன் உடன்பட்டது தான் உடம்படுதல்", "இறந்தது காத்தல்", "எதிரது போற்றல்",
         "மொழிவாம் என்றல்", "கூறிற்று என்றல்", "தான் குறியிடுதல்", "ஒருதலை அன்மை", "முடிந்தது காட்டல்", "ஆணை கூறல்",
         "பல் பொருட்கு ஏற்பின் நல்லது கோடல்", "தொகுத்த மொழியான் வகுத்தனர் கோடல்", "மறுதலை சிதைத்துத் தன் துணிபு உரைத்தல்",
         "பிறன் கோள் கூறல்", "அறியாது உடம்படல்", "பொருள் இடையிடுதல்", "எதிர் பொருள் உணர்த்தல்", "சொல்லின் எச்சம் சொல்லியாங்கு உணர்த்தல்",
         "தந்து புணர்ந்து உரைத்தல்", "ஞாபகம் கூறல்", "உய்த்துக்கொண்டு உணர்த்தல்"]
SITHAIVU = ["கூறியது கூறல்", "மாறு கொளக் கூறல்", "குன்றக் கூறல்", "மிகை படக் கூறல்", "பொருள் இல கூறல்", "மயங்கக் கூறல்",
            "கேட்போர்க்கு இன்னா யாப்பிற்று ஆதல்", "பழித்த மொழியான் இழுக்கம் கூறல்", "தன்னான் ஒரு பொருள் கருதிக் கூறல்", "என்ன வகையினும் மனம் கோள் இன்மை"]
MARKER = {  # அடையாளச் சொல் (நூலின் சொல் வடிவு) → உத்தி எண்
    13: r"(என்ப|என்மனார்|என்மனாரே|மொழிப|மொழிமனார்)$", 25: r"(என்மனார்|மொழிமனார்)\s*புலவர்", 9: r"(போல|அன்ன|ஒக்கும்|ஒத்த|இயற்றே|இயல)",
    16: r"(மொழிவாம்|கூறுதும்|உரைப்பாம்|கிளப்பாம்)", 17: r"(கிளந்த|மொழிந்த|கூறிய|ஒத்த)\s*(இயல்|வழி|முறை|பொருள்)",
    19: r"(வரையார்|வரைநிலை|உரித்தே|ஆகலும்|உரிய|ஒரோவழி)", 21: r"(வேண்டும்|வேண்டுப|வேண்டா|ஆகா|இல்லை|மறுப்ப)",
    28: r"(மறுதலை|எதிர்)"}


def uthi_code(n): return "υ" + en_uru(n)


def utthi(S, book):
    """ஒவ்வொரு உத்திக்கும் (எண், பெயர், கற்பனைக் குறி, வகை, அளவு, நிறுவல்). அளவு = அந்த உத்தி இயங்கும் நூற்பா / இடங்களின் எண்ணிக்கை."""
    K_ = {r["id"]: kol(r) for r in S}; T = thodarbu(S); B = {b["id"][2:]: b for b in book}
    kinds = collections.Counter(k["வகை"] for k in K_.values())
    heads = [r for k_, r in enumerate(S) if k_ == 0 or S[k_ - 1]["othu"] != r["othu"]]
    head_ok = sum(K_[r["id"]]["வகை"] in ("enumeration", "definition", "classification", "meta") for r in heads)
    suttu = sum(1 for v in T.values() if v["முன் இணைப்பு"]); togai = sum(1 for v in T.values() if v["தொகை–விரி"])
    ids_seq = all(int(S[k_]["id"].split(".")[1]) == int(S[k_ - 1]["id"].split(".")[1]) + 1 for k_ in range(1, len(S)) if S[k_]["id"].split(".")[0] == S[k_ - 1]["id"].split(".")[0])
    res = collections.Counter(c for r in S for c, _ in resolve(r["moolam"]))
    ech = sum(m == "," for b in book for a in b["அடி"] for m in a["நிறுத்தம்"])
    gaps = 0
    for o in {r["othu"] for r in S}:
        seq = [K_[r["id"]].get("கணம்") for r in S if r["othu"] == o]
        seen, last = {}, None
        for p, c in enumerate(seq):
            if c in seen and seen[c] != p - 1: gaps += 1
            seen[c] = p
    mine = {n: {r["id"] for r in S if _re.search(pat, r["moolam"].replace("\n", " "))} for n, pat in MARKER.items()}
    import senthamil_marabu as _sm                         # களஞ்சியக் குறிப்பு (உத்தி பெயர் — 793 நூற்பா, 14 பெயர்)
    rep = collections.defaultdict(set)
    for r in _sm._load()[0]:
        for u in r.get("utthi", []): rep[u["peyar"]].add(r["id"])
    R = {n: rep.get(UTTHI[n - 1] if n != 2 else "அதிகார முறை", set()) for n in range(1, 33)}
    def M(n):                                             # அளவு = களஞ்சியக் குறிப்பு ∪ என் அடையாளம்; விவரம் = உடன்பாடு
        a, b = R[n], mine.get(n, set()); return len(a | b), f"களஞ்சியம் {len(a)}, என் அடையாளம் {len(b)}, இரண்டிலும் {len(a & b)}"
    head_suttu = sum(1 for r in heads if T[r["id"]]["முன் இணைப்பு"])
    D = {  # n: (வகை, அளவு, நிறுவல்)
        1: ("நேர்", head_ok, f"ஓத்தின் முதல் நூற்பா தொகை / வரையறை / பகுப்புக் கோள்: {head_ok}/{len(heads)}; மீதி விதி — அதிகாரம் தலைப்பால் அறியப்படும்"),
        2: ("நேர்", len(heads) - head_suttu, f"ஓத்தின் முதல் நூற்பா எதுவும் முன்னதைச் சுட்டாது: {len(heads) - head_suttu}/{len(heads)}; சுட்டுத் தொடர் {suttu} ஓத்துக்குள் (பொருள். 470–474)"),
        3: ("நேர்", kinds["enumeration"], "கோள் வகை enumeration — தொகை எண் + உறுப்பு (kol)"),
        4: ("நேர்", togai, "தொகை–விரி இணைப்பு: தொகை நூற்பாவின் உறுப்பு பின்வரும் நூற்பாவில் விரிதல் (thodarbu)"),
        5: ("நேர்", len(PART_OF) + len(COUNT_FIX), "கூறாத உறுப்பைக் கூறியதொடு முடித்தல்: PART_OF / COUNT_FIX (சொல். 65 = 63 + 64)"),
        6: ("இயலாது", 0, "பொருள் வழி முடிவு — வடிவில் அடையாளம் இல்லை"),
        7: ("அடையாளம்", *M(7)),
        8: ("நேர்", 2, "நிரனிறை வாசிப்பு: எழு. 19–21 (ர் / ழ் பிரிப்பு), எழு. 74 (ஈறு) — வரிசை மாறிப் பொருந்துதல்"),
        9: ("அடையாளம்", *M(9)),
        10: ("நேர்", 4, "ஒருதலை: 14 பதினான்கு (109 குன்றல்), 90, 900, ர் / ழ் — அமைப்பு ஒரு வழியைத் துணிந்தது"),
        11: ("நேர்", kinds["definition"] + kinds["rule"], "அடையாளமின்றி நூலார் தாமே கூறும் விதி / வரையறைக் கோள்"),
        12: ("நேர்", len(S) if ids_seq else 0, "நூற்பா எண் தொடர்ச்சி: கற்பனைக் குறி (ε…) இடையறாது — " + ("நிறுவு" if ids_seq else "மறு")),
        13: ("அடையாளம்", *M(13)),
        14: ("நேர்", suttu, "முன் நூற்பாவைச் சுட்டிக் காத்தல் — முன் இணைப்பு"),
        15: ("இயலாது", 0, "பின் வருவதைக் குறித்தல்: வடிவ அடையாளம் நம்பத்தக்கதாக இல்லை (முன்னர் / மேல் பல பொருள்)"),
        16: ("அடையாளம்", *M(16)),
        17: ("அடையாளம்", *M(17)),
        18: ("நேர்", kinds["definition"], "குறியீடு ≝ — வரையறைக் கோள் (தான் இட்ட பெயர்)"),
        19: ("அடையாளம்", *M(19)),
        20: ("அடையாளம்", *M(20)),
        21: ("அடையாளம்", *M(21)),
        22: ("நேர்", sum(res.values()), "பல வாசிப்பில் விதி ஏற்கும் ஒன்றைக் கோடல்: resolve (விலக்கு 0)"),
        23: ("நேர்", res.get("சேர்த்து எழுதிய இரு சொல்", 0) + res.get("பிரிந்த சொல் (சீர்ப் பிரிப்பு)", 0), "தொகுத்த / பிரிந்த சொல்லை வகுத்துக் கோடல் (resolve)"),
        24: ("இயலாது", 0, "மறுதலைக் கொள்கை பொருள் சார்ந்தது"),
        25: ("அடையாளம்", *M(25)),
        26: ("இயலாது", 0, "உடம்பாட்டின் உள்நோக்கு வடிவில் இல்லை"),
        27: ("நேர்", gaps, "ஒரே கணக் கோள் இடையில் வேறு கணம் வந்து மீளல் (ஓத்துக்குள்)"),
        28: ("அடையாளம்", *M(28)),
        29: ("நேர்", ech, "நிறுத்த அடுக்கு ',' — எச்சம் (சொல். 438; எண்ணும்மை 257)"),
        30: ("நேர்", res.get("புணர்ச்சி ஒற்று", 0) + 1, "புணர் ⊕ₚ (149 / 150 → 109 → 105 → 138) — எண் பெயர் புணர்ச்சி"),
        31: ("இயலாது", 0, "ஞாபகம் (குறிப்பால் உணர்த்தல்) வடிவில் இல்லை"),
        32: ("நேர்", len(TEXT_PROVED) + 2, "உய்த்துணர்ந்த தேற்றம்: TEXT_PROVED + 356 அகல் தேற்றம் + 515 சொற்சீர் தேற்றம்")}
    return [(n, UTTHI[n - 1], uthi_code(n), *D[n]) for n in range(1, 33)]


def decode(txt):
    """மயங்கக் கூறல் சோதனை: குறி வரிசையை அலகுகளாகப் பிரித்தல் ஒரே வழி (எ.கா. y₁x₁ ≠ y₁ x₁, ஏனெனில் y பின் x சொல்லுள் வாராது)."""
    inv = {sym(u): u for u in SIGMA_FULL}; keys = sorted(inv, key=len, reverse=True); out, p = [], 0
    while p < len(txt):
        for k_ in keys:
            if txt.startswith(k_, p): out.append(inv[k_]); p += len(k_); break
        else: return None
    return out


def sithaivu(S, book, render_fn):
    txt = render_fn(book); body = _re.sub(r"\[.*?\]|\(சொற்சீர்\) ", "", txt)
    src_dup = len(S) - len({r["moolam"] for r in S})
    img = ["\n".join(" ".join("".join(sym(u) for u in w) for w in a["சீர்"]) for a in b["அடி"]) for b in book]
    img_dup = len(img) - len(set(img))
    nwords_src = sum(1 for r in S for w in r["moolam"].split() if asai(units(w)))
    nwords_img = sum(len(a["சீர்"]) for b in book for a in b["அடி"])
    bad = sum(1 for b in book for w, _ in sorkal(b) if faults(w))
    dec = all(decode(tok.rstrip("?,.")) == w for b in book for a in b["அடி"] for w, tok in
              zip(a["சீர்"], " ".join("".join(sym(u) for u in w) + m for w, m in zip(a["சீர்"], a["நிறுத்தம்"])).split()))
    cls_ok = all(a["வகை"] for b in book for a in b["அடி"])
    foreign = set(body) - set("xy∴ \n?,.̆") - set("₀₁₂₃₄₅₆₇₈₉")
    allk = all(kol(r) == b["கோள்"] for r, b in zip(S, book))
    h = [hashlib.sha256(render_fn(generate(S, seed=1602)).encode()).hexdigest() for _ in range(2)]
    return [
        (1, SITHAIVU[0], img_dup <= src_dup, f"கற்பனை நூலில் ஒத்த நூற்பா {img_dup}; நூலில் {src_dup} (கூடவில்லை)"),
        (2, SITHAIVU[1], bad == 0, f"கோள் மீறும் சொல் {bad} (சுழற்சி; நி-1…8)"),
        (3, SITHAIVU[2], len(book) == len(S) and nwords_img == nwords_src, f"நூற்பா {len(book)}/{len(S)}, சீர் {nwords_img}/{nwords_src}"),
        (4, SITHAIVU[3], nwords_img == nwords_src, "கூடுதல் சீர் இல்லை"),
        (5, SITHAIVU[4], None, "கற்பனைச் சொல் வடிவம் மட்டும் — பொருள் இல்லை (வடிவாக்கத்தின் இயல்பு; உங்கள் முடிவு)"),
        (6, SITHAIVU[5], dec, "குறி வரிசை → அலகு பிரிப்பு ஒரே வழி (decode; 261 குறி)"),
        (7, SITHAIVU[6], cls_ok, "எல்லா அடியும் அடி வகை [4, 20] அல்லது சொற்சீர் (பொருள். 344–348, 515)"),
        (8, SITHAIVU[7], not foreign, f"Σ' + நிறுத்தம் அல்லாத குறி: {''.join(sorted(foreign)) or 'இல்லை'}"),
        (9, SITHAIVU[8], allk, "ஒவ்வொரு கோளும் நூற்பாவிலிருந்தே (kol மீளக் கணிப்பு ஒன்றே)"),
        (10, SITHAIVU[9], h[0] == h[1], "ஒரே விதை → ஒரே நூல் (SHA-256 நிலை)")]


def en_sol_k(n):
    """எண் பெயர்ச் சொல் + சார்பு வகைப்பாடு (எழு. 34–36): வல்லின ஈற்று உகரம் → குற்றியலுகரம் x̆₈. உரு, பெயர் மாறா; அளவில் ஈற்று உ அரை (12)."""
    return saarbu(en_sol(n))
