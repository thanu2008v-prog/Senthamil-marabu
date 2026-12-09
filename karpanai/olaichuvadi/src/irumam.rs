//! இரும (binary) வடிவம் — `tamil_moolanool.py` IRUMAM இணை (பைட்டுக்குப் பைட் ஒன்று).
//!
//! `KMN\x01` தலைப்பு, பின் பைட் ஓட்டம்:
//!
//! | பைட் | பொருள் |
//! |---|---|
//! | `0x00–0xD7` | உயிர்மெய் yᵢxⱼ = (i−1)·12 + (j−1) |
//! | `0xD8–0xE3` | உயிர் xⱼ = 0xD8 + j−1 |
//! | `0xE4–0xF5` | மெய் yᵢ = 0xE4 + i−1 |
//! | `0xF6` | ஆய்தம் ∴ |
//! | `0xF7 c` | சார்பு yᵢx̆ⱼ, c = உயிர்மெய்க் குறி |
//! | `0xF8` | மகரக் குறுக்கம் |
//! | `0xF9 f` | சீர் முடிவு; f bit0 = ‿, bit1–2 = நிறுத்தம் (0, `.`, `?`, `,`) |
//! | `0xFA` | புது அடி |
//! | `0xFB h l` | புது நூற்பா, எண் u16 (பெரு முனை) |
//! | `0xFC n` | புது ஓத்து |
//! | `0xFD n` | புது அதிகாரம் |

use crate::nool::{Adi, Athikaram, Nool, Nootpa, Othu, Seer};
use crate::{Alagu, Mudivu, Pizhai};

pub const THALAIPPU: &[u8; 4] = b"KMN\x01";
const MARK: [Option<char>; 4] = [None, Some('.'), Some('?'), Some(',')];

fn uyirmei(i: u8, j: u8) -> u8 {
    (i - 1) * 12 + (j - 1)
}

/// நூல் → இரும பைட்டுகள்.
pub fn ezhuthu(nool: &Nool) -> Vec<u8> {
    let mut b = THALAIPPU.to_vec();
    for a in &nool.athikarangal {
        b.extend([0xFD, a.en as u8]);
        for o in &a.othukkal {
            b.extend([0xFC, o.en as u8]);
            for n in &o.nootpakkal {
                b.push(0xFB);
                b.extend((n.en as u16).to_be_bytes());
                for adi in &n.adigal {
                    b.push(0xFA);
                    for s in &adi.seergal {
                        for &u in &s.alagugal {
                            match u {
                                Alagu::UyirMei(i, j) => b.push(uyirmei(i, j)),
                                Alagu::Uyir(j) => b.push(0xD8 + j - 1),
                                Alagu::Mei(i) => b.push(0xE4 + i - 1),
                                Alagu::Aaytham => b.push(0xF6),
                                Alagu::Saarbu(i, j) => b.extend([0xF7, uyirmei(i, j)]),
                                Alagu::MagaraKurukkam => b.push(0xF8),
                            }
                        }
                        let m = MARK.iter().position(|m| *m == s.niruththam).unwrap() as u8;
                        b.extend([0xF9, s.inaippu as u8 | m << 1]);
                    }
                }
            }
        }
    }
    b
}

/// இரும பைட்டுகள் → நூல்.
pub fn padi(b: &[u8]) -> Mudivu<Nool> {
    let bad = |p: usize, kaaranam| Pizhai::Amaippu { vari: p, kaaranam };
    if b.get(..4) != Some(THALAIPPU) {
        return Err(bad(0, "இரும தலைப்பு KMN\\x01 இல்லை"));
    }
    let mut nool = Nool::default();
    let mut seer: Vec<Alagu> = Vec::new();
    let mut p = 4;
    let byte = |p: usize| b.get(p).copied().ok_or(bad(p, "இரும ஓட்டம் இடையில் முடிந்தது"));
    let im = |c: u8| (c / 12 + 1, c % 12 + 1);
    macro_rules! nootpa {
        () => {
            nool.athikarangal
                .last_mut()
                .and_then(|a| a.othukkal.last_mut())
                .and_then(|o| o.nootpakkal.last_mut())
                .ok_or(bad(p, "நூற்பா இன்றி அடி / சீர்"))?
        };
    }
    while p < b.len() {
        let c = b[p];
        p += 1;
        match c {
            0x00..=0xD7 => {
                let (i, j) = im(c);
                seer.push(Alagu::UyirMei(i, j))
            }
            0xD8..=0xE3 => seer.push(Alagu::Uyir(c - 0xD7)),
            0xE4..=0xF5 => seer.push(Alagu::Mei(c - 0xE3)),
            0xF6 => seer.push(Alagu::Aaytham),
            0xF7 => {
                let d = byte(p)?;
                p += 1;
                let (i, j) = im(d);
                let a = Alagu::Saarbu(i, j);
                if !a.sariyaa() || d > 0xD7 {
                    return Err(bad(p, "சார்புக் குறி Σ'-இல் இல்லை"));
                }
                seer.push(a)
            }
            0xF8 => seer.push(Alagu::MagaraKurukkam),
            0xF9 => {
                let f = byte(p)?;
                p += 1;
                let n = nootpa!();
                let adi = n.adigal.last_mut().ok_or(bad(p, "அடி இன்றிச் சீர்"))?;
                let m = *MARK.get((f >> 1) as usize).ok_or(bad(p, "நிறுத்தக் குறி"))?;
                adi.seergal.push(Seer {
                    alagugal: std::mem::take(&mut seer),
                    inaippu: f & 1 == 1,
                    niruththam: m,
                });
            }
            0xFA => nootpa!().adigal.push(Adi { seergal: vec![] }),
            0xFB => {
                let en = u16::from_be_bytes([byte(p)?, byte(p + 1)?]) as u32;
                p += 2;
                let o = nool
                    .athikarangal
                    .last_mut()
                    .and_then(|a| a.othukkal.last_mut())
                    .ok_or(bad(p, "ஓத்து இன்றி நூற்பா"))?;
                o.nootpakkal.push(Nootpa { en, adigal: vec![] });
            }
            0xFC => {
                let en = byte(p)? as u32;
                p += 1;
                let a = nool
                    .athikarangal
                    .last_mut()
                    .ok_or(bad(p, "அதிகாரம் இன்றி ஓத்து"))?;
                a.othukkal.push(Othu {
                    en,
                    nootpakkal: vec![],
                });
            }
            0xFD => {
                let en = byte(p)? as u32;
                p += 1;
                nool.athikarangal.push(Athikaram {
                    en,
                    othukkal: vec![],
                });
            }
            _ => return Err(bad(p, "ஒதுக்கப்பட்ட பைட் 0xFE / 0xFF")),
        }
    }
    if !seer.is_empty() {
        return Err(bad(p, "முடியாச் சீர்"));
    }
    Ok(nool)
}

impl Nool {
    /// இரும வடிவம்.
    pub fn irumam(&self) -> Vec<u8> {
        ezhuthu(self)
    }
    /// இரும வடிவத்திலிருந்து.
    pub fn irumam_padi(b: &[u8]) -> Mudivu<Self> {
        padi(b)
    }
}
