//! `karpanai/veliyeedu/` கோப்புகளை மட்டும் படித்து — `olai_pathippu.py`, `olai_sothanai.py`,
//! `moolanool_sothanai.py`, `nool_amaippu.py` சோதனைகளின் Rust இணை.

use std::collections::BTreeMap;
use std::path::PathBuf;

use olaichuvadi::kuri::Kuri;
use olaichuvadi::{ATHIKARA_NOOTPA, Alagu, Nool, OLAI_VARI, OlaiPathippu, VARI_ALAVU, en};

fn veliyeedu(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../veliyeedu")
        .join(name)
}
fn olai() -> OlaiPathippu {
    OlaiPathippu::kooppu(veliyeedu("karpanai_nool_olai.txt")).unwrap()
}
fn nool() -> Nool {
    Nool::kooppu(veliyeedu("karpanai_moolanool.txt")).unwrap()
}

#[test]
fn olai_232_mulumaiyaaga_pirikirathu() {
    let raw = std::fs::read_to_string(veliyeedu("karpanai_nool_olai.txt")).unwrap();
    let o = olai();
    assert_eq!(o.olaigal.len(), 232);
    // மீளுருவாக்கம் எழுத்துக்கு எழுத்து ஒன்று — பிரிப்பு ஒரே வழி, எஞ்சல் 0
    assert_eq!(o.urai(), raw.trim_end_matches('\n'));
}

#[test]
fn olai_vari_alavu() {
    let o = olai();
    for ol in &o.olaigal {
        assert!(ol.varigal.len() <= OLAI_VARI, "ஓலை {}", ol.en);
        for v in &ol.varigal {
            assert!(v.len() <= VARI_ALAVU, "ஓலை {}", ol.en);
        }
    }
    // அதிகாரம் புது ஓலையில்: ε₁ உடைய நூற்பா ஓலையின் முதல் வரியில் தொடங்கும்
    for n in o.nootpakkal().unwrap().iter().filter(|n| n.en == 1) {
        assert_eq!(n.thodakkam.1, 1);
    }
}

#[test]
fn nootpa_en_varisai() {
    let ns = olai().nootpakkal().unwrap();
    assert_eq!(ns.len(), 1602);
    let mut i = 0;
    for (a, &c) in ATHIKARA_NOOTPA.iter().enumerate() {
        for e in 1..=c {
            assert_eq!((ns[i].athikaram, ns[i].en), (a as u32 + 1, e));
            i += 1;
        }
    }
}

#[test]
fn olai_ulloor_vidhigal() {
    let u: Vec<Alagu> = olai().alagugal().collect();
    for (p, a) in u.iter().enumerate() {
        match *a {
            // மகரக் குறுக்கம்: ன் பின் (52) அல்லது வ முன் (330)
            Alagu::MagaraKurukkam => assert!(
                (p > 0 && u[p - 1] == Alagu::Mei(12))
                    || matches!(
                        u.get(p + 1),
                        Some(Alagu::Mei(16) | Alagu::UyirMei(16, _) | Alagu::Saarbu(16, _))
                    )
            ),
            // சார்பு: குற்றியலுகரம் வல்லினத்தில் (36); குற்றியலிகரம் மியா-வில் (34)
            Alagu::Saarbu(i, 8) => assert!((1..=6).contains(&i)),
            Alagu::Saarbu(i, j) => {
                assert!((i, j) == (11, 3) && u.get(p + 1) == Some(&Alagu::UyirMei(13, 2)))
            }
            _ => {}
        }
    }
}

#[test]
fn moolanool_amaippu() {
    let n = nool();
    assert_eq!(n.athikarangal.len(), 3);
    for (a, &c) in n.athikarangal.iter().zip(&ATHIKARA_NOOTPA) {
        assert_eq!(a.othukkal.len(), 9);
        let ens: Vec<u32> = a
            .othukkal
            .iter()
            .flat_map(|o| o.nootpakkal.iter().map(|n| n.en))
            .collect();
        assert_eq!(ens, (1..=c).collect::<Vec<_>>());
    }
    // '.' ஒவ்வொரு நூற்பாவின் இறுதிச் சீரில் மட்டும் (பொருள். 471)
    let mut dots = 0;
    for (_, _, nt) in n.nootpakkal() {
        assert_eq!(
            nt.adigal.last().unwrap().seergal.last().unwrap().niruththam,
            Some('.')
        );
        dots += nt
            .adigal
            .iter()
            .flat_map(|a| &a.seergal)
            .filter(|s| s.niruththam == Some('.'))
            .count();
        for adi in &nt.adigal {
            assert!(adi.vagai().is_some());
        }
        assert!(
            !nt.adigal.last().unwrap().seergal.last().unwrap().inaippu,
            "‿ நூற்பாவுக்குள் முடிகிறது"
        );
    }
    assert_eq!(dots, 1602);
}

#[test]
fn olai_moolanool_inaippu() {
    let (o, n) = (olai(), nool());
    assert!(o.alagugal().eq(n.alagugal()));
    let idam = n.olai_idam(&o).unwrap();
    assert_eq!(idam.len(), 1602);
    assert_eq!(idam[0], (1, 1));
}

/// `karpanai_nool_amaippu.json` (Python `nool_amaippu.py` வெளியீடு) — ஓத்துதோறும் ஒவ்வொரு எண்ணும் ஒன்று.
#[test]
fn nool_amaippu_json_udan_oppeedu() {
    let (o, n) = (olai(), nool());
    let idam = n.olai_idam(&o).unwrap();
    let j: serde_json::Value = serde_json::from_str(
        &std::fs::read_to_string(veliyeedu("karpanai_nool_amaippu.json")).unwrap(),
    )
    .unwrap();
    let mut k = 0;
    for a in &n.athikarangal {
        for ot in &a.othukkal {
            let v = &j[en::uru(a.en)][en::uru(ot.en)];
            let ns = &ot.nootpakkal;
            let us: Vec<Alagu> = ns.iter().flat_map(|n| n.alagugal()).collect();
            let cnt = |f: fn(&Alagu) -> bool| us.iter().filter(|a| f(a)).count() as u64;
            assert_eq!(v["எண்ணிக்கை"], ns.len() as u64);
            assert_eq!(
                v["அடி"],
                ns.iter().map(|n| n.adigal.len()).sum::<usize>() as u64
            );
            assert_eq!(
                v["சீர்"],
                ns.iter().map(|n| n.seer_ennikkai()).sum::<usize>() as u64
            );
            assert_eq!(v["அலகு"], us.len() as u64);
            assert_eq!(
                v["மாத்திரை"].as_f64().unwrap(),
                ns.iter().map(|n| n.maathirai()).sum::<f64>()
            );
            assert_eq!(v["∴"], cnt(|a| *a == Alagu::Aaytham));
            assert_eq!(v["x̆"], cnt(|a| matches!(a, Alagu::Saarbu(..))));
            assert_eq!(v["y̆"], cnt(|a| *a == Alagu::MagaraKurukkam));
            assert_eq!(
                v["நூற்பா"],
                format!("{} – {}", en::uru(ns[0].en), en::uru(ns.last().unwrap().en))
            );
            let mut vagai = BTreeMap::new();
            for adi in ns.iter().flat_map(|n| &n.adigal) {
                *vagai
                    .entry(adi.vagai().unwrap().peyar().to_string())
                    .or_insert(0u64) += 1;
            }
            let jv: BTreeMap<String, u64> = v["அடி வகை"]
                .as_object()
                .unwrap()
                .iter()
                .map(|(k, x)| (k.clone(), x.as_u64().unwrap()))
                .collect();
            assert_eq!(vagai, jv);
            let ol: Vec<usize> = idam[k..k + ns.len()].iter().map(|p| p.0).collect();
            k += ns.len();
            let (lo, hi) = (
                *ol.iter().min().unwrap() as u32,
                *ol.iter().max().unwrap() as u32,
            );
            assert_eq!(v["ஓலை"], format!("{} – {}", en::uru(lo), en::uru(hi)));
        }
    }
    assert_eq!(k, 1602);
}

#[test]
fn en_kurigal_ellaam_ezhuthil_illai() {
    // ஓலையில் எண் குறி ஒவ்வொன்றும் நூற்பா ஈற்றில் மட்டும் — நூற்பாக்களின் எண்ணிக்கையே
    let e = olai()
        .kurigal()
        .filter(|k| matches!(k, Kuri::En(_)))
        .count();
    assert_eq!(e, 1602);
}

/// மூலநூல்: Σ' ↔ தமிழ் ↔ இரும — Python `tamil_moolanool.py` வெளியீட்டோடு பைட்டுக்குப் பைட்.
#[test]
fn moolanool_tamil_irumam() {
    for stem in ["karpanai_moolanool", "karpanai_vidhi_moolanool"] {
        let raw = std::fs::read_to_string(veliyeedu(&format!("{stem}.txt"))).unwrap();
        let n = Nool::padi(&raw).unwrap();
        assert_eq!(n.urai(), raw, "{stem}: Σ' மீளுருவாக்கம்");
        let ta = n.tamil_urai();
        assert_eq!(
            ta,
            std::fs::read_to_string(veliyeedu(&format!("{stem}_tamil.txt"))).unwrap(),
            "{stem}: தமிழ் = Python"
        );
        assert_eq!(Nool::tamil_padi(&ta).unwrap(), n, "{stem}: தமிழ் → நூல்");
        let bi = n.irumam();
        assert_eq!(
            bi,
            std::fs::read(veliyeedu(&format!("{stem}.bin"))).unwrap(),
            "{stem}: இரும = Python"
        );
        assert_eq!(Nool::irumam_padi(&bi).unwrap(), n, "{stem}: இரும → நூல்");
        assert!(!ta.contains(['x', 'y', 'ε']));
    }
}
