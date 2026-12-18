"""Poetry and prose validation grounded in Tolkappiyam."""

import re
from typing import Any, Dict

from .citaivu_linter import lint_text
from .input_inspector import InputInspector


class CreativeStudio:
    def __init__(self):
        self.inspector = InputInspector()

    def validate_poetry(self, poem: str, meter: str = "venpaa") -> Dict[str, Any]:
        lines = [line.strip() for line in poem.splitlines() if line.strip()]
        analysis = []
        for index, line in enumerate(lines, 1):
            words = re.findall(r"[\u0B80-\u0BFF]+", line)
            analysis.append({"line_no": index, "seer_count": len(words), "words": words})
        notes = []
        if meter == "venpaa" and len(lines) >= 2:
            for item in analysis[:-1]:
                if item["seer_count"] != 4:
                    notes.append(f"வரி {item['line_no']}: வெண்பா அளவடியில் 4 சீர்கள் இருக்க வேண்டும்.")
            if analysis[-1]["seer_count"] != 3:
                notes.append(f"வெண்பா ஈற்றடி 3 சீர்களைக் கொண்டிருக்க வேண்டும்.")
        first_letters = [item["words"][0][0] for item in analysis if item["words"]]
        second_letters = [item["words"][0][1] for item in analysis if len(item["words"][0]) > 1]
        return {
            "genre": "கவிதை (Poetry)", "meter": meter, "line_count": len(lines),
            "line_analysis": analysis,
            "todaigal": {"monai_detected": len(set(first_letters)) < len(first_letters),
                         "edhugai_detected": len(set(second_letters)) < len(second_letters)},
            "meter_notes": notes,
            "citaivu_findings": [finding.__dict__ for finding in lint_text(poem)],
            "tolkappiyam_ref": "பொருள். செய்யுளியல் 309-409",
        }

    def validate_essay_or_prose(self, text: str, genre: str = "essay") -> Dict[str, Any]:
        inspection = self.inspector.inspect_and_transform(text)
        headings = [line.strip() for line in text.splitlines() if line.strip().startswith("#")]
        word_count = len(re.findall(r"[\w\u0B80-\u0BFF]+", text))
        checklist = {
            "nutaliyatu_arital_title": bool(headings),
            "atikara_murai_structure": len(headings) >= 2 or word_count >= 50,
            "zero_citaivu_clean": not inspection["citaivu_findings"],
            "sandhi_corrected": inspection["transformed_output"] == text,
        }
        return {
            "genre": "கட்டுரை (Essay)" if genre == "essay" else "உரைநடை (Prose)",
            "word_count": word_count, "heading_count": len(headings),
            "utti_checklist": checklist, "inspection": inspection,
            "tolkappiyam_ref": "பொருள். மரபியல் 647-656",
        }

    def get_composition_blueprint(self, genre: str, topic: str) -> Dict[str, Any]:
        return {"genre": genre, "topic": topic,
                "prompt_template": f"{topic} குறித்து தொல்காப்பிய மரபியல் மற்றும் 32 உத்தி விதிகளின்படி இயற்றுக."}
