"""
Tamil symbols, numerals, spacing, and classical Tamil number-sandhi helpers.
"""

import re
from typing import Any, Dict, List, Tuple


TAMIL_DIGITS: Dict[int, str] = {
    0: "௦", 1: "௧", 2: "௨", 3: "௩", 4: "௪",
    5: "௫", 6: "௬", 7: "௭", 8: "௮", 9: "௯",
}
REVERSE_TAMIL_DIGITS = {v: k for k, v in TAMIL_DIGITS.items()}
CLASSICAL_UNITS = {"௰": 10, "௱": 100, "௲": 1000}

NUMBER_SANDHI_TABLE: Dict[Tuple[int, int], Tuple[str, str]] = {
    (1, 10): ("ஒருபஃது", "எழுத்து. 436-437"),
    (2, 10): ("இருபஃது", "எழுத்து. 436-438"),
    (3, 10): ("முப்பது", "எழுத்து. 439-440"),
    (4, 10): ("நாற்பது", "எழுத்து. 441"),
    (5, 10): ("ஐம்பது", "எழுத்து. 442"),
    (6, 10): ("அறுபது", "எழுத்து. 439"),
    (7, 10): ("எழுபது", "எழுத்து. 388"),
    (8, 10): ("எண்பது", "எழுத்து. 443"),
    (9, 10): ("தொண்ணூறு", "எழுத்து. 444"),
    (1, 100): ("ஒருநூறு", "எழுத்து. 459"),
    (9, 100): ("தொள்ளாயிரம்", "எழுத்து. 462"),
}


def int_to_classical_tamil(n: int) -> str:
    if n < 0:
        raise ValueError("Negative numbers are not supported in classical Tamil numerals.")
    if n == 0:
        return "௦"

    parts: List[str] = []
    thousands, rem = divmod(n, 1000)
    if thousands:
        parts.append("௲" if thousands == 1 else f"{int_to_classical_tamil(thousands)}௲")

    hundreds, rem = divmod(rem, 100)
    if hundreds:
        parts.append("௱" if hundreds == 1 else f"{TAMIL_DIGITS[hundreds]}௱")

    tens, ones = divmod(rem, 10)
    if tens:
        parts.append("௰" if tens == 1 else f"{TAMIL_DIGITS[tens]}௰")
    if ones:
        parts.append(TAMIL_DIGITS[ones])
    return "".join(parts)


def tamil_numeral_to_int(text: str) -> int:
    s = (text or "").strip()
    if not s:
        raise ValueError("Empty Tamil numeral string.")
    if all(ch in REVERSE_TAMIL_DIGITS for ch in s):
        val = 0
        for ch in s:
            val = val * 10 + REVERSE_TAMIL_DIGITS[ch]
        return val

    total = 0
    current = 0
    for ch in s:
        if ch in REVERSE_TAMIL_DIGITS:
            current = current * 10 + REVERSE_TAMIL_DIGITS[ch]
        elif ch in CLASSICAL_UNITS:
            unit = CLASSICAL_UNITS[ch]
            total += (current if current else 1) * unit
            current = 0
        else:
            raise ValueError(f"Invalid Tamil numeral character: '{ch}'")
    return total + current


def normalize_tamil_spacing_and_symbols(text: str) -> Dict[str, Any]:
    if not text:
        return {
            "normalized": "",
            "changes": [],
            "counts": {"pulli": 0, "aytham": 0, "olaisuvadi_holes": 0, "tamil_numerals": 0},
        }

    changes: List[Dict[str, str]] = []
    out = text
    if re.search(r"[^\S\r\n]{2,}", out):
        out = re.sub(r"[^\S\r\n]{2,}", " ", out)
        changes.append({"rule": "SP01", "ref": "மரபியல் 653", "description": "Repeated spacing normalized."})
    if re.search(r"\s+([.,!?;:])", out):
        out = re.sub(r"\s+([.,!?;:])", r"\1", out)
        changes.append({"rule": "SP02", "ref": "பதிப்பியல் மரபு", "description": "Whitespace before punctuation removed."})
    if re.search(r"([,;])([^\s\d.,;:\"'»)])", out):
        out = re.sub(r"([,;])([^\s\d.,;:\"'»)])", r"\1 \2", out)
        changes.append({"rule": "SP03", "ref": "பதிப்பியல் மரபு", "description": "Spacing after comma or semicolon added."})
    detached_sandhi = re.compile(r"([\u0B80-\u0BFF]+)\s+([கசதப]்)\s+([\u0B80-\u0BFF]+)")
    if detached_sandhi.search(out):
        out = detached_sandhi.sub(r"\1\2 \3", out)
        changes.append({"rule": "SP04", "ref": "எழுத்து. 14, 108", "description": "Detached sandhi consonant joined."})
    if "--" in out:
        out = out.replace("--", "—")
        changes.append({"rule": "SYM01", "ref": "பதிப்பியல் மரபு", "description": "Double hyphen converted to em dash."})

    tamil_numerals_found = re.findall(r"[௦-௲]+", out)
    return {
        "normalized": out.strip(),
        "changes": changes,
        "counts": {
            "pulli": out.count("\u0BCD"),
            "aytham": out.count("ஃ"),
            "olaisuvadi_holes": out.count("○"),
            "tamil_numerals": len(tamil_numerals_found),
            "tamil_numeral_tokens": tamil_numerals_found,
        },
    }


def apply_number_sandhi(first: int, second: int) -> Dict[str, Any]:
    if (first, second) in NUMBER_SANDHI_TABLE:
        form, ref = NUMBER_SANDHI_TABLE[(first, second)]
        return {"found": True, "first": first, "second": second, "tamil_form": form, "tolkappiyam_ref": ref}
    return {
        "found": False,
        "first": first,
        "second": second,
        "tamil_form": f"{int_to_classical_tamil(first)} + {int_to_classical_tamil(second)}",
        "tolkappiyam_ref": "எழுத்து. 432-481",
    }
