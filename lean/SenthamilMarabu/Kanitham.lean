import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.Basic
import SenthamilMarabu.Maiyam

namespace SenthamilMarabu.Kanitham

open SenthamilMarabu

def adhigarams : Finset Adhikaram := {.ezhu, .sol, .porul}

theorem adhigarams_card : adhigarams.card = 3 := by decide

def adhikaramNoorpaCount : Adhikaram → Nat
  | .ezhu => 483
  | .sol => 463
  | .porul => 656

theorem muzhuNoorpa_1602 :
    adhikaramNoorpaCount .ezhu + adhikaramNoorpaCount .sol +
      adhikaramNoorpaCount .porul = 1602 := by decide

end SenthamilMarabu.Kanitham
