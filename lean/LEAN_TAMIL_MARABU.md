# செந்தமிழ் மரபு — Lean 4 முறைசார் உருவாக்கம்

இந்த ஆவணம் `lean/`-இல் உள்ள உருவாக்கப்பட்ட Lean 4 கட்டமைப்பின் Markdown
வெளியீடு. மூலத் தரவு `sources/`, `data_v2/`, `pothu/` என்பனவாகும்.
Lean கோப்புகள் உருவாக்கப் படுபவை; கைமுறையாகத் திருத்தக்கூடாது.

## நிரல் விவரம்

- அதிகாரங்கள்: 3
- ஒத்து: 27
- சூத்திரம்: 1,602
- எழுத்ததிகாரம்: 483
- சொல்லதிகாரம்: 463
- பொருளதிகாரம்: 656
- இயல்/ஒத்து: இயல் என்பது ஒத்து

```text
483 + 463 + 656 = 1602
9 × 3 = 27 ஒத்து
```

## Lake அமைப்பு

கோப்பு: `lean/lakefile.lean`

```lean
import Lake
open Lake DSL

package «SenthamilMarabu» where

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.15.0"

@[default_target]
lean_lib «SenthamilMarabu» where
  roots := #[
    `SenthamilMarabu.Maiyam,
    `SenthamilMarabu.MuzhuNool,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu01,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu02,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu03,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu04,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu05,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu06,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu07,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu08,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu09,
    `SenthamilMarabu.NoolCorpus.SolOthu01,
    `SenthamilMarabu.NoolCorpus.SolOthu02,
    `SenthamilMarabu.NoolCorpus.SolOthu03,
    `SenthamilMarabu.NoolCorpus.SolOthu04,
    `SenthamilMarabu.NoolCorpus.SolOthu05,
    `SenthamilMarabu.NoolCorpus.SolOthu06,
    `SenthamilMarabu.NoolCorpus.SolOthu07,
    `SenthamilMarabu.NoolCorpus.SolOthu08,
    `SenthamilMarabu.NoolCorpus.SolOthu09,
    `SenthamilMarabu.NoolCorpus.PorulOthu01,
    `SenthamilMarabu.NoolCorpus.PorulOthu02,
    `SenthamilMarabu.NoolCorpus.PorulOthu03,
    `SenthamilMarabu.NoolCorpus.PorulOthu04,
    `SenthamilMarabu.NoolCorpus.PorulOthu05,
    `SenthamilMarabu.NoolCorpus.PorulOthu06,
    `SenthamilMarabu.NoolCorpus.PorulOthu07,
    `SenthamilMarabu.NoolCorpus.PorulOthu08,
    `SenthamilMarabu.NoolCorpus.PorulOthu09
  ]

lean_lib «SenthamilMarabuKanitham» where
  roots := #[`SenthamilMarabu.Kanitham]
```

தூய Lean நூலகம் Mathlib சாராதது. Mathlib தேற்றங்கள் தனி
`SenthamilMarabuKanitham` நூலகத்தில் உள்ளன.

## அடிப்படை வகைகள்

கோப்பு: `lean/SenthamilMarabu/Maiyam.lean`

```lean
namespace SenthamilMarabu

inductive Adhikaram where
  | ezhu
  | sol
  | porul
  deriving DecidableEq, Repr

inductive EzhuthuVagai where
  | uyir
  | mey
  | uyirmei
  | saarpu
  | aytham
  deriving DecidableEq, Repr

structure TamilEzhuthu where
  vagai : EzhuthuVagai
  kuriyidu : String
  meyEn : Option Nat
  uyirEn : Option Nat
  deriving DecidableEq, Repr

abbrev TamilSol := List TamilEzhuthu

theorem ka_ki_ko_are_three_letters :
    [kaEzhuthu, kiEzhuthu, koEzhuthu].length = 3 := by rfl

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
  iyal : Nat
  pindam : Nat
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
  deriving Repr

def validEpistemicRule
    (thunivu : Thunivu) (source : ThagavalMoolam) : Prop :=
  thunivu = .oruthalaiAnmai → source ≠ .suthiramNeradi

end SenthamilMarabu
```

`கா`, `கீ`, `கொ` ஒவ்வொன்றும் தனி `TamilEzhuthu` அலகு.
இங்கு அவற்றை மூன்று சொற்/குறியீட்டு ஒன்றாகச் சேர்க்காமல்,
மூன்று எழுத்துத் தொடராகக் குறிக்கலாம்:

```lean
def kaKiKoSol : TamilSol :=
  [kaEzhuthu, kiEzhuthu, koEzhuthu]
```

## மூலப்பாடம் — பொது நூற்பா அமைப்பு

உண்மையான `sol.205` பதிவின் உருவாக்கப்பட்ட முக்கிய அமைப்பு:

```lean
def sol_205 : PothuNoorpa := {
  id := "sol.205"
  adhikaram := .sol
  padalam := "sol"
  iyal := 6
  pindam := 1
  sutra := 205
  moolam := "க ட த ற என்னும்\nஅந் நான்கு ஊர்ந்த குன்றியலுகரமொடு\nஏன் அல் என வரூஉம் ஏழும்\nதன் வினை உரைக்கும் தன்மைச் சொல்லே"
  kaandigai := .objectValue [
    ("en", .objectValue [("enniyathu", .intValue 7),
                         ("kooruvathu", .intValue 7)]),
    ("porul", .stringValue
      "தன்மை ஒருமை ஈறுகள்: கு, டு, து, று, என், ஏன், அல்.")
  ]
  urai := .objectValue [
    ("iyaipu", .arrayValue [.stringValue "sol.204",
                             .stringValue "sol.206",
                             .stringValue "sol.210"]),
    ("thunivu", .stringValue "விதி நூலில் நேரடியாக"),
    ("vagai", .stringValue "விதி")
  ]
  kanini := .objectValue [
    ("kind", .stringValue "enumeration"),
    ("class", .stringValue "தன்மை_ஒருமை_ஈறு"),
    ("count", .intValue 7),
    ("items", .arrayValue [.stringValue "கு", .stringValue "டு",
                           .stringValue "து", .stringValue "று",
                           .stringValue "என்", .stringValue "ஏன்",
                           .stringValue "அல்"])
  ]
  links := [.stringValue "sol.210"]
  nilaiMoolam := "நூலில் நேரடியாக"
  vagai := "எண்ணல்"
  ezhuvaai := ["தன்மை ஒருமை ஈறு"]
  uruppugal := [.stringValue "கு", .stringValue "டு",
                .stringValue "து", .stringValue "று",
                .stringValue "என்", .stringValue "ஏன்",
                .stringValue "அல்"]
  alavu := some 7
  murai := ["நேர்க் கூற்று"]
  nilai := .noolilNeradiyaga
  iyakkam := ["வினைமுற்று ஈறு"]
}
```

மேற்கண்ட அமைப்பின் உண்மையான `PothuNoorpa` புல மதிப்புகள்
`lean/SenthamilMarabu/NoolCorpus/SolOthu06.lean`-இல் உள்ளன.

படர்க்கைப் பன்மை:

- sol.208: அர், ஆர், ப
- sol.209: மார்
- sol.210: 23 = 8 + 7 + 4 + 4

## மொத்த தொகுப்பு

கோப்பு: `lean/SenthamilMarabu/MuzhuNool.lean`

```lean
-- Generated by scripts/generate_lean_pothu.py; do not edit by hand.
import SenthamilMarabu.Maiyam
import SenthamilMarabu.NoolCorpus.EzhuthuOthu01
-- ... ஒத்த 27 modules ...

namespace SenthamilMarabu

def muzhuNoorpaModuleNames : List String :=
  ["EzhuthuOthu01", "EzhuthuOthu02", "EzhuthuOthu03",
   "EzhuthuOthu04", "EzhuthuOthu05", "EzhuthuOthu06",
   "EzhuthuOthu07", "EzhuthuOthu08", "EzhuthuOthu09",
   "SolOthu01", "SolOthu02", "SolOthu03",
   "SolOthu04", "SolOthu05", "SolOthu06",
   "SolOthu07", "SolOthu08", "SolOthu09",
   "PorulOthu01", "PorulOthu02", "PorulOthu03",
   "PorulOthu04", "PorulOthu05", "PorulOthu06",
   "PorulOthu07", "PorulOthu08", "PorulOthu09"]

def muzhuNoorpaModuleCounts : List Nat :=
  [33, 49, 20, 40, 30, 30, 93, 110, 78,
   62, 22, 35, 37, 43, 51, 48, 98, 67,
   58, 30, 51, 53, 52, 27, 38, 235, 112]

theorem muzhuNoorpa_module_count :
    muzhuNoorpaModuleCounts.sum = 1602 := by rfl

def adhikaramNoorpaCount : Adhikaram → Nat
  | .ezhu => 483
  | .sol => 463
  | .porul => 656

theorem muzhuNoorpa_adhikaram_count :
    adhikaramNoorpaCount .ezhu +
    adhikaramNoorpaCount .sol +
    adhikaramNoorpaCount .porul = 1602 := by rfl

end SenthamilMarabu
```

## ஒத்து module அமைப்பு

27 modules ஒவ்வொன்றும்:

```lean
import SenthamilMarabu.Maiyam

namespace SenthamilMarabu.NoolCorpus.SolOthu06

open SenthamilMarabu

def sol_205 : PothuNoorpa := { /* data_v2 + pothu இல் இருந்து உருவாகும் பதிவு */ }
def sol_208 : PothuNoorpa := { /* பல்லோர் படர்க்கை ஈறு */ }
def sol_209 : PothuNoorpa := { /* மார் — காலக் கிளவி */ }
def sol_210 : PothuNoorpa := { /* உயர்திணை வினை ஈறு — 23 */ }

def othuRecords : Array PothuNoorpa := #[
  sol_200, sol_201, sol_202, /* ... 200–? ... */
]

theorem othuRecords_count :
    othuRecords.size = 51 := by rfl

end SenthamilMarabu.NoolCorpus.SolOthu06
```

`SolOthu06.lean`-இன் உண்மையான எண்ணிக்கை 98.

## Mathlib கணித இலக்கு

கோப்பு: `lean/SenthamilMarabu/Kanitham.lean`

```lean
import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.Basic
import SenthamilMarabu.Maiyam

namespace SenthamilMarabu.Kanitham

open SenthamilMarabu

def adhigarams : Finset Adhikaram :=
  {.ezhu, .sol, .porul}

theorem adhigarams_card : adhigarams.card = 3 := by decide

def adhikaramNoorpaCount : Adhikaram → Nat
  | .ezhu => 483
  | .sol => 463
  | .porul => 656

theorem muzhuNoorpa_1602 :
    adhikaramNoorpaCount .ezhu +
    adhikaramNoorpaCount .sol +
    adhikaramNoorpaCount .porul = 1602 := by decide

end SenthamilMarabu.Kanitham
```

## உருவாக்கல்

```bash
python3 scripts/generate_lean_pothu.py
python3 scripts/generate_lean_pothu.py --check
```

Lake build:

```bash
cd lean
lake -Kjobs=1 build SenthamilMarabu
lake -Kjobs=1 build SenthamilMarabuKanitham
```

## நிலைச் சோதனை

- மூலப்பாடம்: 1602/1602
- அதிகாரங்கள்: 483/463/656
- ஒத்து modules: 27
- generated Lean: பழுதின்றி
- `data_v2/`, `pothu/` மாறுபாடு: இல்லை
- தனி விகுதி சொல்லை தொல்காப்பியப் பயன்பாட்டில் பயன்படுத்தாது

அனுமதி: மூலப் பாடங்கள்/தரவு மாறாமல், நூலின் சொல்/எண்ணிக்கை
விதிகளிலிருந்து உருவான பதிவுகளும் தேற்றங்களும் மட்டுமே இங்கே உள்ளன.
