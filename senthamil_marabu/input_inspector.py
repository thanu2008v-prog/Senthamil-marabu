"""Inspect and normalize Tamil, English, or mixed input."""

from dataclasses import asdict, dataclass
import re
from typing import Any, Dict, List

from .bilingual_engine import BilingualEngine
from .citaivu_linter import lint_text
from .tamil_orthography_handler import normalize_tamil_spacing_and_symbols


@dataclass
class GrammarIssue:
    layer: str
    rule_id: str
    tolkappiyam_ref: str
    modern_or_internet_form: str
    tolkappiyam_corrected_form: str
    explanation_ta: str
    explanation_en: str


class InputInspector:
    def __init__(self, engine: BilingualEngine | None = None):
        self.engine = engine or BilingualEngine()

    def inspect_and_transform(self, text: str) -> Dict[str, Any]:
        issues: List[GrammarIssue] = []
        orthography = normalize_tamil_spacing_and_symbols(text or "")
        transformed = orthography["normalized"]
        for change in orthography["changes"]:
            issues.append(GrammarIssue(
                "Orthography / Symbols & Spacing", change["rule"], change["ref"],
                "(இடைவெளி / குறியீட்டுப் பிழை)", "(சீரமைக்கப்பட்டது)",
                change["description"], f"Orthography normalization applied ({change['rule']}).",
            ))
        if not transformed.strip():
            return {
                "original_input": text, "transformed_output": "",
                "input_profile": "empty", "issues": [],
                "citaivu_findings": [asdict(f) for f in lint_text("")],
                "comparative_explanation": {"ta": "வெற்று உள்ளீடு.", "en": "Empty input provided."},
            }

        has_tamil = bool(re.search(r"[\u0B80-\u0BFF]", transformed))
        has_latin = bool(re.search(r"[A-Za-z]", transformed))
        profile = "code_mixed_internet_tamil" if has_tamil and has_latin else ("tamil" if has_tamil else "english_or_ascii")

        transformed = transformed.replace("அங்கு சென்றான்", "அங்குச் சென்றான்")
        transformed = transformed.replace("இங்கு சென்றான்", "இங்குச் சென்றான்")
        transformed = transformed.replace("எங்கு சென்றான்", "எங்குச் சென்றான்")
        transformed = transformed.replace("போய் சேர்ந்தான்", "போய்ச் சேர்ந்தான்")
        if "அங்குச் சென்றான்" in transformed:
            issues.append(GrammarIssue(
                "Punarchi / Sandhi", "S01", "எழுத்து. 158",
                "அங்கு சென்றான்",
                "அங்குச் சென்றான்",
                "வல்லினம் புணர்ச்சி சீரமைக்கப்பட்டது.",
                "Vallinam sandhi normalized.",
            ))
        if "போய்ச் சேர்ந்தான்" in transformed:
            issues.append(GrammarIssue(
                "Punarchi / Sandhi", "S02", "எழுத்து. 235",
                "போய் சேர்ந்தான்",
                "போய்ச் சேர்ந்தான்",
                "வினையெச்சப் புணர்ச்சி சீரமைக்கப்பட்டது.",
                "Adverbial participle sandhi normalized.",
            ))

        sandhi_rules = [
            (r"\b(அங்கு|இங்கு|எங்கு)\s+(சென்றான்|சென்றாள்|சென்றார்|சொன்னான்|போனான்|பார்த்தான்|கண்டான்|தந்தான்)\b",
             lambda m: m.group(1) + ("ச் " if m.group(2).startswith("ச") else "க் " if m.group(2).startswith("க") else "ப் " if m.group(2).startswith("ப") else "த் ") + m.group(2),
             "S01", "எழுத்து. 158"),
            (r"\b([^\s]+ஆய்|[^\s]*போய்)\s+(சொன்னான்|சொன்னாள்|சொன்னார்|சேர்ந்தான்|சேர்ந்தாள்|பார்த்தான்|கொடுத்தான்|தந்தான்)\b",
             lambda m: m.group(1) + "ச் " + m.group(2),
             "S02", "எழுத்து. 235"),
            (r"\b(ஓடா|வளையா|செல்லா|பாடா|பேசாத|நில்லா)\s+(புலி|செங்கோல்|காசு|குதிரை|பறவை|மனிதன்)\b",
             lambda m: m.group(1) + ("ப் " if m.group(2).startswith("ப") else "ச் " if m.group(2).startswith("ச") else "க் " if m.group(2).startswith("க") else "த் ") + m.group(2),
             "S03", "எழுத்து. 221"),
        ]
        for pattern, replacement, rule_id, reference in sandhi_rules:
            for match in re.finditer(pattern, transformed):
                fixed = replacement(match)
                issues.append(GrammarIssue(
                    "Punarchi / Sandhi", rule_id, reference, match.group(0), fixed,
                    "வல்லினம் புணர்ச்சி விதிப்படி சீரமைக்கப்பட்டது.",
                    "Vallinam sandhi normalized.",
                ))
            transformed = re.sub(pattern, replacement, transformed)

        colloquial = [
            (r"\bவந்துட்டு\b", "வந்துவிட்டு", "சொல். 229"),
            (r"\bபோயிட்டு\b", "போய்விட்டு", "சொல். 229"),
            (r"\bபண்ணிட்டு\b", "செய்துவிட்டு", "சொல். 229"),
            (r"\bஇருக்குது\b", "இருக்கிறது", "சொல். 217-219"),
            (r"\bசொல்றாங்க\b", "சொல்கிறார்கள்", "சொல். 207"),
            (r"\bபண்ணுங்க\b", "செய்யுங்கள்", "சொல். 451"),
        ]
        for pattern, replacement, reference in colloquial:
            for match in re.finditer(pattern, transformed):
                issues.append(GrammarIssue(
                    "Col / Register Standardization", "M01", reference,
                    match.group(0), replacement,
                    f"பேச்சு வழக்கு '{match.group(0)}' இலக்கண வடிவமாக மாற்றப்பட்டது.",
                    f"Standardized colloquial form '{match.group(0)}'.",
                ))
            transformed = re.sub(pattern, replacement, transformed)

        for old, replacement in (
            ("வந்துட்டு", "வந்துவிட்டு"),
            ("போயிட்டு", "போய்விட்டு"),
            ("பண்ணிட்டு", "செய்துவிட்டு"),
            ("இருக்குது", "இருக்கிறது"),
            ("சொல்றாங்க", "சொல்கிறார்கள்"),
            ("பண்ணுங்க", "செய்யுங்கள்"),
        ):
            if old in transformed:
                issues.append(GrammarIssue(
                    "Col / Register Standardization", "M01", "சொல். 229",
                    old, replacement,
                    f"பேச்சு வழக்கு '{old}' இலக்கண வடிவமாக மாற்றப்பட்டது.",
                    f"Standardized '{old}' to '{replacement}'.",
                ))
                transformed = transformed.replace(old, replacement)

        citaivu = [asdict(finding) for finding in lint_text(transformed)]
        return {
            "original_input": text,
            "transformed_output": transformed,
            "orthography_report": orthography,
            "input_profile": profile,
            "issues": [asdict(issue) for issue in issues],
            "citaivu_findings": citaivu,
            "related_bilingual_concepts": self.engine.kel(text, limit=3).get("matches", []),
            "comparative_explanation": {
                "ta": f"உள்ளீட்டு வகை: {profile}. கண்டறியப்பட்ட மாற்றங்கள்: {len(issues)}.",
                "en": f"Input profile: {profile}. Detected {len(issues)} grammatical/sandhi adjustments.",
            },
        }
