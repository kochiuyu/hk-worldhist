import curriculumJson from '../data/curriculum.json';
import uiJson from '../data/ui.json';
import s1TopicsJson from '../data/s1/topics.json';
import s1FiguresJson from '../data/s1/figures.json';
import s1GlossaryJson from '../data/s1/glossary.json';
import s1TimelineJson from '../data/s1/timeline.json';
import s1QuizzesJson from '../data/s1/quizzes.json';
import s1MapsJson from '../data/s1/maps.json';
import s1TablesJson from '../data/s1/tables.json';
import s1PicturesJson from '../data/s1/pictures.json';
import s1DiagramsJson from '../data/s1/diagrams.json';
import type {
  CurriculumFile,
  CurriculumTopic,
  FigureRecord,
  GlossaryTerm,
  GradeId,
  LessonTable,
  Locale,
  PictureStudy,
  QuizQuestion,
  QuizSet,
  StudyDiagram,
  StudyMap,
  TimelineEvent,
  TopicContent,
} from './types';

export const curriculum = curriculumJson as CurriculumFile;
export const ui = uiJson as Record<string, Record<Locale, string>>;

export const s1Topics = s1TopicsJson as TopicContent[];
export const s1Figures = s1FiguresJson as FigureRecord[];
export const s1Glossary = s1GlossaryJson as GlossaryTerm[];
export const s1Timeline = s1TimelineJson as TimelineEvent[];
export const s1Questions = s1QuizzesJson.questions as QuizQuestion[];
export const s1QuizSets = s1QuizzesJson.sets as QuizSet[];
export const s1Maps = s1MapsJson as StudyMap[];
export const s1Tables = s1TablesJson as LessonTable[];
export const s1Pictures = s1PicturesJson as PictureStudy[];
export const s1Diagrams = s1DiagramsJson as unknown as StudyDiagram[];

export const allTopics = [...s1Topics];
export const allFigures = [...s1Figures];
export const allGlossary = [...s1Glossary];
export const allTimeline = [...s1Timeline].sort((a, b) => a.year - b.year || (a.month ?? 0) - (b.month ?? 0));
export const allQuestions = [...s1Questions];
export const allQuizSets = [...s1QuizSets];
export const studyMaps = [...s1Maps];
export const mapsById = new Map(studyMaps.map((map) => [map.id, map]));
export const mapsByTopic = new Map<string, StudyMap[]>();
for (const map of studyMaps) {
  const list = mapsByTopic.get(map.topicId) ?? [];
  list.push(map);
  mapsByTopic.set(map.topicId, list);
}
export const tablesByTopic = new Map<string, LessonTable[]>();
for (const table of s1Tables) {
  const list = tablesByTopic.get(table.topicId) ?? [];
  list.push(table);
  tablesByTopic.set(table.topicId, list);
}
export const picturesByTopic = new Map<string, PictureStudy[]>();
export const picturesById = new Map(s1Pictures.map((picture) => [picture.id, picture]));
for (const picture of s1Pictures) {
  const list = picturesByTopic.get(picture.topicId) ?? [];
  list.push(picture);
  picturesByTopic.set(picture.topicId, list);
}
export const diagramsByTopic = new Map<string, StudyDiagram[]>();
for (const diagram of s1Diagrams) {
  const list = diagramsByTopic.get(diagram.topicId) ?? [];
  list.push(diagram);
  diagramsByTopic.set(diagram.topicId, list);
}

export const timelineLevels = {
  core: 'timelineCore',
  supplement: 'timelineSupplement',
  extension: 'timelineExtension',
};

export function uiText(key: string, locale: Locale): string {
  const entry = ui[key];
  if (!entry) throw new Error(`Missing UI string: ${key}`);
  return entry[locale];
}

export function topicsByGrade(grade: GradeId): CurriculumTopic[] {
  return curriculum.topics.filter((topic) => topic.grade === grade);
}

export function getCurriculumTopic(id: string): CurriculumTopic {
  const topic = curriculum.topics.find((item) => item.id === id);
  if (!topic) throw new Error(`Unknown topic: ${id}`);
  return topic;
}

export function getTopicContent(id: string): TopicContent {
  const content = allTopics.find((item) => item.id === id);
  if (!content) throw new Error(`Missing topic content: ${id}`);
  return content;
}

export function getFigure(id: string): FigureRecord {
  const figure = allFigures.find((item) => item.id === id);
  if (!figure) throw new Error(`Unknown figure: ${id}`);
  return figure;
}

export function getQuizSet(id: string): QuizSet {
  const set = allQuizSets.find((item) => item.id === id);
  if (!set) throw new Error(`Unknown quiz set: ${id}`);
  return set;
}

export function questionsForSet(set: QuizSet): QuizQuestion[] {
  return set.questionIds.map((id) => {
    const question = allQuestions.find((item) => item.id === id);
    if (!question) throw new Error(`Unknown question: ${id}`);
    return question;
  });
}

export function topicQuizId(topicId: string): string {
  return `topic-${topicId}`;
}

export function topicPath(topic: CurriculumTopic | string): string {
  const item = typeof topic === 'string' ? getCurriculumTopic(topic) : topic;
  return `${item.grade}/${item.id}`;
}

export function lessonLabel(topicId: string, locale: Locale): string {
  return getCurriculumTopic(topicId).name[locale];
}

export function gradeOfTopic(topicId: string): GradeId {
  return getCurriculumTopic(topicId).grade;
}
