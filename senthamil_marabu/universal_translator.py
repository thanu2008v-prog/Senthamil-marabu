"""Language-agnostic translation planning anchored in Tolkappiyam."""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional

from .bilingual_engine import BilingualEngine
from .book_gap_detector import BookGapDetector
from .citaivu_linter import lint_to_dicts
from .tamil_orthography_handler import normalize_tamil_spacing_and_symbols


@dataclass
class LanguageProfile:
    code: str
    name: str
    word_order: str
    branching: str
    case_system: str
    honorific_system: str
    script_direction: str


LANGUAGE_PROFILES = {
    "ta": LanguageProfile("ta", "Tamil", "SOV", "left", "inflectional_postpositional", "high", "LTR"),
    "en": LanguageProfile("en", "English", "SVO", "right", "prepositional", "low", "LTR"),
    "sa": LanguageProfile("sa", "Sanskrit", "Free/SOV", "left", "inflectional", "high", "LTR"),
    "hi": LanguageProfile("hi", "Hindi", "SOV", "left", "postpositional", "high", "LTR"),
    "ml": LanguageProfile("ml", "Malayalam", "SOV", "left", "inflectional_postpositional", "high", "LTR"),
    "te": LanguageProfile("te", "Telugu", "SOV", "left", "inflectional_postpositional", "high", "LTR"),
    "kn": LanguageProfile("kn", "Kannada", "SOV", "left", "inflectional_postpositional", "high", "LTR"),
    "ja": LanguageProfile("ja", "Japanese", "SOV", "left", "postpositional", "high", "LTR"),
    "ko": LanguageProfile("ko", "Korean", "SOV", "left", "postpositional", "high", "LTR"),
    "fr": LanguageProfile("fr", "French", "SVO", "right", "prepositional", "medium", "LTR"),
    "es": LanguageProfile("es", "Spanish", "SVO", "right", "prepositional", "medium", "LTR"),
    "de": LanguageProfile("de", "German", "V2/SOV", "mixed", "inflectional_prepositional", "medium", "LTR"),
    "ar": LanguageProfile("ar", "Arabic", "VSO/SVO", "right", "inflectional_prepositional", "medium", "RTL"),
    "zh": LanguageProfile("zh", "Mandarin Chinese", "SVO", "mixed", "analytic", "medium", "LTR"),
}


DOMAIN_TOLKAPPIYAM_MAP = {
    "literary_poetry": {"sections": ["அகத்திணையியல்", "மெய்ப்பாட்டியல்", "செய்யுளியல்"],
                        "strategy": "Preserve implied meaning, prosody, and affect."},
    "technical_computing": {"sections": ["சொல். 451", "மரபியல் 645", "மரபியல் 653-656"],
                            "strategy": "Allow contemporary terms while enforcing formal syntax."},
    "academic_research": {"sections": ["மரபியல் 638-648", "மரபியல் 653-656"],
                          "strategy": "Use logical sequencing and the 32-utthi guardrails."},
    "legal_formal": {"sections": ["வேற்றுமையியல்", "எச்சவியல்", "மரபியல் 653"],
                     "strategy": "Disambiguate cases and avoid C06 ambiguity."},
    "conversational_pragmatic": {"sections": ["இரவின் கிளவி", "மரபியல் 653"],
                                 "strategy": "Align honorific register and context."},
    "editorial_publishing": {"sections": ["எழுத்ததிகாரம்", "எண்ணுப்பெயர் புணர்ச்சி", "மரபியல் 653"],
                             "strategy": "Normalize Tamil symbols, numerals, spacing, and redundancy."},
}


class UniversalTranslator:
    def __init__(self, engine: Optional[BilingualEngine] = None):
        self.engine = engine or BilingualEngine()
        self.gap_detector = BookGapDetector(self.engine)
        self.profiles = dict(LANGUAGE_PROFILES)

    def register_language(self, profile: LanguageProfile) -> None:
        self.profiles[profile.code.lower()] = profile

    def get_profile(self, lang_code: str) -> LanguageProfile:
        code = (lang_code or "en").lower()
        if code in self.profiles:
            return self.profiles[code]
        return LanguageProfile(code, f"Custom ({code})", "SVO", "right", "analytic", "medium", "LTR")

    def plan_universal_translation(self, text: str, source_lang: str, target_lang: str,
                                   domain: str = "academic_research",
                                   register: str = "equal_to_equal") -> Dict[str, Any]:
        source = self.get_profile(source_lang)
        target = self.get_profile(target_lang)
        domain_rule = DOMAIN_TOLKAPPIYAM_MAP.get(domain, DOMAIN_TOLKAPPIYAM_MAP["academic_research"])
        orthography = normalize_tamil_spacing_and_symbols(text) if source.code == "ta" else None
        cleaned = orthography["normalized"] if orthography else (text or "").strip()
        if source.branching == target.branching:
            branching = f"Parallel branching; preserve constituent order ({source.branching})."
        else:
            branching = f"Mirror branching from {source.word_order}/{source.branching} to {target.word_order}/{target.branching}."
        return {
            "source_language": asdict(source),
            "target_language": asdict(target),
            "domain": domain,
            "tolkappiyam_pivot": {
                "meta_rule": "மொழிபெயர்த்து அதர்ப்பட யாத்தல் (மரபியல் 642)",
                "sections": domain_rule["sections"],
                "strategy": domain_rule["strategy"],
                "branching_transform": branching,
                "case_alignment": f"{source.case_system} -> 8 Vetrumai -> {target.case_system}",
                "register": self.engine.select_register_verb(register),
            },
            "orthography_normalization": orthography,
            "gap_check": self.gap_detector.detect_topic_gaps(cleaned),
            "quality_gate": {
                "passed": not lint_to_dicts(cleaned),
                "citaivu_findings": lint_to_dicts(cleaned),
            },
        }
