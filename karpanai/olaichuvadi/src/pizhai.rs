//! பிழை வகைகள்.
use std::fmt;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Pizhai {
    /// அறியாக் குறி — (வரி எண், அந்த இடத்திலிருந்து உரை).
    AriyaaKuri { vari: usize, meethi: String },
    /// எண் உரு சரியில்லை (`|…|` அல்லது `εₙ`).
    ThavaranaEn(String),
    /// மூலநூல் அமைப்பு மீறல் (‖ § இன்றி நூற்பா, தலைப்பின்றி அடி முதலியன).
    Amaippu { vari: usize, kaaranam: &'static str },
    /// கோப்பைப் படிக்க இயலவில்லை.
    Kooppu(String),
}

impl fmt::Display for Pizhai {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Pizhai::AriyaaKuri { vari, meethi } => {
                let m: String = meethi.chars().take(12).collect();
                write!(f, "வரி {vari}: அறியாக் குறி «{m}…»")
            }
            Pizhai::ThavaranaEn(s) => write!(f, "எண் உரு சரியில்லை: {s}"),
            Pizhai::Amaippu { vari, kaaranam } => write!(f, "வரி {vari}: {kaaranam}"),
            Pizhai::Kooppu(s) => write!(f, "கோப்பு: {s}"),
        }
    }
}

impl std::error::Error for Pizhai {}
