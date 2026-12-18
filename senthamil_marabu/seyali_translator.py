"""Translation planning and external machine-translation auditing."""

import json
import pathlib
import re
from typing import Any, Dict, List, Optional

from .bilingual_engine import BilingualEngine
from .citaivu_linter import lint_to_dicts
from .input_inspector import InputInspector


DEFAULT_RULES_PATH = pathlib.Path(__file__).resolve().parent.parent / "seyali" / "translation_rules.json"
DEFAULT_PROMPT_PATH = pathlib.Path(__file__).resolve().parent.parent / "seyali" / "TRANSLATION_SYSTEM_PROMPT.md"


class SeyaliTranslator:
    def __init__(self, engine: Optional[BilingualEngine] = None,
                 rules_path: pathlib.Path = DEFAULT_RULES_PATH,
                 prompt_path: pathlib.Path = DEFAULT_PROMPT_PATH):
        self.engine = engine or BilingualEngine()
        self.rules = json.loads(rules_path.read_text(encoding="utf-8")) if rules_path.exists() else {}
        self.system_prompt = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else "Follow Tolkappiyam guardrails."
        self.inspector = InputInspector(self.engine)

    def detect_clauses(self, text: str) -> List[Dict[str, Any]]:
        lowered = f" {text.lower()} "
        checks = [
            ("conditional_if", [" if ", " unless "], "செயின் எச்சம்", "சொல். 229"),
            ("concessive_although", [" although ", " though ", " even though "], "எதிர்மறை உம்மை / எச்சம்", "சொல். 256, 434"),
            ("relative_clause", [" who ", " which ", " that "], "பெயரெச்சம்", "சொல். 432"),
            ("adverbial_clause", [" when ", " while ", " because ", " since "], "வினையெச்சம்", "சொல். 229, 234"),
        ]
        return [{"clause_type": kind, "matched_markers": [marker.strip() for marker in markers if marker in lowered],
                 "tamil_eccam": tamil_form, "tolkappiyam_ref": reference}
                for kind, markers, tamil_form, reference in checks
                if any(marker in lowered for marker in markers)]

    def analyze_translation_plan(self, source_text: str, direction: str = "en_to_ta",
                                 register: str = "equal_to_equal") -> Dict[str, Any]:
        words = re.findall(r"[A-Za-z]+", source_text)
        mappings = []
        seen = set()
        for word in words:
            lower = word.lower()
            if lower in ("with", "by", "to", "for", "from", "than", "of", "in", "on", "at") and lower not in seen:
                seen.add(lower)
                mappings.append(self.engine.map_case(lower))
        rules = self.rules.get("syntax_rules", {})
        return {
            "direction": direction,
            "syntax_transform": rules.get("en_to_ta", {}).get("branching", "SVO to SOV") if direction == "en_to_ta"
                                else rules.get("ta_to_en", {}).get("branching", "SOV to SVO"),
            "detected_cases": mappings,
            "detected_clauses": self.detect_clauses(source_text) if direction == "en_to_ta" else [],
            "register": self.engine.select_register_verb(register),
            "quality_gate": {"passed": not lint_to_dicts(source_text), "citaivu_findings": lint_to_dicts(source_text)},
        }

    def audit_and_correct_external_translation(self, source_text: str, external_draft_tamil: str,
                                               register: str = "equal_to_equal") -> Dict[str, Any]:
        plan = self.analyze_translation_plan(source_text, "en_to_ta", register)
        inspected = self.inspector.inspect_and_transform(external_draft_tamil)
        return {
            "source_text": source_text,
            "external_draft": external_draft_tamil,
            "corrected_tamil": inspected["transformed_output"],
            "structural_plan": plan,
            "detected_issues": inspected["issues"],
            "citaivu_findings": inspected["citaivu_findings"],
            "comparative_explanation": {
                "ta": f"{len(inspected['issues'])} சந்தி/இலக்கணத் திருத்தங்கள் கண்டறியப்பட்டன.",
                "en": f"Applied {len(inspected['issues'])} Tolkappiyam-oriented fixes.",
            },
        }

    def build_claude_payload(self, source_text: str, direction: str = "en_to_ta",
                             register: str = "equal_to_equal") -> Dict[str, Any]:
        plan = self.analyze_translation_plan(source_text, direction, register)
        prompt = f"Direction: {direction}\nSource Text:\n{source_text}\n\nTolkappiyam plan:\n{json.dumps(plan, ensure_ascii=False, indent=2)}"
        return {"system": self.system_prompt, "messages": [{"role": "user", "content": prompt}],
                "tolkappiyam_plan": plan}
