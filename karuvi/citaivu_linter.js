(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.SenthamilCitaivuLinter = factory();
}(typeof self !== "undefined" ? self : this, function () {
  const CITAVU_CATALOG = {
    C01: { tamil: "கூறியது கூறல்", maxim: "Quantity", ref: "பொருள். மரபியல் 653" },
    C02: { tamil: "மாறுகொளக் கூறல்", maxim: "Quality", ref: "பொருள். மரபியல் 653" },
    C03: { tamil: "குன்றக் கூறல்", maxim: "Quantity", ref: "பொருள். மரபியல் 653" },
    C04: { tamil: "மிகைபடக் கூறல்", maxim: "Quantity", ref: "பொருள். மரபியல் 653" },
    C05: { tamil: "பொருளில கூறல்", maxim: "Quality", ref: "பொருள். மரபியல் 653" },
    C06: { tamil: "மயங்கக் கூறல்", maxim: "Manner", ref: "பொருள். மரபியல் 653" },
    C07: { tamil: "கேட்போர்க்கு இன்னா யாப்பிற்று ஆதல்", maxim: "Manner", ref: "பொருள். மரபியல் 653" },
    C08: { tamil: "பழித்த மொழியான் இழுக்கங் கூறல்", maxim: "Manner", ref: "பொருள். மரபியல் 653" },
    C09: { tamil: "தன்னான் ஒருபொருள் கருதிக் கூறல்", maxim: "Relation", ref: "பொருள். மரபியல் 653" },
    C10: { tamil: "மனங்கொளல் இன்மை", maxim: "Manner", ref: "பொருள். மரபியல் 653" }
  };

  function lintText(text, opts) {
    const minWords = (opts && opts.minWords) || 3;
    const maxWords = (opts && opts.maxSentenceWords) || 60;
    const findings = [];
    if (!text || !text.trim()) {
      findings.push({ code: "C05", tamil_name: CITAVU_CATALOG.C05.tamil, grice_maxim: "Quality",
        severity: "error", message: "வெற்று உரை.", line_no: 1 });
      return findings;
    }
    const seen = new Set();
    text.split(/\r?\n/).map(line => line.trim()).filter(Boolean).forEach((line, index) => {
      const lineNo = index + 1;
      const norm = line.toLowerCase().replace(/\s+/g, " ");
      const words = line.match(/[\w\u0B80-\u0BFF]+/g) || [];
      if (seen.has(norm) && words.length >= 3) findings.push({ code: "C01", tamil_name: CITAVU_CATALOG.C01.tamil,
        severity: "warning", message: `வரி ${lineNo}: ஒரே தொடர் மீண்டும் வருகிறது.`, line_no: lineNo });
      seen.add(norm);
      if (!line.startsWith("#") && words.length > 0 && words.length < minWords) findings.push({
        code: "C03", tamil_name: CITAVU_CATALOG.C03.tamil, severity: "info",
        message: `வரி ${lineNo}: குன்றக் கூறல் சாத்தியம்.`, line_no: lineNo });
      if (words.length > maxWords) findings.push({ code: "C04", tamil_name: CITAVU_CATALOG.C04.tamil,
        severity: "warning", message: `வரி ${lineNo}: மிகைபடக் கூறல்.`, line_no: lineNo });
      if (/\b(a\.m\.|p\.m\.)\s+(in the morning|in the evening|at night)\b/i.test(line)) findings.push({
        code: "C04", tamil_name: CITAVU_CATALOG.C04.tamil, severity: "warning",
        message: `வரி ${lineNo}: நேரக் குறிப்பில் இரட்டிப்பு.`, line_no: lineNo });
      if (/\b(TODO|FIXME|TBD|XXX)\b/.test(line)) findings.push({
        code: "C06", tamil_name: CITAVU_CATALOG.C06.tamil, severity: "error",
        message: `வரி ${lineNo}: முழுமையற்ற குறியீடு.`, line_no: lineNo });
    });
    return findings;
  }
  return { CITAVU_CATALOG, lintText };
}));
