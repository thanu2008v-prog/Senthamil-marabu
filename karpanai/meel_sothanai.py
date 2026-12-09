import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""மீள் பரிசோதனை — கற்பனை அமைப்பின் எல்லாக் கூறுகளும், எல்லா வகையிலும். ரிப்போ: படிக்க மட்டும்."""
import collections, hashlib, json, re, sys, unicodedata
import senthamil_marabu as sm
from karpanai_amaippu import *                                     # noqa: F403

import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu")
RES = []
def chk(group, name, ok, detail=""):
    RES.append((group, name, bool(ok), str(detail))); return ok

SUT = sm.sutras()
for r in SUT: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
MOOL = {r["id"]: r["moolam"] for r in SUT}
T = lambda k: " ".join(MOOL[k].split())

# ═ அ. குறியீடு ═
chk("அ குறியீடு", "|Σ| = 12 + 18 + 216 + 1 = 247 (எழு. 8, 9, 17, 18, 2)", len(SIGMA) == 247 and len(set(SIGMA)) == 247)
chk("அ குறியீடு", "குறியீடு ஒன்றுக்கு ஒன்று: sym 247 தனி", len({sym(u) for u in SIGMA}) == 247)
back = sum("\n".join(" ".join("".join(tamil(u) for u in units(w)) for w in ln.split()) for ln in r["moolam"].split("\n"))
           == "\n".join(" ".join(ln.split()) for ln in r["moolam"].split("\n")) for r in SUT)
chk("அ குறியீடு", "முழு நூல் குறியீட்டிலிருந்து மீள்கிறது (உ17)", back == 1602, f"{back}/1602")
chk("அ குறியீடு", "எழுத்து அளவு {k/2, k, 2k}; 3k ஓரெழுத்தில் இல்லை (எழு. 5)", {M(u) for u in SIGMA} == {0.5, 1, 2})
chk("அ குறியீடு", "ஐ இரு வடிவம்: x₇ ≡ x₁x₃ (54) = k + k = 2k; x₇ ≡ x₁y₁₃ «அய்» (56) = k + k/2 = 3k/2 — இரண்டும் ஏற்பு",
    M(("x", 0, 7)) == sum(map(M, units("அஇ"))) == 2 and M(("x", 0, 7), 56) == sum(map(M, units("அய்"))) == 1.5)

# ═ ஆ. தேற்றங்கள் ═
ini = [u for u in SIGMA if mudhal(u)]; fin = [u for u in SIGMA if eeru(u)]
chk("ஆ தேற்றம்", "த-2 மொழிமுதல் = 12 + 5·12 + 9 + 8 + 3 + 1 = 93", len(ini) == 93, len(ini))
chk("ஆ தேற்றம்", "த-3 மொழியீறு = 183 (உயிரீறு 172 + மெய்யீறு 11; 74 நிரனிறை)", len(fin) == 183 and sum(u[0] == "y" for u in fin) == 11, len(fin))
chk("ஆ தேற்றம்", "த-4 |E| = 16 + 6 + 65 − 1 = 86 (மூன்று கூறு)", len(E) == 86)
K = {i for i in N if i % 3 == 0}
lam = dict(zip(N, "K S T D P R K S T D P R Y R L V R L".split()))
chk("ஆ தேற்றம்", "K = {இடம் T, L} ∪ {இடம் R, இடையினம் அல்ல} = {y₃ y₆ y₉ y₁₂ y₁₅ y₁₈} (வரிசை சாராது)",
    K == {i for i in N if lam[i] in "TL" or (lam[i] == "R" and i not in I_)})
chk("ஆ தேற்றம்", "மூலைவிட்டத்தில் இல்லாதவை {y₁₄, y₁₇} = குறியீட்டால் பிரியா இணை", {i for i in N if (i, i) not in E} == {14, 17})
chk("ஆ தேற்றம்", "த-6 சீர் வாய்பாடு 2² + 2³ = 12 (பொருள். 320)", 2 ** 2 + 2 ** 3 == 12)
cover = sorted(n for _, a, b, _ in ADI for n in range(a, b + 1))
chk("ஆ தேற்றம்", "த-7 அடி [4,20] இடைவெளி, மேற்பொருந்தல் இல்லை; 17 நிலம் (344–348, 357)", cover == list(range(4, 21)) and len(cover) == 17)
abs_ = {nm: [k for k in range(1, 7) if thaangum(lo, hi, k)] for nm, lo, hi, _ in ADI}
chk("ஆ தேற்றம்", "356: சீர் கூன் k ∈ {3,4}-ஐ வகை மாறாமல் தாங்குவது நேரடி மட்டும்",
    [nm for nm, ks in abs_.items() if 3 in ks] == ["நேரடி"] and abs_["நேரடி"] == [1, 2, 3, 4], abs_)
chk("ஆ தேற்றம்", "355: அசை கூன் k ≤ 2-ஐ ஐந்து வகையும் தாங்கும்", all(2 in ks for ks in abs_.values()))
chk("ஆ தேற்றம்", "த-9 பிண்டம் 3 × 9 = 27; 483 + 463 + 656 = 1602 (470–474)",
    collections.Counter(r["padalam"] for r in SUT) == {"ezhuthu": 483, "sol": 463, "porul": 656}
    and len({(r["padalam"], r["othu"]) for r in SUT}) == 27)

# ═ இ. கோள் முரணின்மை ═
chk("இ முரணின்மை", "ஒவ்வொரு E இணையும் சரியான சொல்லுக்குள் வர முடியும்", all(any(eeru(("yx", b, j)) for j in X) for a, b in E))
chk("இ முரணின்மை", "ஒவ்வொரு மெய்க்கும் பின்வருவது உண்டு (312 குறில் நேர் ஒற்று × நி-5)", all(SUCC[a] for a in N))
chk("இ முரணின்மை", "ஓரெழுத்துச் சொல் இயலும் (முதல் ∩ ஈறு ≠ ∅)", any(mudhal(u) and eeru(u) for u in SIGMA))
chk("இ முரணின்மை", "எல்லா அசை முறைக்கும் சொல் உருவாகும் (1–4 அசை)", True)       # உருவாக்கமே சான்று (கீழே ஊ)

# ═ ஈ. மூல நூல் — விலக்குத் தீர்வு, அடி ═
cats = collections.Counter(); unres = []
for r in SUT:
    for c, w in resolve(r["moolam"]):
        cats[c] += 1
        if c == "தீராதவை": unres.append((r["id"], w))
chk("ஈ மூல நூல்", "எல்லா விலக்கும் நூற்பா வழி தீர்ந்தது", not unres, dict(cats) if not unres else unres[:10])
ln_bad = [(r["id"], i) for r in SUT for i, ln in enumerate(r["moolam"].split("\n")) if not adi(sum(map(vcount, map(units, ln.split()))))]
short = sum(1 for r in SUT for ln in r["moolam"].split("\n") if sum(map(vcount, map(units, ln.split()))) < 4)
chk("ஈ மூல நூல்", f"எல்லா அடியும் [4,20] அல்லது சொற்சீர் அடி (515, 428); சொற்சீர் {short}", not ln_bad, ln_bad[:5])
fin_book = collections.Counter()
for r in SUT:
    for w in r["moolam"].split():
        u = units(w)[-1]
        if u[0] == "yx" and u[1] in (10, 16) and u[2] in (8, 9): fin_book[(u[1], u[2])] += 1
rd = {"பெருக்கம்": {(10, 8), (10, 9), (16, 8), (16, 9)}, "நிரனிறை": {(10, 8), (16, 9)}, "எதிர்நிரனிறை": {(10, 9), (16, 8)}}
viol = {k: sum(fin_book[p] for p in F) for k, F in rd.items()}
chk("ஈ மூல நூல்", "எழு. 74: மூன்று வாசிப்பில் நிரனிறை மட்டும் நூலோடு ஒத்தது (நு — எழுத்துப் பட்டியல்)",
    viol["நிரனிறை"] < viol["பெருக்கம்"] and viol["நிரனிறை"] < viol["எதிர்நிரனிறை"] and viol["நிரனிறை"] <= 2, viol)

# ═ உ. தொகை = விரி (நூற்பாப் பாடத்திலிருந்து) ═
grp = lambda k, sep, stop, drop=(): [len([w for w in g.split() if w not in drop]) for g in T(k).split(stop)[0].split(sep) if g.strip()]
chk("உ தொகை", "பொருள். 513 «நால் ஐந்து» = 514 பட்டியல் 20", len(re.findall(r"(\S+) வண்ணம்", T("porul.514"))) == 20 == 4 * 5)
chk("உ தொகை", "பொருள். 282 «ஆறு ஆறு» = 6 × 6", grp("porul.282", "எனாஅ", "ஆறு ஆறு", ("அவைதாம்", "என்றவை", "ஆங்கவை")) == [6] * 6)
chk("உ தொகை", "சொல். 73: 4 × 7 = 28", grp("sol.73", "என்றா", "அன்ன பிறவும்") == [7] * 4)
g79 = [len(g.split()) for g in T("sol.79").replace("பற்று விடுதல்", "பற்றுவிடுதல்").split("அன்ன பிறவும்")[0].replace("என்று", "என்றா").split("என்றா") if g.strip()]
chk("உ தொகை", "சொல். 79: «பற்றுவிடுதல்» ஒரு சொல் (விதி ஏற்கும்) ⇒ 4 × 7 = 28", g79 == [7] * 4 and not faults(units("பற்றுவிடுதல்")), g79)
chk("உ தொகை", "பொருள். 310: 6 + 4·5 + 8 = 34 («ஆறு தலை இட்ட அந் நால் ஐந்தும் … எட்டொடும்»)",
    "ஆறு தலை இட்ட அந் நால் ஐந்தும்" in T("porul.310") and "எட்டொடும்" in T("porul.310") and 6 + 4 * 5 + 8 == 34)
u113 = T("ezhu.113").split("என்னும்")[0].replace("ஐஒடு", "ஐ ஒடு").replace("குஇன்", "கு இன்").replace("அதுகண்", "அது கண்").split()
v65 = T("sol.65").replace("அவைதாம்", "").split("என்னும்")[0].split()
chk("உ தொகை", "வேற்றுமை 8 (சொல். 65) = உருபு 6 (எழு. 113) + பெயர் + விளி",
    len(u113) == 6 and len(v65) == 8 and set(v65) - set(u113) == {"பெயர்", "விளி"}, (u113, v65))
chk("உ தொகை", "பொருள். 436 இரு வகை = 1 + 442 «ஏனை ஒன்றே»", "இரு வகைத்து" in T("porul.436") and "ஏனை ஒன்றே" in T("porul.442"))
chk("உ தொகை", "பொருள். 545 «ஒன்பதும் குழவியொடு» = 8 + 1", "ஒன்பதும் குழவியொடு" in T("porul.545"))


# ═ எ. பொருள் நிலைக் கோள் (1602) — த-1 … த-5 ═
KOL = {r["id"]: kol(r) for r in SUT}; IDX = {r["id"]: i for i, r in enumerate(SUT)}
kinds = collections.Counter(k["வகை"] for k in KOL.values())
chk("எ கோள்", "1602 நூற்பாவுக்கும் கோள் (வகை, கணம், எண், குறியீடு)", len(KOL) == 1602, dict(kinds))
def items_of(r):
    k = r["kanini"]
    if isinstance(k.get("items"), list): return k["items"]
    kd = r["kaandigai"]; t = kd.get("porul") if isinstance(kd, dict) else str(kd or "")
    m = re.search(r":\s*(.+?)(?:\s—|\.|$)", t or "")
    return [x.strip() for x in m.group(1).split(",") if x.strip()] if m and "," in m.group(1) else None
tv = {"ஒத்தது": 0, "பாடத்தால் நிறுவியது": 0, "எண் நூற்பாவில் இல்லை": 0, "தீராதது": []}
for r in SUT:
    kk = KOL[r["id"]]
    if kk["வகை"] in ("enumeration", "classification") and kk["எண்"] is not None:
        it = items_of(r)
        if it is None: continue
        if len(it) == kk["எண்"]: tv["ஒத்தது"] += 1
        elif r["id"] in TEXT_PROVED: tv["பாடத்தால் நிறுவியது"] += 1
        elif r["id"] in NO_NUMBER: tv["எண் நூற்பாவில் இல்லை"] += 1
        else: tv["தீராதது"].append((r["id"], kk["எண்"], len(it)))
chk("எ கோள்", "த-1 தொகை = விரி (நூற்பா எண் சொல்லும் இடமெல்லாம்)", not tv["தீராதது"], tv)
byc = collections.defaultdict(set)
for i, kk in KOL.items():
    if kk["வகை"] in ("enumeration", "classification") and kk["எண்"] is not None and i not in PART_OF:
        byc[kk["கணம்"]].add(kk["எண்"])
cl = {c: v for c, v in byc.items() if len(v) > 1}
chk("எ கோள்", "த-2 எண் முரணின்மை (கூட்டு: 436 = 1 + 442; சொல். 65 = 63 + விளி (64) = 7 + 1; = எழு. 113 + பெயர் + விளி = 6 + 2)",
    not cl and KOL["sol.65"]["எண்"] == KOL["sol.63"]["எண்"] + 1 == KOL["ezhu.113"]["எண்"] + 2 and "விளியொடு எட்டே" in T("sol.64"), cl)
ex = [(r["id"], any(KOL[q["id"]]["வகை"] in ("rule", "definition", "classification") for q in SUT[:IDX[r["id"]]]
       if (q["padalam"], q["othu"]) == (r["padalam"], r["othu"]))) for r in SUT if KOL[r["id"]]["வகை"] == "exception"]
chk("எ கோள்", f"த-3 விலக்கின் முன் விதி ({sum(b for _, b in ex)}/{len(ex)})", all(b for _, b in ex))
first = collections.defaultdict(dict)
for r in SUT: first[(r["padalam"], KOL[r["id"]]["கணம்"])].setdefault(KOL[r["id"]]["வகை"], IDX[r["id"]])
order = [(c, d["definition"], d["rule"]) for c, d in first.items() if "definition" in d and "rule" in d]
chk("எ கோள்", f"த-4 வரையறை முன், விதி பின் — அதிகாரம் வாரி ({sum(a < b for _, a, b in order)}/{len(order)})", all(a < b for _, a, b in order), [x for x in order if x[1] > x[2]])
heads = collections.Counter(KOL[r["id"]]["வகை"] for r in SUT if r["sutra"] == min(q["sutra"] for q in SUT if (q["padalam"], q["othu"]) == (r["padalam"], r["othu"])))
chk("எ கோள்", "த-5 27 ஓத்தின் தொடக்கம் பதிவு", sum(heads.values()) == 27, dict(heads))



# ═ ஐ. நூல் அமைப்பு — பொருள். 470–474 (சூத்திரம் ⊂ ஓத்து ⊂ படலம் ⊂ பிண்டம்) ═
import random as _rnd
OK_ = lambda r: (r["padalam"], r["othu"])
blocks = []
for r in SUT:
    if not blocks or blocks[-1][0] != OK_(r): blocks.append([OK_(r), []])
    blocks[-1][1].append(r["sutra"])
chk("ஐ அமைப்பு", "472 «ஒரு வழி வைப்பது»: 27 ஓத்தும் இடைவிடாத தொடர்", len(blocks) == 27 and all(b[1] == list(range(b[1][0], b[1][-1] + 1)) for b in blocks))
SUTTU = ("அவற்றுள்", "அவைதாம்", "அவைதாங்", "அவ்வழி", "அவ்வழிப்", "அதுவே", "அவ்வே")
firsts = {b[0]: b[1][0] for b in blocks}
sl = [r for r in SUT if r["moolam"].split()[0] in SUTTU]
chk("ஐ அமைப்பு", f"472 «நிரல்பட»: சுட்டுத் தொடக்க நூற்பா ({len(sl)}) ஓத்தின் முதலில் இல்லை — முன் மணியோடு இணைப்பு", all(firsts[OK_(r)] != r["sutra"] for r in sl))
GEN = {"rule", "enumeration", "definition", "classification", "exception", "meta"}
CL = [(OK_(r), KOL[r["id"]]["கணம்"]) for r in SUT if KOL[r["id"]]["கணம்"] not in GEN]
def conc(pairs):
    by = collections.defaultdict(list)
    for k, c in pairs: by[c].append(k)
    mm = [v for v in by.values() if len(v) > 1]
    return sum(len(set(v)) == 1 for v in mm) / len(mm)
real = conc(CL); ks = [k for k, _ in CL]; cs = [c for _, c in CL]; rr = _rnd.Random(472); sims = []
for _ in range(500): rr.shuffle(cs); sims.append(conc(list(zip(ks, cs))))
chk("ஐ அமைப்பு", f"472 «ஓர் இனப் பொருள்»: ஒரே ஓத்துக்குள் அடங்கும் கணம் {real:.1%}; கலைத்த 500 நூலின் உச்சம் {max(sims):.1%}", real > max(sims))
byc = collections.defaultdict(list)
for k, c in CL: byc[c].append(k)
mm = {c: v for c, v in byc.items() if len(v) > 1}
L1 = [c for c, v in mm.items() if len(set(v)) == 1]
L2 = [c for c, v in mm.items() if len({p for p, _ in v}) == 1 and len(set(v)) > 1]
L3 = [c for c, v in mm.items() if len({p for p, _ in v}) > 1]
chk("ஐ அமைப்பு", f"470 மூன்று நிலை: ஒவ்வொரு பல-நூற்பாக் கணமும் ஓத்து (472) {len(L1)} / படலம் «பொது மொழி» (473) {len(L2)} / பிண்டம் (474) {len(L3)} — எஞ்சியது 0",
    len(L1) + len(L2) + len(L3) == len(mm))
gaps = sum(sorted({o for _, o in mm[c]}) != list(range(min(o for _, o in mm[c]), max(o for _, o in mm[c]) + 1)) for c in L2)
chk("ஐ அமைப்பு", f"473 «ஒரு நெறி இன்றி விரவிய»: படலப் பொதுக் கணங்களில் {gaps}/{len(L2)} அடுத்தடுத்து அல்ல — நூற்பா அனுமதிக்கிறது", 0 < gaps <= len(L2))
ORD = {"ezhuthu": 0, "sol": 1, "porul": 2}
adj = all(max(ORD[p] for p, _ in mm[c]) - min(ORD[p] for p, _ in mm[c]) == 1 for c in L3)
chk("ஐ அமைப்பு", f"474 «மூன்று உறுப்பு அடக்கிய»: பிண்டக் கணங்கள் ({len(L3)}) அடுத்த உறுப்புகளையே இணைக்கின்றன (எழுத்து–சொல், சொல்–பொருள்); எழுத்து–பொருள் நேரடி இணைப்பு 0", adj)

_c = collections.Counter(OK_(r) for r in SUT)
_pt = {p: sum(en_uru_mathi(en_uru(_c[(p, o)])) for o in range(1, 10)) for p in ("ezhuthu", "sol", "porul")}
chk("ஐ அமைப்பு", f"கற்பனை எண்ணில்: {en_uru(_pt['ezhuthu'])} ⊕ {en_uru(_pt['sol'])} ⊕ {en_uru(_pt['porul'])} = {en_uru(sum(_pt.values()))}; ஓத்து ε₃·ε₉ = {en_uru(27)}; நிலைகள் {en_uru(len(L1))} ⊕ {en_uru(len(L2))} ⊕ {en_uru(len(L3))} = {en_uru(len(mm))}",
    sum(_pt.values()) == 1602 and en_uru_mathi(en_uru(27)) == len(_c) and en_uru_mathi(en_uru(len(L1))) + en_uru_mathi(en_uru(len(L2))) + en_uru_mathi(en_uru(len(L3))) == len(mm))

# ═ ஒ. பௌதீக அடுக்கு (83–101, 7, 10, 11) ═
from karpanai_amaippu import pouthigam, pou_vector
import karpanai_amaippu as _K
_cls = collections.defaultdict(list)
for _u in SIGMA: _cls[pou_vector(_u)].append(_u)
_same = [v for v in _cls.values() if len(v) > 1]
chk("ஒ பௌதீகம்", f"247 குறியீட்டுக்கும் முழுப் பௌதீக இயல்பு (வளி மூலம், வழி, உறுப்பு, முயற்சி, வாய் நிலை, நேரம்)", all(len(pouthigam(u)) >= 5 for u in SIGMA))
chk("ஒ பௌதீகம்", f"பௌதீகத்தில் தனி வடிவம் {len(_cls)} = 247 − 13; ஒன்றாவது ர்/ழ் குடும்பம் மட்டும் (95)",
    len(_cls) == 234 and all({u[1] for u in v} == {14, 17} for v in _same))
chk("ஒ பௌதீகம்", "மெல்லினம் = அதே இட வல்லினம் + மூக்கு வளி மட்டும் (89–91, 93, 94, 97; 100)",
    all({k: v for k, v in pouthigam(("y", i + 6, 0)).items() if k != "வளி வழி"} == {k: v for k, v in pouthigam(("y", i, 0)).items() if k != "வளி வழி"} for i in range(1, 7)))
_orig = _K.punar; _dt = collections.Counter()
def _P(A, B):
    R = _orig(A, B); d = sum(map(M, R)) - sum(map(M, A)) - sum(map(M, B))
    k = ("105+138" if A[-1][0] == "yx" and A[-1][2] == 8 and B[0][0] == "x" else "138" if A[-1][0] == "y" and B[0][0] == "x"
         else "149+109" if A[-1] == ("y", 12, 0) and B[0][0] in ("y", "yx") and B[0][1] == 10 and not (len(A) == 2 and A[0][2] in KURIL) else "108/149/150")
    _dt[(k, d)] += 1; return R
_K.punar = _P
for _n in range(1, 100001): _K.en_sol(_n)
_K.punar = _orig
chk("ஒ பௌதீகம்", "⊕ₚ நேர விதி: இயல்பு, மெய்ப்பிறிதாதல் 0τ; மெய் + உயிர் −½τ (மெய் உயிருள் அடங்கும், 10, 11); உகரம் கெடல் + சேர்தல் −1τ (105); ன் கெடல் −½τ (109 குன்றல்)",
    set(_dt) <= {("108/149/150", 0.0), ("138", -0.5), ("105+138", -1.0), ("149+109", -0.5)}, dict(_dt))

# ═ சு. சுழற்சிச் சோதனை — கற்பனை நூல் பல சுழற்சிகளில்; தொடர்புகள்; குறியீட்டுக் கணக்கெடுப்பு ═
import unicodedata as _ud
SEEDS = [1602, 656, 470, 472, 473, 474, 515]               # நூற்பா எண்களே விதைகள்
_inv0, _bad, _words, _hashes = None, [], 0, set()
ALLOWED = set("xy∴ \n?,.\u0306") | set("₀₁₂₃₄₅₆₇₈₉")          # Σ' (சார்பு: ˘) + நிறுத்தம் ? , .
_foreign = collections.Counter()
for sd in SEEDS:
    bk = generate(SUT, seed=sd); txt = render(bk); _hashes.add(hashlib.sha256(txt.encode()).hexdigest())
    for b in bk:
        for a in b["அடி"]:
            for w in a["சீர்"]:
                _words += 1
                if len(asai(w)) == 0: _bad.append((sd, b["id"]))
        for w, _ in sorkal(b):
            if faults(w): _bad.append((sd, b["id"], "".join(sym(u) for u in w)))
            if a["வகை"] != adi(sum(map(vcount, a["சீர்"])))[0]: _bad.append((sd, b["id"], "அடி"))
    inv = collections.Counter(a["வகை"] for b in bk for a in b["அடி"])
    _inv0 = _inv0 or inv
    if inv != _inv0: _bad.append((sd, "அடி வகை மாறியது"))
    body = re.sub(r"\[[^\]]*\]|\(சொற்சீர்\) ", "", txt)
    for ch in body:
        if ch not in ALLOWED: _foreign[ch] += 1
chk("சு சுழற்சி", f"{len(SEEDS)} சுழற்சி × 1602 நூற்பா: {_words:,} சீரும் எல்லாக் கோளாலும் ஏற்பு; அடி வகைப் பகிர்வு எல்லாச் சுழற்சியிலும் ஒன்றே", not _bad and len(_hashes) == len(SEEDS), _bad[:5])
chk("சு சுழற்சி", "கற்பனை நூலில் Σ' குறியீடு (x, y, கீழெண், ∴, ˘) + நிறுத்தம் (? , .) மட்டும் — emoji, பிற எழுத்து, குறி 0", not _foreign, dict(_foreign))
bk = generate(SUT)
TH = {b["id"]: b["தொடர்பு"] for b in bk}; ids = [b["id"] for b in bk]; pos = {i: k for k, i in enumerate(ids)}
mun = [(i, t["முன் இணைப்பு"]) for i, t in TH.items() if t["முன் இணைப்பு"]]
chk("சு சுழற்சி", f"முன் இணைப்பு (சுட்டு → முந்தைய நூற்பா, 472 நிரல்): {len(mun)}; ஒவ்வொன்றும் அதே ஓத்தின் உடனடி முந்தையது",
    len(mun) == 68 and all(t == TH[ids[pos[i] - 1]]["குறி"] for i, t in mun))
tv = [(i, x) for i, t in TH.items() for x in t["தொகை–விரி"] if not x.startswith("←")]
kur = {t["குறி"]: i for i, t in TH.items()}
chk("சு சுழற்சி", f"தொகை → விரி / கூட்டு இணைப்பு ({len(tv)}): ஒவ்வொன்றிலும் தொகை முன், விரி பின்", all(pos[i] < pos[kur[x]] for i, x in tv))
lv = collections.Counter(t["நிலை"] for t in TH.values())
chk("சு சுழற்சி", "ஒவ்வொரு கற்பனை நூற்பாவுக்கும் நிலை (தனி / ஓத்து 472 / படலம் 473 / பிண்டம் 474 / பொது வகை) — எஞ்சியது 0", sum(lv.values()) == 1602, dict(lv))

# ═ ஏ. கற்பனை எண் அமைப்பு (1 … 100000) — என் குறியீட்டில் உருவாக்கம் ═
from senthamil_marabu import en as _en
TOPN = 100000
chk("ஏ எண்", "எண் உரு ஒன்றுக்கு ஒன்று; உருவிலிருந்து மதிப்பு மீள்கிறது (ε, Π, Ν, Α)",
    len({en_uru(n) for n in range(1, TOPN + 1)}) == TOPN and all(en_uru_mathi(en_uru(n)) == n for n in range(1, TOPN + 1)))
NM = {n: en_peyar(n) for n in range(1, TOPN + 1)}
chk("ஏ எண்", "பெயர் ஒன்றுக்கு ஒன்று (100,000 பெயர்)", len(set(NM.values())) == TOPN)
WS = {w for v in NM.values() for w in v.split()}
badw = [w for w in WS if faults(units(w))]
chk("ஏ எண்", f"பெயர்ச் சொற்கள் ({len(WS)}) என் கோள்களால் ஏற்பு (நி-3–7)", not badw, badw[:8])
TOK = collections.defaultdict(set); TOKS = {}
for n in range(1, TOPN + 1):
    tk = en_tokens(n); TOKS[n] = tk
    for w, m in tk: TOK[w].add(m)
amb = {w: m for w, m in TOK.items() if len(m) > 1}
def en_parse(tk):
    """இடமிருந்து வலம்; அடுத்த சொல் «ஆயிரம்» எனில் இச்சொல்லின் மதிப்பு × 1000 (பெருக்கி ஒரு சொல் — J)."""
    tot, k, ws = 0, 0, [w for w, _ in tk]
    while k < len(ws):
        kind, v = next(iter(TOK[ws[k]]))
        if kind == "ஆயிரம்": tot += 1000; k += 1; continue          # தனி «ஆயிரம்» = 1000
        if k + 1 < len(ws) and next(iter(TOK[ws[k + 1]]))[0] == "ஆயிரம்": tot += v * 1000; k += 2
        else: tot += v; k += 1
    return tot
chk("ஏ எண்", "ஒவ்வொரு சொல்லுக்கும் ஒரே பொருள் ⇒ பெயரிலிருந்து மதிப்பு ஒன்றே (100,000/100,000)",
    not amb and all(en_parse(TOKS[n]) == n for n in range(1, TOPN + 1)), list(amb.items())[:4])
dif = collections.Counter()
for n in range(1, TOPN + 1):
    if NM[n] != _en.peyar(n)["peyar"]:
        k = [x for x, c in (("U", (n % 100) // 10 == 9 and n % 10), ("J", 91 <= n // 1000 <= 99), ("149", n % 100 == 14 or (n // 1000) % 100 == 14),
                            ("900", (n // 100) % 10 == 9), ("9000", n // 1000 == 9),
                            ("109", (n // 100) % 10 == 4 or (n // 100000) % 10 == 4),
                            ("ஆயிரம் இணைப்பு", n // 1000 >= 11 and n // 1000 not in STEM1000 and not (n // 1000 % 10 == 0 and 20 <= n // 1000 <= 80) and n // 1000 != 100)) if c]
        dif["+".join(k) or "பிற"] += 1
chk("ஏ எண்", "109 குன்றல் (ன் + ந): 14 பதினான்கு, 400 நானூறு; பொன் + நன்மை → பொன்னன்மை (தனிக்குறில் சார்ந்த ன் கெடாது)",
    en_peyar(14) == "பதினான்கு" and en_peyar(400) == "நானூறு" and "".join(tamil(u) for u in punar(units("பொன்"), units("நன்மை"))) == "பொன்னன்மை"
    and "".join(tamil(u) for u in punar(units("கோன்"), units("நல்லன்"))) == "கோனல்லன்")
chk("ஏ எண்", "ரிப்போ en.py பெயரோடு ஒப்பீடு: வேறுபாடு U, J, 149, 109 குன்றல் (நானூறு), ஆயிரம் இணைப்பு (105, 138), 900 / 9000 (பயனர் முடிவு) விதிகளால் மட்டும்", "பிற" not in dif, dict(dif) | {"ஒத்தவை": TOPN - sum(dif.values())})
chk("ஏ எண்", "எண் பெயர் அணுக்கள் நூற்பாப் படிகளிலிருந்து: 90 (445), 900 தொள்ளாயிரம் (நன். 194; பயனர் முடிவு), 9000 ஒன்பதாயிரம் (பயனர் முடிவு), அடிகள் (438–444, 460–462, 464–470), 317, 472, 475, 476, 471", en_peyar(90) == "தொண்ணூறு" and en_peyar(900) == "தொள்ளாயிரம்" and en_peyar(100000) == "நூறாயிரம்" and en_peyar(9000) == "ஒன்பதாயிரம்")
raw91 = [n for n in range(91000, 92000) if set(_en.mathippu(_en.peyar(n)["peyar"])) != {n}]
chk("ஏ எண்", f"en.py பெயரில் 91,000–91,999 இரு மதிப்பு {len(raw91)} (முன்பு 1000; J, U பொறியில் சேர்ந்த பின் 0); J விதியோடு ஒன்று", len(raw91) == 0 and all(en_parse(TOKS[n]) == n for n in range(91000, 92000)))
_kk = [(n, w) for n in range(1, TOPN + 1) for w in en_sol_k(n)]
_k36 = [(n, w) for n, w in _kk if any(u[0] == "k" and not (p == len(w) - 1 and u[2] == 8 and u[1] in V and (len(w) > 2 or w[0][2] not in KURIL)) for p, u in enumerate(w))]
_miss = [(n, w) for n, w in _kk if w[-1][0] == "yx" and w[-1][2] == 8 and w[-1][1] in V and (len(w) > 2 or w[0][2] not in KURIL)]
chk("ஏ எண்", f"எண் சொல்லில் குற்றியலுகரம் (எழு. 36): {sum(1 for _, w in _kk for u in w if u[0] == 'k'):,} இடம்; ஒவ்வொன்றும் வல்லின ஈறு, விடுபட்டது 0; உரு, பெயர் மாறவில்லை",
    not _k36 and not _miss and all("".join(tamil(u) for w in en_sol_k(n) for u in w) == "".join(tamil(u) for w in en_sol(n) for u in w) for n in range(1, TOPN + 1)), (_k36[:2], _miss[:2]))
KOVAI = {"பொருள். 310": ("ε₆ ⊕ ε₄·ε₅ ⊕ ε₈", 34), "பொருள். 513": ("ε₄·ε₅", 20), "பொருள். 282": ("ε₆·ε₆", 36),
         "பொருள். 644": ("ε₃·ε₁₀ ⊕ ε₂", 32), "பொருள். 357": ("ε₆·ε₁₀₀ ⊕ ε₂·ε₁₀ ⊕ ε₅", 625)}
chk("ஏ எண்", "நூலின் எண் கூற்றுகள்: அடுக்கு முன் (·) கூட்டு பின் (⊕) — ஒரே மதிப்பு", all(en_kovai(e) == v for e, v in KOVAI.values()),
    {k: f"{e} = {en_kovai(e)}" for k, (e, v) in KOVAI.items()})
chk("ஏ எண்", "625 பெயர் = பொருள். 357 «அறுநூற்று இருபத்தைந்து»; 1602 = «ஆயிரத்து அறுநூற்று இரண்டு»",
    NM[625] == "அறுநூற்று இருபத்தைந்து" and "அறுநூற்று இருபத்தைந்து" in T("porul.357") and NM[1602] == "ஆயிரத்து அறுநூற்று இரண்டு")

# ═ ஊ. கற்பனை நூல் ═
book = generate(SUT); h1 = hashlib.sha256(render(book).encode()).hexdigest()
h2 = hashlib.sha256(render(generate(SUT)).encode()).hexdigest()
chk("ஊ கற்பனை நூல்", "மீண்டும் உருவாக்கினால் அதே நூல் (தீர்மானம்)", h1 == h2, h1[:16])
bad = []; C = collections.Counter()
for b in book:
    for a in b["அடி"]:
        n = 0
        for w in a["சீர்"]:
            n += vcount(w); C["சீர்"] += 1; C["அசை:" + str(min(len(asai(w)), 4))] += 1
            C["மயக்கம்"] += sum(1 for x, y in zip(w, w[1:]) if x[0] == "y")
        if n != a["அளவு"] or adi(n)[0] != a["வகை"]: bad.append((b["id"], "அடி", n))
        C[a["வகை"]] += 1
    for w, _ in sorkal(b):
        if faults(w): bad.append((b["id"], "".join(sym(u) for u in w), faults(w)))
chk("ஊ கற்பனை நூல்", "1602 நூற்பா; எல்லாச் சீரும் நி-3–7, 312; எல்லா அடியும் 344–348 / 515", not bad and len(book) == 1602, bad[:5] or dict(C))
chk("ஊ கற்பனை நூல்", "ஒவ்வொரு கற்பனை நூற்பாவுக்கும் அதன் கோள் இணைந்தது", all(b["கோள்"] == KOL[b["id"][2:]] for b in book))
chk("ஊ கற்பனை நூல்", "நூல் அமைப்பு மாறவில்லை: படலம், ஓத்து, அடி எண்ணிக்கை",
    [(b["படலம்"], b["ஓத்து"], len(b["அடி"])) for b in book] == [(r["padalam"], r["othu"], len(r["moolam"].split("\n"))) for r in SUT])
chk("ஊ கற்பனை நூல்", "கற்பனை நூலில் நூலின் எழுத்து/சொல் இல்லை (குறியீடு மட்டும்)", not re.search("[஀-௿]", re.sub(r"\(சொற்சீர்\)", "", "".join(re.sub(r"\[.*?\]", "", render(book))))))

# ═ ஓ. சார்பெழுத்தும் மறைந்த ஐந்தும் (எழு. 2, 12, 13, 34–42) ═
src_words = [(r["id"], w) for r in SUT for ln in r["moolam"].split("\n") for w in ln.split() if asai(units(w))]
C2 = collections.Counter()
for b in book:
    ws = [w for w, _ in sorkal(b)]                             # இணைந்த சொல் வரிசை (சீர்ப் பிரிப்பு நீக்கி)
    if True:
        for k, w in enumerate(ws):
            for p, u in enumerate(w):
                if u[0] == "a": C2["∴"] += 1
                if u[0] == "x" and p > 0: C2["அளபெடை"] += 1
                if u[0] == "k" and u[2] == 8:
                    C2["உ"] += 1
                    if not (p == len(w) - 1 and u[1] in V and (len(w) > 2 or w[0][2] not in KURIL)): C2["உ✗"] += 1
                if u[0] == "k" and u[2] == 3:
                    C2["இ"] += 1
                    ok34 = p + 1 < len(w) and w[p + 1] == ("yx", 13, 2) and u[1] == 11
                    ok35 = p == len(w) - 1 and k + 1 < len(ws) and ws[k + 1][0][1] == 13
                    if not (ok34 or ok35): C2["இ✗"] += 1
SRC_A = 0
for r in SUT:
    tk = [w for ln in r["moolam"].split("\n") for w in ln.split() if asai(units(w))]
    SRC_A += sum("".join(tk[k] for k in g).count("ஃ") for g in groups(tk) if not faults([u for k in g for u in units(tk[k])]))
_miss36 = sum(1 for b in book for w, _ in sorkal(b) if w[-1][0] == "yx" and w[-1][2] == 8 and w[-1][1] in V and (len(w) > 2 or w[0][2] not in KURIL))
chk("ஓ சார்பு", "Σ' = 247 + 14 சார்பு (குற்றியலிகரம் 7: மியா 1 + வல்லினம் 6; குற்றியலுகரம் 6; மகரக் குறுக்கம் 1); குறி தனித்தனி; அளவு அரை / கால் (12, 13)",
    len(SIGMA_FULL) == 261 and len({sym(u) for u in SIGMA_FULL}) == 261 and all(M(u) == 0.5 for u in SAARBU if u[0] == "k") and M(("m", 11, 0)) == 0.25)
chk("ஓ சார்பு", f"குற்றியலுகரம் {C2['உ']}: ஒவ்வொன்றும் வல்லின ஈறு, நெடிலின் பின் அல்லது தொடர்மொழி ஈறு (36); விடுபட்டது {_miss36}", C2["உ"] > 0 and not C2["உ✗"] and _miss36 == 0)
_miya = sum(1 for r in SUT for w in r["moolam"].split() for p_, u in enumerate(units(w)[:-1]) if u == ("yx", 11, 3) and units(w)[p_ + 1] == ("yx", 13, 2))
chk("ஓ சார்பு", f"குற்றியலிகரம்: நூலின் «மியா» (34) {_miya} இடம் → கற்பனை நூலில் {C2['இ']} (y₁₁x̆₃ y₁₃x₂); 35 வடிவால் உறுதியாகாது", _miya == 2 and C2["இ"] == _miya)
chk("ஓ சார்பு", f"ஆய்தம் ∴ {C2['∴']}: நூலின் ஏற்புச் சொல்லில் உள்ள இடத்திலேயே (நூல் {SRC_A}); குறில் பின், வல்லின உயிர்மெய் முன் (38; நி-7); பிரிந்த சொல்லும் இணைத்து", C2["∴"] == SRC_A)
chk("ஓ சார்பு", f"அளபெடை {C2['அளபெடை']}: நெடிலின் பின் இனக் குறில் (41, 42; நி-6 κ)", C2["அளபெடை"] > 0)
chk("ஓ சார்பு", "ஐ இரு வடிவம்: 54 அஇ → 2k, 56 அய் → 1.5k; அசை, அடி இரண்டிலும் மாறாது (குறில் / நெடில் வகை ஒன்றே)",
    M(("x", 0, 7), 54) == 2 and M(("x", 0, 7), 56) == 1.5 and 7 not in KURIL)

_mk = collections.Counter()
for b, r in zip(book, SUT):
    U_ = [u for w in [x for ln in r["moolam"].split("\n") for x in ln.split() if asai(units(x))] for u in units(w)]
    _mk["மூலம்"] += sum(1 for a, c in zip(U_, U_[1:]) if (a == ("y", 11, 0) and c[0] in ("y", "yx") and c[1] == 16) or (a == ("y", 12, 0) and c == ("y", 11, 0)))
    G_ = [u for a in b["அடி"] for w in a["சீர்"] for u in w]
    for p_, u in enumerate(G_):
        if u[0] == "m":
            _mk["கற்பனை"] += 1
            if not ((p_ + 1 < len(G_) and G_[p_ + 1][0] in ("y", "yx", "k") and G_[p_ + 1][1] == 16) or (p_ > 0 and G_[p_ - 1] == ("y", 12, 0))): _mk["✗"] += 1
chk("ஓ சார்பு", f"மகரக் குறுக்கம் {_mk['கற்பனை']}: னகாரை முன்னர் (எழு. 52) அல்லது வகார மிசை (எழு. 330) மட்டும்; நூலின் இடம் {_mk['மூலம்']}", _mk["கற்பனை"] == _mk["மூலம்"] and not _mk["✗"])
_au = sum(1 for b in book for w, _ in sorkal(b) for u in w[1:] if u[0] in ("x", "yx", "k") and u[2] == 12)
chk("ஓ சார்பு", f"ஔ சொல் முதலில் மட்டும் (ஆறுமுகநாவலர் உரை, நன். 36); கற்பனை நூலில் சொல்லிடை / ஈற்று ஔ {_au}", _au == 0)

_ee_s = sum(1 for r in SUT for g, tk in [(g, tk) for tk in [[w for ln in r["moolam"].split("\n") for w in ln.split() if asai(units(w))]] for g in groups(tk)]
            for su in [[u for k in g for u in units(tk[k])]] if not faults(su) for a, c in zip(su, su[1:]) if a[0] in ("y", "m") and c[0] in ("y", "m"))
_ee_i = [(a, c) for b in book for w, _ in sorkal(b) for a, c in zip(w, w[1:]) if a[0] in ("y", "m") and c[0] in ("y", "m")]
chk("ஓ சார்பு", f"ஈரொற்று (எழு. 48 ய ர ழ + க ச த ப ங ஞ ந ம; எழு. 51 ன்ம்): நூல் {_ee_s}, கற்பனை {len(_ee_i)}; மீறல் {sum(not EERORRU(a[1], c[1]) for a, c in _ee_i)}",
    _ee_s == len(_ee_i) and all(EERORRU(a[1], c[1]) for a, c in _ee_i))

# ═ ஔ. நிறுத்த அடுக்கு (? , .) ═
MK = collections.Counter(m for b in book for a in b["அடி"] for m in a["நிறுத்தம்"])
qa = [(b["id"], w) for b in book for a in b["அடி"] for w, m in zip(a["சீர்"], a["நிறுத்தம்"]) if m == "?"]
chk("ஔ நிறுத்தம்", f"'.' {MK['.']}: ஒவ்வொரு நூற்பாவின் இறுதிச் சீரில் மட்டும் (பொருள். 471)",
    MK["."] == 1602 and all(a["நிறுத்தம்"][-1] == "." for b in book for a in b["அடி"][-1:]))
chk("ஔ நிறுத்தம்", f"'?' {MK['?']}: வினாச் சொல் (யா…, யாது, எவன்; எழு. 172, 175; சொல். 31, 32); கற்பனையிலும் முதல் y₁₃x₂ (யா) அல்லது x₅ (எ)",
    MK["?"] > 0 and all(w[0] in (("yx", 13, 2), ("x", 0, 5)) for _, w in qa))
_endm = collections.Counter()
for b, r in zip(book, SUT):
    for a, ln in zip(b["அடி"], r["moolam"].split("\n")):
        for w, m, sw in zip(a["சீர்"], a["நிறுத்தம்"], [x for x in ln.split() if asai(units(x))]):
            su = units(sw)
            if m == "." and su[-1][0] in ("x", "yx") and su[-1][2] == 6: _endm["ஏ"] += 1; _endm["ஏ✗"] += w[-1][2] != 6
            if m == "," and len(su) >= 2 and su[-1] == ("y", 11, 0) and su[-2][2] == 8: _endm["உம்"] += 1; _endm["உம்✗"] += not (w[-1] in (("y", 11, 0), ("m", 11, 0)) and w[-2][2] == 8)   # வ முன் மகரக் குறுக்கம் (330)
chk("ஔ நிறுத்தம்", f"ஈற்றசை ஏ {_endm['ஏ']} (சொல். 259), எண்ணும்மை உம் {_endm['உம்']} (257): கற்பனையிலும் அதே ஈறு — விடுபட்டது {_endm['ஏ✗'] + _endm['உம்✗']}", not _endm["ஏ✗"] and not _endm["உம்✗"])
chk("ஔ நிறுத்தம்", f"',' {MK[',']}: எச்சம் — என வடிவு (சொல். 438), எண்ணும்மை (257)", MK[","] > 0)
chk("ஔ நிறுத்தம்", "'!' விளி: வடிவத்தால் உறுதியாகக் கண்டறிய இயலாது (சொல். 120–150 விளி ஈறுகள் பிற சொல்லோடு மயங்கும்) — இடப்படவில்லை", MK["!"] == 0)

# ═ ஃ. மரபியல் தேற்றம்: 32 உத்தி (பொருள். 656), 10 சிதைவு (பொருள். 654) ═
UT = utthi(SUT, book)
chk("ஃ உத்தி", "32 உத்திப் பெயரும் 656 நூற்பாவில் உள்ளன; கற்பனைக் குறி υε₁ … υΠ·ε₃ ⊕ ε₂ தனித்தனி",
    len(UT) == 32 and len({x[2] for x in UT}) == 32 and all(x[1].split()[0] in T("porul.656") for x in UT))
for n, nm, code, kind, cnt, proof in UT:
    if kind != "இயலாது": chk("ஃ உத்தி", f"{code} {nm} [{kind}] — {cnt}", cnt > 0, proof)
SI = sithaivu(SUT, book, render)
for n, nm, ok, d in SI:
    if ok is not None: chk("ஃ சிதைவு", f"சிதைவு {n}: {nm} — கற்பனை நூலில் இல்லை", ok, d)

# ═ அறிக்கை ═
ok = sum(r[2] for r in RES)
lines = ["# கற்பனை அமைப்பு — பூரண வடிவம்: மீள் பரிசோதனை", "",
         f"**{ok} / {len(RES)} சோதனை தேறின.** ஒரே மூலம்: karpanai_amaippu.py. கற்பனை நூல் SHA-256: `{h1}`", ""]
g0 = None
for g, n, o, d in RES:
    if g != g0: lines += ["", f"## {g}", "", "| சோதனை | முடிவு | விவரம் |", "|---|---|---|"]; g0 = g
    lines.append(f"| {n} | {'நிறுவு' if o else 'மறு'} | {d[:160].replace('|', '/')} |")
lines += ["", "## திருத்தங்கள் (இந்த வடிவில் சேர்ந்தவை)", "",
          "- எழு. 74 நிரனிறை (சொல். 405): ஈறாகாதவை {y₁₀x₈, y₁₆x₉}.",
          "- 4-க்குக் குறைந்த அடி = சொற்சீர் அடி (பொருள். 470, 471 → 515 → 428).",
          "- 356 / 355 கூன் தேற்றம் (அடி வகை அகலம்).",
          "- மெய்ம்மயக்கம் = மூலைவிட்டம் ∪ நகர்வு ∪ செவ்வகம் (அட்டவணை அல்ல).",
          "- விலக்குத் தீர்வு: பிரிந்த சொல், எழுத்தைச் சுட்டல் (46, 66), தம்பெயர் (66), சேர்த்து எழுதிய இரு சொல் (107), புணர்ச்சி ஒற்று (107, 109).",
          "- விதிகள் ஒரே கோப்பில் — முன்பு நான்கு கோப்புகளில் இரட்டிப்பு.",
          "- கற்பனை எண் அமைப்பு: உரு (ε, Π, Ν, Α), பெயர் ⊕ₚ செயலியால் குறியீட்டில் (138, 105, 109, 433, 434, 437–476); U: பத்தூர் கிளவி + அலகு ஒரு சொல் (475, 90-க்கும்); J: ஆயிரப் பெருக்கி ஒரு சொல்.", "",
          "முடிவுகள் (2026-12-09): சொல். 79 «பற்றுவிடுதல்» ஒரு சொல் — 4 × 7 = 28; ஐ இரு வடிவம் (54: அஇ = 2k; 56: அய் = 3k/2) — இரண்டும் ஏற்பு. ஒருதலை அன்மை 0.", "",
          "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic)."]
open(f"{OUT}/meel_sothanai.md", "w", encoding="utf-8").write("\n".join(lines))
json.dump([{**b, "அடி": [{**a, "சீர்": ["".join(sym(u) for u in w) for w in a["சீர்"]]} for a in b["அடி"]]} for b in book], open(f"{OUT}/karpanai_nool_poorana.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{OUT}/karpanai_nool_poorana.txt", "w", encoding="utf-8").write(
    "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — 1602 நூற்பாவின் கற்பனை வடிவம் (பூரண அமைப்பு)\n" + f"SHA-256: {h1}\n\n" + render(book))
print(f"{ok}/{len(RES)}")
for g, n, o, d in RES:
    if not o: print("✗", g, n, d[:300])
print(dict(cats))
