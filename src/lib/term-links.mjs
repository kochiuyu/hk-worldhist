/**
 * Match only the phrases selected by the lesson author. Keep prose as text
 * so that translations can change word order without embedding HTML.
 * @param {import('./types').StudySection} section
 * @param {import('./types').Locale} locale
 */
export function linkTerms(section, locale) {
  const remaining = new Map(Object.entries(section.terms));
  const paragraphs = section.body.map((paragraph) => {
    const text = paragraph[locale];
    const matches = [];
    for (const [id, phrase] of remaining) {
      if (!phrase) throw new Error(`Missing label for ${id} in ${section.id}`);
      const label = phrase[locale];
      const start = text.indexOf(label);
      if (start < 0) continue;
      matches.push({ id, label, start });
      remaining.delete(id);
    }

    const parts = [];
    let cursor = 0;
    for (const { id, label, start } of matches.sort((a, b) => a.start - b.start)) {
      if (start < cursor) throw new Error(`Overlapping term ${id} in ${section.id} (${locale})`);
      if (start > cursor) parts.push({ id: null, text: text.slice(cursor, start) });
      parts.push({ id, text: label });
      cursor = start + label.length;
    }
    if (cursor < text.length) parts.push({ id: null, text: text.slice(cursor) });
    return parts;
  });
  if (remaining.size) {
    throw new Error(`Missing terms in ${section.id} (${locale}): ${[...remaining.keys()].join(', ')}`);
  }
  return paragraphs;
}
