import json
import re
import unicodedata
from pathlib import Path


ENGLISH_PATTERN = re.compile(r"[a-zA-Z]")
TAMIL_OR_ARABIC_NUM = r"[0-9௦-௯௧-௲]+"


class OlaiChuvadiValidator:
    def __init__(self, karpanai_dir="karpanai"):
        root = Path(__file__).resolve().parent.parent
        self.karpanai_dir = root / karpanai_dir if not Path(karpanai_dir).is_absolute() else Path(karpanai_dir)
        self.report_file = root / "data_v2" / "karpanai_olai_validation.json"

    def parse_olai_markdown(self, text: str) -> dict:
        sections = {
            "kaappu": bool(re.search(r"##\s*ஏடு.*காப்பு", text)),
            "paayiram": bool(re.search(r"##\s*ஏடு.*பாயிரம்", text)),
            "vazhinool_neri": any(w in text for w in ("வழிநூல்", "தொகுத்தல்", "விரித்தல்", "தொகைவிரி")),
            "mutrum": "முற்றும்" in text,
            "aedugal": re.findall(
                rf"##\s*ஏடு\s*({TAMIL_OR_ARABIC_NUM})\s*\((முன்பக்கம்|பின்பக்கம்)\)",
                text,
            ),
            "sutras": [],
        }

        sutra_blocks = re.split(r"(?=###\s*நூற்பா\s+)", text)
        for block in sutra_blocks:
            if not block.strip().startswith("### நூற்பா"):
                continue
            header_match = re.match(rf"###\s*நூற்பா\s+({TAMIL_OR_ARABIC_NUM})", block.strip())
            sutra_no = header_match.group(1) if header_match else "தெரியாதது"
            moolam_lines = [
                ln.lstrip("> ").strip()
                for ln in block.splitlines()
                if ln.strip().startswith(">")
            ]
            kaandigai_porul = re.search(r"\*\*காண்டிகை\s*[—\-]\s*பொருள்:\*\*\s*(.+)", block)
            kaandigai_ethu = re.search(r"\*\*காண்டிகை\s*[—\-]\s*ஏது:\*\*\s*(.+)", block)
            kaandigai_ex = re.search(r"\*\*காண்டிகை\s*[—\-]\s*எடுத்துக்காட்டு:\*\*\s*(.+)", block)
            sutra_ref = re.search(r"\*\*நூற்பாச் சான்று:\*\*\s*(.+)", block)
            thunivu = re.search(r"\*\*துணிவு:\*\*\s*(.+)", block)
            sections["sutras"].append({
                "நூற்பா_எண்": sutra_no,
                "மூலம்": "\n".join(moolam_lines),
                "பொருள்": kaandigai_porul.group(1).strip() if kaandigai_porul else "",
                "ஏது": kaandigai_ethu.group(1).strip() if kaandigai_ethu else "",
                "எடுத்துக்காட்டு": kaandigai_ex.group(1).strip() if kaandigai_ex else "",
                "நூற்பாச்_சான்று": sutra_ref.group(1).strip() if sutra_ref else "",
                "துணிவு": thunivu.group(1).strip() if thunivu else "",
            })
        return sections

    def validate_file(self, file_path: Path) -> dict:
        raw_text = unicodedata.normalize("NFC", file_path.read_text(encoding="utf-8"))
        errors = []
        eng_found = sorted(set(ENGLISH_PATTERN.findall(raw_text)))
        if eng_found:
            errors.append(f"மொழித் தூய்மை மீறல்: ஆங்கில எழுத்துக்கள் ({''.join(eng_found)}) உள்ளன.")

        parsed = self.parse_olai_markdown(raw_text)
        if not parsed["kaappu"]:
            errors.append("சுவடி அமைப்புக் குறை: 'காப்பு' பகுதி இல்லை.")
        if not parsed["paayiram"]:
            errors.append("சுவடி அமைப்புக் குறை: 'பாயிரம்' பகுதி இல்லை.")
        if not parsed["vazhinool_neri"]:
            errors.append("மரபியல் விதி மீறல் (பொருள். 641-643): வழிநூல் நெறி குறிப்பிடப்படவில்லை.")
        if not parsed["aedugal"]:
            errors.append("சுவடி அமைப்புக் குறை: 'ஏடு எண் (முன்பக்கம்/பின்பக்கம்)' குறிப்பு இல்லை.")
        if not parsed["mutrum"]:
            errors.append("சுவடி அமைப்புக் குறை: இறுதியில் 'முற்றும்' குறிப்பு இல்லை.")
        if not parsed["sutras"]:
            errors.append("நூற்பா அமைப்புக் குறை: '### நூற்பா' வடிவத்தில் சூத்திரங்கள் இல்லை.")

        allowed_thunivu = {"நூலில் நேரடியாக", "ஒருதலை அன்மை", "நூலில் இல்லை", "பாட ஐயம்"}
        for sutra in parsed["sutras"]:
            sid = sutra["நூற்பா_எண்"]
            if not sutra["மூலம்"]:
                errors.append(f"நூற்பா {sid}: சூத்திர மூலம் ('>') இல்லை.")
            if not sutra["பொருள்"]:
                errors.append(f"நூற்பா {sid}: காண்டிகை 'பொருள்' இல்லை (பொருள். 647).")
            if not sutra["ஏது"]:
                errors.append(f"நூற்பா {sid}: காண்டிகை 'ஏது' இல்லை (பொருள். 648).")
            if not sutra["எடுத்துக்காட்டு"]:
                errors.append(f"நூற்பா {sid}: காண்டிகை 'எடுத்துக்காட்டு' இல்லை (பொருள். 648).")
            if not sutra["நூற்பாச்_சான்று"]:
                errors.append(f"நூற்பா {sid}: தொல்காப்பிய 'நூற்பாச் சான்று' இல்லை.")
            if sutra["துணிவு"] not in allowed_thunivu:
                errors.append(
                    f"நூற்பா {sid}: 'துணிவு' தவறானது ('{sutra['துணிவு']}'). "
                    f"அனுமதிக்கப்பட்டவை: {', '.join(sorted(allowed_thunivu))}"
                )

        return {
            "கோப்பு": str(file_path),
            "மொத்த_ஏடுகள்": len(parsed["aedugal"]),
            "மொத்த_நூற்பாக்கள்": len(parsed["sutras"]),
            "நிலை": "உறுதி" if not errors else "சீரமைப்பு தேவை",
            "பிழைகள்": errors,
            "கட்டமைப்பு_தரவு": parsed,
        }

    def validate_json_file(self, file_path: Path) -> dict:
        raw_text = unicodedata.normalize("NFC", file_path.read_text(encoding="utf-8"))
        eng_found = sorted(set(ENGLISH_PATTERN.findall(raw_text)))
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            data = None
            errors = [f"செல்லாத JSON: {exc.msg}"]
        else:
            errors = []
            if eng_found:
                errors.append(f"மொழித் தூய்மை மீறல்: ஆங்கில எழுத்துக்கள் ({''.join(eng_found)}) உள்ளன.")

        return {
            "கோப்பு": str(file_path),
            "நிலை": "உறுதி" if not errors else "சீரமைப்பு தேவை",
            "பிழைகள்": errors,
            "கட்டமைப்பு_தரவு": data,
        }

    def run_all(self) -> dict:
        results = []
        if self.karpanai_dir.exists():
            for md_file in sorted(self.karpanai_dir.rglob("*.md")):
                if md_file.name in {"README.md", "கைச்சாத்து.md"}:
                    continue
                text = md_file.read_text(encoding="utf-8")
                if not any(marker in text for marker in ("ஏடு", "காப்பு", "பாயிரம்", "நூற்பா")):
                    continue
                results.append(self.validate_file(md_file))

            for json_file in sorted(self.karpanai_dir.rglob("*.json")):
                name_hint = json_file.name.lower()
                try:
                    data = json.loads(json_file.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    results.append(self.validate_json_file(json_file))
                    continue
                if "olai" in name_hint or "moolam" in name_hint:
                    results.append(self.validate_json_file(json_file))
                elif isinstance(data, list) and data and any("olai" in str(item) or "pakkam" in str(item) for item in data[:3]):
                    results.append(self.validate_json_file(json_file))

        summary = {
            "ஆய்வு_தலைப்பு": "கற்பனை ஓலைச்சுவடி அமைப்பு மற்றும் மரபியல் விதிச் சரிபார்ப்பு",
            "சரிபார்க்கப்பட்ட_கோப்புகள்": len(results),
            "முடிவுகள்": results,
        }
        self.report_file.parent.mkdir(parents=True, exist_ok=True)
        self.report_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        return summary


if __name__ == "__main__":
    validator = OlaiChuvadiValidator()
    print(json.dumps(validator.run_all(), ensure_ascii=False, indent=2))
