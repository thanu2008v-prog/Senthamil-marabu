namespace SenthamilMarabu

inductive Adhikaram where
  | ezhu
  | sol
  | porul
  deriving DecidableEq, Repr

/-- எழுத்து வகை — நூல் கூறும் ஐந்து குறியீட்டு வகைகள். -/
inductive EzhuthuVagai where
  | uyir
  | mey
  | uyirmei
  | saarpu
  | aytham
  deriving DecidableEq, Repr

/-- ஒரு குறியீட்டு எழுத்து; சுட்டெழுத்து/குறியீடு தனித்த அலகு. -/
structure TamilEzhuthu where
  vagai : EzhuthuVagai
  kuriyidu : String
  meyEn : Option Nat
  uyirEn : Option Nat
  deriving DecidableEq, Repr

/-- சொல் = தனித் TamilEzhuthu குறியீட்டு அலகுகளின் வரிசை. -/
abbrev TamilSol := List TamilEzhuthu

/-- கா, கீ, கொ — மெய்/உயிர் இணைப்பாக அல்ல, அவையெல்லாம் தனித் தமிழ் எழுத்துக்கள். -/
def kaEzhuthu : TamilEzhuthu :=
  { vagai := .uyirmei, kuriyidu := "கா", meyEn := some 1, uyirEn := some 2 }

def kiEzhuthu : TamilEzhuthu :=
  { vagai := .uyirmei, kuriyidu := "கீ", meyEn := some 1, uyirEn := some 4 }

def koEzhuthu : TamilEzhuthu :=
  { vagai := .uyirmei, kuriyidu := "கொ", meyEn := some 1, uyirEn := some 10 }

def kaKiKoSol : TamilSol := [kaEzhuthu, kiEzhuthu, koEzhuthu]

theorem ka_ki_ko_are_three_letters : kaKiKoSol.length = 3 := by rfl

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
  | kooriyathuKooral
  | maaruKolaKooral
  | kundrakKooral
  | migaiPadaKooral
  | porulIlKooral
  | mayangaKooral
  | ketporkkuInnaaYaappu
  | pazhiththaMozhi
  | thannaanOruPorul
  | ennaVagaiyinumManam
  deriving DecidableEq, Repr

inductive CorpusValue where
  | nullValue
  | boolValue (value : Bool)
  | intValue (value : Int)
  | floatValue (value : String)
  | stringValue (value : String)
  | arrayValue (values : List CorpusValue)
  | objectValue (values : List (String × CorpusValue))
  deriving Repr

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

def validEpistemicRule (thunivu : Thunivu) (source : ThagavalMoolam) : Prop :=
  thunivu = .oruthalaiAnmai → source ≠ .suthiramNeradi

end SenthamilMarabu
