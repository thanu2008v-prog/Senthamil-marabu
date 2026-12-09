//! ஓலைப் பதிப்பு — `karpanai_nool_olai.txt`.
//! ஓலைகள் வெற்று வரியால் பிரிக்கப்பட்டவை; ஒவ்வொரு ஓலையும் ≤ 8 வரி, வரி ≤ 36 குறி;
//! சொல் இடைவெளியும் நிறுத்தக் குறியும் இல்லை; நூற்பா ஈற்றில் `|εₙ|`; அதிகாரம் புது ஓலையில், எண் மீண்டும் ε₁.

use std::path::Path;

use crate::kuri::{Kuri, olai_pirippu_at};
use crate::{Alagu, Mudivu, Pizhai};

/// ஒரு ஓலை (இதழ்).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Olai {
    /// ஓலை எண் (1 முதல்).
    pub en: usize,
    /// வரிகள் — ஒவ்வொன்றும் குறி வரிசை.
    pub varigal: Vec<Vec<Kuri>>,
}

impl Olai {
    /// ஓலையின் உரை (ஓலைக் குறியில், மீளுருவாக்கம்).
    pub fn urai(&self) -> String {
        self.varigal
            .iter()
            .map(|v| vari_urai(v))
            .collect::<Vec<_>>()
            .join("\n")
    }

    /// தற்காலத் தமிழ் எழுத்தில் (பிரதி; எண் `|n|`).
    pub fn tamil(&self) -> String {
        self.varigal
            .iter()
            .map(|v| {
                v.iter()
                    .map(|k| match k {
                        Kuri::Alagu(a) => a.tamil(),
                        Kuri::En(n) => format!(" |{n}| "),
                    })
                    .collect::<String>()
            })
            .collect::<Vec<_>>()
            .join("\n")
    }
}

/// ஒரு வரியின் குறிகளை மீண்டும் உரையாக்கல்.
pub fn vari_urai(v: &[Kuri]) -> String {
    v.iter()
        .map(|k| match k {
            Kuri::Alagu(a) => a.olai_kuri(),
            Kuri::En(n) => format!("|{}|", crate::en::uru(*n)),
        })
        .collect()
}

/// ஓலையில் படித்த ஒரு நூற்பா.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OlaiNootpa {
    /// அதிகார எண் (1 எழுத்து, 2 சொல், 3 பொருள்).
    pub athikaram: u32,
    /// நூற்பா எண் (அதிகாரத்துக்குள்).
    pub en: u32,
    /// அலகுகள் (சொல் எல்லை இன்றி).
    pub alagugal: Vec<Alagu>,
    /// தொடங்கும் (ஓலை, வரி) — இரண்டும் 1 முதல்.
    pub thodakkam: (usize, usize),
}

/// முழு ஓலைப் பதிப்பு.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct OlaiPathippu {
    pub olaigal: Vec<Olai>,
}

impl OlaiPathippu {
    /// உரையிலிருந்து படித்தல்.
    pub fn padi(urai: &str) -> Mudivu<Self> {
        let mut olaigal = Vec::new();
        let mut vari_en = 0;
        for (k, blk) in urai.trim_matches('\n').split("\n\n").enumerate() {
            let mut varigal = Vec::new();
            for ln in blk.split('\n') {
                vari_en += 1;
                varigal.push(olai_pirippu_at(ln, vari_en)?);
            }
            vari_en += 1; // வெற்று வரி
            olaigal.push(Olai { en: k + 1, varigal });
        }
        Ok(Self { olaigal })
    }

    /// கோப்பிலிருந்து படித்தல்.
    pub fn kooppu(path: impl AsRef<Path>) -> Mudivu<Self> {
        let p = path.as_ref();
        let s = std::fs::read_to_string(p)
            .map_err(|e| Pizhai::Kooppu(format!("{}: {e}", p.display())))?;
        Self::padi(&s)
    }

    /// எல்லாக் குறிகளும் வரிசையாக.
    pub fn kurigal(&self) -> impl Iterator<Item = Kuri> + '_ {
        self.olaigal
            .iter()
            .flat_map(|o| o.varigal.iter().flatten().copied())
    }

    /// எல்லா அலகுகளும் (எண் நீங்கலாக).
    pub fn alagugal(&self) -> impl Iterator<Item = Alagu> + '_ {
        self.kurigal().filter_map(|k| match k {
            Kuri::Alagu(a) => Some(a),
            Kuri::En(_) => None,
        })
    }

    /// நூற்பாக்களாகப் பிரித்தல்: `|ε₁|` மீண்டும் வந்தால் புது அதிகாரம்.
    /// இறுதி எண்ணுக்குப் பின் எழுத்து எஞ்சினால் பிழை.
    pub fn nootpakkal(&self) -> Mudivu<Vec<OlaiNootpa>> {
        let mut out = Vec::new();
        let mut cur: Option<OlaiNootpa> = None;
        let mut athikaram = 0;
        for o in &self.olaigal {
            for (vi, v) in o.varigal.iter().enumerate() {
                for k in v {
                    let n = cur.get_or_insert_with(|| OlaiNootpa {
                        athikaram: 0,
                        en: 0,
                        alagugal: Vec::new(),
                        thodakkam: (o.en, vi + 1),
                    });
                    match *k {
                        Kuri::Alagu(a) => n.alagugal.push(a),
                        Kuri::En(e) => {
                            if e == 1 {
                                athikaram += 1;
                            }
                            let mut n = cur.take().unwrap();
                            n.athikaram = athikaram;
                            n.en = e;
                            out.push(n);
                        }
                    }
                }
            }
        }
        match cur {
            Some(_) => Err(Pizhai::Amaippu {
                vari: 0,
                kaaranam: "இறுதி எண்ணுக்குப் பின் எழுத்து எஞ்சியது",
            }),
            None => Ok(out),
        }
    }

    /// முழு உரை (மீளுருவாக்கம்) — மூலக் கோப்போடு எழுத்துக்கு எழுத்து ஒன்றாக வேண்டும்.
    pub fn urai(&self) -> String {
        self.olaigal
            .iter()
            .map(Olai::urai)
            .collect::<Vec<_>>()
            .join("\n\n")
    }
}
