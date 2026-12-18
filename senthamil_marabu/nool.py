"""நூல் DSL — பிண்டம் › படலம் › ஓத்து › நூற்பா (பொருள். 470–474) வடிவில் மூல நூலைப் படித்தல்.

    from senthamil_marabu import nool
    p = nool.load()                       # nool/செந்தமிழ்_மரபு.pindam முதல் எல்லா ஓத்தும்
    p.padalangal[1].othukkal[7].name      # 'உரியியல்'
    p.get("sol.304").moolam               # நூற்பாப் பாடம்
    p.get("ezhu.1").utthi                 # [('தொகுத்துக் கூறல்', 'முப்பஃ')]
    nool.check()                          # 1602 · 3 · 27, கைரேகை, data_v2 ஒத்திசைவு

    python3 -m senthamil_marabu.nool      # சோதனை

இலக்கணம் (வரிக்கு ஒன்று; «#» குறிப்பு):
    பிண்டம் <எண்> <பெயர்>
    படலம் <எண்> <சாவி> <பெயர்> [<நூற்பா எண்ணிக்கை>]
    ஓத்து <எண்> <பெயர் | கோப்புப் பாதை> <வீச்சு | எண்ணிக்கை> [sha256:<கைரேகை>]
    உத்தி <உத்திப் பெயர்> = <மதிப்பு>          # ஓத்துத் தலைப்பு (பொருள். 656)
    நூற்பா <id> <சுட்டு>
    | <நூற்பா வரி>
    உத்தி <உத்திப் பெயர்> «<சான்றுச் சொல்>»     # நூற்பாவுக்கு
    முடிவு
"""
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
PINDAM_FILE = "செந்தமிழ்_மரபு.pindam"


@dataclass
class Noorpa:                                        # சூத்திரம் (பொருள். 471)
    id: str
    suttu: str
    vari: list = field(default_factory=list)
    utthi: list = field(default_factory=list)       # [(பெயர், சான்று)]

    @property
    def moolam(self):
        return "\n".join(self.vari)


@dataclass
class Othu:                                          # ஓத்து (பொருள். 472)
    en: int
    name: str
    veechu: str = ""
    path: str = ""
    sha256: str = ""
    thalaippu: dict = field(default_factory=dict)   # உத்தி → மதிப்பு
    noorpakkal: list = field(default_factory=list)


@dataclass
class Padalam:                                       # படலம் (பொருள். 473)
    en: int
    saavi: str
    name: str
    ennikkai: int = 0
    othukkal: list = field(default_factory=list)


@dataclass
class Pindam:                                        # பிண்டம் (பொருள். 474)
    en: int
    name: str
    padalangal: list = field(default_factory=list)
    utthi_noorpa: list = field(default_factory=list)  # பொருள். 656 வரிகள்

    def noorpakkal(self):
        return [n for p in self.padalangal for o in p.othukkal for n in o.noorpakkal]

    def get(self, sid):
        for n in self.noorpakkal():
            if n.id == sid:
                return n
        raise KeyError(sid)


class DSLError(ValueError):
    pass


def _utthi_value(rest):
    m = re.fullmatch(r"(.+?) «(.*)»", rest)
    if m:
        return ("noorpa", m.group(1), m.group(2))
    if " = " in rest:
        k, v = rest.split(" = ", 1)
        return ("thalaippu", k, v)
    raise DSLError(f"உத்தி வரி வடிவம் தவறு: {rest}")


def parse_othu(text, path=""):
    """ஒரு .nool கோப்பு → (படலம் எண், சாவி, பெயர், Othu)."""
    othu = padalam = None
    cur = None
    ended = False
    for ln, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip("\r")
        if not line or line.startswith("#"):
            continue
        if ended:
            raise DSLError(f"{path}:{ln}: «முடிவு»க்குப் பின் வரி")
        if line.startswith("| "):
            if cur is None:
                raise DSLError(f"{path}:{ln}: நூற்பா இன்றி வரி")
            cur.vari.append(line[2:])
            continue
        kw, _, rest = line.partition(" ")
        if kw == "பிண்டம்":
            continue
        elif kw == "படலம்":
            en, saavi, name = rest.split(" ", 2)
            padalam = (int(en), saavi, name)
        elif kw == "ஓத்து":
            en, name, veechu = rest.split(" ", 2)
            othu = Othu(int(en), name.replace("_", " "), veechu, path)
        elif kw == "உத்தி":
            kind, k, v = _utthi_value(rest)
            if kind == "thalaippu":
                if cur is not None:
                    raise DSLError(f"{path}:{ln}: தலைப்பு உத்தி நூற்பாவுக்குப் பின்")
                othu.thalaippu[k] = v
            else:
                if cur is None:
                    raise DSLError(f"{path}:{ln}: நூற்பா இன்றி உத்திக் குறி")
                if v not in cur.moolam:
                    raise DSLError(f"{path}:{ln}: உத்திச் சான்று «{v}» நூற்பாவுள் இல்லை")
                cur.utthi.append((k, v))
        elif kw == "நூற்பா":
            sid, suttu = rest.split(" ", 1)
            cur = Noorpa(sid, suttu)
            othu.noorpakkal.append(cur)
        elif kw == "முடிவு":
            ended = True
        else:
            raise DSLError(f"{path}:{ln}: அறியாச் சொல் «{kw}»")
    if othu is None or padalam is None or not ended:
        raise DSLError(f"{path}: படலம் / ஓத்து / முடிவு இல்லை")
    return padalam, othu


def load(root=None):
    """nool/ அடைவு → Pindam. கைரேகை ஒவ்வாவிட்டால் DSLError."""
    root = Path(root) if root else _default_root()
    pindam = None
    padalam = None
    utthi = []
    for ln, raw in enumerate((root / PINDAM_FILE).read_text("utf-8").split("\n"), 1):
        line = raw.rstrip("\r")
        if not line or line.startswith("#"):
            continue
        if line.startswith("| "):
            utthi.append(line[2:])
            continue
        kw, _, rest = line.partition(" ")
        if kw == "பிண்டம்":
            en, name = rest.split(" ", 1)
            pindam = Pindam(int(en), name)
        elif kw == "படலம்":
            en, saavi, name, n = rest.split(" ")
            padalam = Padalam(int(en), saavi, name, int(n))
            pindam.padalangal.append(padalam)
        elif kw == "ஓத்து":
            en, rel, n, sha = rest.split(" ")
            text = (root / rel).read_text("utf-8")
            h = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if sha != f"sha256:{h}":
                raise DSLError(f"{rel}: கைரேகை ஒவ்வவில்லை")
            (pen, psaavi, _), othu = parse_othu(text, rel)
            if pen != padalam.en or psaavi != padalam.saavi or othu.en != int(en):
                raise DSLError(f"{rel}: பிண்டக் கோப்புக்கும் ஓத்துக் கோப்புக்கும் இடம் ஒவ்வவில்லை")
            if len(othu.noorpakkal) != int(n):
                raise DSLError(f"{rel}: நூற்பா எண்ணிக்கை {len(othu.noorpakkal)} ≠ {n}")
            othu.path, othu.sha256 = rel, h
            padalam.othukkal.append(othu)
        elif kw in ("உத்தி", "முடிவு"):
            continue
        else:
            raise DSLError(f"{PINDAM_FILE}:{ln}: அறியாச் சொல் «{kw}»")
    pindam.utthi_noorpa = utthi
    return pindam


def _default_root():
    for p in (_HERE / "data" / "nool", _HERE.parent / "nool"):
        if (p / PINDAM_FILE).exists():
            return p
    raise FileNotFoundError("nool/ இல்லை — python3 scripts/build_nool_dsl.py")


def check(root=None):
    """நூலின் தொகை (1602 · 3 · 27), எண் வரிசை, பொருள். 656, data_v2 ஒத்திசைவு."""
    p = load(root)
    out = {"noorpa": len(p.noorpakkal()), "padalam": len(p.padalangal),
           "othu": sum(len(x.othukkal) for x in p.padalangal),
           "padalam_ennikkai": {x.saavi: sum(len(o.noorpakkal) for o in x.othukkal) for x in p.padalangal}}
    assert out["noorpa"] == 1602 and out["padalam"] == 3 and out["othu"] == 27, out
    for x in p.padalangal:
        assert out["padalam_ennikkai"][x.saavi] == x.ennikkai, x.saavi
        nums = [int(n.id.split(".")[1]) for o in x.othukkal for n in o.noorpakkal]
        assert nums == list(range(1, len(nums) + 1)), f"{x.saavi}: முறை பிறழ்ந்தது"   # முறை பிறழாமை (656)
    assert p.utthi_noorpa == p.get("porul.656").vari
    try:
        import senthamil_marabu as sm
        diff = [n.id for n in p.noorpakkal() if sm.get(n.id)["moolam"] != n.moolam]
        assert not diff, f"data_v2-ஓடு பாடம் ஒவ்வவில்லை: {diff[:5]}"
        out["data_v2"] = "ஒத்தது"
    except ImportError:
        pass
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(check(), ensure_ascii=False, indent=1))
