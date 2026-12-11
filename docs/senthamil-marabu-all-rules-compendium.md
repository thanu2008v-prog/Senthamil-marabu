# Senthamil-marabu: Universal AI &amp; Translation Rules Compendium

**Author:** Thanushanthan Varnakulasingam (ORCID `0009-0005-4309-7476`)  
**Zenodo Concept DOI:** `10.5281/zenodo.24011590`  
**License:** CC BY-NC 4.0 for research data; MIT / CC BY-NC 4.0 for engine integration code.

## Meta-rules

- Tolkappiyam distinguishes primary and derivative works, and prescribes four derivation modes: தொகுத்தல், விரித்தல், தொகைவிரி, and மொழிபெயர்த்து அதர்ப்பட யாத்தல்.
- Marapiyal provides 32 Utti reasoning/structure patterns and 10 Citaivu defects for quality gates.
- Formal grammars use regular, context-free, context-sensitive, and Turing-complete layers according to the required analysis depth.

## Tolkappiyam 27-Iyal coverage

The v6 engine covers all 27 canonical Iyal entries:

- Ezhuttatikaram: 9 Iyal
- Collatikaram: 9 Iyal
- Porulatikaram: 9 Iyal

Machine-readable coverage is checked with `BookGapDetector.audit_27_iyals_coverage()`.

## Universal translation

`UniversalTranslator` combines source/target language profiles, domain rules, and the Tolkappiyam pivot:

- Mirror or preserve SVO/SOV constituent branching
- Map prepositions and roles to the 8 Vetrumai system
- Apply Iravin Kilavi register selection
- Run 10-Citaivu quality gates
- Normalize Tamil orthography and classical numerals

## Programming and AI integration

The package includes Tolkappiyam-oriented bridges for Tamil, English, Python, Rust, Swift, Q#, CUDA, poetry CFG, external machine translation, browser linting, and a unified CLI.
