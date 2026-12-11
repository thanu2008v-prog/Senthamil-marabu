# Senthamil-marabu v6 Integration Guide

## Python

```python
from senthamil_marabu import UnifiedAIConsole

console = UnifiedAIConsole(sm_instance=sm)
print(console.handle("Rust Ownership"))
print(console.handle("lint: 8 a.m. in the morning"))
print(console.handle("numeral: 653"))
print(console.handle("utrans: fr->ta | literary_poetry | L'amour resembles rain."))
```

## CLI

```bash
python3 -m senthamil_marabu.cli kel "Python PEG"
python3 -m senthamil_marabu.cli inspect "அவன் அங்கு சென்றான்"
python3 -m senthamil_marabu.cli --json kel "Q#"
```

## Browser

Include `karuvi/citaivu_linter.js` and open `karuvi/studio_widget.html`.
