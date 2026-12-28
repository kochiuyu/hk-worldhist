import papersData from '../data/dbq.json';
import seniorData from '../data/senior.json';
import type { Localized } from './types';

export const studies = seniorData;
export const papers = papersData;
export const guide = 'https://www.edb.gov.hk/attachment/en/curriculum-development/kla/pshe/10.Hist_C&A_Guide_e(2015.9.25)_edit_r_23%20Oct_r1.pdf';

export function getStudy(id: string) {
  const item = studies.find(s => s.id === id);
  if (!item) throw new Error('Missing senior unit ' + id);
  return item;
}

export function getPaper(id: string) {
  const item = papers.find(p => p.id === id);
  if (!item) throw new Error('Missing paper ' + id);
  return item;
}

export function marks(part: {criteria: {text: Localized; marks: number}[]}) {
  return part.criteria.reduce((sum, criterion) => sum + criterion.marks, 0);
}

export function total(paper: typeof papers[number]) {
  return paper.parts.reduce((sum, part) => sum + marks(part), 0);
}
