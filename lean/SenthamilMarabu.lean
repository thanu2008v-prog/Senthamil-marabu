/-
  செந்தமிழ் மரபு — கற்பனை அமைப்பின் எழுத்ததிகார விதிகள், Lean 4 தேற்றங்களாக (Mathlib தேவையில்லை).
  © 2026 Thanushanthan Varnakulasingam (தனுசாந்தன் வர்ணகுலசிங்கம்). அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.
  தொழில்நுட்ப உதவி: Claude (Anthropic).

  karpanai/gen_lean.py உருவாக்கியது. ஒவ்வொரு தேற்றமும் Python-இல் (karpanai_amaippu.py) முதலில் உண்மை எனச் சோதித்த பின்பே
  எழுதப்படுகிறது; Lean அதைத் தனியே நிறுவுகிறது.

  அலகு ⟨வகை, மெய் i, உயிர் j⟩: வகை 0 உயிர் xⱼ, 1 மெய் yᵢ, 2 உயிர்மெய் yᵢxⱼ, 3 ஆய்தம் ∴, 4 சார்பு உயிர்மெய் (x̆), 5 மகரக் குறுக்கம் (y̆₁₁).
  உயிர் j: 1 அ 2 ஆ 3 இ 4 ஈ 5 எ 6 ஏ 7 ஐ 8 உ 9 ஊ 10 ஒ 11 ஓ 12 ஔ — குறில் {1,3,5,8,10} (எழு. 3).
  மெய் i: 1 க 2 ச 3 ட 4 த 5 ப 6 ற | 7 ங 8 ஞ 9 ண 10 ந 11 ம 12 ன | 13 ய 14 ர 15 ல 16 வ 17 ழ 18 ள (எழு. 19–21).
  மாத்திரை கால் அலகில் (×4): குறில் 4, நெடில் 8, மெய் / ஆய்தம் / சார்பு 2, மகரக் குறுக்கம் 1 (எழு. 3, 4, 11, 12, 13).
-/

namespace SenthamilMarabu

/-- எழுத்து அலகு ⟨வகை, மெய் i, உயிர் j⟩ -/
structure U where
  t : Nat
  i : Nat
  j : Nat
deriving DecidableEq, Repr

/-- குறில் உயிர் (எழு. 3): அ இ எ உ ஒ -/
def kuril (j : Nat) : Bool := j == 1 || j == 3 || j == 5 || j == 8 || j == 10
/-- வல்லின மெய் (எழு. 19): க ச ட த ப ற -/
def vallinam (i : Nat) : Bool := 1 ≤ i && i ≤ 6

/-- Σ' = 247 + 14 சார்பு -/
def sigma : List U := [⟨0, 0, 1⟩, ⟨0, 0, 2⟩, ⟨0, 0, 3⟩, ⟨0, 0, 4⟩, ⟨0, 0, 5⟩, ⟨0, 0, 6⟩, ⟨0, 0, 7⟩, ⟨0, 0, 8⟩, ⟨0, 0, 9⟩, ⟨0, 0, 10⟩, ⟨0, 0, 11⟩, ⟨0, 0, 12⟩, ⟨1, 1, 0⟩, ⟨1, 2, 0⟩, ⟨1, 3, 0⟩, ⟨1, 4, 0⟩, ⟨1, 5, 0⟩, ⟨1, 6, 0⟩, ⟨1, 7, 0⟩, ⟨1, 8, 0⟩, ⟨1, 9, 0⟩, ⟨1, 10, 0⟩, ⟨1, 11, 0⟩, ⟨1, 12, 0⟩, ⟨1, 13, 0⟩, ⟨1, 14, 0⟩, ⟨1, 15, 0⟩, ⟨1, 16, 0⟩, ⟨1, 17, 0⟩, ⟨1, 18, 0⟩, ⟨2, 1, 1⟩, ⟨2, 1, 2⟩, ⟨2, 1, 3⟩, ⟨2, 1, 4⟩, ⟨2, 1, 5⟩, ⟨2, 1, 6⟩, ⟨2, 1, 7⟩, ⟨2, 1, 8⟩, ⟨2, 1, 9⟩, ⟨2, 1, 10⟩, ⟨2, 1, 11⟩, ⟨2, 1, 12⟩, ⟨2, 2, 1⟩, ⟨2, 2, 2⟩, ⟨2, 2, 3⟩, ⟨2, 2, 4⟩, ⟨2, 2, 5⟩, ⟨2, 2, 6⟩, ⟨2, 2, 7⟩, ⟨2, 2, 8⟩, ⟨2, 2, 9⟩, ⟨2, 2, 10⟩, ⟨2, 2, 11⟩, ⟨2, 2, 12⟩, ⟨2, 3, 1⟩, ⟨2, 3, 2⟩, ⟨2, 3, 3⟩, ⟨2, 3, 4⟩, ⟨2, 3, 5⟩, ⟨2, 3, 6⟩, ⟨2, 3, 7⟩, ⟨2, 3, 8⟩, ⟨2, 3, 9⟩, ⟨2, 3, 10⟩, ⟨2, 3, 11⟩, ⟨2, 3, 12⟩, ⟨2, 4, 1⟩, ⟨2, 4, 2⟩, ⟨2, 4, 3⟩, ⟨2, 4, 4⟩, ⟨2, 4, 5⟩, ⟨2, 4, 6⟩, ⟨2, 4, 7⟩, ⟨2, 4, 8⟩, ⟨2, 4, 9⟩, ⟨2, 4, 10⟩, ⟨2, 4, 11⟩, ⟨2, 4, 12⟩, ⟨2, 5, 1⟩, ⟨2, 5, 2⟩, ⟨2, 5, 3⟩, ⟨2, 5, 4⟩, ⟨2, 5, 5⟩, ⟨2, 5, 6⟩, ⟨2, 5, 7⟩, ⟨2, 5, 8⟩, ⟨2, 5, 9⟩, ⟨2, 5, 10⟩, ⟨2, 5, 11⟩, ⟨2, 5, 12⟩, ⟨2, 6, 1⟩, ⟨2, 6, 2⟩, ⟨2, 6, 3⟩, ⟨2, 6, 4⟩, ⟨2, 6, 5⟩, ⟨2, 6, 6⟩, ⟨2, 6, 7⟩, ⟨2, 6, 8⟩, ⟨2, 6, 9⟩, ⟨2, 6, 10⟩, ⟨2, 6, 11⟩, ⟨2, 6, 12⟩, ⟨2, 7, 1⟩, ⟨2, 7, 2⟩, ⟨2, 7, 3⟩, ⟨2, 7, 4⟩, ⟨2, 7, 5⟩, ⟨2, 7, 6⟩, ⟨2, 7, 7⟩, ⟨2, 7, 8⟩, ⟨2, 7, 9⟩, ⟨2, 7, 10⟩, ⟨2, 7, 11⟩, ⟨2, 7, 12⟩, ⟨2, 8, 1⟩, ⟨2, 8, 2⟩, ⟨2, 8, 3⟩, ⟨2, 8, 4⟩, ⟨2, 8, 5⟩, ⟨2, 8, 6⟩, ⟨2, 8, 7⟩, ⟨2, 8, 8⟩, ⟨2, 8, 9⟩, ⟨2, 8, 10⟩, ⟨2, 8, 11⟩, ⟨2, 8, 12⟩, ⟨2, 9, 1⟩, ⟨2, 9, 2⟩, ⟨2, 9, 3⟩, ⟨2, 9, 4⟩, ⟨2, 9, 5⟩, ⟨2, 9, 6⟩, ⟨2, 9, 7⟩, ⟨2, 9, 8⟩, ⟨2, 9, 9⟩, ⟨2, 9, 10⟩, ⟨2, 9, 11⟩, ⟨2, 9, 12⟩, ⟨2, 10, 1⟩, ⟨2, 10, 2⟩, ⟨2, 10, 3⟩, ⟨2, 10, 4⟩, ⟨2, 10, 5⟩, ⟨2, 10, 6⟩, ⟨2, 10, 7⟩, ⟨2, 10, 8⟩, ⟨2, 10, 9⟩, ⟨2, 10, 10⟩, ⟨2, 10, 11⟩, ⟨2, 10, 12⟩, ⟨2, 11, 1⟩, ⟨2, 11, 2⟩, ⟨2, 11, 3⟩, ⟨2, 11, 4⟩, ⟨2, 11, 5⟩, ⟨2, 11, 6⟩, ⟨2, 11, 7⟩, ⟨2, 11, 8⟩, ⟨2, 11, 9⟩, ⟨2, 11, 10⟩, ⟨2, 11, 11⟩, ⟨2, 11, 12⟩, ⟨2, 12, 1⟩, ⟨2, 12, 2⟩, ⟨2, 12, 3⟩, ⟨2, 12, 4⟩, ⟨2, 12, 5⟩, ⟨2, 12, 6⟩, ⟨2, 12, 7⟩, ⟨2, 12, 8⟩, ⟨2, 12, 9⟩, ⟨2, 12, 10⟩, ⟨2, 12, 11⟩, ⟨2, 12, 12⟩, ⟨2, 13, 1⟩, ⟨2, 13, 2⟩, ⟨2, 13, 3⟩, ⟨2, 13, 4⟩, ⟨2, 13, 5⟩, ⟨2, 13, 6⟩, ⟨2, 13, 7⟩, ⟨2, 13, 8⟩, ⟨2, 13, 9⟩, ⟨2, 13, 10⟩, ⟨2, 13, 11⟩, ⟨2, 13, 12⟩, ⟨2, 14, 1⟩, ⟨2, 14, 2⟩, ⟨2, 14, 3⟩, ⟨2, 14, 4⟩, ⟨2, 14, 5⟩, ⟨2, 14, 6⟩, ⟨2, 14, 7⟩, ⟨2, 14, 8⟩, ⟨2, 14, 9⟩, ⟨2, 14, 10⟩, ⟨2, 14, 11⟩, ⟨2, 14, 12⟩, ⟨2, 15, 1⟩, ⟨2, 15, 2⟩, ⟨2, 15, 3⟩, ⟨2, 15, 4⟩, ⟨2, 15, 5⟩, ⟨2, 15, 6⟩, ⟨2, 15, 7⟩, ⟨2, 15, 8⟩, ⟨2, 15, 9⟩, ⟨2, 15, 10⟩, ⟨2, 15, 11⟩, ⟨2, 15, 12⟩, ⟨2, 16, 1⟩, ⟨2, 16, 2⟩, ⟨2, 16, 3⟩, ⟨2, 16, 4⟩, ⟨2, 16, 5⟩, ⟨2, 16, 6⟩, ⟨2, 16, 7⟩, ⟨2, 16, 8⟩, ⟨2, 16, 9⟩, ⟨2, 16, 10⟩, ⟨2, 16, 11⟩, ⟨2, 16, 12⟩, ⟨2, 17, 1⟩, ⟨2, 17, 2⟩, ⟨2, 17, 3⟩, ⟨2, 17, 4⟩, ⟨2, 17, 5⟩, ⟨2, 17, 6⟩, ⟨2, 17, 7⟩, ⟨2, 17, 8⟩, ⟨2, 17, 9⟩, ⟨2, 17, 10⟩, ⟨2, 17, 11⟩, ⟨2, 17, 12⟩, ⟨2, 18, 1⟩, ⟨2, 18, 2⟩, ⟨2, 18, 3⟩, ⟨2, 18, 4⟩, ⟨2, 18, 5⟩, ⟨2, 18, 6⟩, ⟨2, 18, 7⟩, ⟨2, 18, 8⟩, ⟨2, 18, 9⟩, ⟨2, 18, 10⟩, ⟨2, 18, 11⟩, ⟨2, 18, 12⟩, ⟨3, 0, 0⟩, ⟨4, 11, 3⟩, ⟨4, 1, 3⟩, ⟨4, 2, 3⟩, ⟨4, 3, 3⟩, ⟨4, 4, 3⟩, ⟨4, 5, 3⟩, ⟨4, 6, 3⟩, ⟨4, 1, 8⟩, ⟨4, 2, 8⟩, ⟨4, 3, 8⟩, ⟨4, 4, 8⟩, ⟨4, 5, 8⟩, ⟨4, 6, 8⟩, ⟨5, 11, 0⟩]
/-- முதல் 247 (சார்பு நீங்கலாக) -/
def sigma247 : List U := sigma.take 247

/-- மாத்திரை, கால் அலகில் (ஐ = 2 மாத்திரை, எழு. 54) -/
def q (u : U) : Nat :=
  if u.t == 1 || u.t == 3 || u.t == 4 then 2 else if u.t == 5 then 1 else if kuril u.j then 4 else 8

/-- மொழிமுதல் — எழு. 59–65 -/
def mudhal (u : U) : Bool :=
  if u.t == 0 then true                                           -- 59
  else if u.t != 2 then false                                     -- மெய், ஆய்தம், சார்பு (60, 101)
  else if [1, 4, 5, 10, 11].contains u.i then true               -- 61 க த ந ப ம
  else if u.i == 2 then !([1, 7, 12].contains u.j)               -- 62 சகரம் — அ ஐ ஔ அலங்கடை
  else if u.i == 16 then !([8, 9, 10, 11].contains u.j)          -- 63 வகரம் — உ ஊ ஒ ஓ இல்லை
  else if u.i == 8 then [2, 5, 10].contains u.j                  -- 64 ஞகரம் — ஆ எ ஒ
  else if u.i == 13 then u.j == 2                                -- 65 யகரம் — ஆ
  else false

/-- மொழியீறு — எழு. 69–74, 78 (74 நிரனிறை: சொல். 405) -/
def eeru (u : U) : Bool :=
  if u.t == 1 then decide (u.i ≥ 8)                                            -- 78 ஞ ண ந ம ன ய ர ல வ ழ ள
  else if u.t == 3 then false
  else if u.t == 4 || u.t == 5 then true
  else if u.j == 12 then u.t == 2 && (u.i == 1 || u.i == 16)                   -- 69, 70
  else if u.t == 2 && u.j == 5 then false                                       -- 71
  else if u.t == 2 && u.j == 10 && u.i != 10 then false                         -- 72
  else if u.t == 2 && u.i == 8 && (u.j == 6 || u.j == 11) then false            -- 73
  else if u.t == 2 && ((u.i == 10 && u.j == 8) || (u.i == 16 && u.j == 9)) then false   -- 74 நிரனிறை
  else true

/-- மெய்ம்மயக்கம் (மூன்று கூறு நூற்பா, எழு. 23–30): 86 இணை -/
def mayakkam : List (Nat × Nat) := [(1, 1), (2, 2), (3, 1), (3, 2), (3, 3), (3, 5), (4, 4), (5, 5), (6, 1), (6, 2), (6, 5), (6, 6), (7, 1), (7, 7), (8, 2), (8, 8), (8, 13), (9, 1), (9, 2), (9, 3), (9, 5), (9, 8), (9, 9), (9, 11), (9, 13), (9, 16), (10, 4), (10, 10), (10, 13), (11, 5), (11, 11), (11, 13), (11, 16), (12, 1), (12, 2), (12, 5), (12, 6), (12, 8), (12, 11), (12, 12), (12, 13), (12, 16), (13, 1), (13, 2), (13, 4), (13, 5), (13, 7), (13, 8), (13, 10), (13, 11), (13, 13), (13, 16), (14, 1), (14, 2), (14, 4), (14, 5), (14, 7), (14, 8), (14, 10), (14, 11), (14, 13), (14, 16), (15, 1), (15, 2), (15, 5), (15, 13), (15, 15), (15, 16), (16, 13), (16, 16), (17, 1), (17, 2), (17, 4), (17, 5), (17, 7), (17, 8), (17, 10), (17, 11), (17, 13), (17, 16), (18, 1), (18, 2), (18, 5), (18, 13), (18, 16), (18, 18)]

/-- ஈரொற்று — எழு. 48 (ய ர ழ + க ச த ப ங ஞ ந ம), எழு. 51 (ன் ம்) -/
def eerorru (a b : Nat) : Bool :=
  ([13, 14, 17].contains a && [1, 2, 4, 5, 7, 8, 10, 11].contains b) || (a == 12 && b == 11)

/-! ## தேற்றங்கள் -/

theorem sigma_card : sigma.length = 261 := by native_decide
theorem sigma247_card : sigma247.length = 247 := by native_decide
theorem uyir_12 : (sigma.filter (·.t == 0)).length = 12 := by native_decide
theorem mey_18 : (sigma.filter (·.t == 1)).length = 18 := by native_decide
theorem uyirmei_216 : (sigma.filter (·.t == 2)).length = 216 := by native_decide
theorem saarbu_14 : (sigma.filter (fun u => u.t == 4 || u.t == 5)).length = 14 := by native_decide
theorem kutriyalugaram_vallinam : (sigma.filter (fun u => u.t == 4 && u.j == 8)).all (fun u => vallinam u.i) = true := by native_decide

/-- 247 எழுத்தின் மாத்திரைக் கூட்டு (கால் அலகு) -/
theorem maathirai_247 : (sigma247.map q).foldl (· + ·) 0 = 1482 := by native_decide

/-- எழு. 59: பன்னீருயிரும் மொழிமுதல் -/
theorem ezhu59 : (sigma.filter (·.t == 0)).all mudhal = true := by native_decide
/-- எழு. 60: மெய் மொழிமுதல் ஆகா -/
theorem ezhu60 : (sigma.filter (·.t == 1)).all (fun u => !mudhal u) = true := by native_decide
/-- எழு. 62: சகரம் அ ஐ ஔ உடன் மொழிமுதல் ஆகாது -/
theorem ezhu62 : mudhal ⟨2, 2, 1⟩ = false ∧ mudhal ⟨2, 2, 7⟩ = false ∧ mudhal ⟨2, 2, 12⟩ = false ∧ mudhal ⟨2, 2, 3⟩ = true := by decide
theorem mudhal_count : (sigma247.filter mudhal).length = 93 := by native_decide
theorem eeru_count : (sigma247.filter eeru).length = 183 := by native_decide
/-- எழு. 78: பதினொரு புள்ளி யிறுதி -/
theorem ezhu78 : (sigma.filter (fun u => u.t == 1 && eeru u)).length = 11 := by native_decide
/-- எழு. 74 «உ ஊ காரம் நவவொடு நவிலா» — நிரனிறைப் பொருள் (சொல். 405): நு, வூ இல்லை; நூ, வு உண்டு -/
theorem ezhu74_niranirai : eeru ⟨2, 10, 8⟩ = false ∧ eeru ⟨2, 16, 9⟩ = false ∧ eeru ⟨2, 10, 9⟩ = true ∧ eeru ⟨2, 16, 8⟩ = true := by decide

theorem mayakkam_86 : mayakkam.length = 86 := by native_decide
theorem eerorru_count : ((List.range 18).foldl (fun acc a => acc + ((List.range 18).filter (fun b => eerorru (a+1) (b+1))).length) 0) = 25 := by native_decide
/-- ஈரொற்றின் முதல் இணை மெய்ம்மயக்கத்துள் அடங்கும் -/
theorem eerorru_in_mayakkam : ([13, 14, 17].all fun a => [1, 2, 4, 5, 7, 8, 10, 11].all fun b => mayakkam.contains (a, b)) = true := by native_decide

/-! ## குற்றியலுகரப் புணர்ச்சி (எழு. 105 «உயிர் வரின் உக்குறள் மெய்விட்டோடும்» — நன்னூல் 164 ஒப்பு) -/

/-- நிலைமொழி ஈறு குற்றியலுகரம் (வல்லின மெய் + உ), வருமொழி முதல் உயிர் → உகரம் கெட்டு மெய் உயிரோடு புணரும் -/
def punarU (a b : List U) : List U :=
  match a.getLast?, b.head? with
  | some x, some y =>
    if (x.t == 2 || x.t == 4) && x.j == 8 && vallinam x.i && y.t == 0 then a.dropLast ++ [⟨2, x.i, y.j⟩] ++ b.tail
    else a ++ b
  | _, _ => a ++ b

/-- காடு + அழகு = காடழகு -/
theorem punar_1 : punarU [⟨2, 1, 2⟩, ⟨2, 3, 8⟩] [⟨0, 0, 1⟩, ⟨2, 17, 1⟩, ⟨2, 1, 8⟩] = [⟨2, 1, 2⟩, ⟨2, 3, 1⟩, ⟨2, 17, 1⟩, ⟨2, 1, 8⟩] := by decide

/-- பதினான்கு + ஆயிரம் = பதினான்காயிரம் -/
theorem punar_2 : punarU [⟨2, 5, 1⟩, ⟨2, 4, 3⟩, ⟨2, 12, 2⟩, ⟨1, 12, 0⟩, ⟨2, 1, 8⟩] [⟨0, 0, 2⟩, ⟨2, 13, 3⟩, ⟨2, 14, 1⟩, ⟨1, 11, 0⟩] = [⟨2, 5, 1⟩, ⟨2, 4, 3⟩, ⟨2, 12, 2⟩, ⟨1, 12, 0⟩, ⟨2, 1, 2⟩, ⟨2, 13, 3⟩, ⟨2, 14, 1⟩, ⟨1, 11, 0⟩] := by decide

/-- நாடு + அரசு = நாடரசு -/
theorem punar_3 : punarU [⟨2, 10, 2⟩, ⟨2, 3, 8⟩] [⟨0, 0, 1⟩, ⟨2, 14, 1⟩, ⟨2, 2, 8⟩] = [⟨2, 10, 2⟩, ⟨2, 3, 1⟩, ⟨2, 14, 1⟩, ⟨2, 2, 8⟩] := by decide

/-- எட்டு + ஆயிரம் = எட்டாயிரம் -/
theorem punar_4 : punarU [⟨0, 0, 5⟩, ⟨1, 3, 0⟩, ⟨2, 3, 8⟩] [⟨0, 0, 2⟩, ⟨2, 13, 3⟩, ⟨2, 14, 1⟩, ⟨1, 11, 0⟩] = [⟨0, 0, 5⟩, ⟨1, 3, 0⟩, ⟨2, 3, 2⟩, ⟨2, 13, 3⟩, ⟨2, 14, 1⟩, ⟨1, 11, 0⟩] := by decide

/-! ## தமிழ் எண் ௧ … ௲ (Π ↔ ௰, Ν ↔ ௱, Α ↔ ௲) — எழுதலும் படித்தலும் ஒன்றுக்கொன்று -/

/-- எண் → தமிழ் எண் குறிகள் (1 முதல் 9999): ௧–௯ = 1–9, 10 = ௰, 11 = ௱, 12 = ௲ -/
def tamilEn (n : Nat) : List Nat :=
  let a := n / 1000; let h := n % 1000 / 100; let t := n % 100 / 10; let u := n % 10
  (if a == 0 then [] else (if a == 1 then [] else [a]) ++ [12]) ++
  (if h == 0 then [] else (if h == 1 then [] else [h]) ++ [11]) ++
  (if t == 0 then [] else (if t == 1 then [] else [t]) ++ [10]) ++
  (if u == 0 then [] else [u])

/-- தமிழ் எண் குறிகள் → எண் -/
def tamilMathi (s : List Nat) : Nat :=
  let step := fun (acc : Nat × Nat) (c : Nat) =>
    let (tot, cur) := acc
    if c == 12 then (tot + (if cur == 0 then 1 else cur) * 1000, 0)
    else if c == 11 then (tot + (if cur == 0 then 1 else cur) * 100, 0)
    else if c == 10 then (tot + (if cur == 0 then 1 else cur) * 10, 0)
    else (tot, c)
  let (tot, cur) := s.foldl step (0, 0)
  tot + cur

theorem tamilEn_1602 : tamilEn 1602 = [12, 6, 11, 2] := by decide
theorem tamilEn_roundtrip : ((List.range 9999).all fun k => tamilMathi (tamilEn (k + 1)) == k + 1) = true := by native_decide


/-! ## அளவைக் கோட்பாட்டு இணைப்பு (பிறன் கோள்) — மாத்திரை ஓர் அளவு -/

/-- மதிப்பு v (கால் அலகு) உடைய எழுத்துக் கணத்தின் அளவு (எண்ணிக்கை) -/
def muOf (v : Nat) : Nat := (sigma247.filter (fun u => q u == v)).length

/-- லெபெக் முறைக் கூட்டு: மதிப்பால் பிரித்து Σ v · μ{q = v} — நேரடிக் கூட்டோடு ஒன்று (1482 கால் = 370½ மாத்திரை) -/
theorem maathirai_lebesgue : 1 * muOf 1 + 2 * muOf 2 + 4 * muOf 4 + 8 * muOf 8 = (sigma247.map q).foldl (· + ·) 0 := by native_decide
/-- மதிப்புப் பிரிவு: ½ → 19, 1 → 95, 2 → 133 (247 எழுத்து; ¼ சார்பில் மட்டும்) -/
theorem maathirai_pirivu : muOf 1 = 0 ∧ muOf 2 = 19 ∧ muOf 4 = 95 ∧ muOf 8 = 133 := by native_decide
/-- எழு. 5 «மூவள பிசைத்தல் ஓரெழுத் தின்றே»: 3 மாத்திரை (12 கால்) எழுத்துக் கணம் வெறுமை — அளவு 0 -/
theorem ezhu5_alavu_poojyam : (sigma.filter (fun u => q u == 12)).length = 0 := by native_decide

/-! ## குறியீட்டுக் கோட்பாட்டு இணைப்பு (பிறன் கோள்) — பொருள். 650 «ஐயமும் மருட்கையும் நீக்கி ஒரு பொருள்» ≈ ஒற்றைப் பிழை திருத்தம் -/

/-- மூன்றின் XOR -/
def xor3 (a b c : Bool) : Bool := xor (xor a b) c

/-- Hamming(7,4): (P1 P2 D1 P4 D2 D3 D4) -/
def hEnc (d1 d2 d3 d4 : Bool) : List Bool :=
  [xor3 d1 d2 d4, xor3 d1 d3 d4, d1, xor3 d2 d3 d4, d2, d3, d4]

/-- k-ஆம் பிட்டை மாற்றுதல் (பிழை) -/
def flip (w : List Bool) (k : Nat) : List Bool := w.mapIdx fun i b => if i == k then !b else b

/-- syndrome (S4 S2 S1)₂ — பிழை இடம் (1–7), 0 = பிழையில்லை -/
def syndrome (w : List Bool) : Nat :=
  let b := fun i => w.getD (i - 1) false
  let s1 := xor (xor3 (b 1) (b 3) (b 5)) (b 7)
  let s2 := xor (xor3 (b 2) (b 3) (b 6)) (b 7)
  let s4 := xor (xor3 (b 4) (b 5) (b 6)) (b 7)
  (if s4 then 4 else 0) + (if s2 then 2 else 0) + (if s1 then 1 else 0)

/-- syndrome கொண்டு திருத்துதல் -/
def hDec (w : List Bool) : List Bool := let s := syndrome w; if s == 0 then w else flip w (s - 1)

/-- PDF எடுத்துக்காட்டு: 1011 → 0110011; 6-ஆம் பிட் பிழை → syndrome 6 -/
theorem hamming_pdf : hEnc true false true true = [false, true, true, false, false, true, true] ∧
    syndrome (flip (hEnc true false true true) 5) = 6 := by decide

/-- இரு பூலியன் மதிப்பும் -/
def bools : List Bool := [false, true]

/-- 16 தரவுச் சொல் × 7 இடம்: ஒவ்வொரு ஒற்றைப் பிழையும் திருத்தப்படும்; பிழையில்லாச் சொல் மாறாது -/
theorem hamming_corrects_single : (bools.all fun a => bools.all fun b => bools.all fun c => bools.all fun d =>
    let w := hEnc a b c d
    syndrome w == 0 && (List.range 7).all fun k => hDec (flip w k) == w) = true := by native_decide


/-! ## இரும வன்பொருள் இணைப்பு (பிறன் கோள்) — எழு. 6 «கூட்டி யெழூஉதல்» ≈ கூட்டல் -/

/-- அரைக் கூட்டி: (கூட்டு, ஏற்றம்) = (a XOR b, a AND b) -/
def halfAdd (a b : Bool) : Bool × Bool := (xor a b, a && b)

/-- முழுக் கூட்டி: இரண்டு அரைக் கூட்டி + OR -/
def fullAdd (a b c : Bool) : Bool × Bool :=
  let (s1, c1) := halfAdd a b
  let (s, c2) := halfAdd s1 c
  (s, c1 || c2)

/-- பிட்டை எண்ணாக -/
def bv (b : Bool) : Nat := if b then 1 else 0

/-- முழுக் கூட்டி சரி: a + b + c = கூட்டு + 2 × ஏற்றம் (8 உள்ளீடும்) -/
theorem fullAdd_correct : (bools.all fun a => bools.all fun b => bools.all fun c =>
    bv a + bv b + bv c == bv (fullAdd a b c).1 + 2 * bv (fullAdd a b c).2) = true := by decide

/-- அலை ஏற்றக் கூட்டி (ripple-carry), குறைந்த பிட் முதலில் -/
def ripple : List Bool → List Bool → Bool → List Bool
  | a :: as, b :: bs, c => let (s, c') := fullAdd a b c; s :: ripple as bs c'
  | _, _, c => [c]

/-- n பிட் பட்டியல் → எண் (குறைந்த பிட் முதலில்) -/
def toNat : List Bool → Nat
  | [] => 0
  | b :: bs => bv b + 2 * toNat bs

/-- எண் → n பிட் -/
def ofNat : Nat → Nat → List Bool
  | 0, _ => []
  | n + 1, k => (k % 2 == 1) :: ofNat n (k / 2)

/-- 4-பிட் அலை ஏற்றக் கூட்டி: 0–15 இன் எல்லா 256 இணைக்கும் சரியான கூட்டு -/
theorem ripple4_correct : ((List.range 16).all fun x => (List.range 16).all fun y =>
    toNat (ripple (ofNat 4 x) (ofNat 4 y) false) == x + y) = true := by native_decide

/-! ## மீளக்கூடிய வாயில் (பிறன் கோள்) — பொருள். 655 «எதிர் மறுத்து உணரின் அத் திறத்தவும் அவையே» ≈ மீள்தன்மை -/

/-- டோஃபோலி (CCNOT): a, b இரண்டும் 1 எனில் c மாறும் -/
def toffoli (x : Bool × Bool × Bool) : Bool × Bool × Bool :=
  let (a, b, c) := x; (a, b, xor c (a && b))

/-- டோஃபோலி தன்னைத் தானே மீட்கும் (இருமுறை = மாற்றமில்லை) — 8 நிலையும் -/
theorem toffoli_reversible : (bools.all fun a => bools.all fun b => bools.all fun c =>
    toffoli (toffoli (a, b, c)) == (a, b, c)) = true := by decide

/-- டோஃபோலியிலிருந்து AND (c = 0), NAND (c = 1), NOT (a = b = 1) -/
theorem toffoli_universal : (bools.all fun a => bools.all fun b =>
    (toffoli (a, b, false)).2.2 == (a && b) && (toffoli (a, b, true)).2.2 == !(a && b) &&
    (toffoli (true, true, a)).2.2 == !a) = true := by decide

/-! ## யூனிகோட் இணைப்பு (பிறன் கோள்) — தமிழ் எழுத்தின் UTF-8 குறியாக்கம் -/

/-- 3 பைட் UTF-8 (U+0800–U+FFFF) -/
def utf8_3 (cp : Nat) : List Nat := [0xE0 + cp / 4096, 0x80 + cp / 64 % 64, 0x80 + cp % 64]

/-- «த» U+0BA4 = 2980 → E0 AE A4 = 11100000 10101110 10100100; Lean தன் String குறியாக்கத்தோடும் ஒன்று -/
theorem utf8_tha : 0x0BA4 = 2980 ∧ utf8_3 0x0BA4 = [224, 174, 164] ∧
    ("த".toUTF8.toList.map (·.toNat)) = utf8_3 0x0BA4 := by native_decide

/-- தமிழ் அடைவு U+0B80–U+0BFF முழுவதும்: நம் குறியாக்கம் = Lean String குறியாக்கம் -/
theorem utf8_tamil_block : ((List.range 128).all fun k =>
    let cp := 0x0B80 + k
    (String.singleton (Char.ofNat cp)).toUTF8.toList.map (·.toNat) == utf8_3 cp) = true := by native_decide

end SenthamilMarabu

-- அடிக்கோள் சரிபார்ப்பு: native_decide தேற்றங்கள் Lean.ofReduceBool-ஐயும் சார்ந்தவை
#print axioms SenthamilMarabu.sigma_card
#print axioms SenthamilMarabu.mayakkam_86
