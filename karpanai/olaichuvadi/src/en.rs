//! கற்பனை எண் உரு — ε₁…ε₉, Π (10), Ν (100), Α (1000); ⊕ கூட்டல், · பெருக்கல் (எழு. 471).
//! ஓலையிலும் மூலநூலிலும் இடைவெளி இன்றி: `Ν·ε₆⊕Π·ε₅⊕ε₆` = 656.

use crate::alagu::keezh;

/// எண் → எண் உரு (இடைவெளி இன்றி). 1 ≤ n < 100000 (இந்நூலுக்கு 656 வரை போதும்).
pub fn uru(n: u32) -> String {
    if n == 100_000 {
        return "Ν·Α".into();
    }
    let (a, r) = (n / 1000, n % 1000);
    let (h, r) = (r / 100, r % 100);
    let (t, u) = (r / 10, r % 10);
    let mut parts: Vec<String> = Vec::new();
    if a > 0 {
        let inner = uru(a);
        parts.push(match (a, inner.contains('⊕')) {
            (1, _) => "Α".into(),
            (_, true) => format!("Α·({inner})"),
            _ => format!("Α·{inner}"),
        });
    }
    for (d, b) in [(h, 'Ν'), (t, 'Π')] {
        if d == 1 {
            parts.push(b.to_string());
        } else if d > 1 {
            let mut s = format!("{b}·ε");
            keezh(d, &mut s);
            parts.push(s);
        }
    }
    if u > 0 {
        let mut s = "ε".to_string();
        keezh(u, &mut s);
        parts.push(s);
    }
    parts.join("⊕")
}

fn keezh_mathi(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    s.chars().try_fold(0u32, |acc, c| {
        let d = (c as u32).checked_sub('₀' as u32).filter(|d| *d < 10)?;
        Some(acc * 10 + d)
    })
}

/// எண் உரு → எண். `|…|` சுற்று இருந்தாலும் ஏற்கும்.
pub fn mathi(uru: &str) -> Option<u32> {
    let s = uru.trim_matches('|');
    if s == "Ν·Α" {
        return Some(100_000);
    }
    let mut tot = 0u32;
    let mut depth = 0i32;
    let mut start = 0;
    let mut parts = Vec::new();
    for (i, c) in s.char_indices() {
        match c {
            '(' => depth += 1,
            ')' => depth -= 1,
            '⊕' if depth == 0 => {
                parts.push(&s[start..i]);
                start = i + c.len_utf8();
            }
            _ => {}
        }
    }
    parts.push(&s[start..]);
    for p in parts {
        if let Some(d) = p.strip_prefix('ε') {
            tot += keezh_mathi(d).filter(|d| (1..=9).contains(d))?;
            continue;
        }
        let mut it = p.chars();
        let base = match it.next()? {
            'Α' => 1000,
            'Ν' => 100,
            'Π' => 10,
            _ => return None,
        };
        let rest = it.as_str();
        let k = match rest.strip_prefix('·') {
            None if rest.is_empty() => 1,
            None => return None,
            Some(k) => {
                let k = k
                    .strip_prefix('(')
                    .and_then(|k| k.strip_suffix(')'))
                    .unwrap_or(k);
                mathi(k)?
            }
        };
        tot += base * k;
    }
    (tot > 0).then_some(tot)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn iru_vazhi() {
        for n in 1..=5000 {
            assert_eq!(mathi(&uru(n)), Some(n), "{n} → {}", uru(n));
        }
        assert_eq!(uru(656), "Ν·ε₆⊕Π·ε₅⊕ε₆");
        assert_eq!(uru(11), "Π⊕ε₁");
        assert_eq!(mathi("|Π·ε₂⊕ε₁|"), Some(21));
        assert_eq!(mathi("ε₀"), None);
    }
}
