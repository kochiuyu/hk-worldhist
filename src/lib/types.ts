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

export interface SimulationPoint {
  x: number;
  y: number;
}

export interface SimulationLabelOffset {
  dx: number;
  dy: number;
}

export interface SimulationMapLabel extends SimulationPoint {
  angle?: number;
}

export interface SimulationBaseMap {
  id: string;
  kind: string;
  viewBox: string;
  mobileViewBox?: string;
  width: number;
  height: number;
  schematic: boolean;
  disclaimer: Localized;
  badge: Localized;
  sea: { fill: string; shallow?: string };
  land: { d: string; coast?: string; fill: string; stroke: string; strokeWidth: number };
  lakes?: { id: string; d: string; label?: SimulationPoint; name?: Localized }[];
  grid: { d?: string; step?: number; stroke: string; opacity: number };
  rivers: {
    id: string;
    name: Localized;
    d: string;
    segments?: { d: string; strokeWidth: number }[];
    label: SimulationMapLabel;
    labelEn?: SimulationMapLabel;
    hideLabel?: boolean;
  }[];
  terrain: {
    id: string;
    name: Localized;
    d: string;
    ticks?: string;
    label: SimulationMapLabel;
    labelEn?: SimulationMapLabel;
    hideLabel?: boolean;
  }[];
  waters?: { id: string; name: Localized; x: number; y: number; hideLabel?: boolean }[];
  passes: {
    id: string;
    name: Localized;
    x: number;
    y: number;
    label: SimulationLabelOffset;
    labelEn?: SimulationLabelOffset;
  }[];
  north: {
    x: number;
    y: number;
    label: Localized;
  };
}

export interface SimulationFaction {
  id: string;
  name: Localized;
  color: string;
  ink: string;
}

export interface SimulationTerritory {
  id: string;
  faction: string;
  name?: Localized;
  capitalId?: string | null;
  annexedYear: number | null;
  d: string;
  label: SimulationPoint;
  labelEn?: SimulationPoint;
  showLabel?: boolean;
  note: Localized;
}

export interface SimulationCapital {
  id: string;
  faction: string;
  territoryId?: string;
  phases?: number[];
  name: Localized;
  x: number;
  y: number;
  label: SimulationLabelOffset;
  labelEn?: SimulationLabelOffset;
  note: Localized;
}

export type SimulationArrowKind = 'campaign' | 'canal' | 'sea' | 'trade' | 'migration';

export interface SimulationArrow {
  id: string;
  from: [number, number];
  to: [number, number];
  controlPoint: [number, number];
  waypoints?: [number, number][];
  label: Localized;
  labelOffset?: SimulationPoint;
  labelOffsetEn?: SimulationPoint;
  labelPos?: SimulationPoint;
  labelPosEn?: SimulationPoint;
  trimStart?: boolean;
  trimEnd?: boolean;
  muted?: boolean;
  kind?: SimulationArrowKind;
}

export interface SimulationWallOverlay {
  id: string;
  type: 'wall';
  d: string;
  label?: Localized;
  labelPos?: SimulationPoint;
  labelPosEn?: SimulationPoint;
  style?: 'wall' | 'divider';
  phases?: number[];
}

export interface SimulationInsetItem {
  kind: 'dot' | 'arrow' | 'label' | 'river';
  x?: number;
  y?: number;
  d?: string;
  from?: [number, number];
  to?: [number, number];
  controlPoint?: [number, number];
  waypoints?: [number, number][];
  arrowKind?: SimulationArrowKind;
  text?: Localized;
  dx?: number;
  dy?: number;
  anchor?: 'start' | 'middle' | 'end';
  hot?: boolean;
  fontSize?: number;
  strokeWidth?: number;
  color?: string;
}

export interface SimulationInsetOverlay {
  id: string;
  type: 'inset';
  title: Localized;
  box: { x: number; y: number; w: number; h: number };
  viewBox: string;
  anchor?: [number, number];
  phases?: number[];
  items?: SimulationInsetItem[];
}

export type SimulationOverlay = SimulationWallOverlay | SimulationInsetOverlay;

export interface SimulationPhase {
  id: string;
  year: number;
  yearLabel: Localized;
  stepLabel?: Localized;
  balanceNote?: Localized;
  fallen: string | null;
  label: Localized;
  summary: Localized;
  keyTakeaway: Localized;
  ownership: Record<string, string>;
  arrows: SimulationArrow[];
  highlightCapitals: string[];
  relatedFigures: string[];
}

export interface MapSimulationData {
  id: string;
  grade: GradeId;
  topicId: string;
  section: string;
  alsoSections?: string[];
  baseMapId: string;
  title: Localized;
  subtitle: Localized;
  schematicDisclaimer: Localized;
  factions: SimulationFaction[];
  territories: SimulationTerritory[];
  capitals: SimulationCapital[];
  phases: SimulationPhase[];
  unifiedLabel?: SimulationPoint;
  homeFactionId?: string;
  openingLabel?: Localized;
  unifiedNote?: Localized;
  showPasses?: boolean;
  terrainLabelOffsets?: Record<string, { dx?: number; dy?: number }>;
  balanceMode?: 'conquest' | 'conflict' | 'network';
  balanceTitle?: Localized;
  overlays?: SimulationOverlay[];
}

export type DiagramNodeKind = 'seal' | 'card' | 'box' | 'band';
export type DiagramTone = 'cinnabar' | 'jade' | 'ochre' | 'ink' | 'paper';
export type DiagramAnchor = 'top' | 'bottom' | 'left' | 'right';
export type DiagramRoute = 'straight' | 'orthogonal' | 'curve';
export type DiagramEdgeStyle = 'solid' | 'dashed';

export interface DiagramNode {
  id: string;
  kind: DiagramNodeKind;
  tone: DiagramTone;
  x: number;
  y: number;
  w: number;
  h: number;
  label: Localized;
  sublabel?: Localized;
  note: Localized;
}

export interface DiagramEdge {
  id: string;
  from: string;
  to: string;
  route: DiagramRoute;
  style: DiagramEdgeStyle;
  tone: DiagramTone;
  fromAnchor: DiagramAnchor;
  toAnchor: DiagramAnchor;
  mid?: number;
  curve?: number;
  label?: Localized;
  labelOffset?: { x: number; y: number };
  labelOffsetEn?: { x: number; y: number };
}

export interface DiagramStep {
  id: string;
  label: Localized;
  summary: Localized;
  takeaway: Localized;
  visibleNodes: string[];
  highlightNodes: string[];
  visibleEdges: string[];
  highlightEdges: string[];
}

export interface DiagramMode {
  id: string;
  label: Localized;
  steps: DiagramStep[];
}

export interface InteractiveDiagramData {
  id: string;
  grade: GradeId;
  topicId: string;
  section: string;
  alsoSections?: string[];
  alsoTopicIds?: string[];
  viewBox: string;
  kicker?: Localized;
  title: Localized;
  subtitle: Localized;
  disclaimer: Localized;
  nodes: DiagramNode[];
  edges: DiagramEdge[];
  modes: DiagramMode[];
}
