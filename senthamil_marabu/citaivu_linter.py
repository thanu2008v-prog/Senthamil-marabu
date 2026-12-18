"""Tolkappiyam-inspired 10-citaivu text linter."""

from dataclasses import asdict, dataclass
import re
from typing import Any, Dict, List


@dataclass
class CitaivuFinding:
    code: str
    tamil_name: str
    grice_maxim: str
    tolkappiyam_ref: str
    severity: str
    message: str
    line_no: int = 0


CITAVU_CATALOG = {
    "C01": {"tamil": "கூறியது கூறல்", "english": "Redundancy", "maxim": "Quantity", "ref": "பொருள். மரபியல் 653"},
    "C02": {"tamil": "மாறுகொளக் கூறல்", "english": "Self-contradiction", "maxim": "Quality", "ref": "பொருள். மரபியல் 653"},
    "C03": {"tamil": "குன்றக் கூறல்", "english": "Under-specification", "maxim": "Quantity", "ref": "பொருள். மரபியல் 653"},
    "C04": {"tamil": "மிகைபடக் கூறல்", "english": "Over-specification", "maxim": "Quantity", "ref": "பொருள். மரபியல் 653"},
    "C05": {"tamil": "பொருளில கூறல்", "english": "Vacuous statement", "maxim": "Quality", "ref": "பொருள். மரபியல் 653"},
    "C06": {"tamil": "மயங்கக் கூறல்", "english": "Ambiguity", "maxim": "Manner", "ref": "பொருள். மரபியல் 653"},
    "C07": {"tamil": "கேட்போர்க்கு இன்னா யாப்பிற்று ஆதல்", "english": "Harsh prosody", "maxim": "Manner", "ref": "பொருள். மரபியல் 653"},
    "C08": {"tamil": "பழித்த மொழியான் இழுக்கங் கூறல்", "english": "Faulty diction", "maxim": "Manner", "ref": "பொருள். மரபியல் 653"},
    "C09": {"tamil": "தன்னான் ஒருபொருள் கருதிக் கூறல்", "english": "Irrelevant framing", "maxim": "Relation", "ref": "பொருள். மரபியல் 653"},
    "C10": {"tamil": "மனங்கொளல் இன்மை", "english": "Unintelligible", "maxim": "Manner", "ref": "பொருள். மரபியல் 653"},
}


def lint_text(text: str, min_words: int = 3, max_sentence_words: int = 60) -> List[CitaivuFinding]:
    findings: List[CitaivuFinding] = []
    if not text or not text.strip():
        findings.append(CitaivuFinding("C05", CITAVU_CATALOG["C05"]["tamil"], "Quality", "பொருள். மரபியல் 653", "error", "வெற்று உரை.", 1))
        return findings

    seen_sentences = set()
    for idx, line in enumerate([ln.strip() for ln in text.splitlines() if ln.strip()], start=1):
        norm = re.sub(r"\s+", " ", line.lower())
        if norm in seen_sentences and len(norm.split()) >= 3:
            findings.append(CitaivuFinding("C01", CITAVU_CATALOG["C01"]["tamil"], "Quantity", "பொருள். மரபியல் 653", "warning", f"வரி {idx}: மீண்டும் வரும் தொடர்.", idx))
        seen_sentences.add(norm)

        words = re.findall(r"[\w\u0B80-\u0BFF]+", line)
        for w1, w2 in zip(words, words[1:]):
            if w1.lower() == w2.lower() and len(w1) > 1:
                findings.append(CitaivuFinding("C01", CITAVU_CATALOG["C01"]["tamil"], "Quantity", "பொருள். மரபியல் 653", "warning", f"வரி {idx}: '{w1}' அடுத்தடுத்து இரட்டித்துள்ளது.", idx))
        if not line.startswith("#") and 0 < len(words) < min_words:
            findings.append(CitaivuFinding("C03", CITAVU_CATALOG["C03"]["tamil"], "Quantity", "பொருள். மரபியல் 653", "info", f"வரி {idx}: குறைந்த சொற்கள் ({len(words)}).", idx))
        if len(words) > max_sentence_words:
            findings.append(CitaivuFinding("C04", CITAVU_CATALOG["C04"]["tamil"], "Quantity", "பொருள். மரபியல் 653", "warning", f"வரி {idx}: மிகைபடக் கூறல் ({len(words)} சொற்கள்).", idx))
        if re.search(r"\b(TODO|FIXME|TBD|XXX)\b", line):
            findings.append(CitaivuFinding("C06", CITAVU_CATALOG["C06"]["tamil"], "Manner", "பொருள். மரபியல் 653", "error", f"வரி {idx}: முழுமையற்ற குறியீடு.", idx))
        if re.search(r"\b(?:a\.m\.|p\.m\.)\s+(?:in the morning|in the evening|at night)\b", line, re.I):
            findings.append(CitaivuFinding("C04", CITAVU_CATALOG["C04"]["tamil"], "Quantity", "பொருள். மரபியல் 653", "warning", f"வரி {idx}: நேரக் குறிப்பில் இரட்டிப்பு.", idx))
    return findings


def lint_to_dicts(text: str) -> List[Dict[str, Any]]:
    return [asdict(f) for f in lint_text(text)]


def utti_audit(text: str) -> Dict[str, Any]:
    findings = lint_text(text)
    error_count = sum(f.severity == "error" for f in findings)
    warning_count = sum(f.severity == "warning" for f in findings)
    info_count = sum(f.severity == "info" for f in findings)
    passed = error_count == 0 and warning_count == 0
    return {
        "passed": passed,
        "status": "நூல் மரபுச் சிறப்பு (Compliant)" if passed else "திருத்தம் தேவை (Needs Revision)",
        "summary": {"errors": error_count, "warnings": warning_count, "info": info_count},
        "tolkappiyam_ref": "பொருள். மரபியல் 653-656",
        "findings": [asdict(f) for f in findings],
    }
