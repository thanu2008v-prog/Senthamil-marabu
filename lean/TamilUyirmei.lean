/-
  செந்தமிழ் மரபு — 216 உயிர்மெய் அட்டவணையின் கணிதத் தேற்றங்கள் (Lean 4, Mathlib தேவையில்லை)
  © Thanushanthan Varnakulasingam. அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.

  வரிசை (நூலின் வழி): மெய் m = 1..18 (க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன; எழு. 9)
                      உயிர் v = 1..12 (அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ; எழு. 8)
  குறில் v ∈ {1,3,5,7,10} (எழு. 3); மற்றவை நெடில் (எழு. 4).
  மாத்திரை அரைகளாக (×2) எண்ணப்படுகிறது, பின்னம் தவிர்க்க: குறில் 2, நெடில் 4, மெய் 1.

  பகுதி A — நூல் கூறுவது (எழு. 3, 4, 8, 9, 10, 11).
  பகுதி B — நூலின் 18 × 12 அமைப்புக்குப் பொருத்திய கணிதம்.
-/

def kuril (v : Nat) : Bool := v == 1 || v == 3 || v == 5 || v == 7 || v == 10

/-- 216 உயிர்மெய் இணைகள் (m, v) -/
def pairs : List (Nat × Nat) :=
  (List.range 18).foldr (fun i acc => (List.range 12).map (fun j => (i + 1, j + 1)) ++ acc) []

def allDistinct : List (Nat × Nat) → Bool
  | [] => true
  | x :: xs => !xs.contains x && allDistinct xs

def distinctNats : List Nat → List Nat
  | [] => []
  | x :: xs => let r := distinctNats xs; if r.contains x then r else x :: r

def sumBy (f : Nat × Nat → Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | p :: ps => f p + sumBy f ps

/-- உயிர்மெய்யின் மாத்திரை ×2: எழு. 10 «மெய்யோடு இயையினும் உயிரியல் திரியா» -/
def uyirmeiHalf (p : Nat × Nat) : Nat := if kuril p.2 then 2 else 4
/-- மெய் அரையையும் கூட்டினால் ×2 (எழு. 11 «மெய்யின் அளவே அரை») -/
def addedHalf (p : Nat × Nat) : Nat := uyirmeiHalf p + 1

def choose2 (n : Nat) : Nat := n * (n - 1) / 2

/-! ## பகுதி A — நூல் கூறுவது -/

/-- உயிர் 12 = குறில் 5 + நெடில் 7 (எழு. 3, 4, 8) -/
theorem uyir_kuril_nedil :
    (((List.range 12).map (· + 1)).filter kuril).length = 5 := by native_decide

/-- உயிர்மெய் 18 × 12 = 216 -/
theorem uyirmei_216 : pairs.length = 216 := by native_decide

/-- 216 உயிர்மெய்யின் மொத்த மாத்திரை 342 (×2 = 684) — எழு. 10 -/
theorem maathirai_342 : sumBy uyirmeiHalf pairs = 684 := by native_decide

/-- மெய் அரையைக் கூட்டினால் 450 (×2 = 900); வேறுபாடு 108 (×2 = 216) — எழு. 10, 11 -/
theorem maathirai_450_108 :
    sumBy addedHalf pairs = 900 ∧ sumBy addedHalf pairs - sumBy uyirmeiHalf pairs = 216 := by
  native_decide

/-! ## கணம்: உயிர்மெய் = மெய் × உயிர் (வரிசைப்பட்ட இணைகள்), எண் n = 12(m − 1) + v -/

def M : List Nat := (List.range 18).map (· + 1)
def V : List Nat := (List.range 12).map (· + 1)

/-- இணைக் கணம் M × V இன் ஒவ்வோர் உறுப்பும் pairs இல்; pairs இன் ஒவ்வோர் உறுப்பும் M × V இல் -/
theorem pairs_eq_product :
    M.all (fun m => V.all (fun v => pairs.contains (m, v))) = true ∧
    pairs.all (fun p => M.contains p.1 && V.contains p.2) = true := by native_decide

def num (p : Nat × Nat) : Nat := 12 * (p.1 - 1) + p.2

def allDistinctN : List Nat → Bool
  | [] => true
  | x :: xs => !xs.contains x && allDistinctN xs

/-- n : M × V → {1..216} இருமுனைப் பொருத்தம் (ஒன்றுக்கொன்று, முழுமை) -/
theorem num_bijective :
    allDistinctN (pairs.map num) = true ∧
    pairs.all (fun p => 1 ≤ num p && num p ≤ 216) = true ∧
    (pairs.map num).length = 216 := by native_decide

/-- மீட்பு: m = (n − 1)/12 + 1, v = (n − 1) % 12 + 1 -/
theorem num_recover :
    pairs.all (fun p => (num p - 1) / 12 + 1 == p.1 && (num p - 1) % 12 + 1 == p.2) = true := by
  native_decide

/-! ## பகுதி B — நூலின் அமைப்புக்குப் பொருத்திய கணிதம் -/

/-- s = m + v, d = m + 12 − v : 216 இணையும் தனித்தனி (இருமுனைப் பொருத்தம்) -/
theorem sd_injective :
    allDistinct (pairs.map fun p => (p.1 + p.2, p.1 + 12 - p.2)) = true := by native_decide

/-- s ∈ [2,30], d ∈ [1,29] -/
theorem sd_range :
    pairs.all (fun p => 2 ≤ p.1 + p.2 && p.1 + p.2 ≤ 30 &&
                        1 ≤ p.1 + 12 - p.2 && p.1 + 12 - p.2 ≤ 29) = true := by native_decide

/-- மீட்பு: m = (s + d − 12)/2, v = (s + 12 − d)/2 -/
theorem sd_recover :
    pairs.all (fun p =>
      let s := p.1 + p.2; let d := p.1 + 12 - p.2
      (s + d - 12) / 2 == p.1 && (s + 12 - d) / 2 == p.2) = true := by native_decide

/-- அணித் தரவரிசை r = m + v − 2 : 29 நிலைகள் -/
theorem rank_levels : (distinctNats (pairs.map fun p => p.1 + p.2)).length = 29 := by native_decide

/-- β₁: K₁₈,₁₂ இல் 216 − 30 + 1; Hasse வரைபடத்தில் (17·12 + 18·11) − 216 + 1; இரண்டும் 17 × 11 = 187 -/
theorem betti_187 :
    216 - 30 + 1 = 187 ∧ (17 * 12 + 18 * 11) - 216 + 1 = 187 ∧ 17 * 11 = 187 := by decide

/-- (s,d) தளத்தில் இணைகரப் பரப்பு: |Jacobian| = 2 → 2 × 17 × 11 = 374 = 2 × β₁ -/
theorem area_374 : 2 * 17 * 11 = 374 := by decide

/-- நாற்கரச் சுற்றுகள் C(18,2) × C(12,2) = 10,098 -/
theorem four_cycles : choose2 18 * choose2 12 = 10098 := by decide

/-- C(30,2) = 435 = 66 (உயிர்–உயிர்) + 153 (மெய்–மெய்) + 216 (உயிர்–மெய்) -/
theorem pairs_435 : choose2 30 = 435 ∧ choose2 30 = choose2 12 + choose2 18 + 216 := by decide

/-- சமச்சீர் S₆³ × S₅ × S₇ (வல்லினம்/மெல்லினம்/இடையினம் 6 ஆறு; குறில் 5; நெடில் 7) -/
theorem symmetry_order : 720 ^ 3 * 120 * 5040 = 225740390400000 := by decide

/-! ## பகுதி C — 12 × 18 கட்டத்தில் நூல் விதிகள் (எண்ணால் மட்டும்)
  (0, v) உயிர் · (m, 0) மெய் · (m, v) உயிர்மெய் · (0, 0) ஆய்தம்.
  எழுத்துப் பொறியோடு எல்லாப் புள்ளியிலும் ஒப்பீடு: senthamil_ds/kattam.py (வேறுபாடு 0). -/

def val (m : Nat) : Bool := m == 1 || m == 3 || m == 5 || m == 7 || m == 9 || m == 17
def mel (m : Nat) : Bool := m == 2 || m == 4 || m == 6 || m == 8 || m == 10 || m == 18

/-- மொழிமுதல் (எழு. 59–62) -/
def muthal (m v : Nat) : Bool :=
  if v == 0 then false
  else if m == 0 then true
  else if m == 1 || m == 7 || m == 8 || m == 9 || m == 10 then true
  else if m == 3 then !(v == 1 || v == 9 || v == 12)
  else if m == 14 then !(v == 5 || v == 6 || v == 10 || v == 11)
  else if m == 4 then v == 2 || v == 7 || v == 10
  else if m == 11 then v == 2
  else false

/-- புள்ளியீறு (எழு. 78): ஞ ண ந ம ன ய ர ல வ ழ ள -/
def eeruMei (m : Nat) : Bool := !val m && m != 2

/-- கட்டப் புள்ளிகள்: 13 × 19 = 247 = ஆய்தம் 1 + உயிர் 12 + மெய் 18 + உயிர்மெய் 216 -/
theorem points_247 : 19 * 13 = 247 ∧ 1 + 12 + 18 + 216 = 247 := by decide

/-- மொழிமுதலாகும் உயிர்மெய் 81 (216-இல் 3/8); உயிருடன் 93 -/
theorem muthal_81 :
    (pairs.filter (fun p => muthal p.1 p.2)).length = 81 ∧
    (V.filter (fun v => muthal 0 v)).length = 12 := by native_decide

/-- மெய் மொழிமுதல் ஆகாது -/
theorem mei_not_initial : (M.filter (fun m => muthal m 0)).length = 0 := by native_decide

/-- புள்ளியீறு 11 மெய் (எழு. 78 «அப்பதினொன்றே») -/
theorem eeru_11 : (M.filter eeruMei).length = 11 := by native_decide

/-- வல்லினம் எதுவும் புள்ளியீறு ஆகாது; ஙகரம் தவிர மெல்லினம் எல்லாம் ஆகும் -/
theorem eeru_val_mel :
    (M.filter (fun m => val m && eeruMei m)).length = 0 ∧
    (M.filter (fun m => mel m && !eeruMei m)) = [2] := by native_decide

/-- இன இணை: ஒவ்வொரு வல்லினம் m-க்கும் மெல்லினம் m + 1 (க-ங, ச-ஞ, ட-ண, த-ந, ப-ம, ற-ன; எழு. 19–21, 89–97) -/
theorem inam_pair : (M.filter val).all (fun m => mel (m + 1)) = true := by native_decide
