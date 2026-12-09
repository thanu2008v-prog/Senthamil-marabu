// © 2026 தனுசாந்தன் வர்ணகுலசிங்கம் — தமிழுக்கும் உருவாக்கியவருக்குமான உரிமை; தொழில்நுட்ப உதவி: Claude (Anthropic).
// உரியவரின் எழுத்து அனுமதியின்றி நகலெடுத்தல், பகிர்தல், மாற்றுதல், வணிகப் பயன், பிற AI பயிற்சி அல்லது உருவாக்கத்துக்குப் பயன்படுத்தல் கூடாது.

//! # ஓலைச்சுவடி — கற்பனை நூலின் Rust அமைப்பு
//!
//! `karpanai/veliyeedu/`-இல் உள்ள இரண்டு உரைக் கோப்புகளை மட்டும் படிக்கிறது
//! (Python உருவாக்கியின் தரவு இன்றி):
//!
//! - `karpanai_nool_olai.txt` → [`OlaiPathippu`] : ஓலை → வரி → குறி (அலகு / எண்)
//! - `karpanai_moolanool.txt` → [`Nool`] : அதிகாரம் → ஓத்து → நூற்பா → அடி → சீர் → அலகு
//!
//! [`Nool::olai_idam`] இரண்டையும் இணைக்கிறது: ஒவ்வொரு நூற்பாவும் எந்த ஓலை, எந்த வரியில் தொடங்குகிறது.
//!
//! மூலநூலின் மூன்று வடிவம், விதி மாறாமல் (மூன்றும் ஒன்றிலிருந்து ஒன்று மீள்கின்றன):
//! Σ' உரை ([`Nool::urai`]), தமிழ் எழுத்துப் பிரதி ([`tamil`], [`Nool::tamil_urai`]), இரும வடிவம் ([`irumam`], [`Nool::irumam`]).
//!
//! ```
//! use olaichuvadi::{Alagu, kuri};
//! // ẏ₁₂ = தனி மெய் (புள்ளி, எழு. 15); y₅x₈ = உயிர்மெய் (எழு. 17, 18)
//! let k = kuri::olai_pirippu("ẏ₁₂y₅x₈|Π⊕ε₁|").unwrap();
//! assert_eq!(k.len(), 3);
//! assert_eq!(k[0], kuri::Kuri::Alagu(Alagu::Mei(12)));
//! assert_eq!(k[2], kuri::Kuri::En(11));
//! ```

pub mod alagu;
pub mod en;
pub mod irumam;
pub mod kuri;
pub mod nool;
pub mod olai;
pub mod pizhai;
pub mod tamil;

pub use alagu::Alagu;
pub use nool::{Adi, AdiVagai, Athikaram, Nool, Nootpa, Othu, Seer};
pub use olai::{Olai, OlaiNootpa, OlaiPathippu};
pub use pizhai::Pizhai;

/// நூலகத்தின் `Result`.
pub type Mudivu<T> = Result<T, Pizhai>;

/// ஒரு வரியில் அதிகம் 36 குறி (அலகு அல்லது எண்) — `olai_pathippu.py` VARI.
pub const VARI_ALAVU: usize = 36;
/// ஓர் ஓலையில் அதிகம் 8 வரி — `olai_pathippu.py` OLAI_VARI.
pub const OLAI_VARI: usize = 8;
/// அதிகாரந்தோறும் நூற்பா எண்ணிக்கை (எழுத்து, சொல், பொருள்).
pub const ATHIKARA_NOOTPA: [u32; 3] = [483, 463, 656];
