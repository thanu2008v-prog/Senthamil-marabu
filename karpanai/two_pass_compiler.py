"""Two-pass, immutable compiler for the repository's Tolkappiyam sutras."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from types import MappingProxyType
from typing import Dict, Iterable, List, Literal, Mapping, Optional, Tuple, Union, cast

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import senthamil_marabu as sm

AdhikaramType = Literal["ezhu", "sol", "porul"]
ThunivuType = Literal["நூலில் நேரடியாக", "ஒருதலை அன்மை", "நூலில் இல்லை", "பாட ஐயம்", "எண்ணியது"]
FrozenValue = Union[str, int, float, bool, None, Tuple["FrozenValue", ...], Mapping[str, "FrozenValue"]]

_ADHIKARAM_COUNTS = {"ezhu": 483, "sol": 463, "porul": 656}
_SUTRA_ID = re.compile(r"(ezhu|sol|porul)\.([1-9][0-9]*)\Z")
_THUNIVU_VALUES = frozenset({
    "நூலில் நேரடியாக",
    "ஒருதலை அன்மை",
    "நூலில் இல்லை",
    "பாட ஐயம்",
    "எண்ணியது",
})
_DEFAULT_THUNIVU = "நூலில் நேரடியாக"


@dataclass(frozen=True)
class ImmutableSutra:
    """Validated sutra record; nested rule mappings are immutable as well."""

    sutra_id: str
    adhikaram: AdhikaramType
    moolam: str
    nilai: ThunivuType
    pothu_rules: Mapping[str, FrozenValue]
    urai: str = ""
    eduthukkattu: str = ""


class TwoPassTolkappiyamCompiler:
    """Collect all symbols first, then validate records and forward references."""

    def __init__(self, expected_count: Optional[int] = None):
        self.expected_count = expected_count
        self.symbol_table: Dict[str, ImmutableSutra] = {}
        self.compile_errors: List[dict] = []
        self._raw_nilai: Dict[str, object] = {}

    def _error(self, sid: str, stage: str, message: str, code: str) -> None:
        self.compile_errors.append({
            "id": sid,
            "நிலை": stage,
            "குறியீடு": code,
            "பிழை": message,
        })

    @staticmethod
    def _freeze(value: object) -> FrozenValue:
        if isinstance(value, dict):
            frozen = {str(key): TwoPassTolkappiyamCompiler._freeze(item)
                      for key, item in value.items()}
            return MappingProxyType(frozen)
        if isinstance(value, (list, tuple)):
            return tuple(TwoPassTolkappiyamCompiler._freeze(item) for item in value)
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        return str(value)

    def pass1_collect_symbols(self, raw_sutras: Iterable[dict]) -> None:
        """Validate identifiers and construct the immutable symbol table."""
        self.symbol_table.clear()
        self.compile_errors.clear()
        self._raw_nilai.clear()

        seen = set()
        for rec in raw_sutras:
            if not isinstance(rec, dict):
                self._error("", "Lexical/Type Error", "சூத்திரப் பதிவு அகராதி வடிவில் இல்லை.", "INVALID_RECORD")
                continue

            sid = rec.get("id", "")
            if not isinstance(sid, str):
                sid = str(sid)
            match = _SUTRA_ID.fullmatch(sid)
            if not match:
                self._error(sid, "Lexical/Type Error", "தவறான நூற்பா அடையாளம்.", "INVALID_SUTRA_ID")
                continue
            prefix, number_text = match.groups()
            number = int(number_text)
            if number > _ADHIKARAM_COUNTS[prefix]:
                self._error(sid, "Lexical/Type Error", "அதிகார எல்லைக்கு வெளியே நூற்பா எண்.", "SUTRA_ID_OUT_OF_RANGE")
                continue
            if sid in seen:
                self._error(sid, "Lexical/Type Error", "நூற்பா அடையாளம் மீண்டும் வருகிறது.", "DUPLICATE_SUTRA_ID")
                continue
            seen.add(sid)

            raw_nilai = rec.get("nilai", _DEFAULT_THUNIVU)
            self._raw_nilai[sid] = raw_nilai
            nilai = (
                cast(ThunivuType, raw_nilai)
                if isinstance(raw_nilai, str) and raw_nilai in _THUNIVU_VALUES
                else _DEFAULT_THUNIVU
            )
            moolam = rec.get("moolam", "")
            if not isinstance(moolam, str):
                moolam = ""
            urai = rec.get("urai", "")
            if not isinstance(urai, str):
                urai = ""
            eduthukkattu = rec.get("eduthukkattu", "")
            if not isinstance(eduthukkattu, str):
                eduthukkattu = ""
            rules = rec.get("pothu", rec.get("pothu_rules", {}))
            if not isinstance(rules, dict):
                rules = {}

            self.symbol_table[sid] = ImmutableSutra(
                sutra_id=sid,
                adhikaram=cast(AdhikaramType, prefix),
                moolam=moolam,
                nilai=nilai,
                pothu_rules=self._freeze(rules),
                urai=urai,
                eduthukkattu=eduthukkattu,
            )

        if self.expected_count is not None and len(self.symbol_table) != self.expected_count:
            self._error(
                "",
                "Completeness Error",
                f"எதிர்பார்த்த {self.expected_count} பதிவுகள்; கிடைத்தவை {len(self.symbol_table)}.",
                "SUTRA_COUNT_MISMATCH",
            )

    @staticmethod
    def _cyclic_symbols(maatteru_map: Mapping[str, List[str]]) -> set:
        state: Dict[str, int] = {}
        stack: List[str] = []
        cyclic = set()

        def visit(sid: str) -> None:
            state[sid] = 1
            stack.append(sid)
            for target in maatteru_map.get(sid, []):
                if target not in maatteru_map:
                    continue
                if state.get(target, 0) == 0:
                    visit(target)
                elif state.get(target) == 1:
                    cyclic.update(stack[stack.index(target):])
            stack.pop()
            state[sid] = 2

        for sid in maatteru_map:
            if state.get(sid, 0) == 0:
                visit(sid)
        return cyclic

    def pass2_semantic_and_recovery(
        self,
        maatteru_map: Optional[Mapping[str, List[str]]] = None,
    ) -> List[ImmutableSutra]:
        """Validate data and references; report faults and continue compiling."""
        references = maatteru_map or {}
        cyclic = self._cyclic_symbols(references)
        verified: List[ImmutableSutra] = []

        for sid, sutra in self.symbol_table.items():
            invalid = False
            raw_nilai = self._raw_nilai.get(sid, _DEFAULT_THUNIVU)
            if not isinstance(raw_nilai, str) or raw_nilai not in _THUNIVU_VALUES:
                self._error(sid, "Exhaustiveness Error", f"அறியப்படாத துணிவு நிலை: {raw_nilai}", "INVALID_THUNIVU")
                invalid = True
            if not sutra.moolam.strip():
                self._error(sid, "Semantic Error", "சூத்திர மூலம் வெறுமையாக உள்ளது.", "EMPTY_SUTRA_TEXT")
                invalid = True

            for ref_sid in references.get(sid, []):
                if ref_sid not in self.symbol_table:
                    self._error(
                        sid,
                        "Symbol Resolution Error",
                        f"சுட்டப்பட்ட மாட்டேறு சூத்திரம் '{ref_sid}' Symbol Table-இல் இல்லை.",
                        "UNRESOLVED_REFERENCE",
                    )
                    invalid = True
            if sid in cyclic:
                self._error(sid, "Semantic Error", "மாட்டேறு சுட்டுகளில் வட்டச் சார்பு உள்ளது.", "CYCLIC_REFERENCE")
                invalid = True
            if not invalid:
                verified.append(sutra)
        return verified

    def compile(
        self,
        raw_sutras: Iterable[dict],
        maatteru_map: Optional[Mapping[str, List[str]]] = None,
    ) -> List[ImmutableSutra]:
        self.pass1_collect_symbols(raw_sutras)
        return self.pass2_semantic_and_recovery(maatteru_map)

    def compile_repository(self) -> List[ImmutableSutra]:
        """Compile this checkout's complete 1602-record corpus and references."""
        records = []
        references: Dict[str, List[str]] = {}
        for source in sm.sutras():
            record = dict(source)
            record["pothu"] = sm.pothu(source["id"])
            records.append(record)
            chain = sm.maatteru_sangili(source["id"])
            references[source["id"]] = [target for target in chain if target != source["id"]]
        self.expected_count = 1602
        return self.compile(records, references)

    def report(self, verified: List[ImmutableSutra]) -> dict:
        return {
            "எதிர்பார்த்த_நூற்பாக்கள்": self.expected_count,
            "சின்ன_அட்டவணை_அளவு": len(self.symbol_table),
            "சரிபார்க்கப்பட்ட_நூற்பாக்கள்": len(verified),
            "பிழைகள்_எண்ணிக்கை": len(self.compile_errors),
            "பிழைகள்": list(self.compile_errors),
            "நிலை": "தேர்ச்சி" if not self.compile_errors else "பிழைகள் உள்ளன",
        }


def main() -> int:
    compiler = TwoPassTolkappiyamCompiler(expected_count=1602)
    verified = compiler.compile_repository()
    print(json.dumps(compiler.report(verified), ensure_ascii=False, indent=2))
    return 0 if not compiler.compile_errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
