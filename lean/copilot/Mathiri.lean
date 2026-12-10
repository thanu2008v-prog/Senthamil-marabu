/-
  LeanCopilot மாதிரி — VS Code அல்லது editor-இல் திறந்து பயன்படுத்த (build target அல்ல).
  முன்பு: `lake exe LeanCopilot/download` (மாதிரிகள் ~/.cache/lean_copilot/).
-/
import LeanCopilot
import SenthamilMarabu

open SenthamilMarabu

-- தந்திரப் பரிந்துரை: எழு. 74 நிரனிறை
example : eeru ⟨2, 10, 8⟩ = false := by
  suggest_tactics

-- தேற்றத் தேடல்
example : (sigma.filter (·.t == 0)).length = 12 := by
  search_proof

-- தொடர்புடைய தேற்றங்கள் (premise selection)
example : mayakkam.length = 86 := by
  select_premises
  native_decide
