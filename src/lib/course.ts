import { curriculum, topicPath } from './data';
import { papers, studies } from './studies';
import type { GradeId, Locale } from './types';

export const seniorYears = ['s4', 's5', 's6'] as const;
export type SeniorYear = typeof seniorYears[number];
export type Year = GradeId | SeniorYear;
export const years: Year[] = [...curriculum.grades.map(g => g.id), ...seniorYears];
export const yearName = (grade: string, locale: Locale) =>
  locale === 'en' ? grade.toUpperCase() : '中' + '一二三四五六'[Number(grade[1]) - 1];

export const chapters = [
  ...curriculum.topics.map(topic => ({
    id: topic.id, grade: topic.grade, title: topic.name, path: topicPath(topic),
    question: topic.enquiry,
  })),
  ...studies.map(unit => ({
    id: unit.id, grade: unit.grade, title: unit.title, path: 'senior/' + unit.id,
    question: unit.aim,
  })),
];

export function neighbours(id: string) {
  const index = chapters.findIndex(chapter => chapter.id === id);
  return { previous: chapters[index - 1], next: chapters[index + 1] };
}

// Pair the comparisons on junior source papers with further reading on the same themes.
// One list supplies both the links to HKDSE material and the links back for review.
const furtherReading: Record<string, string[]> = {
  'human-needs': ['planet'],
  'early-hong-kong': ['civic'],
  'rise-of-modern-europe': ['origins', 'health'],
  'european-colonial-expansion': ['origins', 'republic', 'africa'],
  'united-states': ['cuba'],
  'hong-kong-late-19th': ['civic', 'republic'],
  'two-world-wars': ['japan', 'july', 'wars'],
  'cold-war': ['mao', 'growth', 'middle', 'balkans', 'peacekeeping'],
  'international-cooperation': ['wars', 'asean', 'europe', 'planet', 'health'],
  'hong-kong-20th-century': ['civic', 'housing'],
};
for (const paper of papers) {
  if (paper.further) (furtherReading[paper.id] ??= []).push(paper.further);
}

export function relatedChapters(id: string) {
  return chapters.filter(c => furtherReading[id]?.includes(c.id) || furtherReading[c.id]?.includes(id));
}
