//! குறிப் பிரிப்பு — `olai_pathippu.odecode` / `karpanai_amaippu.decode` இணை.
//! ஓலையில் சொல் இடைவெளி இல்லை; பிரிப்பு ஒரே வழி (y பின் x சொல்லுள் வாராது → yᵢxⱼ ஒரே அலகு).

use crate::alagu::{Alagu, BREVE, DOT};
use crate::{Mudivu, Pizhai, en};

/// ஓலை உரையின் ஒரு குறி: எழுத்து அலகு, அல்லது நூற்பா ஈற்று எண் `|εₙ|`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Kuri {
    Alagu(Alagu),
    En(u32),
}

struct Padi<'a> {
    s: &'a str,
    p: usize,
}

impl<'a> Padi<'a> {
    fn adutha(&self) -> Option<char> {
        self.s[self.p..].chars().next()
    }
    fn edu(&mut self, c: char) -> bool {
        if self.adutha() == Some(c) {
            self.p += c.len_utf8();
            true
        } else {
            false
        }
    }
    fn en(&mut self) -> Option<u8> {
        let mut v: u32 = 0;
        let mut n = 0;
        while let Some(c) = self.adutha() {
            let Some(d) = (c as u32).checked_sub('₀' as u32).filter(|d| *d < 10) else {
                break;
            };
            v = v * 10 + d;
            n += 1;
            self.p += c.len_utf8();
        }
        (n > 0 && v <= 99).then_some(v as u8)
    }
    fn pizhai(&self, vari: usize) -> Pizhai {
        Pizhai::AriyaaKuri {
            vari,
            meethi: self.s[self.p..].to_string(),
        }
    }
}

/// ஒரு குறி. `olai` = true எனில் தனி மெய் புள்ளியோடு (ẏ) மட்டும்; புள்ளியில்லா y உயிரோடு மட்டும்.
fn oru_kuri(r: &mut Padi, olai: bool) -> Option<Kuri> {
    let start = r.p;
    let k = (|| {
        if r.edu('∴') {
            return Some(Kuri::Alagu(Alagu::Aaytham));
        }
        if r.edu('|') {
            let rest = &r.s[r.p..];
            let end = rest.find('|')?;
            let v = en::mathi(&rest[..end])?;
            r.p += end + 1;
            return Some(Kuri::En(v));
        }
        if r.edu('x') {
            return Some(Kuri::Alagu(Alagu::Uyir(r.en()?)));
        }
        // முன்கூட்டிய ẏ (U+1E8F) — வேறு எழுதிகள் இயல்பாக்கினால்
        if olai && r.edu('\u{1E8F}') {
            return Some(Kuri::Alagu(Alagu::Mei(r.en()?)));
        }
        if !r.edu('y') {
            return None;
        }
        if r.edu(BREVE) {
            return (r.en()? == 11).then_some(Kuri::Alagu(Alagu::MagaraKurukkam));
        }
        if olai && r.edu(DOT) {
            return Some(Kuri::Alagu(Alagu::Mei(r.en()?)));
        }
        let i = r.en()?;
        if r.edu('x') {
            let saarbu = r.edu(BREVE);
            let j = r.en()?;
            return Some(Kuri::Alagu(if saarbu {
                Alagu::Saarbu(i, j)
            } else {
                Alagu::UyirMei(i, j)
            }));
        }
        // ஓலையில் புள்ளியில்லா y எப்போதும் உயிரோடு (எழு. 17, 18)
        (!olai).then_some(Kuri::Alagu(Alagu::Mei(i)))
    })();
    match k {
        Some(Kuri::Alagu(a)) if !a.sariyaa() => None,
        None => {
            r.p = start;
            None
        }
        k => k,
    }
}

fn pirippu(s: &str, olai: bool, vari: usize) -> Mudivu<Vec<Kuri>> {
    let mut r = Padi { s, p: 0 };
    let mut out = Vec::new();
    while r.p < s.len() {
        match oru_kuri(&mut r, olai) {
            Some(k) => out.push(k),
            None => return Err(r.pizhai(vari)),
        }
    }
    Ok(out)
}

/// ஓலை வரியைக் குறிகளாகப் பிரித்தல் (எஞ்சல் இருந்தால் பிழை).
pub fn olai_pirippu(vari: &str) -> Mudivu<Vec<Kuri>> {
    pirippu(vari, true, 0)
}

pub(crate) fn olai_pirippu_at(vari: &str, en: usize) -> Mudivu<Vec<Kuri>> {
    pirippu(vari, true, en)
}

/// மூலநூல் சீரை அலகுகளாகப் பிரித்தல் (`K.decode`).
pub fn seer_pirippu(seer: &str, vari: usize) -> Mudivu<Vec<Alagu>> {
    pirippu(seer, false, vari)?
        .into_iter()
        .map(|k| match k {
            Kuri::Alagu(a) => Ok(a),
            Kuri::En(_) => Err(Pizhai::Amaippu {
                vari,
                kaaranam: "சீருக்குள் எண் உரு",
            }),
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn olai_vs_moolam() {
        // மூலநூலில் y₈y₂x₈ = மெய் + உயிர்மெய்; ஓலையில் அதே ẏ₈y₂x₈
        assert_eq!(
            seer_pirippu("y₈y₂x₈", 1).unwrap(),
            vec![Alagu::Mei(8), Alagu::UyirMei(2, 8)]
        );
        assert_eq!(
            olai_pirippu("ẏ₈y₂x₈").unwrap(),
            vec![
                Kuri::Alagu(Alagu::Mei(8)),
                Kuri::Alagu(Alagu::UyirMei(2, 8))
            ]
        );
        assert!(olai_pirippu("y₈y₂x₈").is_err());
        assert!(olai_pirippu("x₁ x₂").is_err());
        assert!(olai_pirippu("y₁₉x₁").is_err());
    }
}
