"""Bilingual Tolkappiyam lookup and translation-rule engine."""

import json
import pathlib
import re
from typing import Any, Dict, List, Optional


DEFAULT_DATA_ROOT = pathlib.Path(__file__).resolve().parent.parent


class BilingualEngine:
    def __init__(self, data_root: Optional[pathlib.Path] = None) -> None:
        self.root = pathlib.Path(data_root) if data_root else DEFAULT_DATA_ROOT
        self.map_path = self.root / "pothu" / "bilingual_map.jsonl"
        self.rules_path = self.root / "seyali" / "translation_rules.json"
        self.entries = self._load_jsonl(self.map_path)
        self.rules = self._load_json(self.rules_path)

    @staticmethod
    def _load_jsonl(path: pathlib.Path) -> List[Dict[str, Any]]:
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    @staticmethod
    def _load_json(path: pathlib.Path) -> Dict[str, Any]:
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def kel(self, query: str, limit: int = 5) -> Dict[str, Any]:
        q = (query or "").strip()
        if not q:
            return {"query": q, "status": "நூலில் இல்லை", "matches": [], "message": "வினா வெற்றாக உள்ளது."}
        q_lower = q.lower()
        tokens = [t for t in re.findall(r"[\w\u0B80-\u0BFF+#.-]+", q_lower) if len(t) > 1]
        scored: List[tuple[int, Dict[str, Any]]] = []
        for entry in self.entries:
            haystack = " ".join([
                entry.get("english_term", ""), entry.get("tamil_term", ""), entry.get("domain", ""),
                entry.get("tolkappiyam_ref", ""), entry.get("notes", ""),
                " ".join(entry.get("keywords", [])),
            ]).lower()
            score = 10 if q_lower in haystack else 0
            score += sum(5 for kw in entry.get("keywords", []) if kw.lower() in q_lower or q_lower in kw.lower())
            score += sum(2 for tok in tokens if tok in haystack)
            if score:
                scored.append((score, entry))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = [entry for _, entry in scored[:limit]]
        if not top:
            return {"query": q, "status": "நூலில் இல்லை", "matches": [], "message": "இருமொழித் தரவில் நேரடிப் பொருத்தம் இல்லை."}
        return {
            "query": q,
            "status": "நேரடியாக" if scored[0][0] >= 8 else "ஒருதலை அன்மை",
            "count": len(top),
            "matches": top,
        }

    def lookup_domain(self, domain: str) -> List[Dict[str, Any]]:
        domain = domain.strip().lower()
        return [entry for entry in self.entries if entry.get("domain", "").lower() == domain]

    def map_case(self, preposition_or_role: str) -> Dict[str, Any]:
        q = preposition_or_role.strip().lower()
        cases = self.rules.get("syntax_rules", {}).get("en_to_ta", {}).get("prepositions_to_cases", {})
        for role_name, info in cases.items():
            if q == role_name.lower() or q in [p.lower() for p in info.get("prepositions", [])]:
                return {"found": True, "input": preposition_or_role, "role": role_name,
                        "case": info.get("number", 0), "tamil_marker": info["marker"],
                        "tolkappiyam_ref": info["ref"]}
        return {"found": False, "input": preposition_or_role,
                "message": "பொருந்தும் வேற்றுமை உருபு நேரடியாகக் கிடைக்கவில்லை."}

    def select_register_verb(self, relation: str) -> Dict[str, Any]:
        register = self.rules.get("pragmatic_registers", {}).get("iravin_kilavi_giving", {})
        key = relation.strip().lower()
        aliases = {"humble": "inferior_to_superior", "peer": "equal_to_equal",
                   "equal": "equal_to_equal", "formal": "superior_to_inferior"}
        key = aliases.get(key, key)
        if key in register:
            return {"found": True, "relation": key, **register[key]}
        return {"found": False, "relation": relation, "available": list(register.keys())}
