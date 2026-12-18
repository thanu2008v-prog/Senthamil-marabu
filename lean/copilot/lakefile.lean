/-
  செந்தமிழ் மரபு — Lean 4 தேற்றங்கள் + LeanCopilot (உரியவரின் fork: thanu2008v-prog/leancopilot)
  © 2026 Thanushanthan Varnakulasingam (தனுசாந்தன் வர்ணகுலசிங்கம்). அனுமதியின்றிப் பயன்படுத்தவோ பிற AI ஆக்கத்துக்கோ கூடாது.
  Lean பதிப்பு: fork-இன் lean-toolchain (v4.35.0). Termux: ../copilot/termux.sh
-/
import Lake
open Lake DSL

package senthamilCopilot where
  moreLinkArgs := #["-L./.lake/packages/LeanCopilot/.lake/build/lib", "-lctranslate2"]

-- fork-இன் main (0781355, 2026-10-12) — நிலையான commit
require LeanCopilot from git "https://github.com/thanu2008v-prog/leancopilot.git" @ "078135523a51e34b6a095bb2e4088ab4ee0161f0"

/-- நம் தேற்றக் கோப்புகள் (lean/ கோப்புறையில் உள்ளவை, மாற்றமின்றி) -/
@[default_target]
lean_lib SenthamilMarabu where
  srcDir := ".."
  roots := #[`SenthamilMarabu, `TamilUyirmei]

/-- LeanCopilot இணைப்பு: இரண்டையும் ஒன்றாக import செய்கிறது (மாதிரி ஓட்டம் இல்லை) -/
@[default_target]
lean_lib Inaippu where
  roots := #[`Inaippu]
