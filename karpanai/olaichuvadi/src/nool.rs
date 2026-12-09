//! பிரதி வழி மூலநூல் — `karpanai_moolanool.txt`.
//! பிண்டம் → அதிகாரம் (‖εₐ‖) → ஓத்து (§εₒ) → நூற்பா (εₙ) → அடி → சீர் → அலகு.
//! சீர் இடைவெளியால்; `‿` = அடுத்த சீரோடு ஒரு சொல்; `. ? ,` = நிறுத்தம்.

use std::path::Path;

use crate::kuri::seer_pirippu;
use crate::olai::OlaiPathippu;
use crate::{Alagu, Mudivu, Pizhai, en};

/// சீர்.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Seer {
    pub alagugal: Vec<Alagu>,
    /// `‿` — அடுத்த சீரோடு ஒரே சொல்.
    pub inaippu: bool,
    /// நிறுத்தக் குறி (`.`, `?`, `,`).
    pub niruththam: Option<char>,
}

/// அடி.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Adi {
    pub seergal: Vec<Seer>,
}

/// அடி வகை (பொருள். 344–348; குறைந்தது சொற்சீர் அடி 515, 428).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum AdiVagai {
    SorseerAdi,
    Kuraladi,
    Sinthadi,
    Neradi,
    Nediladi,
    Kazhinediladi,
}

impl AdiVagai {
    /// உயிர் எண்ணிக்கையிலிருந்து; 20-க்கு மேல் எனில் `None`.
    pub fn alavil(n: usize) -> Option<Self> {
        Some(match n {
            0..=3 => Self::SorseerAdi,
            4..=6 => Self::Kuraladi,
            7..=9 => Self::Sinthadi,
            10..=14 => Self::Neradi,
            15..=17 => Self::Nediladi,
            18..=20 => Self::Kazhinediladi,
            _ => return None,
        })
    }

    pub fn peyar(self) -> &'static str {
        match self {
            Self::SorseerAdi => "சொற்சீர் அடி",
            Self::Kuraladi => "குறளடி",
            Self::Sinthadi => "சிந்தடி",
            Self::Neradi => "நேரடி",
            Self::Nediladi => "நெடிலடி",
            Self::Kazhinediladi => "கழிநெடிலடி",
        }
    }
}

impl Adi {
    pub fn alagugal(&self) -> impl Iterator<Item = Alagu> + '_ {
        self.seergal.iter().flat_map(|s| s.alagugal.iter().copied())
    }
    /// உயிர் எண்ணிக்கை (பொருள். 351).
    pub fn uyir_ennikkai(&self) -> usize {
        self.alagugal().filter(|a| a.uyir_udaiyathu()).count()
    }
    pub fn vagai(&self) -> Option<AdiVagai> {
        AdiVagai::alavil(self.uyir_ennikkai())
    }
}

/// நூற்பா.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Nootpa {
    pub en: u32,
    pub adigal: Vec<Adi>,
}

impl Nootpa {
    pub fn alagugal(&self) -> impl Iterator<Item = Alagu> + '_ {
        self.adigal.iter().flat_map(Adi::alagugal)
    }
    pub fn seer_ennikkai(&self) -> usize {
        self.adigal.iter().map(|a| a.seergal.len()).sum()
    }
    pub fn maathirai(&self) -> f64 {
        self.alagugal().map(Alagu::maathirai).sum()
    }
    /// சொற்கள் — `‿` இணைப்பு வழி சீர்களைச் சேர்த்து.
    pub fn sorkal(&self) -> Vec<Vec<Alagu>> {
        let mut out = Vec::new();
        let mut buf = Vec::new();
        for s in self.adigal.iter().flat_map(|a| &a.seergal) {
            buf.extend_from_slice(&s.alagugal);
            if !s.inaippu {
                out.push(std::mem::take(&mut buf));
            }
        }
        if !buf.is_empty() {
            out.push(buf);
        }
        out
    }
}

/// ஓத்து.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Othu {
    pub en: u32,
    pub nootpakkal: Vec<Nootpa>,
}

/// அதிகாரம்.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Athikaram {
    pub en: u32,
    pub othukkal: Vec<Othu>,
}

/// முழு நூல் (பிண்டம்).
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Nool {
    pub athikarangal: Vec<Athikaram>,
}

fn en_uru(s: &str, vari: usize) -> Mudivu<u32> {
    let _ = vari;
    en::mathi(s).ok_or_else(|| Pizhai::ThavaranaEn(s.to_string()))
}

impl Nool {
    /// மூலநூல் உரையிலிருந்து (`moolanool_sothanai.parse` இணை).
    pub fn padi(urai: &str) -> Mudivu<Self> {
        let mut nool = Nool::default();
        for (k, ln) in urai.split('\n').enumerate() {
            let vari = k + 1;
            if ln.trim().is_empty() {
                continue;
            }
            if let Some(a) = ln.strip_prefix('‖') {
                let en = en_uru(a.trim_end_matches('‖'), vari)?;
                nool.athikarangal.push(Athikaram {
                    en,
                    othukkal: Vec::new(),
                });
                continue;
            }
            let amaippu = |kaaranam| Pizhai::Amaippu { vari, kaaranam };
            if let Some(o) = ln.strip_prefix('§') {
                let en = en_uru(o, vari)?;
                let a = nool
                    .athikarangal
                    .last_mut()
                    .ok_or(amaippu("‖ அதிகாரம் இன்றி ஓத்து"))?;
                a.othukkal.push(Othu {
                    en,
                    nootpakkal: Vec::new(),
                });
                continue;
            }
            let (tag, body) = ln.split_once('\t').ok_or(amaippu("தத்தல் (tab) இல்லை"))?;
            let othu = nool
                .athikarangal
                .last_mut()
                .and_then(|a| a.othukkal.last_mut())
                .ok_or(amaippu("§ ஓத்து இன்றி நூற்பா"))?;
            if !tag.is_empty() {
                othu.nootpakkal.push(Nootpa {
                    en: en_uru(tag, vari)?,
                    adigal: Vec::new(),
                });
            }
            let nootpa = othu
                .nootpakkal
                .last_mut()
                .ok_or(amaippu("நூற்பா எண் இன்றி அடி"))?;
            let mut seergal = Vec::new();
            for t in body.split(' ') {
                let (t, niruththam) = match t.chars().last() {
                    Some(c @ ('?' | ',' | '.')) => (&t[..t.len() - 1], Some(c)),
                    _ => (t, None),
                };
                let inaippu = t.ends_with('‿');
                let t = t.trim_end_matches('‿');
                seergal.push(Seer {
                    alagugal: seer_pirippu(t, vari)?,
                    inaippu,
                    niruththam,
                });
            }
            nootpa.adigal.push(Adi { seergal });
        }
        Ok(nool)
    }

    /// கோப்பிலிருந்து.
    pub fn kooppu(path: impl AsRef<Path>) -> Mudivu<Self> {
        let p = path.as_ref();
        let s = std::fs::read_to_string(p)
            .map_err(|e| Pizhai::Kooppu(format!("{}: {e}", p.display())))?;
        Self::padi(&s)
    }

    /// எல்லா நூற்பாக்களும் (அதிகாரம், ஓத்து, நூற்பா) வரிசையில்.
    pub fn nootpakkal(&self) -> impl Iterator<Item = (&Athikaram, &Othu, &Nootpa)> + '_ {
        self.athikarangal.iter().flat_map(|a| {
            a.othukkal
                .iter()
                .flat_map(move |o| o.nootpakkal.iter().map(move |n| (a, o, n)))
        })
    }

    pub fn alagugal(&self) -> impl Iterator<Item = Alagu> + '_ {
        self.nootpakkal().flat_map(|(_, _, n)| n.alagugal())
    }

    /// ஓலைப் பதிப்போடு இணைத்தல்: ஒவ்வொரு நூற்பாவும் தொடங்கும் (ஓலை, வரி).
    /// அலகு வரிசையோ நூற்பா எண்ணோ வேறுபட்டால் பிழை.
    pub fn olai_idam(&self, olai: &OlaiPathippu) -> Mudivu<Vec<(usize, usize)>> {
        let on = olai.nootpakkal()?;
        let mn: Vec<_> = self.nootpakkal().collect();
        if on.len() != mn.len() {
            return Err(Pizhai::Amaippu {
                vari: 0,
                kaaranam: "ஓலை / மூலநூல் நூற்பா எண்ணிக்கை வேறு",
            });
        }
        on.iter()
            .zip(&mn)
            .map(|(o, (a, _, n))| {
                if o.athikaram != a.en
                    || o.en != n.en
                    || !o.alagugal.iter().copied().eq(n.alagugal())
                {
                    Err(Pizhai::Amaippu {
                        vari: 0,
                        kaaranam: "ஓலை / மூலநூல் நூற்பா பொருந்தவில்லை",
                    })
                } else {
                    Ok(o.thodakkam)
                }
            })
            .collect()
    }
}
