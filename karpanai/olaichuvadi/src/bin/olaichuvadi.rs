//! இயக்க: cargo run --release -- [veliyeedu அடைவு] [ஓலை எண்]
//! ஓலை எண் கொடுத்தால் அந்த ஓலையைக் கற்பனைக் குறியிலும் தமிழ்ப் பிரதியிலும் காட்டும்.

use std::path::PathBuf;

use olaichuvadi::{AdiVagai, Alagu, Nool, OlaiPathippu};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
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
