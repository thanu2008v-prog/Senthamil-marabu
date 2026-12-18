"""Unified bridge for CLI and core Senthamil-marabu query handling."""

from typing import Any, Dict, Optional

from .bilingual_engine import BilingualEngine
from .citaivu_linter import utti_audit
from .seyali_translator import SeyaliTranslator
from .input_inspector import InputInspector
from .creative_studio import CreativeStudio
from .book_gap_detector import BookGapDetector
from .universal_translator import UniversalTranslator
from .tamil_orthography_handler import int_to_classical_tamil, tamil_numeral_to_int, normalize_tamil_spacing_and_symbols


class UnifiedAIConsole:
    def __init__(self, sm_instance: Optional[Any] = None, engine: Optional[BilingualEngine] = None):
        self.sm = sm_instance
        self.bilingual = engine or BilingualEngine()
        self.translator = SeyaliTranslator(engine=self.bilingual)
        self.universal_translator = UniversalTranslator(engine=self.bilingual)
        self.gap_detector = BookGapDetector(engine=self.bilingual)
        self.inspector = InputInspector(self.bilingual)
        self.studio = CreativeStudio()

    def handle(self, query: str) -> Dict[str, Any]:
        q = (query or "").strip()
        lower = q.lower()
        if lower.startswith("inspect:"):
            return {"mode": "input_inspector", "result": self.inspector.inspect_and_transform(q[8:].strip())}
        if lower.startswith("lint:"):
            return {"mode": "citaivu_lint", "result": utti_audit(q[5:].strip())}
        if lower.startswith("audit_mt:") and "||" in q:
            en, ta = [part.strip() for part in q[9:].strip().split("||", 1)]
            return {"mode": "external_mt_audit", "result": self.translator.audit_and_correct_external_translation(en, ta)}
        if lower.startswith("utrans:") and "|" in q:
            parts = [part.strip() for part in q[7:].strip().split("|")]
            langs = parts[0].split("->")
            source = langs[0].strip() if langs else "en"
            target = langs[1].strip() if len(langs) > 1 else "ta"
            domain = parts[1] if len(parts) > 2 else "academic_research"
            text = parts[-1]
            return {"mode": "universal_translation",
                    "result": self.universal_translator.plan_universal_translation(text, source, target, domain)}
        if lower.startswith("gaps:"):
            target = q[5:].strip()
            return {"mode": "book_gap_audit",
                    "result": self.gap_detector.audit_27_iyals_coverage() if not target or target == "all"
                    else self.gap_detector.detect_topic_gaps(target)}
        if lower.startswith("numeral:"):
            value = q[8:].strip()
            if value.isdigit():
                return {"mode": "tamil_numeral", "arabic": int(value), "classical_tamil": int_to_classical_tamil(int(value))}
            return {"mode": "tamil_numeral", "tamil": value, "arabic": tamil_numeral_to_int(value)}
        if lower.startswith("ortho:"):
            return {"mode": "orthography_normalization", "result": normalize_tamil_spacing_and_symbols(q[6:].strip())}
        if lower.startswith("translate:"):
            return {"mode": "translation_plan", "plan": self.translator.analyze_translation_plan(q[10:].strip())}
        if lower.startswith("poetry:"):
            return {"mode": "creative_poetry", "result": self.studio.validate_poetry(q[7:].strip())}
        if lower.startswith("essay:"):
            return {"mode": "creative_essay", "result": self.studio.validate_essay_or_prose(q[6:].strip())}
        if lower.startswith("case:"):
            return {"mode": "case_mapping", "result": self.bilingual.map_case(q[5:].strip())}
        if lower.startswith("register:"):
            return {"mode": "register_selection", "result": self.bilingual.select_register_verb(q[9:].strip())}
        return {"mode": "kel", "bilingual": self.bilingual.kel(q),
                "core_sm": self.sm.kel(q) if self.sm and hasattr(self.sm, "kel") else None}

    def ask(self, query: str) -> Dict[str, Any]:
        return self.handle(query)
