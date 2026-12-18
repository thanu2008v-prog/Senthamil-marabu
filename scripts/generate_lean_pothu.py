#!/usr/bin/env python3
"""Generate the Lean representation of the canonical 1,602-sutra corpus."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / "lean" / "MuzhuNoorpa.lean"
EXPECTED_COUNTS = {"ezhu": 483, "sol": 463, "porul": 656}
THUNIVU = {
    "நூலில் நேரடியாக": "noolilNeradiyaga",
    "ஒருதலை அன்மை": "oruthalaiAnmai",
    "நூலில் இல்லை": "noolilIllai",
}
PATHU_SITHAIVU = (
    "kooriyathuKooral",
    "maaruKolaKooral",
    "kundrakKooral",
    "migaiPadaKooral",
    "porulIlKooral",
    "mayangaKooral",
    "ketporkkuInnaaYaappu",
    "pazhiththaMozhi",
    "thannaanOruPorul",
    "ennaVagaiyinumManam",
)


def _read_jsonl(paths: list[Path]) -> list[dict[str, Any]]:
    records = []
    for path in paths:
        with path.open(encoding="utf-8") as source:
            for line_number, line in enumerate(source, 1):
                if line.strip():
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError as error:
                        raise ValueError(f"{path}:{line_number}: {error}") from error
                    if not isinstance(record, dict):
                        raise ValueError(f"{path}:{line_number}: expected a JSON object")
                    records.append(record)
    return records


def _lean_string(value: str) -> str:
    escapes = {
        '"': r'\"',
        "\\": r"\\",
        "\n": r"\n",
        "\r": r"\r",
        "\t": r"\t",
        "\0": r"\x00",
    }
    return '"' + "".join(escapes.get(char, char) for char in value) + '"'


def _lean_list(items: list[str]) -> str:
    if not all(isinstance(item, str) for item in items):
        raise ValueError("expected a list of strings")
    return "[" + ", ".join(_lean_string(item) for item in items) + "]"


def _lean_values(items: list[Any]) -> str:
    return "[" + ", ".join(_lean_value(item) for item in items) + "]"


def _lean_value(value: Any) -> str:
    if value is None:
        return ".nullValue"
    if isinstance(value, bool):
        return f".boolValue {str(value).lower()}"
    if isinstance(value, int):
        return f".intValue {value}"
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("non-finite JSON number")
        return f".floatValue {_lean_string(json.dumps(value))}"
    if isinstance(value, str):
        return f".stringValue {_lean_string(value)}"
    if isinstance(value, list):
        return ".arrayValue [" + ", ".join(_lean_value(item) for item in value) + "]"
    if isinstance(value, dict):
        pairs = (
            f"({_lean_string(key)}, {_lean_value(item)})"
            for key, item in sorted(value.items())
        )
        return ".objectValue [" + ", ".join(pairs) + "]"
    raise ValueError(f"unsupported JSON value: {type(value).__name__}")


def _lean_string_map(value: Any, field: str) -> str:
    if value is None:
        return "[]"
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    pairs = []
    for key, item in sorted(value.items()):
        if not isinstance(key, str):
            raise ValueError(f"{field} keys must be strings")
        pairs.append(f"({_lean_string(key)}, {_lean_value(item)})")
    return "[" + ", ".join(pairs) + "]"


def _lean_optional_nat(value: Any, field: str) -> str:
    if value is None:
        return "none"
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer or null")
    return f"some {value}"


def _lean_optional_bool(value: Any, field: str) -> str:
    if value is None:
        return "none"
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be a boolean or null")
    return f"some {str(value).lower()}"


def _validate_records(
    sutras: list[dict[str, Any]], rules: list[dict[str, Any]], source_texts: dict[str, str]
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    sutra_by_id = {record.get("id"): record for record in sutras}
    rule_by_id = {record.get("id"): record for record in rules}
    if len(sutra_by_id) != len(sutras):
        raise ValueError("data_v2 contains duplicate sutra IDs")
    if len(rule_by_id) != len(rules):
        raise ValueError("pothu contains duplicate sutra IDs")
    if len(sutras) != 1602:
        raise ValueError(f"expected 1,602 data_v2 sutras, found {len(sutras)}")
    if sutra_by_id.keys() != rule_by_id.keys():
        raise ValueError("data_v2 and pothu must contain the same sutra IDs")
    if sutra_by_id.keys() != source_texts.keys():
        raise ValueError("data_v2 and sources/moolam.json must contain the same sutra IDs")

    counts = {name: 0 for name in EXPECTED_COUNTS}
    known_ids = set(sutra_by_id)
    joined = []
    for sutra_id, sutra in sutra_by_id.items():
        parts = sutra_id.split(".")
        if len(parts) != 2 or parts[0] not in counts or not parts[1].isdigit():
            raise ValueError(f"invalid sutra ID: {sutra_id!r}")
        counts[parts[0]] += 1
        expected_padalam = {"ezhu": "ezhuthu", "sol": "sol", "porul": "porul"}[
            parts[0]
        ]
        if sutra.get("padalam") != expected_padalam:
            raise ValueError(f"{sutra_id}: padalam does not match its ID")
        if not isinstance(sutra.get("moolam"), str) or not sutra["moolam"].strip():
            raise ValueError(f"{sutra_id}: missing canonical moolam")
        if sutra["moolam"] != source_texts[sutra_id]:
            raise ValueError(f"{sutra_id}: data_v2 moolam differs from sources/moolam.json")
        rule = rule_by_id[sutra_id]
        if rule.get("nilai") not in THUNIVU:
            raise ValueError(f"{sutra_id}: unsupported nilai {rule.get('nilai')!r}")
        if sutra.get("nilai") != rule.get("nilai"):
            raise ValueError(f"{sutra_id}: data_v2 and pothu nilai differ")
        maatteru = rule.get("maatteru")
        if maatteru is not None and not isinstance(maatteru, dict):
            raise ValueError(f"{sutra_id}: maatteru must be an object or null")
        references = maatteru.get("suttu", []) if maatteru else []
        if not isinstance(references, list) or not all(
            isinstance(reference, str) for reference in references
        ):
            raise ValueError(f"{sutra_id}: maatteru.suttu must contain IDs")
        if any(reference not in known_ids for reference in references):
            raise ValueError(f"{sutra_id}: maatteru contains an unknown sutra ID")
        joined.append((sutra, rule))
    if counts != EXPECTED_COUNTS:
        raise ValueError(f"unexpected adhikaram counts: {counts}")

    def sutra_order(pair: tuple[dict[str, Any], dict[str, Any]]) -> tuple[int, int]:
        record = pair[0]
        return ({"ezhu": 0, "sol": 1, "porul": 2}[record["id"].split(".")[0]],
                int(record["id"].split(".")[1]))

    return sorted(joined, key=sutra_order)


def load_corpus(root: Path = ROOT) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    sutra_paths = sorted((root / "data_v2").glob("*/*.jsonl"))
    rule_paths = [root / "pothu" / "pothu.jsonl"]
    sutras = _read_jsonl(sutra_paths)
    rules = _read_jsonl(rule_paths)
    source_texts = json.loads((root / "sources" / "moolam.json").read_text(encoding="utf-8"))
    if not isinstance(source_texts, dict) or not all(
        isinstance(key, str) and isinstance(value, str)
        for key, value in source_texts.items()
    ):
        raise ValueError("sources/moolam.json must map sutra IDs to source text")
    return _validate_records(sutras, rules, source_texts)


def _render_record(sutra: dict[str, Any], rule: dict[str, Any]) -> str:
    sutra_id = sutra["id"]
    adhikaram, number = sutra_id.split(".")
    if (
        isinstance(sutra.get("sutra"), bool)
        or not isinstance(sutra.get("sutra"), int)
        or sutra["sutra"] != int(number)
    ):
        raise ValueError(f"{sutra_id}: data_v2 sutra number does not match ID")
    if isinstance(sutra.get("othu"), bool) or not isinstance(sutra.get("othu"), int):
        raise ValueError(f"{sutra_id}: data_v2 othu must be an integer")
    if isinstance(sutra.get("pindam"), bool) or not isinstance(sutra.get("pindam"), int):
        raise ValueError(f"{sutra_id}: data_v2 pindam must be an integer")
    if rule.get("id") != sutra_id:
        raise ValueError(f"{sutra_id}: mismatched pothu record")
    for field in (
        "murai",
        "ezhuvaai",
        "nibanthanai",
        "vilaivu",
        "uruppugal",
        "iyakkam",
    ):
        if field in rule and not isinstance(rule[field], list):
            raise ValueError(f"{sutra_id}: {field} must be a list")
    maatteru = rule.get("maatteru")
    if maatteru is not None and not isinstance(maatteru, dict):
        raise ValueError(f"{sutra_id}: maatteru must be an object or null")
    if maatteru is not None:
        if not isinstance(maatteru.get("suttu", []), list):
            raise ValueError(f"{sutra_id}: maatteru.suttu must be a list")
        for item in maatteru.get("suttu", []):
            if not isinstance(item, str):
                raise ValueError(f"{sutra_id}: maatteru.suttu IDs must be strings")
    utthi = sutra.get("utthi", [])
    if utthi is None:
        utthi = []
    if not isinstance(utthi, list):
        raise ValueError(f"{sutra_id}: data_v2 utthi must be a list")
    alavu = rule.get("alavu")
    if alavu is not None and (
        isinstance(alavu, bool) or not isinstance(alavu, int) or alavu < 0
    ):
        raise ValueError(f"{sutra_id}: alavu must be a non-negative integer or null")

    return f"""  {{
    id := {_lean_string(sutra_id)}
    adhikaram := .{adhikaram}
    padalam := {_lean_string(sutra["padalam"])}
    pindam := {sutra["pindam"]}
    othu := {sutra["othu"]}
    sutra := {int(number)}
    moolam := {_lean_string(sutra["moolam"])}
    kaandigai := {_lean_value(sutra["kaandigai"])}
    urai := {_lean_value(sutra["urai"])}
    kanini := {_lean_value(sutra["kanini"])}
    links := {_lean_values(sutra["links"])}
    utthi := {_lean_values(utthi)}
    nilaiMoolam := {_lean_string(sutra["nilai"])}
    vagai := {_lean_string(rule.get("vagai", ""))}
    ezhuvaai := {_lean_list(rule.get("ezhuvaai", []))}
    nibanthanai := {_lean_list(rule.get("nibanthanai", []))}
    vilaivu := {_lean_list(rule.get("vilaivu", []))}
    uruppugal := {_lean_values(rule.get("uruppugal", []))}
    alavu := {_lean_optional_nat(alavu, "alavu")}
    murai := {_lean_list(rule.get("murai", []))}
    muraiMothal := {_lean_optional_bool(rule.get("murai_mothal"), "murai_mothal")}
    maatteru := {f'some {{ sol := {_lean_string(maatteru.get("sol", ""))}, suttu := {_lean_list(maatteru.get("suttu", []))}, vazhi := {_lean_string(maatteru.get("vazhi", ""))}, karuthu := {_lean_string(maatteru.get("karuthu", ""))} }}' if maatteru is not None else "none"}
    saanru := {_lean_string_map(rule.get("saanru"), "saanru")}
    saanruVazhi := {_lean_string_map(rule.get("saanru_vazhi"), "saanru_vazhi")}
    nilai := .{THUNIVU[rule["nilai"]]}
    iyakkam := {_lean_list(rule.get("iyakkam", []))}
  }}"""


def render_lean(records: list[tuple[dict[str, Any], dict[str, Any]]]) -> str:
    rendered = []
    example_record = None
    for sutra, rule in records:
        record = _render_record(sutra, rule)
        if sutra["id"] == "ezhu.302":
            example_record = record
            rendered.append("  noorpaEzhuthu302")
        else:
            rendered.append(record)
    if example_record is None:
        raise ValueError("the canonical corpus is missing ezhu.302")
    rendered_records = ",\n".join(rendered)
    pathu_sithaivu = "\n".join(f"  | {name}" for name in PATHU_SITHAIVU)
    return f"""-- Generated by scripts/generate_lean_pothu.py; do not edit by hand.
-- Source: data_v2/ and pothu/pothu.jsonl; source-text parity: sources/moolam.json.
namespace SenthamilMarabu

inductive Adhikaram where
  | ezhu
  | sol
  | porul
  deriving DecidableEq, Repr

inductive Thunivu where
  | noolilNeradiyaga
  | oruthalaiAnmai
  | noolilIllai
  deriving DecidableEq, Repr

inductive ThagavalMoolam where
  | suthiramNeradi
  | enniyathu
  | paadaAiyam
  | vadivamaippu
  deriving DecidableEq, Repr

inductive PathuSithaivu where
{pathu_sithaivu}
  deriving DecidableEq, Repr

def adhikaramNoorpaCount : Adhikaram → Nat
  | .ezhu => 483
  | .sol => 463
  | .porul => 656

theorem muzhuNoorpa_1602 :
    adhikaramNoorpaCount .ezhu + adhikaramNoorpaCount .sol +
      adhikaramNoorpaCount .porul = 1602 := by decide

def validEpistemicRule (thunivu : Thunivu) (source : ThagavalMoolam) : Prop :=
  thunivu = .oruthalaiAnmai → source ≠ .suthiramNeradi

inductive CorpusValue where
  | nullValue
  | boolValue (value : Bool)
  | intValue (value : Int)
  | floatValue (value : String)
  | stringValue (value : String)
  | arrayValue (values : List CorpusValue)
  | objectValue (values : List (String × CorpusValue))
  deriving DecidableEq, Repr

structure Maatteru where
  sol : String
  suttu : List String
  vazhi : String
  karuthu : String
  deriving DecidableEq, Repr

structure PothuNoorpa where
  id : String
  adhikaram : Adhikaram
  padalam : String
  pindam : Nat
  othu : Nat
  sutra : Nat
  moolam : String
  kaandigai : CorpusValue
  urai : CorpusValue
  kanini : CorpusValue
  links : List CorpusValue
  utthi : List CorpusValue
  nilaiMoolam : String
  vagai : String
  ezhuvaai : List String
  nibanthanai : List String
  vilaivu : List String
  uruppugal : List CorpusValue
  alavu : Option Nat
  murai : List String
  muraiMothal : Option Bool
  maatteru : Option Maatteru
  saanru : List (String × CorpusValue)
  saanruVazhi : List (String × CorpusValue)
  nilai : Thunivu
  iyakkam : List String
  deriving DecidableEq, Repr

def noorpaEzhuthu302 : PothuNoorpa :=
{example_record}

def muzhuNoorpa : Array PothuNoorpa := #[\n{rendered_records}\n]

theorem muzhuNoorpa_ennikkai : muzhuNoorpa.size = 1602 := by rfl

namespace PothuExamples

inductive PunarchiPorul where
  | vetrumai
  | alvazhi
  deriving DecidableEq, Repr

def applyEzhu302 (stem ending next : String) (porul : PunarchiPorul) : String :=
  if ending == "ண்" && porul == .vetrumai then
    stem ++ "ட்" ++ next
  else
    stem ++ ending ++ next

theorem ezhu302_data_id : noorpaEzhuthu302.id = "ezhu.302" := by rfl

theorem ezhu302_vetrumai_example :
    applyEzhu302 "ம" "ண்" "குடம்" .vetrumai = "மட்குடம்" := by rfl

theorem ezhu302_alvazhi_exception :
    applyEzhu302 "ம" "ண்" "கடிது" .alvazhi = "மண்கடிது" := by rfl

end PothuExamples

end SenthamilMarabu
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated output is stale")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    try:
        generated = render_lean(load_corpus())
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.check:
        if not args.output.exists() or args.output.read_text(encoding="utf-8") != generated:
            print(f"stale generated Lean corpus: {args.output}")
            return 1
        print("Lean corpus is up to date (1,602 sutras).")
        return 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(generated, encoding="utf-8", newline="\n")
    print(f"Generated {args.output} (1,602 sutras).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
