//! எழுத்து அலகு — Σ' (261): xⱼ உயிர், yᵢ மெய், yᵢxⱼ உயிர்மெய், ∴ ஆய்தம், சார்பு.
//! `karpanai_amaippu.py`-இன் (t, i, j) மும்மைக்கு நேர் இணை.

use std::fmt;

/// ஓரெழுத்து அலகு. i ∈ 1..=18 (மெய், எழு. 19–21 வரிசை), j ∈ 1..=12 (உயிர், எழு. 85–87 வரிசை).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum Alagu {
    /// xⱼ — உயிர் (`"x"`).
    Uyir(u8),
    /// yᵢ — மெய் (`"y"`); ஓலையில் புள்ளியோடு ẏᵢ (எழு. 15).
    Mei(u8),
    /// yᵢxⱼ — உயிர்மெய் (`"yx"`, எழு. 17, 18).
    UyirMei(u8, u8),
    /// ∴ — ஆய்தம் (`"a"`, எழு. 2).
    Aaytham,
    /// yᵢx̆ⱼ — சார்பு உயிர்மெய் (`"k"`): x̆₃ குற்றியலிகரம் (34, 35), x̆₈ குற்றியலுகரம் (36).
    Saarbu(u8, u8),
    /// y̆₁₁ — மகரக் குறுக்கம் (`"m"`, எழு. 13).
    MagaraKurukkam,
}

/// குறில் உயிர்கள் (எழு. 3): அ இ எ உ ஒ.
pub const KURIL: [u8; 5] = [1, 3, 5, 8, 10];
/// வல்லினம் (எழு. 19): க ச ட த ப ற.
pub const VALLINAM: std::ops::RangeInclusive<u8> = 1..=6;

const SUB: [char; 10] = ['₀', '₁', '₂', '₃', '₄', '₅', '₆', '₇', '₈', '₉'];
pub(crate) const DOT: char = '\u{0307}';
pub(crate) const BREVE: char = '\u{0306}';

pub(crate) fn keezh(n: u32, s: &mut String) {
    for c in n.to_string().chars() {
        s.push(SUB[c.to_digit(10).unwrap() as usize]);
    }
}

impl Alagu {
    /// Python `(t, i, j)` வடிவம் — ஒப்பீட்டுக்கு.
    pub fn moonru(self) -> (&'static str, u8, u8) {
        match self {
            Alagu::Uyir(j) => ("x", 0, j),
            Alagu::Mei(i) => ("y", i, 0),
            Alagu::UyirMei(i, j) => ("yx", i, j),
            Alagu::Aaytham => ("a", 0, 0),
            Alagu::Saarbu(i, j) => ("k", i, j),
            Alagu::MagaraKurukkam => ("m", 11, 0),
        }
    }

    /// Σ'-இல் உள்ளதா (261 = 12 + 18 + 216 + 1 + சார்பு 14)?
    pub fn sariyaa(self) -> bool {
        let m = |i: u8| (1..=18).contains(&i);
        let u = |j: u8| (1..=12).contains(&j);
        match self {
            Alagu::Uyir(j) => u(j),
            Alagu::Mei(i) => m(i),
            Alagu::UyirMei(i, j) => m(i) && u(j),
            Alagu::Aaytham | Alagu::MagaraKurukkam => true,
            Alagu::Saarbu(i, 3) => i == 11 || VALLINAM.contains(&i),
            Alagu::Saarbu(i, 8) => VALLINAM.contains(&i),
            Alagu::Saarbu(..) => false,
        }
    }

    /// உயிர் உடைய அலகா (x, yx, k) — அடி அளவுக்கு எண்ணப்படுவது (பொருள். 351).
    pub fn uyir_udaiyathu(self) -> bool {
        matches!(
            self,
            Alagu::Uyir(_) | Alagu::UyirMei(..) | Alagu::Saarbu(..)
        )
    }

    /// மாத்திரை (எழு. 3, 4, 10–13; ஐ = 2, எழு. 54 வடிவம்).
    pub fn maathirai(self) -> f64 {
        match self {
            Alagu::Mei(_) | Alagu::Aaytham | Alagu::Saarbu(..) => 0.5,
            Alagu::MagaraKurukkam => 0.25,
            Alagu::Uyir(j) | Alagu::UyirMei(_, j) => {
                if KURIL.contains(&j) {
                    1.0
                } else {
                    2.0
                }
            }
        }
    }

    /// மூலநூல் குறி (தனி மெய் புள்ளியின்றி yᵢ).
    pub fn kuri(self) -> String {
        self.ezhuthu(false)
    }

    /// ஓலைக் குறி (தனி மெய் புள்ளியோடு ẏᵢ).
    pub fn olai_kuri(self) -> String {
        self.ezhuthu(true)
    }

    fn ezhuthu(self, pulli: bool) -> String {
        let mut s = String::new();
        match self {
            Alagu::Uyir(j) => {
                s.push('x');
                keezh(j.into(), &mut s);
            }
            Alagu::Mei(i) => {
                s.push('y');
                if pulli {
                    s.push(DOT);
                }
                keezh(i.into(), &mut s);
            }
            Alagu::UyirMei(i, j) | Alagu::Saarbu(i, j) => {
                s.push('y');
                keezh(i.into(), &mut s);
                s.push('x');
                if matches!(self, Alagu::Saarbu(..)) {
                    s.push(BREVE);
                }
                keezh(j.into(), &mut s);
            }
            Alagu::Aaytham => s.push('∴'),
            Alagu::MagaraKurukkam => {
                s.push('y');
                s.push(BREVE);
                s.push_str("₁₁");
            }
        }
        s
    }

    /// தற்காலத் தமிழ் எழுத்து (பிரதி; சார்புக்குத் தனி வரிவடிவம் இல்லை).
    pub fn tamil(self) -> String {
        const XA: [&str; 12] = ["அ", "ஆ", "இ", "ஈ", "எ", "ஏ", "ஐ", "உ", "ஊ", "ஒ", "ஓ", "ஔ"];
        const SIGN: [&str; 12] = ["", "ா", "ி", "ீ", "ெ", "ே", "ை", "ு", "ூ", "ொ", "ோ", "ௌ"];
        const YA: [&str; 18] = [
            "க", "ச", "ட", "த", "ப", "ற", "ங", "ஞ", "ண", "ந", "ம", "ன", "ய", "ர", "ல", "வ", "ழ",
            "ள",
        ];
        match self {
            Alagu::Uyir(j) => XA[j as usize - 1].into(),
            Alagu::Mei(i) => format!("{}்", YA[i as usize - 1]),
            Alagu::MagaraKurukkam => "ம்".into(),
            Alagu::Aaytham => "ஃ".into(),
            Alagu::UyirMei(i, j) | Alagu::Saarbu(i, j) => {
                format!("{}{}", YA[i as usize - 1], SIGN[j as usize - 1])
            }
        }
    }
}

impl fmt::Display for Alagu {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.kuri())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sigma_ennikkai() {
        let mut all = std::collections::HashSet::new();
        for i in 0..=20u8 {
            for j in 0..=14u8 {
                for a in [
                    Alagu::Uyir(j),
                    Alagu::Mei(i),
                    Alagu::UyirMei(i, j),
                    Alagu::Saarbu(i, j),
                ] {
                    if a.sariyaa() {
                        all.insert(a);
                    }
                }
            }
        }
        all.insert(Alagu::Aaytham);
        all.insert(Alagu::MagaraKurukkam);
        assert_eq!(all.len(), 261); // Σ' = 247 + சார்பு 14
    }

    #[test]
    fn kuri_vadivam() {
        assert_eq!(Alagu::Mei(12).olai_kuri(), "y\u{307}₁₂"); // கோப்பில் உள்ள வடிவம்: y + U+0307
        assert_eq!(Alagu::Saarbu(5, 8).kuri(), "y₅x̆₈");
        assert_eq!(Alagu::MagaraKurukkam.kuri(), "y̆₁₁");
        assert_eq!(Alagu::UyirMei(1, 8).tamil(), "கு");
    }
}
