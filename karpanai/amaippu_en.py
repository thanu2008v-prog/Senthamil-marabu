import os as _o, sys as _s; _s.path[:0] = [_o.path.dirname(_o.path.abspath(__file__)), _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))]   # கற்பனை/ + களஞ்சிய வேர் (senthamil_marabu)
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
"""நூல் அமைப்பு (470–474) — கற்பனை எண்ணில்: ஒவ்வொரு எண்ணிக்கையும் உரு (ε Π Ν Α), பெயர் (⊕ₚ), குறியீடு; கூட்டல் உருவிலேயே."""
import collections, json
import senthamil_marabu as sm
from karpanai_amaippu import en_uru, en_uru_mathi, en_peyar, units, sym, faults, kol

NAMES = json.load(open("sources/othu_names.json", encoding="utf-8"))
R = sm.sutras(); PAD = ["ezhuthu", "sol", "porul"]
cnt = collections.Counter((r["padalam"], r["othu"]) for r in R)
rng = {}
for r in R: rng.setdefault((r["padalam"], r["othu"]), [r["sutra"], r["sutra"]])[1] = r["sutra"]
U = lambda n: en_uru(n)
def uadd(*terms): return sum(en_uru_mathi(t) for t in terms)        # கூட்டல் — உருவிலிருந்து மதிப்பு வழி
chk = []
pt = {}
for p in PAD:
    terms = [U(cnt[(p, o)]) for o in range(1, 10)]
    pt[p] = uadd(*terms)
    chk.append((f"{NAMES[p]['_']}: 9 ஓத்து உருக்களின் கூட்டு = {U(pt[p])}", pt[p] == sum(cnt[(p, o)] for o in range(1, 10))))
tot = uadd(*(U(pt[p]) for p in PAD))
chk.append((f"பிண்டம்: {U(pt['ezhuthu'])}  +  {U(pt['sol'])}  +  {U(pt['porul'])}  =  {U(tot)}", tot == 1602))
chk.append((f"ஓத்து எண்ணிக்கை: ε₃·ε₉ = {U(27)} (474, 472)", en_uru_mathi(U(27)) == 3 * 9 == len(cnt)))
gen = {"rule", "enumeration", "definition", "classification", "exception", "meta"}
by = collections.defaultdict(set)
for r in R:
    c = kol(r)["கணம்"]
    if c not in gen: by[c].add((r["padalam"], r["othu"]))
multi = collections.Counter(kol(r)["கணம்"] for r in R if kol(r)["கணம்"] not in gen)
mm = [c for c, k in multi.items() if k > 1]
L1 = sum(len(by[c]) == 1 for c in mm); L3 = sum(len({p for p, _ in by[c]}) > 1 for c in mm); L2 = len(mm) - L1 - L3
chk.append((f"470 மூன்று நிலை: {U(L1)} ⊕ {U(L2)} ⊕ {U(L3)} = {U(L1 + L2 + L3)}", uadd(U(L1), U(L2), U(L3)) == len(mm)))
words = {w for n in list(cnt.values()) + [pt[p] for p in PAD] + [1602, 27, L1, L2, L3] for w in en_peyar(n).split()}
chk.append((f"எல்லா எண்ணிக்கைப் பெயரும் ({len(words)} சொல்) என் கோள்களால் ஏற்பு", not [w for w in words if faults(units(w))]))

md = ["# நூல் அமைப்பு (பொருள். 470–474) — கற்பனை எண்ணில்", "",
      f"**{sum(b for _, b in chk)} / {len(chk)} நிறுவல் தேறின.** எல்லாக் கூட்டலும் உருவிலிருந்தே (ε அலகு, Π பத்து, Ν நூறு, Α ஆயிரம்; ⊕ கூட்டு, · அடுக்கு).", ""]
md += [f"- {'✔' if b else '✗'} {n}" for n, b in chk]
for p in PAD:
    md += ["", f"## {NAMES[p]['_']} — {U(pt[p])} · {en_peyar(pt[p])}", "",
           "| ஓத்து | பெயர் | நூற்பா (முதல் – இறுதி) | எண்ணிக்கை (உரு) | பெயர் | குறியீடு |", "|---|---|---|---|---|---|"]
    for o in range(1, 10):
        a, b = rng[(p, o)]; n = cnt[(p, o)]
        md.append(f"| {U(o)} | {NAMES[p][str(o)]} | {U(a)} – {U(b)} | {U(n)} | {en_peyar(n)} | {' '.join(''.join(sym(u) for u in units(w)) for w in en_peyar(n).split())} |")
md += ["", f"## பிண்டம் — {U(1602)} · {en_peyar(1602)}", "",
       f"{U(483)} ⊕ {U(463)} ⊕ {U(656)} = {U(1602)}", "",
       "© 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic)."]
open("veliyeedu/amaippu_en.md", "w", encoding="utf-8").write("\n".join(md))
for n, b in chk: print("✔" if b else "✗", n)
print("\n".join(md[9:22]))
