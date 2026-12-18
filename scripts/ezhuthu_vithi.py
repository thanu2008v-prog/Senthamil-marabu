"""எழுத்து விதிச் சோதனை — நூற்பாச் சொல் ஒவ்வொன்றும் நூலின் எழுத்து விதிக்கு அமைகிறதா.

மொழிமுதல் (எழு. 59–66), மொழியீறு (69–78), மெய்ம்மயக்கம் (22–30), ஆய்தம் (38); மாத்திரை (3, 4, 10–12).
சொல் எல்லையில் வரும் புணர்ச்சி ஒற்று மொழியீறு அன்று (அடுத்த சொல்லின் முதல் வல்லினம்).
"""
import re, unicodedata, json, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

V = 'அஆஇஈஉஊஎஏஐஒஓஔ'
SIGNS = {'': 'அ', 'ா': 'ஆ', 'ி': 'இ', 'ீ': 'ஈ', 'ு': 'உ', 'ூ': 'ஊ', 'ெ': 'எ', 'ே': 'ஏ', 'ை': 'ஐ', 'ொ': 'ஒ', 'ோ': 'ஓ', 'ௌ': 'ஔ'}
KURIL = set('அஇஉஎஒ'); NEDIL = set('ஆஈஊஏஐஓஔ')
CONS = 'கஙசஞடணதநபமயரலவழளறன'
VAL = set('கசடதபற'); MEL = set('ஙஞணநமன'); IDAI = set('யரலவழள')

def letters(word):
    """Return list of (kind, cons, vowel) : kind in uyir/uyirmei/mei/aytham."""
    w = unicodedata.normalize('NFC', word)
    out = []; i = 0
    while i < len(w):
        c = w[i]
        if c in V:
            out.append(('uyir', None, c)); i += 1
        elif c == 'ஃ':
            out.append(('aytham', None, None)); i += 1
        elif c in CONS:
            nxt = w[i + 1] if i + 1 < len(w) else ''
            if nxt == '்':
                out.append(('mei', c, None)); i += 2
            elif nxt in SIGNS and nxt != '':
                out.append(('uyirmei', c, SIGNS[nxt])); i += 2
            else:
                out.append(('uyirmei', c, 'அ')); i += 1
        elif "\u0b80" <= c <= "\u0bff" and c not in SIGNS and c != "்":
            # நூல் எண்ணும் முப்பதும் சார்பு மூன்றும் அல்லாத எழுத்து/குறி (ஶ ஜ ஷ ஸ ஹ ௐ ௵ ௷ …) — எழு. 1, 2; சொல். 401
            j = i + 1
            while j < len(w) and (w[j] == "்" or w[j] in SIGNS):
                j += 1
            out.append(('puram', w[i:j], None)); i = j
        else:
            i += 1  # punctuation etc.
    return out

INITIAL = {}
for c in 'கதநபம': INITIAL[c] = set(V)
INITIAL['ச'] = set(V) - set('அஐஔ')
INITIAL['வ'] = set(V) - set('உஊஒஓ')
INITIAL['ஞ'] = set('ஆஎஒ')
INITIAL['ய'] = set('ஆ')
INIT_SUTRA = {'க': 61, 'த': 61, 'ந': 61, 'ப': 61, 'ம': 61, 'ச': 62, 'வ': 63, 'ஞ': 64, 'ய': 65}
FINAL_MEI = set('ஞணநமனயரலவழள')
HOMORG = {'ங': 'க', 'ஞ': 'ச', 'ண': 'ட', 'ந': 'த', 'ம': 'ப', 'ன': 'ற'}
INIT_CONS = set('கசதபஞநமயவ')

def pair_ok(a, b):
    """a = mei consonant, b = following consonant. Return sutra number or None."""
    if a == b: return 30 if a not in 'ரழ' else None
    if a in 'டறலள' and b in 'கசப': return 23
    if a in 'லள' and b in 'யவ': return 24
    if a in HOMORG and HOMORG[a] == b: return 25
    if a in 'ணன' and b in 'கசஞபமயவ': return 26
    if a in 'ஞநமவ' and b == 'ய': return 27
    if a == 'ம' and b == 'வ': return 28
    if a in 'யரழ' and (b in INIT_CONS or b == 'ங'): return 29
    return None

def is_tampeyar(word):
    return bool(re.search('கார|கரம்|கரக்|கர |ஃகான்|கான்$|காரை|கரத்', word))

def check_word(word):
    lt = letters(word)
    flags = []
    if not lt: return lt, flags
    pu = [c for k, c, v in lt if k == 'puram']
    if pu:
        flags.append(('புறவெழுத்து', f'{" ".join(pu)} — நூல் எண்ணும் எழுத்துக்குள் இல்லை (எழு. 1, 2); வடசொல் எனின் வட எழுத்து ஒரீஇ (சொல். 401)', 'நூலில் இல்லை'))
        if lt[0][0] == 'puram':
            return lt, flags                                    # முதல் எழுத்தே புறம் — மொழிமுதல் விதி இங்கு பொருந்தாது
        lt = [x for x in lt if x[0] != 'puram']
    k, c, v = lt[0]
    tp = is_tampeyar(word)
    if k == 'mei':
        flags.append(('முதல்', f'மெய் முதல் ({c}்) — எழு. 60', 'தம்பெயர் (எழு. 66)' if tp else 'மாறு'))
    elif k == 'aytham':
        flags.append(('முதல்', 'ஆய்த முதல் — எழு. 60', 'மாறு'))
    elif k == 'uyirmei':
        if c not in INITIAL:
            flags.append(('முதல்', f'{c} மொழிமுதல் ஆகாது — எழு. 60', 'தம்பெயர் (எழு. 66)' if tp else 'மாறு'))
        elif v not in INITIAL[c]:
            flags.append(('முதல்', f'{c}+{v} — எழு. {INIT_SUTRA[c]}', 'தம்பெயர் (எழு. 66)' if tp else 'மாறு'))
    # final
    k, c, v = lt[-1]
    if k == 'mei' and c not in FINAL_MEI:
        flags.append(('ஈறு', f'{c}் புள்ளி இறுதி அன்று — எழு. 78', 'புணர்ச்சி ஒற்று?' if c in VAL or c == 'ங' else 'மாறு'))
    if k == 'uyirmei':
        if v == 'ஔ' and c not in 'கவ': flags.append(('ஈறு', f'{c}ௌ — எழு. 70', 'மாறு'))
        if v == 'எ': flags.append(('ஈறு', f'{c}+எ — எழு. 71', 'மாறு'))
        if v == 'ஒ' and c != 'ந': flags.append(('ஈறு', f'{c}+ஒ — எழு. 72', 'மாறு'))
        if v in 'ஏஓ' and c == 'ஞ': flags.append(('ஈறு', f'ஞ+{v} — எழு. 73', 'மாறு'))
        if v in 'உஊ' and c in 'நவ' and not (c == 'ந' and v == 'உ'):
            flags.append(('ஈறு', f'{c}+{v} — எழு. 74', 'ஒருதலை அன்மை (ஆய்வு 16)'))
    if k == 'uyir' and v == 'ஔ': flags.append(('ஈறு', 'ஔ தனி இறுதி — எழு. 69', 'மாறு'))
    # clusters
    for i in range(len(lt) - 1):
        a, b = lt[i], lt[i + 1]
        if a[0] == 'mei' and b[1]:
            s = pair_ok(a[1], b[1])
            if s is None:
                flags.append(('மயக்கம்', f'{a[1]}்{b[1]} — எழு. 22–30-இல் இல்லை', 'மாறு'))
        if a[0] == 'aytham':
            prev = lt[i - 1] if i > 0 else None
            okprev = prev is not None and prev[2] in KURIL and prev[0] in ('uyir', 'uyirmei')
            oknext = b[0] == 'uyirmei' and b[1] in VAL
            if not (okprev and oknext):
                flags.append(('ஆய்தம்', 'எழு. 38 நிலை இல்லை', 'ஐயம்'))
    return lt, flags

def kutriyalukaram(lt):
    if len(lt) >= 2 and lt[-1][0] == 'uyirmei' and lt[-1][1] in VAL and lt[-1][2] == 'உ':
        if len(lt) > 2 or (lt[-2][2] in NEDIL):
            return True
    return False

def matrai(lt):
    m = 0.0
    for idx, (k, c, v) in enumerate(lt):
        if k in ('uyir', 'uyirmei'):
            m += 1 if v in KURIL else 2
        else:
            m += 0.5
    return m


LIST_SUFFIX = ("வெனத்", "வெனும்", "வென்", "வென", "எனும்", "என்", "என", "முன்")


def is_ezhuthu_pattiyal(w):
    """எழுத்துப் பெயர்ப் பட்டியல் (ஙஞண, லள, ரழ, டணவென …) — தம்பெயர் (எழு. 66)."""
    core = w
    for suf in LIST_SUFFIX:
        if core.endswith(suf) and len(core) > len(suf):
            core = core[: -len(suf)]
            break
    lt = letters(core)
    if len(lt) >= 2 and all(k == "uyir" for k, c, v in lt):
        return True                                             # உயிர் எழுத்துப் பட்டியல் (அஆ, ஏஔ)
    return bool(lt) and all(k == "uyirmei" and v == "அ" for k, c, v in lt) or (lt and lt[0][0] == "aytham" and is_tampeyar(w))


def _pattiyal_thodakkam(lt):
    """இரண்டு வெறும் அகர மெய் எழுத்தில் தொடங்கும் துண்டு — எழுத்துப் பெயர்ப் பட்டியலின் தொடக்கம் (ரழவலங் = ர ழ அலங்)."""
    return len(lt) >= 2 and all(k == "uyirmei" and v == "அ" for k, c, v in lt[:2]) and not _ok_initial(lt[:1])


def _ok_initial(lt):
    k, c, v = lt[0]
    if k == "uyir":
        return True
    if k != "uyirmei":
        return False
    return c in INITIAL and v in INITIAL[c]


def _eeru_maaru(w):
    lt, fl = check_word(w)
    return bool(lt) and lt[-1][0] == "uyirmei" and any(k == "ஈறு" and st == "மாறு" for k, d, st in fl)


def _payir_pirippu(w):
    """சொல்லுக்குள் மெய்யின் பின் தனி உயிர் வர இயலாது (புணர்ந்தால் உயிர்மெய் ஆகும், எழு. 18) — அச்சில் இணைந்த இரு சொல் (உயிர்ஔ = உயிர் ஔ)."""
    return [x for x in re.split(r"(?<=்)(?=[அ-ஔ])", w) if x]


def seer_ottu(ws):
    """சீர்ப் பிரிப்பில் பிரிந்த சொல்லை ஒன்றாக்குதல் (குற்றிய லிகரம் → குற்றியலிகரம்): மொழிமுதல் ஆகா எழுத்தில் தொடங்கும்
    துண்டு முன் துண்டோடு சேரும். ஓரெழுத்துத் துண்டு எழுத்தின் பெயர் (தம்பெயர், எழு. 66) — தனியே நிற்கும்."""
    out = []
    for w in ws:
        lt = letters(w)
        if out and _eeru_maaru(out[-1]):
            out[-1] = out[-1] + w                                 # முன் துண்டு ஈறு ஆகாத எழுத்தில் முடிகிறது — சீர்ப் பிரிப்பு (முறைதொ கூஉம்)
        elif out and len(lt) > 1 and not _ok_initial(lt) and not is_tampeyar(w) and not is_ezhuthu_pattiyal(w) \
                and not _pattiyal_thodakkam(lt):
            out[-1] = out[-1] + w
        else:
            out.append(w)
    return out


def check_sutra(moolam):
    """ஒரு நூற்பா → [(சொல், வகை, விவரம், நிலை)]."""
    ws = seer_ottu([x for w in re.split(r"\s+", moolam.replace("\n", " ")) if w for x in _payir_pirippu(w)])
    out = []
    for i, w in enumerate(ws):
        lt, fl = check_word(w)
        if len(lt) == 1 or is_ezhuthu_pattiyal(w) or _pattiyal_thodakkam(lt):
            continue                                            # ஓரெழுத்து — எழுத்தின் பெயர் (எழு. 66)
        for kind, det, st in fl:
            if kind == "ஈறு" and lt[-1][0] == "mei":
                nx = letters(ws[i + 1]) if i + 1 < len(ws) else []
                if nx and nx[0][1] and pair_ok(lt[-1][1], nx[0][1]):
                    continue                                    # புணர்ச்சி ஒற்று — அடுத்த சொல்லோடு மயக்கம் ஏற்கும் (எழு. 22–30)
            out.append((w, kind, det, st))
    return out
