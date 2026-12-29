import chapterMaps from '../data/atlas.json';
import investigations from '../data/investigations.json';
import papersData from '../data/dbq.json';
import seniorData from '../data/senior.json';
import essaysData from '../data/essays.json';
import maps from '../data/senior-maps.json';
import pictures from '../data/senior-pictures.json';
import { mapsById, picturesById } from './data';
import type { Localized, StudyMap } from './types';

export const studies = seniorData;
export const papers = papersData;
export const guide = 'https://www.edb.gov.hk/attachment/en/curriculum-development/kla/pshe/10.Hist_C&A_Guide_e(2015.9.25)_edit_r_23%20Oct_r1.pdf';

export function getInvestigation(id: string) {
  const lesson = investigations.find(row => row.id === id);
  if (!lesson) throw new Error('Missing investigation ' + id);
  return lesson;
}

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

export const framework = 'https://www.hkeaa.edu.hk/en/hkdse/assessment/assessment_framework/';
export const essays = essaysData;
export const sets = ['a', 'b', 'c', 'd', 'e'];
export const hasLongModel = (id:string) => /^[des]/.test(id);
export function scope(unit: typeof studies[number]) {
  if (unit.code === 'I') return 'scopeI';
  if (unit.id === 'peacekeeping') return 'scopeExtra';
  return ['A3ii','B4iiib'].includes(unit.code) ? 'scopeEssay' : 'scopeBoth';
}
export function sourceLabel(id: string) {
  const unit = studies.find(s => s.id === id);
  return unit && scope(unit) !== 'scopeBoth' ? 'extraSource' : 'dbqTitle';
}
const atlasPhotos = new Map(chapterMaps.flatMap(c=>c.photos).map(p=>[p.src, {...p, alt:p.title}]));
export function studyPhoto(id: string) {
  const photo = pictures.find(p => p.id === id) ?? picturesById.get(id) ?? atlasPhotos.get(id);
  if (!photo) throw new Error('Missing photograph ' + id);
  return photo;
}
export function studyMap(id: string) {
  const map = maps.find(m => m.id === id) ?? mapsById.get(id);
  if (!map) throw new Error('Missing map ' + id);
  // The content check validates the path types imported from JSON.
  return { ...map, paths: map.paths as StudyMap['paths'] };
}

export const strands = new Map([
  ['I', ''],
  ['A1', 'A (1)'],
  ['A2', 'A (2)'],
  ['A3i', 'A (3)(i)'],
  ['A3ii', 'A (3)(ii)'],
  ['B4i', 'B (4)(i)'],
  ['B4ii', 'B (4)(ii)'],
  ['B4iiia', 'B (4)(iii)a'],
  ['B4iiib', 'B (4)(iii)b'],
  ['B5i', 'B (5)(i)'],
  ['B5ii', 'B (5)(ii)'],
]);
