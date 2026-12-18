"""Coverage detector for the 27 canonical Tolkappiyam iyals."""

import json
from typing import Any, Dict, List, Optional

from .bilingual_engine import BilingualEngine


TOLKAPPIYAM_27_IYALS: List[Dict[str, Any]] = [
    {"id": f"E{i}", "atikaram": "எழுத்ததிகாரம்",
     "iyal": name, "keywords": keywords}
    for i, (name, keywords) in enumerate([
        ("நூன்மரபு", ["மாத்திரை", "புள்ளி", "ஆய்தம்", "phoneme"]),
        ("மொழிமரபு", ["மொழிமுதல்", "மொழியிறுதி", "lexical"]),
        ("பிறப்பியல்", ["பிறப்பியல்", "phonetics", "articulation"]),
        ("புணரியல்", ["புணரியல்", "sandhi", "morphophonemics"]),
        ("தொகைமரபு", ["தொகைமரபு", "compound"]),
        ("உருபியல்", ["உருபியல்", "சாரியை", "case suffix"]),
        ("உயிர்மயங்கியல்", ["உயிரீறு", "vowel"]),
        ("புள்ளிமயங்கியல்", ["மெய்யீறு", "consonant"]),
        ("குற்றியலுகரப் புணரியல்", ["குற்றியலுகரம்", "numeral"]),
    ], start=1)
] + [
    {"id": f"C{i}", "atikaram": "சொல்லதிகாரம்", "iyal": name, "keywords": keywords}
    for i, (name, keywords) in enumerate([
        ("கிளவியாக்கம்", ["கிளவி", "gender", "agreement"]),
        ("வேற்றுமையியல்", ["வேற்றுமை", "case", "preposition"]),
        ("வேற்றுமை மயங்கியல்", ["வேற்றுமை மயக்கம்", "metonymy"]),
        ("விளிமரபு", ["விளி", "vocative"]),
        ("பெயரியல்", ["பெயரியல்", "noun", "pronoun"]),
        ("வினையியல்", ["வினை", "tense", "aspect", "verb"]),
        ("இடையியல்", ["இடைச்சொல்", "particle"]),
        ("உரியியல்", ["உரிச்சொல்", "modifier"]),
        ("எச்சவியல்", ["எச்சம்", "clause", "கடிசொல்"]),
    ], start=1)
] + [
    {"id": f"P{i}", "atikaram": "பொருளதிகாரம்", "iyal": name, "keywords": keywords}
    for i, (name, keywords) in enumerate([
        ("அகத்திணையியல்", ["அகத்திணை", "akam"]),
        ("புறத்திணையியல்", ["புறத்திணை", "puram"]),
        ("களவியல்", ["களவு", "kalavu"]),
        ("கற்பியல்", ["கற்பு", "karpu"]),
        ("பொருளியல்", ["பொருளியல்", "implicature"]),
        ("மெய்ப்பாட்டியல்", ["மெய்ப்பாடு", "emotion"]),
        ("உவமவியல்", ["உவமை", "simile", "metaphor"]),
        ("செய்யுளியல்", ["செய்யுள்", "prosody", "யாப்பு"]),
        ("மரபியல்", ["மரபியல்", "உத்தி", "meta-rule"]),
    ], start=1)
]


class BookGapDetector:
    def __init__(self, engine: Optional[BilingualEngine] = None):
        self.engine = engine or BilingualEngine()

    def audit_27_iyals_coverage(self) -> Dict[str, Any]:
        corpus = " ".join(json.dumps(entry, ensure_ascii=False).lower() for entry in self.engine.entries)
        covered, missing = [], []
        for iyal in TOLKAPPIYAM_27_IYALS:
            hits = [keyword for keyword in iyal["keywords"] if keyword.lower() in corpus]
            bucket = covered if hits else missing
            item = {"id": iyal["id"], "atikaram": iyal["atikaram"], "iyal": iyal["iyal"]}
            if hits:
                item["matched_keywords"] = hits
            else:
                item["suggested_keywords"] = iyal["keywords"]
            bucket.append(item)
        return {
            "total_iyals": 27,
            "covered_count": len(covered),
            "missing_count": len(missing),
            "coverage_ratio": round(len(covered) / 27, 4),
            "covered_iyals": covered,
            "missing_iyals": missing,
        }

    def detect_topic_gaps(self, text_or_topic: str) -> Dict[str, Any]:
        lowered = (text_or_topic or "").lower()
        relevant = [iyal for iyal in TOLKAPPIYAM_27_IYALS
                    if any(keyword.lower() in lowered for keyword in iyal["keywords"])]
        missing_ids = {item["id"] for item in self.audit_27_iyals_coverage()["missing_iyals"]}
        missing = [iyal for iyal in relevant if iyal["id"] in missing_ids]
        return {"relevant_iyals_count": len(relevant),
                "missing_in_kb_for_topic": missing,
                "gap_detected": bool(missing)}

    def enrich_missing_rules(self, new_entries: List[Dict[str, Any]], persist: bool = True) -> Dict[str, Any]:
        existing = {entry.get("id") for entry in self.engine.entries}
        added = []
        for entry in new_entries:
            entry_id = entry.get("id")
            if entry_id and entry_id not in existing:
                self.engine.entries.append(entry)
                existing.add(entry_id)
                added.append(entry_id)
        if persist and added and self.engine.map_path.exists():
            with self.engine.map_path.open("a", encoding="utf-8") as handle:
                for entry in new_entries:
                    if entry.get("id") in added:
                        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return {"added_count": len(added), "added_ids": added, "total_entries": len(self.engine.entries)}
