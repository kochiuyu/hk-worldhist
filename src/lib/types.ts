export const LOCALES = ['en', 'zh-HK', 'zh-CN'] as const;
export type Locale = (typeof LOCALES)[number];

export type Localized = Record<Locale, string>;

export type GradeId = 's1' | 's2' | 's3';
export type TopicStatus = 'available' | 'upcoming';

export interface CurriculumTopic {
  id: string;
  number: number;
  grade: GradeId;
  periods: number;
  status: TopicStatus;
  name: Localized;
  enquiry: Localized;
  expected: Localized[];
  extended?: Localized[];
}

export interface CurriculumFile {
  sources: {
    curriculumGuideEn: string;
    curriculumGuideZh: string;
    glossary: string;
  };
  totals: {
    lessonsPerYear: number;
    lessonsTotal: number;
    topics: number;
  };
  grades: {
    id: GradeId;
    name: Localized;
    theme: Localized;
    lessons: number;
    status: TopicStatus;
  }[];
  topics: CurriculumTopic[];
}

export interface Investigation {
  source: Localized;
  url: string;
  reading: Localized;
  question: Localized;
  answer: Localized;
}

export interface StudySection {
  episodes?: { title: Localized; text: Localized }[];
  investigations?: Investigation[];
  id: string;
  heading: Localized;
  part: 'foundation' | 'extended';
  body: Localized[];
  caseStudy: {
    title: Localized;
    paragraphs: Localized[];
  };
  terms: Partial<Record<string, Localized>>;
  comparison?: {
    title: Localized;
    items: { label: Localized; text: Localized }[];
  };
}

export interface TopicContent {
  id: string;
  summary: Localized;
  sections: StudySection[];
  keyPoints: Localized[];
}

export interface FigureRecord {
  portrait?: string;
  id: string;
  grade: GradeId;
  topicIds: string[];
  name: Localized;
  dates: Localized;
  role: Localized;
  significance: Localized;
  question?: Localized;
  answer?: Localized;
  noteAnchor?: string;
  extended?: boolean;
}

export interface GlossaryTerm {
  pictureId?: string;
  id: string;
  grade: GradeId;
  topicIds: string[];
  term: Localized;
  short: Localized;
  definition: Localized;
  example: Localized;
  noteAnchor: string;
}

export interface TimelineEvent {
  id: string;
  grade: GradeId;
  year: number;
  month?: number;
  yearLabel: Localized;
  era: Localized;
  level: 'core' | 'supplement' | 'extension';
  background: Localized;
  title: Localized;
  detail: Localized;
  topicId: string;
  noteAnchor: string;
}

export interface LessonTable {
  id: string;
  topicId: string;
  section: string;
  title: Localized;
  headers: Localized[];
  rows: Localized[][];
  detail: Localized;
}

export interface QuizQuestion {
  timeline?: { skill: 'sequence' | 'connection'; eventIds: string[] };
  map?: boolean | string;
  pictureId?: string;
  source?: {
    citation: Localized;
    reading: Localized;
    original: string;
    hint: Localized;
  };
  id: string;
  topicId: string;
  grade: GradeId;
  noteAnchor: string;
  stem: Localized;
  options: Localized[];
  answer: number;
  explanation: Localized;
}

export interface QuizSet {
  id: string;
  kind: 'topic' | 'grade' | 'skill';
  grade?: GradeId;
  topicId?: string;
  title: Localized;
  questionIds: string[];
}

export interface PictureStudy {
  layer?: string;
  section?: string;
  id: string;
  topicId: string;
  src: string;
  width: number;
  height: number;
  alt: Localized;
  title: Localized;
  caption: Localized;
  studyQuestion: Localized;
  studyAnswer: Localized;
  credit: string;
  licence: string;
  recordDate?: string;
  sourceUrl: string;
}

export interface StudyDiagram {
  id: string;
  topicId: string;
  section: string;
  events?: string[];
  kind: 'sequence' | 'flow' | 'pyramid' | 'manor' | 'pillars' | 'exchange' | 'heritage' | 'causes' | 'estates' | 'triangle' | 'powers' | 'colony' | 'bipolar' | 'organs';
  title: Localized;
  caption: Localized;
  labels: Record<string, Localized>;
}

export interface StudyMap {
  id: string;
  topicId: string;
  section: string;
  base: string;
  label: Localized;
  era: Localized;
  title: Localized;
  reading: Localized;
  question: Localized;
  answer: Localized;
  paths: {
    type: 'ties' | 'trade' | 'move' | 'river' | 'route';
    d: string;
  }[];
  points: {
    type: 'capital' | 'site' | 'battle' | 'region' | 'water';
    x: number;
    y: number;
    dx: number;
    dy: number;
    label: Localized;
  }[];
}
