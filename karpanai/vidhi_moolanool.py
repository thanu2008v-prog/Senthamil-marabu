import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# விதி வழி கற்பனை மூலநூல் — கட்டமைப்பு மூல நூலின் சொல் / எழுத்து வரிசையைப் பிரதி செய்யாமல், விதி / தேற்றங்களிலிருந்தே:
#   நூல்  : 3 அதிகாரம் × 9 ஓத்து (பொருள். 470–474); நூற்பா ஒவ்வொன்றும் மூல நூற்பாவோடு தொடர்பு (எண்ணிக்கை விதியால் வராது — மூலப்படி).
#   அடி   : வகை ஒவ்வொன்றும் மூல அடியின் வகையே (ஒப்பீடு); அவ்வகைக்குள் உயிர் எண்ணிக்கை விதியால் (344–348; 4 கீழ் சொற்சீர் 515).
#   சீர்  : நூற்பால் சொற்சீர் (515) — சீர் = சொல்; அசை வாய்பாடு 312, 320 (1–3 அசை).
#   சொல் : நி-1…8 (59–78, 23–30, 38, 41, 48, 51); குற்றியலுகரம் 36; மகரக் குறுக்கம் 52, 330.
#   எண்  : மூல நூற்பாவில் எண்ணுப் பெயர் உள்ள இடத்தில் என் எண் அமைப்பின் கற்பனை எண் சொல் (en_sol_k); நூற்பா எண் கற்பனை எண் உரு.
import collections, hashlib, json, os, random, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karpanai_amaippu as K
import senthamil_marabu as sm

OUT = os.environ.get("MOOLA_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "veliyeedu"))
EN = lambda n: K.en_uru(n).replace(" ", "")
PATTERNS = [p for L in (1, 2, 3) for p in __import__("itertools").product(("நேர்", "நிரை"), repeat=L)]
VOW = {p: sum(1 if a == "நேர்" else 2 for a in p) for p in PATTERNS}
NUMW = {}
for n in range(1, 1001):
    for k_, w in enumerate(K.en_peyar(n).split()):
        NUMW.setdefault(w, (n, k_))


def num_units(w):
    n, k_ = NUMW[w]
    return list(K.en_sol_k(n)[k_])


def fill(budget, rnd):
    ws = []
    while budget > 0:
        p = rnd.choice([p for p in PATTERNS if VOW[p] <= budget])
        ws.append(K.make_word(list(p), rnd)); budget -= VOW[p]
    return ws


def build(seed=1602):
    rnd = random.Random(seed)
    S = sm.sutras()
    for r in S: r["moolam"] = unicodedata.normalize("NFC", r["moolam"])
    book = []
    for r in S:
        lines = r["moolam"].split("\n"); adis = []
        for ln in lines:
            src = [w for w in ln.split() if K.asai(K.units(w))]
            v_src = sum(K.vcount(K.units(w)) for w in src)
            cls = K.adi(v_src)[0]
            lo, hi = next(((a, b) for c, a, b, _ in K.ADI if c == cls), (1, 3))
            nums = [(i, num_units(w)) for i, w in enumerate(src) if w in NUMW]
            nv = sum(K.vcount(u) for _, u in nums)
            target = max(rnd.randint(lo, hi), nv if lo <= nv <= hi else lo)
            rest = target - nv
            slots = len(nums) + 1; parts = [0] * slots
            for _ in range(rest): parts[rnd.randrange(slots)] += 1
            ws, isnum = [], []
            for s in range(slots):
                f = fill(parts[s], rnd); ws += f; isnum += [False] * len(f)
                if s < len(nums): ws.append(nums[s][1]); isnum.append(True)
            adis.append({"சீர்": ws, "எண்": isnum, "மூல வகை": cls})
        # சார்பு (36) சொல் வரிசையில்; மகரக் குறுக்கம் (330) — ம் ஈற்றுச் சொல்லின் பின் வ முதல் சொல்
        flat = [w for a in adis for w in a["சீர்"]]
        flat = K.saarbu(flat)
        for k_ in range(len(flat) - 1):
            if flat[k_][-1] == ("y", 11, 0) and flat[k_ + 1][0][0] in ("yx", "y") and flat[k_ + 1][0][1] == 16:
                flat[k_] = flat[k_][:-1] + [("m", 11, 0)]
        p = 0
        for a in adis:
            n = len(a["சீர்"]); a["சீர்"] = flat[p:p + n]; p += n
            v = sum(map(K.vcount, a["சீர்"])); c = K.adi(v)
            a.update({"வகை": c[0], "நூற்பா": c[1], "அளவு": v, "நிறுத்தம்": [""] * n})
        adis[-1]["நிறுத்தம்"][-1] = "."
        book.append({"id": "க." + r["id"], "ஓத்து": r["othu"], "அடி": adis})
    return S, book


def render(book):
    lines, index, prev_a, prev_o, adh, oth, n = [], {}, None, None, 0, 0, 0
    for b in book:
        a = b["id"].split(".")[1]
        if a != prev_a:
            adh += 1; oth = 0; n = 0; prev_o = None
            if lines: lines.append("")
            lines.append("‖" + EN(adh) + "‖")
        if b["ஓத்து"] != prev_o: oth += 1; lines += ["", "§" + EN(oth)]
        prev_a, prev_o = a, b["ஓத்து"]; n += 1
        for li, ad in enumerate(b["அடி"]):
            lines.append((EN(n) if li == 0 else "") + "\t" + " ".join("".join(K.sym(u) for u in w) + m for w, m in zip(ad["சீர்"], ad["நிறுத்தம்"])))
        index[f"{EN(adh)}:{EN(n)}"] = {"நூற்பா": b["id"][2:], "அதிகாரம்": adh, "ஓத்து": oth, "எண்": n}
    return "\n".join(lines) + "\n", index


def compare(S, book):
    C = collections.Counter(); T = []
    src_lines = [[w for w in ln.split() if K.asai(K.units(w))] for r in S for ln in r["moolam"].split("\n")]
    img_lines = [a for b in book for a in b["அடி"]]
    T.append(("அடி எண்ணிக்கை = மூலம் (" + str(len(src_lines)) + ")", len(src_lines) == len(img_lines)))
    T.append(("ஒவ்வொரு அடியின் வகையும் மூல அடி வகையே (விதி வரம்புக்குள் உயிர் எண்ணிக்கை)", all(a["வகை"] == a["மூல வகை"] for a in img_lines)))
    same_v = sum(sum(K.vcount(K.units(w)) for w in s) == a["அளவு"] for s, a in zip(src_lines, img_lines))
    nums = sum(sum(a["எண்"]) for a in img_lines)
    ok_num = all(K.sym(u) for a in img_lines for w, f in zip(a["சீர்"], a["எண்"]) if f for u in w)
    T.append((f"எண்ணுப் பெயர் இடம் {nums}: ஒவ்வொன்றிலும் என் கற்பனை எண் சொல் (en_sol_k)", nums == 114 and ok_num))
    sw = sum(len(s) for s in src_lines); iw = sum(len(a["சீர்"]) for a in img_lines)
    return T, {"அளவு ஒத்த அடி": f"{same_v}/{len(img_lines)}", "சீர் மூலம் / விதி நூல்": (sw, iw)}


if __name__ == "__main__":
    S, book = build()
    text, index = render(book)
    sha = hashlib.sha256(text.encode()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "karpanai_vidhi_moolanool.txt"), "w", encoding="utf-8").write(text)
    json.dump(index, open(os.path.join(OUT, "karpanai_vidhi_moolanool_thodarbu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    T, info = compare(S, book)
    for name, ok in T: print("நிறுவு" if ok else "மறு", name)
    print(info, "| SHA", sha[:12])
