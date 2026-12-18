# -*- coding: utf-8 -*-
# © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் (Thanushanthan Varnakulasingam) — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
# உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.
"""நூல் குரல் — நூற்பாவை நூல் தரவிலிருந்தே விளக்கி, குரலுக்கு ஏற்ற உரையாக்கி, வேண்டினால் வாசித்தல்.

நெறி:
  • விளக்கம் நூல் சொல்லியது மட்டும்: மூலம், காண்டிகைப் பொருள், உரை, உத்தி — செந்தமிழ் மரபு ரிப்போ தரவிலிருந்து (sm.get).
    வெளி AI (Gemini முதலியன) இல்லை: உரியவர் கட்டளைப்படி அவரது உரை, ஆய்வு பிற AI-க்குப் போகக்கூடாது.
  • உள்ளீடு: நூற்பாச் சுட்டு (ezhu.36, எழு. 36, சொல் 82), அல்லது PDF / TXT கோப்பு — கோப்பில் உள்ள நூற்பாக்கள் மூலத்தோடு
    சொல்லிணை பொருத்தி அறியப்படும் (சொல்லிணையில் 60%-க்கு மேல் ஒத்தவை).
  • குரல் உரை: குறிகள் நீக்கம்; எண் நூல்வழி எண்ணுப்பெயராக (senthamil_marabu.en, எழு. 433–483); «எழு.» → எழுத்ததிகாரம்.
  • ஐயம்: உள்ளூர் நூல் வினாவிடை (ai_console.handle → sm.kel) — நூல் தரவு மட்டும்.
  • குரல்: இயல்பாகக் கோப்பு (.txt) மட்டும். --kural எனின் edge-tts (Microsoft இணையச் சேவை) — உரை வெளியே செல்லும்;
    அதனால் --veli-anumathi என்று உரியவர் தாமே ஒப்புதல் தந்தால் மட்டும். குரல் இயல்பாக ta-LK-KumarNeural (இலங்கை).
பயன்:
  python scripts/nool_kural.py ezhu.36 sol.82
  python scripts/nool_kural.py --koppu நூல்.pdf --mudhal 1 --mudivu 3
  python scripts/nool_kural.py ezhu.36 --kural --veli-anumathi
  python scripts/nool_kural.py --varudi பழைய_நூல்.pdf --mudhal 1 --mudivu 2     # வருடிய (scan) PDF
வருடிய PDF: பக்கம் → படம் (PyMuPDF, dpi 300) → உள்ளூர் OCR (Tesseract «tam»; TESSDATA_PREFIX) → நூற்பா அறிதல்
  (சொல்லிணை 40%) → உரை நூலின் சரிபார்த்த மூலத்திலிருந்து; OCR-க்கும் மூலத்துக்கும் உள்ள வேறுபாடு «பாட வேறுபாடு» ஆகப் பதிவு
  (பழைய அச்சு வரிவடிவம், பிழை — ஓலைச்சுவடி விதிகள் §3–4). படம் எந்த வெளிச் சேவைக்கும் போகாது.
"""
import os, re, sys, json, argparse, asyncio

TN = "௦௧௨௩௪௫௬௭௮௯"
AK = {"ezhu": "எழுத்ததிகாரம்", "sol": "சொல்லதிகாரம்", "porul": "பொருளதிகாரம்"}
SURUKKAM = {"எழு.": "ezhu", "எழுத்து.": "ezhu", "சொல்.": "sol", "பொருள்.": "porul", "எழு": "ezhu", "சொல்": "sol", "பொருள்": "porul"}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def repo_path(r=ROOT):
    sys.path.insert(0, r)
    global sm, en, AI
    import senthamil_marabu as sm
    from senthamil_marabu import en
    try:
        import ai_console as AI
    except Exception:
        AI = None

def sutti(s):
    """«ezhu.36», «எழு. 36», «எழு.௩௬» → ezhu.36"""
    s = s.strip()
    m = re.fullmatch(r"(ezhu|sol|porul)\.(\d+)", s)
    if m: return s
    m = re.fullmatch(r"(எழுத்து\.|எழு\.|சொல்\.|பொருள்\.|எழு|சொல்|பொருள்)\s*([0-9௦-௯]+)", s)
    if m:
        n = m[2] if m[2].isascii() else "".join(str(TN.index(c)) for c in m[2])
        return f"{SURUKKAM[m[1]]}.{int(n)}"
    return None

def en_sol(n):
    p = en.peyar(int(n)); return p["peyar"] if isinstance(p, dict) else str(p)

def aam(n):
    """வரிசை எண் (முப்பத்தாறாம்): குற்றியலுகர ஈறு உயிர் வர மெய்யீறுபோல் நின்று உயிர் ஏறும் (எழு. 105, 138)"""
    w = en_sol(n)
    if w.endswith("ு"): return w[:-1] + "ாம்"
    if w.endswith("ம்"): return w[:-1] + "ாம்"     # மெய்யீறு + ஆ
    return w + "ஆம்"

def kural_urai(t):
    """குரலுக்கு: சுட்டு → சொல்; எண் → எண்ணுப்பெயர்; குறிகள் நீக்கம்"""
    t = re.sub(r"\b(ezhu|sol|porul)\.(\d+)\b", lambda m: f"{AK[m[1]]} {aam(m[2])} நூற்பா", t)
    t = re.sub(r"(எழு|சொல்|பொருள்)\.\s*(\d+)", lambda m: f"{AK[SURUKKAM[m[1]]]} {aam(m[2])} நூற்பா", t)
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)                 # 1,853 → 1853
    t = re.sub(r"\d+", lambda m: en_sol(m[0]), t)
    t = re.sub(r"[*#_|«»\[\]{}()<>`~^=+→←↔•…\"“”/—–]", " ", t)
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()

def vilakkam(sid):
    s = sm.get(sid)
    if not s: return None
    k = s.get("kaandigai") or {}; u = s.get("urai") or {}
    a, n = sid.split(".")
    ut = [x.get("peyar") for x in (s.get("utthi") or []) if isinstance(x, dict) and x.get("peyar")]
    parts = [f"{AK[a]}, {aam(n)} நூற்பா.", "நூற்பா: " + " ".join(s.get("moolam", "").split()) + "."]
    if k.get("porul"): parts.append("பொருள்: " + k["porul"])
    ed = k.get("eduthukkaattu") or []
    if ed: parts.append("எடுத்துக்காட்டு (நூலிலிருந்தே): " + ", ".join((x.get("text", "") + (f" ({x['from']})" if x.get("from") else "")) if isinstance(x, dict) else str(x) for x in ed) + ".")
    if k.get("ethu"): parts.append("ஏது: " + k["ethu"])
    if u.get("text"): parts.append("உரை: " + u["text"])
    if ut: parts.append("உத்தி: " + ", ".join(ut))
    return {"id": sid, "எழுத்துரை": "\n".join(parts), "குரலுரை": kural_urai(" ".join(parts))}

def read_document(path, mudhal=1, mudivu=3):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".txt": return open(path, encoding="utf-8").read()
    if ext == ".pdf":
        try:
            import fitz
        except ImportError:
            raise SystemExit("PDF படிக்க PyMuPDF தேவை: pip install pymupdf")
        d = fitz.open(path)
        return "\n".join(d[i].get_text("text") for i in range(max(0, mudhal - 1), min(len(d), mudivu)))
    raise SystemExit("PDF அல்லது TXT மட்டும்")

def varudi_ocr(path, mudhal=1, mudivu=2, dpi=300):
    """வருடிய PDF → உரை, உள்ளூர் Tesseract மட்டும்"""
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            raise SystemExit("PyMuPDF தேவை: pip install pymupdf")
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        raise SystemExit("OCR தேவை: pip install pytesseract pillow; Tesseract நிறுவல் + tam.traineddata (TESSDATA_PREFIX)")
    import io
    d = fitz.open(path); out = []
    for i in range(max(0, mudhal - 1), min(len(d), mudivu)):
        img = Image.open(io.BytesIO(d[i].get_pixmap(dpi=dpi).tobytes("png")))
        out.append(pytesseract.image_to_string(img, lang="tam"))
    return "\n".join(out)

def paada_veru(text, sid):
    """OCR உரைக்கும் நூல் மூலத்துக்கும் சொல்வாரி வேறுபாடு (பாட வேறுபாடு / OCR பிழை)"""
    import difflib
    norm = lambda s: re.sub(r"[^\u0b80-\u0bff ]", " ", s).split()
    M = norm(sm.get(sid).get("moolam", "")); T = norm(text)
    best = max(range(max(1, len(T) - len(M) + 1)), key=lambda i: difflib.SequenceMatcher(None, M, T[i:i + len(M)]).ratio(), default=0)
    W = T[best:best + len(M)]; sm_ = difflib.SequenceMatcher(None, M, W)
    return [{"மூலம்": " ".join(M[a:b]), "வருடல்": " ".join(W[c:d])} for op, a, b, c, d in sm_.get_opcodes() if op != "equal"]

def kandu(text, alavu=0.6):
    """கோப்பில் உள்ள நூற்பாக்கள்: வெளிப்படைச் சுட்டு + மூலச் சொல்லிணை பொருத்தம் (பதிப்பு வேறுபாட்டைத் தாங்க)"""
    out = []
    for m in re.finditer(r"\b(?:ezhu|sol|porul)\.\d+\b|(?:எழு|சொல்|பொருள்)\.\s*[0-9௦-௯]+", text):
        x = sutti(m[0])
        if x and x not in out: out.append(x)
    norm = lambda s: re.sub(r"[^஀-௿ ]", " ", s).split()
    T = norm(text); pairs = set(zip(T, T[1:]))
    for s in sm.sutras():
        w = norm(s.get("moolam", ""))
        if len(w) < 3: continue
        bi = list(zip(w, w[1:]))
        if sum(b in pairs for b in bi) / len(bi) >= alavu and s["id"] not in out: out.append(s["id"])
    return out

async def pesu(text, kopu, kural="ta-LK-KumarNeural"):
    import edge_tts
    await edge_tts.Communicate(text, kural, rate="-5%").save(kopu)
    try:
        import pygame
        pygame.mixer.init(); pygame.mixer.music.load(kopu); pygame.mixer.music.play()
        while pygame.mixer.music.get_busy(): pygame.time.Clock().tick(10)
    except Exception:
        print("ஒலிக்கோப்பு:", kopu)

def main(argv=None):
    ap = argparse.ArgumentParser(description="நூல் குரல் — நூல் தரவு மட்டும்")
    ap.add_argument("sutti", nargs="*"); ap.add_argument("--repo", default=ROOT)
    ap.add_argument("--koppu"); ap.add_argument("--varudi"); ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--mudhal", type=int, default=1); ap.add_argument("--mudivu", type=int, default=3)
    ap.add_argument("--kural", action="store_true"); ap.add_argument("--veli-anumathi", action="store_true")
    ap.add_argument("--kural-peyar", default="ta-LK-KumarNeural"); ap.add_argument("--veliyeedu", default=os.path.join(ROOT, "build", "nool_kural"))
    ap.add_argument("--aiyam", action="store_true", help="விளக்கத்துக்குப் பின் நூல் வினாவிடை")
    a = ap.parse_args(argv); repo_path(a.repo)
    ids = [x for x in (sutti(s) for s in a.sutti) if x]
    if a.koppu: ids += [x for x in kandu(read_document(a.koppu, a.mudhal, a.mudivu)) if x not in ids]
    ocr = ""
    if a.varudi:
        ocr = varudi_ocr(a.varudi, a.mudhal, a.mudivu, a.dpi)
        os.makedirs(a.veliyeedu, exist_ok=True)
        open(os.path.join(a.veliyeedu, "varudal_ocr.txt"), "w", encoding="utf-8").write(ocr)
        ids += [x for x in kandu(ocr, 0.4) if x not in ids]
    if not ids: raise SystemExit("நூற்பா எதுவும் காணவில்லை (சுட்டு அல்லது --koppu தருக)")
    os.makedirs(a.veliyeedu, exist_ok=True); R = []
    for sid in ids:
        v = vilakkam(sid)
        if not v: print("இல்லை:", sid); continue
        if ocr: v["பாட_வேறுபாடு"] = paada_veru(ocr, sid)
        R.append(v); print("\n" + v["எழுத்துரை"])
        if v.get("பாட_வேறுபாடு"): print("பாட வேறுபாடு (வருடல் ↔ மூலம்):", v["பாட_வேறுபாடு"])
        open(os.path.join(a.veliyeedu, sid + ".txt"), "w", encoding="utf-8").write(v["குரலுரை"] + "\n")
        if a.kural:
            if not a.veli_anumathi:
                print("குரல்: உரை Microsoft சேவைக்குச் செல்லும் — --veli-anumathi தந்தால் மட்டும். இப்போது .txt மட்டும்.")
            else:
                asyncio.run(pesu(v["குரலுரை"], os.path.join(a.veliyeedu, sid + ".mp3"), a.kural_peyar))
    json.dump(R, open(os.path.join(a.veliyeedu, "vilakkam.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.aiyam and AI:
        while True:
            q = input("\nஐயம் (வெளியேற exit): ").strip()
            if q.lower() in ("exit", "quit"): break
            ans = AI.handle(q)
            if ans: print(ans)
    return R

if __name__ == "__main__":
    main()
