"""1602 சூத்திரங்களை விதி/தேற்றம்/இலக்கணச் சங்கிலியாகச் சரிபார்த்தல்."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent.parent
EXPECTED_COUNTS = {"ezhu": 483, "sol": 463, "porul": 656}


@dataclass(frozen=True)
class DerivationRule:
    id: str
    moolam: str
    vagai: str
    ezhuvaai: tuple[str, ...]
    nibanthanai: tuple[str, ...]
    vilaivu: tuple[str, ...]
    murai: tuple[str, ...]
    maatteru: tuple[str, ...]
    nilaim: str
    saandru: dict


def _read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def load_corpus(root: Path = ROOT) -> tuple[list[dict], dict[str, dict]]:
    records = []
    for path in sorted((root / "data_v2").glob("*/*.jsonl")):
        records.extend(_read_jsonl(path))
    source = json.loads((root / "sources" / "moolam.json").read_text(encoding="utf-8"))
    return records, source


def normalize(text: str) -> str:
    return "".join(text.replace("\n", "").replace(" ", "").split())


def build_rules(root: Path = ROOT) -> dict[str, DerivationRule]:
    records, source = load_corpus(root)
    pothu_rows = _read_jsonl(root / "pothu" / "pothu.jsonl")
    pothu = {row["id"]: row for row in pothu_rows}
    rules = {}
    for record in records:
        sid = record["id"]
        row = pothu[sid]
        maatteru = row.get("maatteru") or {}
        rules[sid] = DerivationRule(
            id=sid,
            moolam=record["moolam"],
            vagai=row["vagai"],
            ezhuvaai=tuple(row.get("ezhuvaai") or []),
            nibanthanai=tuple(row.get("nibanthanai") or []),
            vilaivu=tuple(row.get("vilaivu") or []),
            murai=tuple(row.get("murai") or []),
            maatteru=tuple(maatteru.get("suttu") or []),
            nilaim=row["nilai"],
            saandru=row.get("saanru") or {},
        )
    return rules


def cyclic_components(rules: dict[str, DerivationRule]) -> list[tuple[str, ...]]:
    """மாட்டேறு வட்டங்களை வேறுவினைச் சுட்டிகளாகப் பட்டியலிடுகிறது."""
    state = {}
    stack = []
    found = set()

    def visit(sid: str) -> None:
        state[sid] = 1
        stack.append(sid)
        for target in rules[sid].maatteru:
            if target not in rules:
                continue
            if state.get(target, 0) == 0:
                visit(target)
            elif state.get(target) == 1:
                start = stack.index(target)
                found.add(tuple(stack[start:] + [target]))
        stack.pop()
        state[sid] = 2

    for sid in sorted(rules):
        if state.get(sid, 0) == 0:
            visit(sid)
    return sorted(found)


def verify(rules: dict[str, DerivationRule], source: dict[str, str]) -> dict:
    errors = []
    notices = []
    counts = {name: 0 for name in EXPECTED_COUNTS}

    if len(rules) != 1602:
        errors.append({"குறியீடு": "RULE_COUNT", "பிழை": f"1,602 எதிர்பார்த்தது; {len(rules)} கிடைத்தது"})
    if set(rules) != set(source):
        errors.append({"குறியீடு": "SOURCE_ID_SET", "பிழை": "மூலச்சான்று ID-கள் நூற்பா ID-களுடன் பொருந்தவில்லை"})

    for sid, rule in rules.items():
        prefix = sid.split(".", 1)[0]
        if prefix in counts:
            counts[prefix] += 1
        if normalize(rule.moolam) != normalize(source.get(sid, "")):
            errors.append({"id": sid, "குறியீடு": "SOURCE_MISMATCH", "பிழை": "பொது மின்பாடம் மூலம் மூலத்துடன் பொருந்தவில்லை"})
        if not rule.vagai or not rule.murai or not rule.nilaim:
            errors.append({"id": sid, "குறியீடு": "INCOMPLETE_RULE", "பிழை": "வகை/முறைமை/நிலை புலம் இல்லை"})
        if not rule.ezhuvaai and not rule.nibanthanai and not rule.vilaivu:
            errors.append({"id": sid, "குறியீடு": "NO_DERIVATION_FIELDS", "பிழை": "எழுவாய்/நிபந்தனை/விளைவு ஏதும் இல்லை"})

        normalized_moolam = normalize(rule.moolam)
        for evidence_list in rule.saandru.values():
            if not isinstance(evidence_list, (list, tuple)):
                evidence_list = [evidence_list]
            for evidence in evidence_list:
                if isinstance(evidence, str) and evidence and normalize(evidence) not in normalized_moolam:
                    errors.append({
                        "id": sid,
                        "குறியீடு": "EVIDENCE_NOT_IN_SOURCE",
                        "பிழை": f"சான்று மூலப்பாடத்தில் இல்லை: {evidence}",
                    })

        for target in rule.maatteru:
            if target not in rules:
                errors.append({
                    "id": sid,
                    "குறியீடு": "UNRESOLVED_DERIVATION",
                    "பிழை": f"மாட்டேறு சுட்டு இல்லை: {target}",
                })

    if counts != EXPECTED_COUNTS:
        errors.append({"குறியீடு": "ADHIKARAM_COUNT", "பிழை": f"எண்ணிக்கை வேறுபாடு: {counts}"})

    cycles = cyclic_components(rules)
    if cycles:
        notices.append({
            "குறியீடு": "MUTUAL_DERIVATION",
            "விளக்கம்": "ஒன்றையொன்றை மாட்டேறு சுட்டும் வட்டங்கள்",
            "வட்டங்கள்": cycles,
        })

    exceptions = [
        sid for sid, rule in rules.items()
        if "விலக்கு" in rule.murai or "மறுப்பு" in rule.murai
        or "விலக்கின்மை" in rule.murai or "இசைவு" in rule.murai
        or rule.vagai in {"விலக்கு", "மாட்டேறு"}
    ]
    notices.append({
        "குறியீடு": "EXCEPTION_AND_SPECIAL_RULES",
        "எண்ணிக்கை": len(exceptions),
        "நூற்பாக்கள்": exceptions,
    })

    return {
        "எதிர்பார்த்த_நூற்பாக்கள்": 1602,
        "சரிபார்க்கப்பட்ட_நூற்பாக்கள்": len(rules),
        "அதிகாரம்_எண்ணிக்கை": counts,
        "பிழைகள்_எண்ணிக்கை": len(errors),
        "பிழைகள்": errors,
        "சுட்டிகள்": notices,
        "நிலை": "தேர்ச்சி" if not errors else "மூலப்பிழைகள் உள்ளன",
    }


def main() -> int:
    rules = build_rules()
    _, source = load_corpus()
    report = verify(rules, source)
    out = ROOT / "build" / "sutra_derivation_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "கோப்பு": str(out),
        "நிலை": report["நிலை"],
        "பிழைகள்": report["பிழைகள்_எண்ணிக்கை"],
        "வட்டங்கள்": len(cyclic_components(rules)),
    }, ensure_ascii=False))
    return 0 if report["நிலை"] == "தேர்ச்சி" else 1


if __name__ == "__main__":
    raise SystemExit(main())
