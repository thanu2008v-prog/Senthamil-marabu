# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் (Thanushanthan Varnakulasingam) — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.
"""விதி மொழி (.விதி) படிப்பான் + சோதனை: தொடரியல், நூற்பாச் சுட்டு, 1602 நூற்பா உள்ளடக்கம், மீள்மாற்றம்.
பயன்: python tamizh_kuriyiyal/varaivu/vithi_padi.py [கோப்புறை] [moolam.json] [வெளியீடு.json] — இயல்பாக இக்கோப்புறை, sources/moolam.json.
இலக்கணம்:  மதிப்பு ::= «சரம்» | சொல் | ( மதிப்பு* ) | { பெயர்: மதிப்பு ... } ;  # குறிப்பு
"""
import os, re, sys, json, glob, collections

TN = "௦௧௨௩௪௫௬௭௮௯"
def tnum(s):  # தமிழ் எண் (௰ ௱ ௲ இல்லாத இடமதிப்பு வடிவம்) → int
    return int("".join(str(TN.index(c)) for c in s)) if s and all(c in TN for c in s) else None

class Err(Exception): pass

def tokens(src):
    i = 0; n = len(src); line = 1
    while i < n:
        c = src[i]
        if c == "\n": line += 1; i += 1
        elif c.isspace(): i += 1
        elif c == "#":
            while i < n and src[i] != "\n": i += 1
        elif c == "«":
            j = src.find("»", i + 1)
            if j < 0: raise Err(f"வரி {line}: «» மூடப்படவில்லை")
            s = src[i + 1:j]; yield ("str", s, line); line += s.count("\n"); i = j + 1
        elif c in "(){}": yield (c, c, line); i += 1
        else:
            j = i
            while j < n and not src[j].isspace() and src[j] not in "(){}«#": j += 1
            w = src[i:j]
            if w.endswith(":"): yield ("key", w[:-1], line)
            else: yield ("word", w, line)
            i = j

def parse(src):
    T = list(tokens(src)); p = [0]
    def peek(): return T[p[0]] if p[0] < len(T) else (None, None, -1)
    def val():
        t = peek()
        if t[0] in ("str", "word"): p[0] += 1; return t[1]
        if t[0] == "(":
            p[0] += 1; L = []
            while peek()[0] != ")":
                if peek()[0] is None: raise Err(f"வரி {t[2]}: ( மூடப்படவில்லை")
                if peek()[0] == "key": raise Err(f"வரி {peek()[2]}: பட்டியலில் பெயர் «{peek()[1]}:»")
                L.append(val())
            p[0] += 1; return L
        if t[0] == "{":
            p[0] += 1; D = []
            while peek()[0] != "}":
                k = peek()
                if k[0] is None: raise Err(f"வரி {t[2]}: {{ மூடப்படவில்லை")
                if k[0] != "key": raise Err(f"வரி {k[2]}: பெயர் எதிர்பார்க்கப்பட்டது, «{k[1]}» வந்தது")
                p[0] += 1; D.append((k[1], val()))
            p[0] += 1; return D
        raise Err(f"வரி {t[2]}: எதிர்பாராதது «{t[1]}»")
    out = []
    while peek()[0] is not None: out.append(val())
    return out

def show(v, ind=0):
    """மீள்மாற்றம் (சீர்வடிவம்)"""
    s = "  " * ind
    if isinstance(v, str): return f"«{v}»" if (" " in v or not v or any(c in v for c in "(){}#:")) else v
    if v and isinstance(v[0], tuple) or v == [] and False: pass
    if isinstance(v, list) and v and isinstance(v[0], tuple):
        return "{\n" + "".join(f"{s}  {k}: {show(x, ind + 1)}\n" for k, x in v) + s + "}"
    return "( " + " ".join(show(x, ind + 1) for x in v) + " )"

def walk(v, key=None):
    if isinstance(v, list) and v and isinstance(v[0], tuple):
        yield ("obj", v, key)
        for k, x in v: yield from walk(x, k)
    elif isinstance(v, list):
        for x in v: yield from walk(x, key)

REF = re.compile(r"(எழுத்து|சொல்|பொருள்)\.([௦-௯]+)")
AK = {"எழுத்து": "ezhu", "சொல்": "sol", "பொருள்": "porul"}

def main(folder, moolam):
    M = json.load(open(moolam, encoding="utf-8")); ids = set(M)
    R = {"கோப்புகள்": 0, "தொடரியல்_பிழை": {}, "மீள்மாற்றம்_பிழை": [], "இல்லாச்_சுட்டு": collections.Counter()}
    rule = collections.defaultdict(set); anyref = collections.defaultdict(set); nilai = collections.Counter()
    utthi = collections.Counter(); vithi_ilaa = 0; pairs = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(folder, "*.விதி"))):
        R["கோப்புகள்"] += 1; name = os.path.basename(f); src = open(f, encoding="utf-8").read()
        try: V = parse(src)
        except Err as e: R["தொடரியல்_பிழை"][name] = str(e); continue
        if parse(" ".join(show(x) for x in V)) != V: R["மீள்மாற்றம்_பிழை"].append(name)
        for a, n in REF.findall(src):
            sid = f"{AK[a]}.{tnum(n)}"
            if sid in ids: anyref[sid].add(name)
            else: R["இல்லாச்_சுட்டு"][f"{a}.{n} ({name})"] += 1
        for top in V:
            for kind, obj, key in walk(top):
                d = dict(obj)
                if "நூற்பா" in d and ("விதி" in d or "கூற்று" in d):
                    refs = d["நூற்பா"] if isinstance(d["நூற்பா"], list) else [d["நூற்பா"]]
                    for r in refs:
                        m = REF.fullmatch(r) if isinstance(r, str) else None
                        if m: sid = f"{AK[m[1]]}.{tnum(m[2])}"; rule[sid].add(name); pairs[sid].append((name, d))
                    nilai[d.get("நிலை", "—") if isinstance(d.get("நிலை"), str) else "—"] += 1
                    if "விதி" not in d: vithi_ilaa += 1
                    for u in d.get("உத்தி", []) if isinstance(d.get("உத்தி"), list) else []: utthi[u] += 1
    by = lambda S, a: sum(1 for s in S if s.startswith(a + "."))
    R["இல்லாச்_சுட்டு"] = dict(R["இல்லாச்_சுட்டு"])
    R["நூற்பா"] = {"மொத்தம்": len(ids), "விதியுடன்": len(rule), "சுட்டு_மட்டும்": len(set(anyref) - set(rule)),
                   "இல்லாதவை": len(ids - set(anyref) - set(rule)),
                   "அதிகாரவாரி_விதியுடன்": {a: f"{by(rule, a)}/{by(ids, a)}" for a in ("ezhu", "sol", "porul")}}
    R["நிலை"] = dict(nilai.most_common()); R["விதி_புலம்_இல்லாதவை"] = vithi_ilaa
    R["உத்தி_வகை"] = len(utthi); R["உத்தி_எண்ணிக்கை"] = dict(utthi.most_common())
    R["பல_கோப்பில்_வரும்_நூற்பா"] = sum(1 for s in rule.values() if len(s) > 1)
    miss = sorted(ids - set(rule), key=lambda s: (s.split(".")[0], int(s.split(".")[1])))
    R["விதியில்லா_நூற்பாக்கள்"] = miss
    return R

if __name__ == "__main__":
    _D = os.path.dirname(os.path.abspath(__file__)); _ROOT = os.path.dirname(os.path.dirname(_D))
    R = main(sys.argv[1] if len(sys.argv) > 1 else _D, sys.argv[2] if len(sys.argv) > 2 else os.path.join(_ROOT, "sources", "moolam.json"))
    json.dump(R, open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(_ROOT, "build", "vithi_padi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in R.items() if k not in ("விதியில்லா_நூற்பாக்கள்", "உத்தி_எண்ணிக்கை")}, ensure_ascii=False, indent=1)[:3500])
