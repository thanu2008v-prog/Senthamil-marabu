namespace SenthamilMarabu

inductive Adhikaram where
  | ezhu
  | sol
  | porul
  deriving DecidableEq, Repr

inductive LinguisticLayer where
  | phonology
  | morphophon
  | morphology
  | syntax
  | semantics
  | metaTheory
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
  iyal : Option String
  linguisticTier : Option LinguisticLayer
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
  deriving Repr

def validEpistemicRule (thunivu : Thunivu) (source : ThagavalMoolam) : Prop :=
  thunivu = .oruthalaiAnmai → source ≠ .suthiramNeradi

end SenthamilMarabu
