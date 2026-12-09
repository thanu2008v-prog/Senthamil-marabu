//! இயக்க: cargo run --release -- [veliyeedu அடைவு] [ஓலை எண்]
//! ஓலை எண் கொடுத்தால் அந்த ஓலையைக் கற்பனைக் குறியிலும் தமிழ்ப் பிரதியிலும் காட்டும்.
//!
//! cargo run --release -- maatru <மூலநூல் கோப்பு> <வெளியீட்டு அடைவு>
//!   Σ' உரை, தமிழ்ப் பிரதி (`_tamil.txt`) அல்லது இரும (`.bin`) — எதைக் கொடுத்தாலும் படித்து,
//!   மூன்று வடிவத்தையும் (`<பெயர்>.txt`, `<பெயர்>_tamil.txt`, `<பெயர்>.bin`) எழுதும்.

use std::path::PathBuf;

use olaichuvadi::{AdiVagai, Alagu, Nool, OlaiPathippu};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1).peekable();
    if args.peek().map(String::as_str) == Some("maatru") {
        args.next();
        let src = PathBuf::from(args.next().ok_or("மூலநூல் கோப்பு தேவை")?);
        let out = PathBuf::from(args.next().ok_or("வெளியீட்டு அடைவு தேவை")?);
        return maatru(&src, &out);
    }
    let dir = args
        .next()
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../veliyeedu"));
    let olai = OlaiPathippu::kooppu(dir.join("karpanai_nool_olai.txt"))?;
    let nool = Nool::kooppu(dir.join("karpanai_moolanool.txt"))?;
    let idam = nool.olai_idam(&olai)?;

    if let Some(n) = args.next() {
        let n: usize = n.parse()?;
        let o = olai.olaigal.get(n.wrapping_sub(1)).ok_or("அந்த ஓலை இல்லை")?;
        println!(
            "ஓலை {n} ({} வரி)\n{}\n\n{}",
            o.varigal.len(),
            o.urai(),
            o.tamil()
        );
        return Ok(());
    }

    let mut adi = std::collections::BTreeMap::<AdiVagai, usize>::new();
    let (mut seer, mut maathirai) = (0, 0.0);
    for (_, _, n) in nool.nootpakkal() {
        seer += n.seer_ennikkai();
        maathirai += n.maathirai();
        for a in &n.adigal {
            *adi.entry(a.vagai().ok_or("அடி அளவு 20-க்கு மேல்")?)
                .or_default() += 1;
        }
    }
    let us: Vec<Alagu> = nool.alagugal().collect();
    println!("கற்பனை நூல் — ஓலைச்சுவடி (Rust)");
    println!(
        "ஓலை {} | நூற்பா {} | அடி {} | சீர் {seer} | அலகு {} | மாத்திரை {maathirai}",
        olai.olaigal.len(),
        idam.len(),
        adi.values().sum::<usize>(),
        us.len()
    );
    for a in &nool.athikarangal {
        let ns: Vec<_> = a.othukkal.iter().flat_map(|o| &o.nootpakkal).collect();
        let first = idam
            .iter()
            .zip(nool.nootpakkal())
            .find(|(_, (x, _, _))| x.en == a.en)
            .unwrap()
            .0;
        println!(
            "  ‖{}‖ ஓத்து {} · நூற்பா {} · முதல் ஓலை {}",
            olaichuvadi::en::uru(a.en),
            a.othukkal.len(),
            ns.len(),
            first.0
        );
    }
    for (v, c) in adi {
        println!("  {} {c}", v.peyar());
    }
    println!("ஓலைப் பதிப்பு ↔ மூலநூல்: அலகு வரிசை ஒன்றே ({})", us.len());
    Ok(())
}

/// எந்த வடிவத்திலிருந்தும் மூன்று வடிவமும்.
fn maatru(src: &std::path::Path, out: &std::path::Path) -> Result<(), Box<dyn std::error::Error>> {
    let name = src
        .file_name()
        .and_then(|n| n.to_str())
        .ok_or("கோப்புப் பெயர்")?;
    let (stem, nool) = if let Some(s) = name.strip_suffix(".bin") {
        (s, Nool::irumam_padi(&std::fs::read(src)?)?)
    } else if let Some(s) = name.strip_suffix("_tamil.txt") {
        (s, Nool::tamil_padi(&std::fs::read_to_string(src)?)?)
    } else {
        (
            name.trim_end_matches(".txt"),
            Nool::padi(&std::fs::read_to_string(src)?)?,
        )
    };
    std::fs::create_dir_all(out)?;
    let (s, t, b) = (nool.urai(), nool.tamil_urai(), nool.irumam());
    // விதி மாறாமை: மூன்றும் ஒரே நூலுக்கு மீள்கின்றன
    assert_eq!(Nool::padi(&s)?, nool);
    assert_eq!(Nool::tamil_padi(&t)?, nool);
    assert_eq!(Nool::irumam_padi(&b)?, nool);
    std::fs::write(out.join(format!("{stem}.txt")), &s)?;
    std::fs::write(out.join(format!("{stem}_tamil.txt")), &t)?;
    std::fs::write(out.join(format!("{stem}.bin")), &b)?;
    let n = nool.nootpakkal().count();
    println!(
        "{stem}: நூற்பா {n} | அலகு {} | Σ' {} பைட் | தமிழ் {} பைட் | இரும {} பைட்",
        nool.alagugal().count(),
        s.len(),
        t.len(),
        b.len()
    );
    Ok(())
}
