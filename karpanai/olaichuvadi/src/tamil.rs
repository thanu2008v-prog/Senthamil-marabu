//! தமிழ் எழுத்துப் பிரதி — `tamil_moolanool.py` இணை (பைட்டுக்குப் பைட் ஒன்று).
//! Σ' அலகு → தமிழ் எழுத்து; சார்பு (x̆, y̆₁₁) → அதே எழுத்து + U+0306; எண் → ௧…௯ ௰ ௱ ௲.
//! மீள்தல் முழுமையானது: தமிழ் → [`Nool`] → Σ' உரை = மூல உரை (விதி மாறாமை).

use crate::alagu::BREVE;
use crate::nool::{Adi, Athikaram, Nool, Nootpa, Othu, Seer};
use crate::{Alagu, Mudivu, Pizhai};

const XA: [char; 12] = ['அ', 'ஆ', 'இ', 'ஈ', 'எ', 'ஏ', 'ஐ', 'உ', 'ஊ', 'ஒ', 'ஓ', 'ஔ'];
const SIGN: [Option<char>; 12] = [
    None,
    Some('ா'),
    Some('ி'),
    Some('ீ'),
    Some('ெ'),
    Some('ே'),
    Some('ை'),
    Some('ு'),
    Some('ூ'),
    Some('ொ'),
    Some('ோ'),
    Some('ௌ'),
];
const YA: [char; 18] = [
    'க', 'ச', 'ட', 'த', 'ப', 'ற', 'ங', 'ஞ', 'ண', 'ந', 'ம', 'ன', 'ய', 'ர', 'ல', 'வ', 'ழ', 'ள',
];
const PULLI: char = '்';
const TD: [char; 9] = ['௧', '௨', '௩', '௪', '௫', '௬', '௭', '௮', '௯'];

/// எண் → மரபுத் தமிழ் எண் (1 ≤ n < 1000; பெருக்கி 1 எழுதப்படாது).
pub fn tamil_en(n: u32) -> String {
    let (h, r) = (n / 100, n % 100);
    let (t, u) = (r / 10, r % 10);
    let mut s = String::new();
    for (d, b) in [(h, '௱'), (t, '௰')] {
        if d > 1 {
            s.push(TD[d as usize - 1]);
        }
        if d > 0 {
            s.push(b);
        }
    }
    if u > 0 {
        s.push(TD[u as usize - 1]);
    }
    s
}

/// மரபுத் தமிழ் எண் → எண்.
pub fn tamil_en_mathi(s: &str) -> Option<u32> {
    let (mut tot, mut k) = (0u32, None);
    for c in s.chars() {
        if let Some(d) = TD.iter().position(|&x| x == c) {
            k = Some(d as u32 + 1);
        } else {
            let b = match c {
                '௰' => 10,
                '௱' => 100,
                '௲' => 1000,
                _ => return None,
            };
            tot += k.take().unwrap_or(1) * b;
        }
    }
    let v = tot + k.unwrap_or(0);
    (v > 0).then_some(v)
}

impl Alagu {
    /// தமிழ்ப் பிரதி எழுத்து — சார்பு எனில் ˘ (U+0306) சேர்த்து (மீளக்கூடியது).
    pub fn tamil_prathi(self) -> String {
        let mut s = self.tamil();
        if matches!(self, Alagu::Saarbu(..) | Alagu::MagaraKurukkam) {
            s.push(BREVE);
        }
        s
    }
}

/// தமிழ் எழுத்துச் சரம் → அலகுகள் (ஒரே வழி).
pub fn tamil_alagugal(s: &str, vari: usize) -> Mudivu<Vec<Alagu>> {
    let cs: Vec<char> = s.chars().collect();
    let err = |p: usize| Pizhai::AriyaaKuri {
        vari,
        meethi: cs[p..].iter().collect(),
    };
    let (mut out, mut p) = (Vec::new(), 0);
    while p < cs.len() {
        let c = cs[p];
        let start = p;
        let a = if let Some(i) = YA.iter().position(|&y| y == c) {
            let i = i as u8 + 1;
            p += 1;
            if cs.get(p) == Some(&PULLI) {
                p += 1;
                if cs.get(p) == Some(&BREVE) {
                    p += 1;
                    if i != 11 {
                        return Err(err(start));
                    }
                    Alagu::MagaraKurukkam
                } else {
                    Alagu::Mei(i)
                }
            } else {
                let j = match cs
                    .get(p)
                    .and_then(|n| SIGN.iter().position(|s| *s == Some(*n)))
                {
                    Some(j) => {
                        p += 1;
                        j as u8 + 1
                    }
                    None => 1,
                };
                if cs.get(p) == Some(&BREVE) {
                    p += 1;
                    Alagu::Saarbu(i, j)
                } else {
                    Alagu::UyirMei(i, j)
                }
            }
        } else if let Some(j) = XA.iter().position(|&x| x == c) {
            p += 1;
            Alagu::Uyir(j as u8 + 1)
        } else if c == 'ஃ' {
            p += 1;
            Alagu::Aaytham
        } else {
            return Err(err(start));
        };
        if !a.sariyaa() {
            return Err(err(start));
        }
        out.push(a);
    }
    Ok(out)
}

/// நூலை உரையாக்கல் — ஒரே அமைப்பு, எழுத்தும் எண்ணும் மட்டும் வேறு.
pub(crate) fn urai(
    nool: &Nool,
    ezhuthu: impl Fn(Alagu) -> String,
    en: impl Fn(u32) -> String,
) -> String {
    let mut blocks = Vec::new();
    for a in &nool.athikarangal {
        let othus: Vec<String> = a
            .othukkal
            .iter()
            .map(|o| {
                let mut lines = vec![format!("§{}", en(o.en))];
                for n in &o.nootpakkal {
                    for (k, adi) in n.adigal.iter().enumerate() {
                        let body: Vec<String> = adi
                            .seergal
                            .iter()
                            .map(|s| {
                                let mut t: String =
                                    s.alagugal.iter().map(|&u| ezhuthu(u)).collect();
                                if s.inaippu {
                                    t.push('‿');
                                }
                                if let Some(m) = s.niruththam {
                                    t.push(m);
                                }
                                t
                            })
                            .collect();
                        let tag = if k == 0 { en(n.en) } else { String::new() };
                        lines.push(format!("{tag}\t{}", body.join(" ")));
                    }
                }
                lines.join("\n")
            })
            .collect();
        blocks.push(format!("‖{}‖\n\n{}", en(a.en), othus.join("\n\n")));
    }
    blocks.join("\n\n") + "\n"
}

impl Nool {
    /// Σ' மூலநூல் உரை (மூலக் கோப்போடு எழுத்துக்கு எழுத்து ஒன்று).
    pub fn urai(&self) -> String {
        urai(self, Alagu::kuri, crate::en::uru)
    }

    /// தமிழ் எழுத்துப் பிரதி.
    pub fn tamil_urai(&self) -> String {
        urai(self, Alagu::tamil_prathi, tamil_en)
    }

    /// தமிழ்ப் பிரதியைப் படித்தல்.
    pub fn tamil_padi(text: &str) -> Mudivu<Self> {
        let mut nool = Nool::default();
        for (k, ln) in text.split('\n').enumerate() {
            let vari = k + 1;
            if ln.trim().is_empty() {
                continue;
            }
            let en = |s: &str| tamil_en_mathi(s).ok_or_else(|| Pizhai::ThavaranaEn(s.to_string()));
            let amaippu = |kaaranam| Pizhai::Amaippu { vari, kaaranam };
            if let Some(a) = ln.strip_prefix('‖') {
                nool.athikarangal.push(Athikaram {
                    en: en(a.trim_end_matches('‖'))?,
                    othukkal: vec![],
                });
                continue;
            }
            if let Some(o) = ln.strip_prefix('§') {
                let en = en(o)?;
                let a = nool
                    .athikarangal
                    .last_mut()
                    .ok_or(amaippu("‖ அதிகாரம் இன்றி ஓத்து"))?;
                a.othukkal.push(Othu {
                    en,
                    nootpakkal: vec![],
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
                    en: en(tag)?,
                    adigal: vec![],
                });
            }
            let n = othu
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
                seergal.push(Seer {
                    alagugal: tamil_alagugal(t.trim_end_matches('‿'), vari)?,
                    inaippu,
                    niruththam,
                });
            }
            n.adigal.push(Adi { seergal });
        }
        Ok(nool)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn en_iru_vazhi() {
        for n in 1..1000 {
            assert_eq!(tamil_en_mathi(&tamil_en(n)), Some(n));
        }
        assert_eq!(tamil_en(656), "௬௱௫௰௬");
        assert_eq!(tamil_en(11), "௰௧");
    }

    #[test]
    fn ezhuthu_iru_vazhi() {
        let us = [
            Alagu::Uyir(12),
            Alagu::Mei(3),
            Alagu::UyirMei(1, 1),
            Alagu::Saarbu(1, 8),
            Alagu::Saarbu(11, 3),
            Alagu::MagaraKurukkam,
            Alagu::Aaytham,
            Alagu::UyirMei(18, 12),
        ];
        let s: String = us.iter().map(|u| u.tamil_prathi()).collect();
        assert_eq!(tamil_alagugal(&s, 0).unwrap(), us);
        assert!(tamil_alagugal("ச்\u{306}", 0).is_err()); // மகரம் மட்டுமே குறுகும்
    }
}
