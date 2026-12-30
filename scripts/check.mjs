import { linkTerms } from '../src/lib/term-links.mjs';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

const LOCALES = ['en', 'zh-HK', 'zh-CN'];
const errors = [];

function fail(message) {
  errors.push(message);
}

function readJson(path) {
  return JSON.parse(readFileSync(path, 'utf8'));
}

function isLocalized(value) {
  return value && typeof value === 'object' && LOCALES.every((locale) => typeof value[locale] === 'string' && value[locale].trim() !== '');
}

const readingYears = text => [...new Set(text.match(/(?<![0-9])(?:1[4-9]|20)[0-9]{2}(?![0-9])/g))].sort().join(',');

function walkLocalized(value, path, checkYears = false) {
  if (Array.isArray(value)) {
    value.forEach((item, index) => walkLocalized(item, `${path}[${index}]`, checkYears));
    return;
  }
  if (!value || typeof value !== 'object') return;
  const keys = Object.keys(value);
  if (keys.includes('zh-HK') || keys.includes('zh-CN') || keys.includes('en')) {
    if (!isLocalized(value)) fail(`Missing locale string at ${path}`);
    else if (checkYears && LOCALES.some(locale => readingYears(value[locale]) !== readingYears(value.en))) {
      fail('Check dates across translations at '+path);
    }
    return;
  }
  for (const key of keys) walkLocalized(value[key], `${path}.${key}`, checkYears);
}

function walkFiles(dir, acc = []) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walkFiles(path, acc);
    else acc.push(path);
  }
  return acc;
}

const curriculum = readJson('src/data/curriculum.json');
const ui = readJson('src/data/ui.json');
const topics = readJson('src/data/s1/topics.json');
const figures = readJson('src/data/s1/figures.json');
const glossary = readJson('src/data/s1/glossary.json');
const timeline = readJson('src/data/s1/timeline.json');
const tables = readJson('src/data/s1/tables.json');
const maps = readJson('src/data/s1/maps.json');
const quizzes = readJson('src/data/s1/quizzes.json');
const pictures = readJson('src/data/s1/pictures.json');
const diagrams = readJson('src/data/s1/diagrams.json');
const s2Topics = readJson('src/data/s2/topics.json');
const s2Figures = readJson('src/data/s2/figures.json');
const s2Glossary = readJson('src/data/s2/glossary.json');
const s2Timeline = readJson('src/data/s2/timeline.json');
const s2Tables = readJson('src/data/s2/tables.json');
const s2Maps = readJson('src/data/s2/maps.json');
const s2Quizzes = readJson('src/data/s2/quizzes.json');
const s2Pictures = readJson('src/data/s2/pictures.json');
const s2Diagrams = readJson('src/data/s2/diagrams.json');
const s3Topics = readJson('src/data/s3/topics.json');
const s3Figures = readJson('src/data/s3/figures.json');
const s3Glossary = readJson('src/data/s3/glossary.json');
const s3Timeline = readJson('src/data/s3/timeline.json');
const s3Tables = readJson('src/data/s3/tables.json');
const s3Maps = readJson('src/data/s3/maps.json');
const s3Quizzes = readJson('src/data/s3/quizzes.json');
const s3Pictures = readJson('src/data/s3/pictures.json');
const s3Diagrams = readJson('src/data/s3/diagrams.json');

walkLocalized(curriculum, 'curriculum');
walkLocalized(ui, 'ui');
walkLocalized(topics, 's1.topics');
walkLocalized(figures, 's1.figures');
walkLocalized(glossary, 's1.glossary');
walkLocalized(timeline, 's1.timeline');
walkLocalized(tables, 's1.tables');
walkLocalized(maps, 's1.maps');
walkLocalized(quizzes, 's1.quizzes');
walkLocalized(pictures, 's1.pictures');
walkLocalized(diagrams, 's1.diagrams');
walkLocalized(s2Topics, 's2.topics');
walkLocalized(s2Figures, 's2.figures');
walkLocalized(s2Glossary, 's2.glossary');
walkLocalized(s2Timeline, 's2.timeline');
walkLocalized(s2Tables, 's2.tables');
walkLocalized(s2Maps, 's2.maps');
walkLocalized(s2Quizzes, 's2.quizzes');
walkLocalized(s2Pictures, 's2.pictures');
walkLocalized(s2Diagrams, 's2.diagrams');
walkLocalized(s3Topics, 's3.topics');
walkLocalized(s3Figures, 's3.figures');
walkLocalized(s3Glossary, 's3.glossary');
walkLocalized(s3Timeline, 's3.timeline');
walkLocalized(s3Tables, 's3.tables');
walkLocalized(s3Maps, 's3.maps');
walkLocalized(s3Quizzes, 's3.quizzes');
walkLocalized(s3Pictures, 's3.pictures');
walkLocalized(s3Diagrams, 's3.diagrams');

if (curriculum.sources.curriculumGuideEn !== 'https://www.edb.gov.hk/attachment/en/curriculum-development/kla/pshe/Hist_Curr_Guide_S1-3_Eng_final_10072019.pdf') {
  fail('English curriculum guide URL mismatch');
}
if (curriculum.sources.curriculumGuideZh !== 'https://www.edb.gov.hk/attachment/tc/curriculum-development/kla/pshe/Hist_Curr_Guide_S1-3_Chi_final_10072019.pdf') {
  fail('Chinese curriculum guide URL mismatch');
}
if (curriculum.sources.glossary !== 'https://www.edb.gov.hk/attachment/tc/curriculum-development/kla/pshe/references-and-resources/history/History_glossary_clear.pdf') {
  fail('glossary URL mismatch');
}
if (curriculum.totals.lessonsPerYear !== 50 || curriculum.totals.lessonsTotal !== 150 || curriculum.totals.topics !== 12) {
  fail('curriculum totals must be 50/year, 150 total and 12 topics');
}

const expectedTopics = {
  'human-needs': { number: 1, grade: 's1', periods: 14, status: 'available', en: 'Human needs: past and present', zh: '人類的需要：古與今' },
  'european-civilisation': { number: 2, grade: 's1', periods: 18, status: 'available', en: 'The development of European civilisation', zh: '歐洲文明的發展' },
  'islamic-civilisation-eurasia': { number: 3, grade: 's1', periods: 10, status: 'available', en: 'The rise of Islamic civilisation and cultural interactions between Europe and Asia in Medieval Times', zh: '伊斯蘭文明的興起與中古時代歐亞的文化交流' },
  'early-hong-kong': { number: 4, grade: 's1', periods: 8, status: 'available', en: 'History, culture and heritage of early Hong Kong region', zh: '早期香港地區的歷史、文化與傳承' },
  'rise-of-modern-europe': { number: 5, grade: 's2', periods: 22, status: 'available', en: 'The rise of modern Europe', zh: '近代歐洲的興起' },
  'european-colonial-expansion': { number: 6, grade: 's2', periods: 10, status: 'available', en: 'European colonial expansion', zh: '歐洲國家的殖民擴張' },
  'united-states': { number: 7, grade: 's2', periods: 10, status: 'available', en: 'The founding and development of the United States', zh: '美國的成立及發展' },
  'hong-kong-late-19th': { number: 8, grade: 's2', periods: 8, status: 'available', en: 'Growth and development of Hong Kong up to the late 19th century', zh: '香港直至 19 世紀末的成長與發展' },
  'two-world-wars': { number: 9, grade: 's3', periods: 18, status: 'available', en: 'International conflicts and crises in the 20th century (I) – the two World Wars', zh: '20 世紀的國際紛爭及危機 (I) — 兩次世界大戰' },
  'cold-war': { number: 10, grade: 's3', periods: 16, status: 'available', en: 'International conflicts and crises in the 20th century (II) – the Cold War and the post-Cold War period', zh: '20 世紀的國際紛爭及危機 (II) — 冷戰及後冷戰時代' },
  'international-cooperation': { number: 11, grade: 's3', periods: 6, status: 'available', en: 'International cooperation since the 20th century', zh: '20 世紀以來的國際合作' },
  'hong-kong-20th-century': { number: 12, grade: 's3', periods: 10, status: 'available', en: 'The growth and transformation of Hong Kong in the 20th century', zh: '20 世紀香港的成長與蛻變' },
};

if (curriculum.topics.length !== 12) fail(`expected 12 topics, got ${curriculum.topics.length}`);
for (const topic of curriculum.topics) {
  const spec = expectedTopics[topic.id];
  if (!spec) fail(`unexpected topic ${topic.id}`);
  else {
    if (topic.number !== spec.number) fail(`${topic.id} number mismatch`);
    if (topic.grade !== spec.grade) fail(`${topic.id} grade mismatch`);
    if (topic.periods !== spec.periods) fail(`${topic.id} periods mismatch`);
    if (topic.status !== spec.status) fail(`${topic.id} status mismatch`);
    if (topic.name.en !== spec.en) fail(`${topic.id} English title mismatch`);
    if (topic.name['zh-HK'] !== spec.zh) fail(`${topic.id} zh-HK title mismatch`);
  }
  if (!topic.enquiry || !topic.expected?.length) fail(`${topic.id} missing enquiry or expected content`);
}

for (const grade of curriculum.grades) {
  const periods = curriculum.topics.filter((topic) => topic.grade === grade.id).reduce((sum, topic) => sum + topic.periods, 0);
  if (grade.lessons !== 50 || periods !== 50) fail(`${grade.id} must total 50 lessons`);
}
if (curriculum.grades.find((grade) => grade.id === 's1')?.status !== 'available') fail('S1 should be available');
if (curriculum.grades.find((grade) => grade.id === 's2')?.status !== 'available') fail('S2 should be available');
if (curriculum.grades.find((grade) => grade.id === 's3')?.status !== 'available') fail('S3 should be available');

const s1Ids = curriculum.topics.filter((topic) => topic.grade === 's1').map((topic) => topic.id);
if (topics.length !== 4) fail(`expected 4 S1 topic notes, got ${topics.length}`);
for (const id of s1Ids) {
  const content = topics.find((topic) => topic.id === id);
  if (!content) fail(`missing topic notes for ${id}`);
  else {
    if (!content.sections.some((section) => section.part === 'foundation')) fail(`${id} needs Foundation sections`);
    if (!content.sections.some((section) => section.part === 'extended')) fail(`${id} needs an Extended section`);
    const anchors = new Set(content.sections.map((section) => section.id));
    for (const section of content.sections) {
      for (const locale of LOCALES) {
        try {
          linkTerms(section, locale);
        } catch (error) {
          fail(String(error.message || error));
        }
      }
    }
    for (const term of glossary.filter((item) => item.topicIds.includes(id))) {
      if (!anchors.has(term.noteAnchor)) fail(`glossary ${term.id} noteAnchor ${term.noteAnchor} missing in ${id}`);
    }
  }
}

if (glossary.length < 60) fail(`glossary needs 60+ terms, got ${glossary.length}`);
if (new Set(glossary.map((term) => term.id)).size !== glossary.length) fail('duplicate glossary ID');
if (timeline.length < 40) fail(`timeline needs 40+ events, got ${timeline.length}`);
if (new Set(timeline.map((event) => event.id)).size !== timeline.length) fail('duplicate timeline ID');
if (figures.length < 16) fail(`figures must be 16+, got ${figures.length}`);
if (new Set(figures.map((figure) => figure.id)).size !== figures.length) fail('duplicate figure ID');
if (maps.length < 8) fail(`need 8+ S1 maps, got ${maps.length}`);
if (tables.length < 8) fail(`need 2+ comparison tables per S1 topic, got ${tables.length}`);
if (pictures.length < 16) fail(`need 16+ picture studies, got ${pictures.length}`);
if (diagrams.length < 5) fail(`need 5+ study diagrams, got ${diagrams.length}`);

const topicAnchors = Object.fromEntries(topics.map((topic) => [topic.id, new Set(topic.sections.map((section) => section.id))]));
for (const event of timeline) {
  if (!s1Ids.includes(event.topicId)) fail(`timeline ${event.id} unknown topic`);
  if (!topicAnchors[event.topicId]?.has(event.noteAnchor)) fail(`timeline ${event.id} missing anchor ${event.noteAnchor}`);
}
for (const figure of figures) {
  for (const topicId of figure.topicIds) {
    if (!s1Ids.includes(topicId)) fail(`figure ${figure.id} unknown topic ${topicId}`);
  }
  if (figure.noteAnchor && !topicAnchors[figure.topicIds[0]]?.has(figure.noteAnchor)) {
    fail(`figure ${figure.id} missing anchor ${figure.noteAnchor}`);
  }
}
for (const table of tables) {
  if (!topicAnchors[table.topicId]?.has(table.section)) fail(`table ${table.id} missing section ${table.section}`);
}
const mapIds = new Set();
for (const map of maps) {
  if (mapIds.has(map.id)) fail(`duplicate map ${map.id}`);
  mapIds.add(map.id);
  if (!s1Ids.includes(map.topicId)) fail(`map ${map.id} unknown topic`);
  if (!topicAnchors[map.topicId]?.has(map.section)) fail(`map ${map.id} missing section ${map.section}`);
  const svg = join('public/maps', `${map.base}.svg`);
  if (!existsSync(svg)) fail(`missing map asset ${svg}`);
  else {
    const markup = readFileSync(svg, 'utf8');
    if (!markup.includes('<svg') || !markup.includes('viewBox="0 0 400 310"')) fail(`map asset ${svg} is not a valid 400×310 SVG`);
    if (!markup.includes('Natural Earth')) fail(`map asset ${svg} should credit Natural Earth`);
  }
}
for (const topicId of s1Ids) {
  if (!maps.some((map) => map.topicId === topicId)) fail(`no map for ${topicId}`);
  const topicTables = tables.filter((table) => table.topicId === topicId);
  if (topicTables.length < 2) fail(`${topicId} needs at least 2 tables, got ${topicTables.length}`);
  const topicPictures = pictures.filter((picture) => picture.topicId === topicId);
  if (topicPictures.length < 4) fail(`${topicId} needs at least 4 pictures, got ${topicPictures.length}`);
}
const pictureIds = new Set();
for (const picture of pictures) {
  if (pictureIds.has(picture.id)) fail(`duplicate picture ${picture.id}`);
  pictureIds.add(picture.id);
  if (!s1Ids.includes(picture.topicId)) fail(`picture ${picture.id} unknown topic`);
  if (!picture.credit?.trim() || !picture.licence?.trim() || !picture.sourceUrl?.trim()) {
    fail(`picture ${picture.id} missing credit, licence or sourceUrl`);
  }
  if (!/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/.test(picture.sourceUrl)) {
    fail(`picture ${picture.id} sourceUrl must be a Wikimedia Commons file page`);
  }
  const image = join('public', picture.src);
  if (!existsSync(image)) fail(`missing picture asset ${image}`);
  else if (statSync(image).size < 1000) fail(`picture asset ${image} is empty or too small`);
}
const diagramIds = new Set();
const diagramKinds = new Set(['sequence', 'flow', 'pyramid', 'manor', 'pillars', 'exchange', 'heritage']);
for (const diagram of diagrams) {
  if (diagramIds.has(diagram.id)) fail(`duplicate diagram ${diagram.id}`);
  diagramIds.add(diagram.id);
  if (!s1Ids.includes(diagram.topicId)) fail(`diagram ${diagram.id} unknown topic`);
  if (!topicAnchors[diagram.topicId]?.has(diagram.section)) fail(`diagram ${diagram.id} missing section ${diagram.section}`);
  if (!diagramKinds.has(diagram.kind)) fail(`diagram ${diagram.id} unknown kind ${diagram.kind}`);
  if (!diagram.labels || typeof diagram.labels !== 'object') fail(`diagram ${diagram.id} missing labels`);
}
for (const topicId of s1Ids) {
  if (!diagrams.some((diagram) => diagram.topicId === topicId)) fail(`no diagram for ${topicId}`);
}

const questions = quizzes.questions;
if (questions.length < 80) fail(`need 80+ questions, got ${questions.length}`);
if (new Set(questions.map((question) => question.id)).size !== questions.length) fail('duplicate quiz question ids');
const questionIds = new Set(questions.map((question) => question.id));
const timelineIds = new Set(timeline.map((event) => event.id));
for (const question of questions) {
  if (!s1Ids.includes(question.topicId)) fail(`${question.id} unknown topic`);
  if (!topicAnchors[question.topicId]?.has(question.noteAnchor)) fail(`${question.id} missing anchor ${question.noteAnchor}`);
  if (!Array.isArray(question.options) || question.options.length !== 4) fail(`${question.id} must have 4 options`);
  if (question.answer < 0 || question.answer > 3) fail(`${question.id} invalid answer index`);
  for (const locale of LOCALES) {
    const labels = question.options.map((option) => option[locale]);
    if (new Set(labels).size !== 4) fail(`${question.id} options not unique in ${locale}`);
    if (!question.explanation[locale]?.trim()) fail(`${question.id} empty explanation in ${locale}`);
  }
  if (question.map && question.map !== true && !mapIds.has(question.map)) fail(`${question.id} unknown map ${question.map}`);
  if (question.pictureId && !pictureIds.has(question.pictureId)) fail(`${question.id} unknown picture ${question.pictureId}`);
  if (question.timeline) {
    for (const eventId of question.timeline.eventIds) {
      if (!timelineIds.has(eventId)) fail(`${question.id} unknown timeline event ${eventId}`);
    }
  }
}

const requiredSets = [
  'topic-human-needs', 'topic-european-civilisation', 'topic-islamic-civilisation-eurasia', 'topic-early-hong-kong',
  's1-mixed', 's1-timeline', 's1-maps', 's1-sources', 's1-causes', 'picture-study',
];
for (const id of requiredSets) {
  if (!quizzes.sets.some((set) => set.id === id)) fail(`missing quiz set ${id}`);
}
for (const set of quizzes.sets) {
  if (!set.questionIds.length) fail(`quiz set ${set.id} is empty`);
  for (const id of set.questionIds) {
    if (!questionIds.has(id)) fail(`quiz set ${set.id} unknown question ${id}`);
  }
}

const requiredUi = ['siteTitle', 'siteByline', 'comingSoon', 'foundation', 'extended', 'footerNote', 'guideLinkEn', 'guideLinkZh', 'glossaryLink'];
for (const key of requiredUi) {
  if (!ui[key]) fail(`missing UI string ${key}`);
}
if (ui.siteByline.en !== 'Secondary 1–6') fail('English byline mismatch');
if (ui.siteByline['zh-HK'] !== '中一至中六') fail('zh-HK byline mismatch');
if (ui.siteByline['zh-CN'] !== '中一至中六') fail('zh-CN byline mismatch');
for (const locale of LOCALES) {
  if (/Chiu Yu KO|高肖玉/.test(ui.siteByline[locale])) fail(`byline still contains a personal name in ${locale}`);
}

for (const asset of [
  'public/.nojekyll', 'public/site.js', 'public/favicon.svg', 'public/globe.svg',
  'public/maps/rivers.svg', 'public/maps/greece.svg', 'public/maps/greece-rome.svg',
  'public/maps/roman-empire.svg', 'public/maps/medieval-europe.svg', 'public/maps/islamic-spread.svg',
  'public/maps/islamic-eurasia.svg', 'public/maps/hong-kong.svg', 'public/maps/hk-stone-age.svg',
  'public/maps/renaissance-europe.svg', 'public/maps/industrial-europe.svg', 'public/maps/voyages-discovery.svg',
  'public/maps/colonial-world.svg', 'public/maps/thirteen-colonies.svg', 'public/maps/united-states.svg',
  'public/maps/mughal-ottoman.svg',
  'public/maps/wwi-europe.svg', 'public/maps/wwii-europe.svg', 'public/maps/wwii-pacific.svg',
  'public/maps/cold-war-europe.svg', 'public/maps/cold-war-world.svg', 'public/maps/international-orgs.svg',
  'public/maps/hong-kong-20c.svg', 'public/maps/pearl-river-delta.svg',
]) {
  if (!existsSync(asset)) fail(`missing asset ${asset}`);
}

const siteJs = readFileSync('public/site.js', 'utf8');
for (const key of ['hk-worldhist-locale', 'hk-worldhist-last-lesson']) {
  if (!siteJs.includes(key)) fail(`site.js missing ${key}`);
}
const quizTs = readFileSync('src/lib/quiz.ts', 'utf8');
if (!quizTs.includes('hk-worldhist-quiz-progress')) fail('quiz storage key mismatch');

const sourceFiles = walkFiles('src').concat(walkFiles('public')).concat(['astro.config.mjs', 'package.json']);
for (const file of sourceFiles) {
  if (!/\.(astro|ts|mjs|js|json|css|svg|md)$/.test(file) && !file.endsWith('.nojekyll')) continue;
  const text = readFileSync(file, 'utf8');
  if (text.includes('hk-chhist')) fail(`${file} still mentions hk-chhist`);
}

if (errors.length) {
  console.error(`check failed with ${errors.length} error(s):`);
  for (const error of errors) console.error(`- ${error}`);
  process.exit(1);
}

const s2Ids = curriculum.topics.filter((topic) => topic.grade === 's2').map((topic) => topic.id);
if (s2Topics.length !== 4) fail(`expected 4 S2 topic notes, got ${s2Topics.length}`);
for (const id of s2Ids) {
  const content = s2Topics.find((topic) => topic.id === id);
  if (!content) fail(`missing topic notes for ${id}`);
  else {
    if (!content.sections.some((section) => section.part === 'foundation')) fail(`${id} needs Foundation sections`);
    if (!content.sections.some((section) => section.part === 'extended')) fail(`${id} needs an Extended section`);
    const anchors = new Set(content.sections.map((section) => section.id));
    for (const section of content.sections) {
      for (const locale of LOCALES) {
        try {
          linkTerms(section, locale);
        } catch (error) {
          fail(String(error.message || error));
        }
      }
    }
    for (const term of s2Glossary.filter((item) => item.topicIds.includes(id))) {
      if (!anchors.has(term.noteAnchor)) fail(`glossary ${term.id} noteAnchor ${term.noteAnchor} missing in ${id}`);
    }
  }
}

if (s2Glossary.length < 30) fail(`S2 glossary needs 30+ terms, got ${s2Glossary.length}`);
if (s2Timeline.length < 20) fail(`S2 timeline needs 20+ events, got ${s2Timeline.length}`);
if (s2Figures.length < 16) fail(`S2 figures must be 16+, got ${s2Figures.length}`);
if (s2Maps.length < 6) fail(`need 6+ S2 maps, got ${s2Maps.length}`);
if (s2Tables.length < 10) fail(`need at least 10 S2 comparison tables, got ${s2Tables.length}`);
if (s2Pictures.length < 20) fail(`need 20 S2 picture studies, got ${s2Pictures.length}`);
if (s2Diagrams.length < 6) fail(`need at least 6 S2 study diagrams, got ${s2Diagrams.length}`);

const allGlossaryIds = [...glossary, ...s2Glossary].map((term) => term.id);
if (new Set(allGlossaryIds).size !== allGlossaryIds.length) fail('duplicate glossary ID across S1 and S2');
const allTimelineIds = [...timeline, ...s2Timeline].map((event) => event.id);
if (new Set(allTimelineIds).size !== allTimelineIds.length) fail('duplicate timeline ID across S1 and S2');
const allFigureIds = [...figures, ...s2Figures].map((figure) => figure.id);
if (new Set(allFigureIds).size !== allFigureIds.length) fail('duplicate figure ID across S1 and S2');

const s2Anchors = Object.fromEntries(s2Topics.map((topic) => [topic.id, new Set(topic.sections.map((section) => section.id))]));
for (const event of s2Timeline) {
  if (!s2Ids.includes(event.topicId)) fail(`S2 timeline ${event.id} unknown topic`);
  if (!s2Anchors[event.topicId]?.has(event.noteAnchor)) fail(`S2 timeline ${event.id} missing anchor ${event.noteAnchor}`);
}
for (const figure of s2Figures) {
  if (figure.grade !== 's2') fail(`figure ${figure.id} should be grade s2`);
  for (const topicId of figure.topicIds) {
    if (!s2Ids.includes(topicId)) fail(`figure ${figure.id} unknown topic ${topicId}`);
  }
  if (figure.noteAnchor && !s2Anchors[figure.topicIds[0]]?.has(figure.noteAnchor)) {
    fail(`figure ${figure.id} missing anchor ${figure.noteAnchor}`);
  }
}
for (const table of s2Tables) {
  if (!s2Anchors[table.topicId]?.has(table.section)) fail(`S2 table ${table.id} missing section ${table.section}`);
}
const s2MapIds = new Set();
for (const map of s2Maps) {
  if (s2MapIds.has(map.id) || mapIds.has(map.id)) fail(`duplicate map ${map.id}`);
  s2MapIds.add(map.id);
  if (!s2Ids.includes(map.topicId)) fail(`S2 map ${map.id} unknown topic`);
  if (!s2Anchors[map.topicId]?.has(map.section)) fail(`S2 map ${map.id} missing section ${map.section}`);
  const svg = join('public/maps', `${map.base}.svg`);
  if (!existsSync(svg)) fail(`missing map asset ${svg}`);
  else {
    const markup = readFileSync(svg, 'utf8');
    if (!markup.includes('<svg') || !markup.includes('viewBox="0 0 400 310"')) fail(`map asset ${svg} is not a valid 400×310 SVG`);
    if (!markup.includes('Natural Earth')) fail(`map asset ${svg} should credit Natural Earth`);
  }
  for (const point of map.points) {
    if (point.x < 0 || point.x > 400 || point.y < 0 || point.y > 310) fail(`S2 map ${map.id} point out of bounds`);
  }
}
for (const topicId of s2Ids) {
  if (!s2Maps.some((map) => map.topicId === topicId)) fail(`no S2 map for ${topicId}`);
  const topicTables = s2Tables.filter((table) => table.topicId === topicId);
  if (topicTables.length < 2) fail(`${topicId} needs at least 2 tables, got ${topicTables.length}`);
  const topicPictures = s2Pictures.filter((picture) => picture.topicId === topicId);
  if (topicPictures.length < 5) fail(`${topicId} needs 5 pictures, got ${topicPictures.length}`);
}
const s2PictureIds = new Set();
for (const picture of s2Pictures) {
  if (s2PictureIds.has(picture.id) || pictureIds.has(picture.id)) fail(`duplicate picture ${picture.id}`);
  s2PictureIds.add(picture.id);
  if (!s2Ids.includes(picture.topicId)) fail(`S2 picture ${picture.id} unknown topic`);
  if (!picture.credit?.trim() || !picture.licence?.trim() || !picture.sourceUrl?.trim()) {
    fail(`S2 picture ${picture.id} missing credit, licence or sourceUrl`);
  }
  if (!/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/.test(picture.sourceUrl)) {
    fail(`S2 picture ${picture.id} sourceUrl must be a Wikimedia Commons file page`);
  }
  const image = join('public', picture.src);
  if (!existsSync(image)) fail(`missing picture asset ${image}`);
  else if (statSync(image).size < 1000) fail(`picture asset ${image} is empty or too small`);
}
const s2DiagramIds = new Set();
const s2DiagramKinds = new Set(['sequence', 'flow', 'pyramid', 'manor', 'pillars', 'exchange', 'heritage', 'causes', 'estates', 'triangle', 'powers', 'colony']);
for (const diagram of s2Diagrams) {
  if (s2DiagramIds.has(diagram.id) || diagramIds.has(diagram.id)) fail(`duplicate diagram ${diagram.id}`);
  s2DiagramIds.add(diagram.id);
  if (!s2Ids.includes(diagram.topicId)) fail(`S2 diagram ${diagram.id} unknown topic`);
  if (!s2Anchors[diagram.topicId]?.has(diagram.section)) fail(`S2 diagram ${diagram.id} missing section ${diagram.section}`);
  if (!s2DiagramKinds.has(diagram.kind)) fail(`S2 diagram ${diagram.id} unknown kind ${diagram.kind}`);
  if (!diagram.labels || typeof diagram.labels !== 'object') fail(`S2 diagram ${diagram.id} missing labels`);
}
for (const topicId of s2Ids) {
  if (!s2Diagrams.some((diagram) => diagram.topicId === topicId)) fail(`no S2 diagram for ${topicId}`);
}

const s2Questions = s2Quizzes.questions;
if (s2Questions.length < 60) fail(`need 60+ S2 questions, got ${s2Questions.length}`);
if (new Set(s2Questions.map((question) => question.id)).size !== s2Questions.length) fail('duplicate S2 quiz question ids');
const s1QuestionIds = new Set(questions.map((question) => question.id));
const s2QuestionIds = new Set(s2Questions.map((question) => question.id));
for (const id of s2QuestionIds) {
  if (s1QuestionIds.has(id)) fail(`quiz question id ${id} reused across S1 and S2`);
}
const s2TimelineIds = new Set(s2Timeline.map((event) => event.id));
for (const question of s2Questions) {
  if (question.grade !== 's2') fail(`${question.id} should be grade s2`);
  if (!s2Ids.includes(question.topicId)) fail(`${question.id} unknown topic`);
  if (!s2Anchors[question.topicId]?.has(question.noteAnchor)) fail(`${question.id} missing anchor ${question.noteAnchor}`);
  if (!Array.isArray(question.options) || question.options.length !== 4) fail(`${question.id} must have 4 options`);
  if (question.answer < 0 || question.answer > 3) fail(`${question.id} invalid answer index`);
  for (const locale of LOCALES) {
    const labels = question.options.map((option) => option[locale]);
    if (new Set(labels).size !== 4) fail(`${question.id} options not unique in ${locale}`);
    if (!question.explanation[locale]?.trim()) fail(`${question.id} empty explanation in ${locale}`);
  }
  if (question.map && question.map !== true && !s2MapIds.has(question.map)) fail(`${question.id} unknown map ${question.map}`);
  if (question.pictureId && !s2PictureIds.has(question.pictureId)) fail(`${question.id} unknown picture ${question.pictureId}`);
  if (question.timeline) {
    for (const eventId of question.timeline.eventIds) {
      if (!s2TimelineIds.has(eventId)) fail(`${question.id} unknown timeline event ${eventId}`);
    }
  }
}

const requiredS2Sets = [
  'topic-rise-of-modern-europe', 'topic-european-colonial-expansion', 'topic-united-states', 'topic-hong-kong-late-19th',
  's2-mixed', 's2-timeline', 's2-maps', 's2-sources', 's2-causes', 's2-picture-study',
];
for (const id of requiredS2Sets) {
  if (!s2Quizzes.sets.some((set) => set.id === id)) fail(`missing quiz set ${id}`);
}
for (const set of s2Quizzes.sets) {
  if (!set.questionIds.length) fail(`quiz set ${set.id} is empty`);
  for (const id of set.questionIds) {
    if (!s2QuestionIds.has(id)) fail(`quiz set ${set.id} unknown question ${id}`);
  }
}

if (errors.length) {
  console.error(`check failed with ${errors.length} error(s):`);
  for (const error of errors) console.error(`- ${error}`);
  process.exit(1);
}

const s3Ids = curriculum.topics.filter((topic) => topic.grade === 's3').map((topic) => topic.id);
if (s3Topics.length !== 4) fail(`expected 4 S3 topic notes, got ${s3Topics.length}`);
for (const id of s3Ids) {
  const content = s3Topics.find((topic) => topic.id === id);
  if (!content) fail(`missing topic notes for ${id}`);
  else {
    if (!content.sections.some((section) => section.part === 'foundation')) fail(`${id} needs Foundation sections`);
    if (!content.sections.some((section) => section.part === 'extended')) fail(`${id} needs an Extended section`);
    const anchors = new Set(content.sections.map((section) => section.id));
    for (const section of content.sections) {
      for (const locale of LOCALES) {
        try {
          linkTerms(section, locale);
        } catch (error) {
          fail(String(error.message || error));
        }
      }
    }
    for (const term of s3Glossary.filter((item) => item.topicIds.includes(id))) {
      if (!anchors.has(term.noteAnchor)) fail(`glossary ${term.id} noteAnchor ${term.noteAnchor} missing in ${id}`);
    }
  }
}

if (s3Glossary.length < 30) fail(`S3 glossary needs 30+ terms, got ${s3Glossary.length}`);
if (s3Timeline.length < 20) fail(`S3 timeline needs 20+ events, got ${s3Timeline.length}`);
if (s3Figures.length < 16) fail(`S3 figures must be 16+, got ${s3Figures.length}`);
if (s3Maps.length < 7) fail(`need 7+ S3 maps, got ${s3Maps.length}`);
if (s3Tables.length < 10) fail(`need at least 10 S3 comparison tables, got ${s3Tables.length}`);
if (s3Pictures.length < 20) fail(`need 20 S3 picture studies, got ${s3Pictures.length}`);
if (s3Diagrams.length < 6) fail(`need at least 6 S3 study diagrams, got ${s3Diagrams.length}`);

const allGradeGlossaryIds = [...glossary, ...s2Glossary, ...s3Glossary].map((term) => term.id);
if (new Set(allGradeGlossaryIds).size !== allGradeGlossaryIds.length) fail('duplicate glossary ID across S1, S2 and S3');
const allGradeTimelineIds = [...timeline, ...s2Timeline, ...s3Timeline].map((event) => event.id);
if (new Set(allGradeTimelineIds).size !== allGradeTimelineIds.length) fail('duplicate timeline ID across S1, S2 and S3');
const allGradeFigureIds = [...figures, ...s2Figures, ...s3Figures].map((figure) => figure.id);
if (new Set(allGradeFigureIds).size !== allGradeFigureIds.length) fail('duplicate figure ID across S1, S2 and S3');

const s3Anchors = Object.fromEntries(s3Topics.map((topic) => [topic.id, new Set(topic.sections.map((section) => section.id))]));
for (const event of s3Timeline) {
  if (!s3Ids.includes(event.topicId)) fail(`S3 timeline ${event.id} unknown topic`);
  if (!s3Anchors[event.topicId]?.has(event.noteAnchor)) fail(`S3 timeline ${event.id} missing anchor ${event.noteAnchor}`);
}
for (const figure of s3Figures) {
  if (figure.grade !== 's3') fail(`figure ${figure.id} should be grade s3`);
  for (const topicId of figure.topicIds) {
    if (!s3Ids.includes(topicId)) fail(`figure ${figure.id} unknown topic ${topicId}`);
  }
  if (figure.noteAnchor && !s3Anchors[figure.topicIds[0]]?.has(figure.noteAnchor)) {
    fail(`figure ${figure.id} missing anchor ${figure.noteAnchor}`);
  }
}
for (const table of s3Tables) {
  if (!s3Anchors[table.topicId]?.has(table.section)) fail(`S3 table ${table.id} missing section ${table.section}`);
}
const s3MapIds = new Set();
for (const map of s3Maps) {
  if (s3MapIds.has(map.id) || mapIds.has(map.id) || s2MapIds.has(map.id)) fail(`duplicate map ${map.id}`);
  s3MapIds.add(map.id);
  if (!s3Ids.includes(map.topicId)) fail(`S3 map ${map.id} unknown topic`);
  if (!s3Anchors[map.topicId]?.has(map.section)) fail(`S3 map ${map.id} missing section ${map.section}`);
  const svg = join('public/maps', `${map.base}.svg`);
  if (!existsSync(svg)) fail(`missing map asset ${svg}`);
  else {
    const markup = readFileSync(svg, 'utf8');
    if (!markup.includes('<svg') || !markup.includes('viewBox="0 0 400 310"')) fail(`map asset ${svg} is not a valid 400×310 SVG`);
    if (!markup.includes('Natural Earth')) fail(`map asset ${svg} should credit Natural Earth`);
  }
  for (const point of map.points) {
    if (point.x < 0 || point.x > 400 || point.y < 0 || point.y > 310) fail(`S3 map ${map.id} point out of bounds`);
  }
}
for (const topicId of s3Ids) {
  if (!s3Maps.some((map) => map.topicId === topicId)) fail(`no S3 map for ${topicId}`);
  const topicTables = s3Tables.filter((table) => table.topicId === topicId);
  if (topicTables.length < 2) fail(`${topicId} needs at least 2 tables, got ${topicTables.length}`);
  const topicPictures = s3Pictures.filter((picture) => picture.topicId === topicId);
  if (topicPictures.length < 5) fail(`${topicId} needs 5 pictures, got ${topicPictures.length}`);
}
const s3PictureIds = new Set();
for (const picture of s3Pictures) {
  if (s3PictureIds.has(picture.id) || pictureIds.has(picture.id) || s2PictureIds.has(picture.id)) fail(`duplicate picture ${picture.id}`);
  s3PictureIds.add(picture.id);
  if (!s3Ids.includes(picture.topicId)) fail(`S3 picture ${picture.id} unknown topic`);
  if (!picture.credit?.trim() || !picture.licence?.trim() || !picture.sourceUrl?.trim()) {
    fail(`S3 picture ${picture.id} missing credit, licence or sourceUrl`);
  }
  if (!/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/.test(picture.sourceUrl)) {
    fail(`S3 picture ${picture.id} sourceUrl must be a Wikimedia Commons file page`);
  }
  const image = join('public', picture.src);
  if (!existsSync(image)) fail(`missing picture asset ${image}`);
  else if (statSync(image).size < 1000) fail(`picture asset ${image} is empty or too small`);
}
const s3DiagramIds = new Set();
const s3DiagramKinds = new Set(['sequence', 'flow', 'pyramid', 'manor', 'pillars', 'exchange', 'heritage', 'causes', 'estates', 'triangle', 'powers', 'colony', 'bipolar', 'organs']);
for (const diagram of s3Diagrams) {
  if (s3DiagramIds.has(diagram.id) || diagramIds.has(diagram.id) || s2DiagramIds.has(diagram.id)) fail(`duplicate diagram ${diagram.id}`);
  s3DiagramIds.add(diagram.id);
  if (!s3Ids.includes(diagram.topicId)) fail(`S3 diagram ${diagram.id} unknown topic`);
  if (!s3Anchors[diagram.topicId]?.has(diagram.section)) fail(`S3 diagram ${diagram.id} missing section ${diagram.section}`);
  if (!s3DiagramKinds.has(diagram.kind)) fail(`S3 diagram ${diagram.id} unknown kind ${diagram.kind}`);
  if (!diagram.labels || typeof diagram.labels !== 'object') fail(`S3 diagram ${diagram.id} missing labels`);
}
for (const topicId of s3Ids) {
  if (!s3Diagrams.some((diagram) => diagram.topicId === topicId)) fail(`no S3 diagram for ${topicId}`);
}

const s3Questions = s3Quizzes.questions;
if (s3Questions.length < 60) fail(`need 60+ S3 questions, got ${s3Questions.length}`);
if (new Set(s3Questions.map((question) => question.id)).size !== s3Questions.length) fail('duplicate S3 quiz question ids');
const earlierQuestionIds = new Set([...questions, ...s2Questions].map((question) => question.id));
const s3QuestionIds = new Set(s3Questions.map((question) => question.id));
for (const id of s3QuestionIds) {
  if (earlierQuestionIds.has(id)) fail(`quiz question id ${id} reused across grades`);
}
const s3TimelineIds = new Set(s3Timeline.map((event) => event.id));
for (const question of s3Questions) {
  if (question.grade !== 's3') fail(`${question.id} should be grade s3`);
  if (!s3Ids.includes(question.topicId)) fail(`${question.id} unknown topic`);
  if (!s3Anchors[question.topicId]?.has(question.noteAnchor)) fail(`${question.id} missing anchor ${question.noteAnchor}`);
  if (!Array.isArray(question.options) || question.options.length !== 4) fail(`${question.id} must have 4 options`);
  if (question.answer < 0 || question.answer > 3) fail(`${question.id} invalid answer index`);
  for (const locale of LOCALES) {
    const labels = question.options.map((option) => option[locale]);
    if (new Set(labels).size !== 4) fail(`${question.id} options not unique in ${locale}`);
    if (!question.explanation[locale]?.trim()) fail(`${question.id} empty explanation in ${locale}`);
  }
  if (question.map && question.map !== true && !s3MapIds.has(question.map)) fail(`${question.id} unknown map ${question.map}`);
  if (question.pictureId && !s3PictureIds.has(question.pictureId)) fail(`${question.id} unknown picture ${question.pictureId}`);
  if (question.timeline) {
    for (const eventId of question.timeline.eventIds) {
      if (!s3TimelineIds.has(eventId)) fail(`${question.id} unknown timeline event ${eventId}`);
    }
  }
}

const requiredS3Sets = [
  'topic-two-world-wars', 'topic-cold-war', 'topic-international-cooperation', 'topic-hong-kong-20th-century',
  's3-mixed', 's3-timeline', 's3-maps', 's3-sources', 's3-causes', 's3-picture-study',
];
for (const id of requiredS3Sets) {
  if (!s3Quizzes.sets.some((set) => set.id === id)) fail(`missing quiz set ${id}`);
}
for (const set of s3Quizzes.sets) {
  if (!set.questionIds.length) fail(`quiz set ${set.id} is empty`);
  for (const id of set.questionIds) {
    if (!s3QuestionIds.has(id)) fail(`quiz set ${set.id} unknown question ${id}`);
  }
}

import {practice} from '../src/lib/practice.mjs';
const chapters = [...topics, ...s2Topics, ...s3Topics];
const photos = [...pictures, ...s2Pictures, ...s3Pictures];
const bank = practice(curriculum.topics, [...glossary,...s2Glossary,...s3Glossary], [...timeline,...s2Timeline,...s3Timeline], photos);
const allDates = [...timeline,...s2Timeline,...s3Timeline];
for (const diagram of [...diagrams,...s2Diagrams,...s3Diagrams].filter(d=>d.kind==='sequence')) {
  const dates = diagram.events?.map(id=>allDates.find(e=>e.topicId===diagram.topicId && e.id===id));
  if (dates?.length !== 4 || !isLocalized(diagram.labels.answer) ||
      dates.some((e,i)=>!e || (i && dates[i-1].year>e.year))) fail('Broken sequence '+diagram.id);
}
for (const term of [...glossary,...s2Glossary,...s3Glossary]) {
  if (term.pictureId && !photos.some(p=>p.id===term.pictureId && p.topicId===term.topicIds[0])) fail('Missing glossary image '+term.id);
}
const items = [...questions,...s2Questions,...s3Questions,...bank.questions];
if(new Set(items.map(q=>q.id)).size !== items.length) fail('Duplicate assessment id');
for (const q of bank.questions) {
  if (q.timeline?.skill === 'sequence') {
    const years = q.timeline.eventIds.map(id => allDates.find(e => e.id === id && e.topicId === q.topicId)?.year);
    for (const locale of LOCALES) {
      for (const [index, label] of q.options.entries()) {
        const order = label[locale].split(' → ').map(Number);
        if (order.slice().sort().join() !== '1,2,3') fail('Invalid sequence option for ' + q.id);
        const chronological = order.every((position, i) => !i || years[position-1] > years[order[i-1]-1]);
        if (chronological !== (index === q.answer)) fail('Wrong sequence answer for ' + q.id);
      }
    }
  }
  if (!chapters.find(c=>c.id===q.topicId)?.sections.some(s=>s.id===q.noteAnchor)) fail('Unknown note for '+q.id);
  if (!isLocalized(q.stem) || !isLocalized(q.explanation) || !q.options[q.answer] || LOCALES.some(l=>new Set(q.options.map(o=>o[l])).size!==4)) fail('Invalid exercise '+q.id);
}
const atlas = [...maps, ...s2Maps, ...s3Maps];
const people = [...figures, ...s2Figures, ...s3Figures];
const visuals = [...diagrams, ...s2Diagrams, ...s3Diagrams];
for (const [label, count, minimum] of [
  ['distinct picture sources', new Set(photos.map(p => p.sourceUrl)).size, 300],
  ['maps', atlas.length, 80], ['figures', people.length, 150],
  ['timeline', allDates.length, 300], ['diagrams', visuals.length, 80],
  ['terms', allGradeGlossaryIds.length, 400], ['questions', items.length, 1460],
]) {
  if (count < minimum) fail(`Expected at least ${minimum} ${label}, got ${count}`);
}
if (new Set(photos.map(p => p.sourceUrl)).size !== photos.length) fail('Repeated picture source');
for (const map of atlas) {
  for (const {x, y} of map.points) {
    if (!(x >= 5 && x <= 395 && y >= 5 && y <= 305)) fail('Map marker outside frame in ' + map.id);
  }
}
for (const group of [photos, atlas, people, visuals, allDates]) {
  if (new Set(group.map(item => item.id)).size !== group.length) fail('Duplicate resource id across grades');
}
for (const chapter of chapters) {
  const sections = new Set(chapter.sections.map(s => s.id));
  if (sections.size !== chapter.sections.length) fail('Duplicate section in ' + chapter.id);
  for (const section of chapter.sections) {
    for (const task of section.investigations ?? []) {
      if (!/^https:\/\//.test(task.url) || !['reading','source','question','answer'].every(k=>isLocalized(task[k]))) fail('Invalid investigation in ' + section.id);
    }
  }
  const quiz = [...quizzes.sets, ...s2Quizzes.sets, ...s3Quizzes.sets].find(s => s.id === 'topic-' + chapter.id);
  if (new Set(quiz?.questionIds).size < (chapter.id === 'human-needs' ? 32 : 16)) {
    fail('Incomplete chapter self-check for ' + chapter.id);
  }
  const investigations = chapter.sections.flatMap(s => s.investigations ?? []);
  if (!investigations.length) fail('Missing source enquiry in ' + chapter.id);
  for (const [kind, minimum] of [['words', 4], ['dates', 4], ['sources', 4], ['order', 10]]) {
    const set = bank.sets.find(s => s.id === kind + '-' + chapter.id);
    if (!set || set.questionIds.length < minimum) fail('Incomplete practice set ' + kind + '-' + chapter.id);
  }
  const images = photos.filter(p=>p.topicId === chapter.id);
  for (const p of images) {
    if (p.section && !sections.has(p.section)) fail('Invalid section for ' + p.id);
    if (!(p.width > 0 && p.height > 0 && isLocalized(p.alt))) fail('Invalid image ' + p.id);
  }
  for (const person of people.filter(f => f.topicIds[0] === chapter.id && f.portrait)) {
    if (!images.some(p=>p.id === person.portrait)) fail('Unknown portrait for ' + person.id);
  }
}
const studies = readJson('src/data/senior.json');
const papers = readJson('src/data/dbq.json');
const essays = readJson('src/data/essays.json');
const seniorPhotos = readJson('src/data/senior-pictures.json');
const seniorMaps = readJson('src/data/senior-maps.json');
const coursePhotoIds = new Set([...photos, ...seniorPhotos].map(p=>p.id));
const courseMapIds = new Set([...atlas, ...seniorMaps].map(m=>m.id));
if (coursePhotoIds.size !== photos.length + seniorPhotos.length || courseMapIds.size !== atlas.length + seniorMaps.length) fail('Duplicate senior media ID');
for (const p of seniorPhotos) {
  if (!isLocalized(p.title) || !isLocalized(p.alt) || !p.credit || !p.licence || !p.sourceUrl.startsWith('https://') ||
      !(p.width>0 && p.height>0) || !existsSync(join('public',p.src))) fail('Invalid senior image '+p.id);
}
for (const m of seniorMaps) {
  if (m.paths.some(p=>!['ties','move','route','trade','river'].includes(p.type) || !p.d)) fail('Invalid senior map path '+m.id);
  if (!isLocalized(m.title) || !existsSync(join('public/maps',m.base+'.svg')) || m.points.length<3 ||
      m.points.some(p=>!isLocalized(p.label) || !(p.x>0 && p.x<400 && p.y>0 && p.y<310))) fail('Invalid senior map '+m.id);
}
const textbook = readJson('src/data/textbook.json');
const bookPhotos = new Set();
const readingText = new Set();
const imageQuestions = new Set();
const interpretations = new Set();
walkLocalized(textbook, 'textbook');
for (const row of textbook) {
  const id = row.id;
  if (!studies.some(s=>s.id===row.unit) || !new RegExp('^'+row.unit+'-[1-5]$').test(id) ||
      !isLocalized(row.question) || !isLocalized(row.judgement) || row.notes.length!==2 || !row.notes.every(isLocalized) ||
      row.dates.length!==2 || row.images.length!==2 || row.places.length<2 ||
      !['P','G','L'].includes(row.measure) || row.years.length<2 || !existsSync(join('public',row.base))) fail('Invalid book study '+id);
  if (!isLocalized(row.visual.question) || !isLocalized(row.visual.answer) ||
      !['percent','delta','gap','ratio','range'].includes(row.comparison) ||
      imageQuestions.has(row.visual.question.en)) fail('Invalid visual exercise '+id);
  imageQuestions.add(row.visual.question.en);
  const probe = row.interpretation;
  if (!probe || !isLocalized(probe.question) || !isLocalized(probe.answer) ||
      LOCALES.some(l=>probe.question[l]===row.question[l] || probe.answer[l]===row.judgement[l] ||
        interpretations.has(probe.question[l]) || interpretations.has(probe.answer[l]))) {
    fail('Check interpretation question and explanation '+id);
  } else {
    for (const l of LOCALES) {
      interpretations.add(probe.question[l]);
      interpretations.add(probe.answer[l]);
    }
  }
  const readings = readJson('src/data/book/'+id+'.json');
  if (readings.length!==2) fail('Missing paired readings in '+id);
  for (const [n,reading] of readings.entries()) {
    const { topic, paragraphs, further, document } = reading;
    if (topic !== row.topics[n]?.en || !isLocalized(row.topics[n]) ||
        !Array.isArray(paragraphs) || paragraphs.length < 2 || !paragraphs.every(isLocalized) ||
        !isLocalized(further) || (document && (!isLocalized(document.label) || !document.link?.startsWith('https://')))) {
      fail('Incomplete or misplaced reading '+id+' '+n);
      continue;
    }
    for (const [index, paragraph] of paragraphs.entries()) {
      const years = readingYears(paragraph.en);
      if (LOCALES.some(lang => readingYears(paragraph[lang]) !== years)) {
        fail('Check dates across translations in '+id+' reading '+(n+1)+' paragraph '+(index+1));
      }
    }
    for (const lang of LOCALES) {
      const body = paragraphs.map(p => p[lang]).join(' ');
      if (readingText.has(body) || body === row.notes[n][lang] || body.includes('[…]')) {
        fail('Repeated or excerpted reading '+id+' '+lang);
      }
      readingText.add(body);
      const url = new URL(further[lang]);
      if (url.protocol !== 'https:' || (url.hostname.endsWith('.wikipedia.org') && !url.searchParams.get('oldid'))) {
        fail('Invalid background reference '+id+' '+lang);
      }
    }
  }
  for (const p of row.images) {
    if (!isLocalized(p.title) || !existsSync(join('public',p.src)) || !p.credit || !p.licence ||
        !p.sourceUrl.startsWith('https://commons.wikimedia.org/wiki/File:') || bookPhotos.has(p.src)) fail('Invalid study image '+p.src);
    bookPhotos.add(p.src);
  }
  for (const [i,p] of row.places.entries()) {
    if (p.values.length!==row.years.length || !p.values.every(v=>Number.isFinite(v) && v>0) ||
        p.x<12 || p.x>388 || p.y<12 || p.y>298 ||
        row.places.slice(0,i).some(q=>Math.hypot(p.x-q.x,p.y-q.y)<25)) fail('Check study map or series '+id);
  }
}
console.log('Textbook studies',textbook.length,'with',bookPhotos.size,'illustrations.');
const chapterMaps = readJson('src/data/atlas.json');
walkLocalized(chapterMaps,'atlas',true);
walkLocalized(papers.filter(p=>p.unit),'challenges',true);
walkLocalized(essays.filter(e=>e.id.startsWith('e')),'setE',true);
if (chapterMaps.length!==studies.length) fail('Each senior chapter needs a map and cases');
const atlasPhotos = new Set(textbook.flatMap(x=>x.images.map(p=>p.sourceUrl)));
const atlasLinks = new Set();
for (const [i,chapter] of chapterMaps.entries()) {
  const {id,points,photos,cases,base} = chapter;
  if (id !== studies[i]?.id || points.length !== 3 || photos.length !== 2 || cases.length !== 5 ||
      !existsSync(join('public',base))) fail('Missing atlas material for '+id);
  for (const [j,p] of points.entries()) {
    if (!p.year || !isLocalized(p.name) || !isLocalized(p.body)) fail('Missing atlas text '+id+' '+j);
    if (!(p.x>=16 && p.x<=384 && p.y>=16 && p.y<=294) ||
        points.slice(0,j).some(q=>Math.hypot(p.x-q.x,p.y-q.y)<31)) fail('Check map position '+id+' '+j);
  }
  for (const p of photos) {
    if (!isLocalized(p.title) || !isLocalized(p.caption) || !existsSync(join('public',p.src)) ||
        !p.licence || !p.credit || !p.sourceUrl.startsWith('https://commons.wikimedia.org/wiki/File:') ||
        atlasPhotos.has(p.sourceUrl)) fail('Check atlas photograph '+p.src);
    atlasPhotos.add(p.sourceUrl);
  }
  for (const [j,c] of cases.entries()) {
    if (c.id !== id+'-'+(j+1) || !isLocalized(c.heading) || c.body.length!==2 ||
        c.body.some(p=>!isLocalized(p))) fail('Invalid case study '+c.id);
    for (const r of c.refs) {
      if (!r.url.startsWith('https://') || !isLocalized(r.label)) fail('Check reference '+c.id);
      atlasLinks.add(r.url);
    }
  }
}
console.log(chapterMaps.length,'chapter maps with',atlasLinks.size,'additional references.');
const gallery = readJson('src/data/photos.json');
walkLocalized(gallery,'photos',true);
const photoPairs = readJson('src/data/photo-pairs.json');
walkLocalized(photoPairs,'photo pairs',true);
for (const pair of photoPairs) {
  if (pair.ids.length !== 2 || new Set(pair.ids).size !== 2 || pair.ids.some(id => !gallery.some(p => p.id===id)) ||
      ![pair.title, pair.question, pair.answer].every(isLocalized)) fail('Invalid photograph comparison '+pair.ids);
}
const expectedGallery = new Map();
for (const topic of [...curriculum.topics, ...studies]) {
  for (let i = 1; i <= 5; i++) expectedGallery.set(topic.id+'-'+i, topic);
}
const fileKey = url => decodeURIComponent(url.split('File:').at(-1)).replaceAll(' ', '_').normalize();
const photoKeys = new Set([...atlasPhotos, ...[...photos, ...seniorPhotos].map(p=>p.sourceUrl)].map(fileKey));
for (const p of gallery) {
  const topic = expectedGallery.get(p.id);
  if (!topic || p.unit !== topic.id || p.grade !== topic.grade) fail('Check photograph topic '+p.id);
  expectedGallery.delete(p.id);
  if (!['archive','later','compare'].includes(p.kind) || !isLocalized(p.title) || !isLocalized(p.body) || !isLocalized(p.answer) || !isLocalized(p.alt) ||
      !p.credit.trim() || !/^(Public domain|CC0|CC BY(-SA)? (2\.0|2\.5|3\.0|4\.0)( DE)?)$/.test(p.licence) ||
      !p.sourceUrl.startsWith('https://commons.wikimedia.org/wiki/File:') || photoKeys.has(fileKey(p.sourceUrl))) {
    fail('Check photograph description, duplicate source or rights for '+p.id);
  }
  photoKeys.add(fileKey(p.sourceUrl));
  if (p.large && (p.large !== 'photos/detail/'+p.id+'.jpg' || !existsSync(join('public',p.large)))) {
    fail('Missing or mismatched large photograph '+p.id);
  }
  if (p.src !== 'photos/'+p.id+'.jpg' || !existsSync(join('public',p.src)) || !(p.width>0 && p.height>0)) {
    fail('Check photograph file for '+p.id);
  }
}
if (expectedGallery.size) fail('Missing photos for '+[...expectedGallery.keys()].join(', '));
console.log(gallery.length, 'gallery photographs across', curriculum.topics.length + studies.length, 'chapters.');

const investigations = readJson('src/data/investigations.json');
walkLocalized(investigations, 'investigations');
if (investigations.length !== studies.length) fail('Expect one investigation per unit');
for (const {id} of studies) {
  const lesson = investigations.find(row => row.id === id);
  if (!lesson || !courseMapIds.has('case-'+id) || !coursePhotoIds.has('case-'+id) ||
      !lesson.url.startsWith('https://') || !['title','citation','mapNote','document','question','answer'].every(k=>isLocalized(lesson[k])) ||
      lesson.sections.length !== 3 || !lesson.sections.every(s=>isLocalized(s.heading) && isLocalized(s.body)) ||
      lesson.parts.length !== 2 || !lesson.parts.every(p=>isLocalized(p.question) && isLocalized(p.answer)) ||
      lesson.criteria.length !== 4 || !lesson.criteria.every(isLocalized)) fail('Incomplete investigation '+id);
}
const synthesis = readJson('src/data/synthesis.json');
walkLocalized(synthesis,'synthesis');
walkLocalized(synthesis.filter(s=>s.cases),'caseGuides',true);
const essayQuestions = new Set(essays.map(e=>e.question.en));
const selections = new Set();
const casesById = new Map(chapterMaps.flatMap(a=>a.cases).map(c=>[c.id,c]));
for (const [i,m] of synthesis.entries()) {
  const lessons = m.refs.map(ref=>textbook.find(l=>l.id===ref));
  const key = (m.cases?'cases/':'notes/')+[...m.refs].sort().join('/');
  if (m.id!=='s'+String(i+1).padStart(2,'0') || ![5,6].includes(m.refs.length) ||
      lessons.some(l=>!l) || new Set(m.refs).size!==m.refs.length || selections.has(key) ||
      essayQuestions.has(m.question.en) || ![m.question,m.opening,m.transition,m.conclusion].every(isLocalized)) {
    fail('Invalid guided essay '+m.id);
    continue;
  }
  essayQuestions.add(m.question.en);
  selections.add(key);
  const body=[m.opening, ...lessons.flatMap(l=>m.cases ? casesById.get(l.id).body : [...l.notes,l.judgement]),m.transition,m.conclusion];
  if (body.map(p=>p.en).join(' ').split(/\s+/).length<500 ||
      ['zh-HK','zh-CN'].some(lang=>body.map(p=>p[lang]).join('').length<800)) {
    fail('Incomplete guided response '+m.id);
  }
}
console.log(synthesis.length,'guided essay questions with annotated responses');
const plans = readJson('src/data/paragraphs.json');
walkLocalized(plans,'paragraphs');
for (const s of studies) {
  if (textbook.filter(l=>l.unit===s.id).length!==5 || plans.filter(p=>p.unit===s.id).length!==3) fail('Missing chapter material '+s.id);
}
for (const [i,p] of plans.entries()) {
  if (p.id!=='p'+String(i+1).padStart(2,'0') || !isLocalized(p.paragraph) || !isLocalized(p.question) ||
      essayQuestions.has(p.question.en) || new Set(p.refs).size!==2 ||
      p.refs.some(id=>!textbook.some(t=>t.id===id && t.unit===p.unit))) fail('Invalid paragraph exercise '+p.id);
  essayQuestions.add(p.question.en);
}
console.log(essayQuestions.size,'essay questions including',plans.length,'paragraph exercises');
walkLocalized(essays,'essays');
for (const set of ['a','b','c','d','e']) {
  for (let n=1; n<=7; n++) {
    if (!essays.some(e=>e.id===set+n)) fail('Missing essay '+set+n);
  }
}
for (const e of essays) {
  if (!/^[abcde][1-7]$/.test(e.id) || !e.units.length || e.units.some(key=>!studies.some(s=>s.id===key)) ||
      !['question','evidence','analysis'].every(k=>isLocalized(e[k])) ||
      e.model.length<3 || !e.model.every(isLocalized)) fail('Invalid essay '+e.id);
  if (/^[de]/.test(e.id) && (e.model.length < 6 ||
      e.model.map(p=>p.en).join(' ').split(/\s+/).length < 500 ||
      ['zh-HK','zh-CN'].some(lang=>e.model.map(p=>p[lang]).join('').length < 800))) {
    fail('Expected a full-length model essay for '+e.id);
  }
}
const codes = ['I','A1','A2','A3i','A3ii','B4i','B4ii','B4iiia','B4iiib','B5i','B5ii'];
for (const code of codes) {
  if (!studies.some(s=>s.code===code) || !isLocalized(ui['strand'+code])) fail('Missing syllabus strand '+code);
}
walkLocalized(studies, 'senior');
walkLocalized(papers, 'dbq');
for (const rows of [studies, papers, essays]) {
  if (new Set(rows.map(row=>row.id)).size !== rows.length) fail('Duplicate study or paper ID');
}
for (const grade of ['s4','s5','s6']) {
  if (!studies.some(s=>s.grade===grade)) fail('Missing studies for '+grade);
}
for (const study of studies) {
  if (!/^s[456]$/.test(study.grade) || !codes.includes(study.code) || study.code[0]!==study.theme ||
      !coursePhotoIds.has(study.picture) || !coursePhotoIds.has(study.second) || study.picture===study.second ||
      !courseMapIds.has(study.map) || !isLocalized(study.visual) ||
      !isLocalized(study.title) || !isLocalized(study.aim) || study.sections.length < 4 ||
      study.sections.some(s=>!s.period || !isLocalized(s.heading) || !isLocalized(s.body))) {
    fail('Incomplete senior study '+study.id);
  }
  if (study.code!=='I' && !essays.some(e=>e.units.includes(study.id))) fail('Missing essay for '+study.id);
}
const courses = [...curriculum.topics, ...studies];
for (const topic of courses) {
  // The introduction and the two essay-only strands do not require source papers.
  if (['I','A3ii','B4iiib'].includes(topic.code)) continue;
  if (!papers.some(p=>p.id===topic.id && p.grade===topic.grade)) fail('Missing source paper for '+topic.id);
}
for (const paper of papers) {
  const junior = curriculum.topics.some(t=>t.id===paper.id);
  const challenge = chapterMaps.find(c=>c.id===paper.unit);
  const visual = paper.unit && paper.id === paper.unit+'-visual';
  if (visual && (!isLocalized(paper.mapNote) || !paper.url ||
      paper.picture !== 'visual-'+paper.unit || paper.map !== 'visual-'+paper.unit ||
      !seniorPhotos.some(p=>p.id===paper.picture) || !seniorMaps.some(m=>m.id===paper.map && isLocalized(m.reading)) ||
      !['en','zh-HK','zh-CN'].every(l=>paper.parts[2]?.model?.[l]?.split('\n\n').length >= 2))) {
    fail('Incomplete visual sources for '+paper.id);
  }
  if (paper.unit && (!challenge || (!visual && paper.id!==paper.unit+'-evidence') ||
      !studies.some(c=>c.id===paper.unit && !['I','A3ii','B4iiib'].includes(c.code)))) {
    fail('Invalid challenge paper '+paper.id);
  }
  if (!courses.some(c=>c.id===(paper.unit ?? paper.id) && c.grade===paper.grade) ||
      (junior ? !isLocalized(paper.bridge) || !studies.some(s=>s.id===paper.further) : !!paper.further)) {
    fail('Invalid level or study link for '+paper.id);
  }
  const photoExists = challenge && !visual ? challenge.photos.some(p=>p.src===paper.picture) : coursePhotoIds.has(paper.picture);
  if (!photoExists || !courseMapIds.has(paper.map) ||
      !['title','description','citation','document'].every(k=>isLocalized(paper[k])) ||
      (paper.url && !paper.url.startsWith('https://'))) fail('Invalid sources for '+paper.id);
  if (paper.table) {
    const { headings, labels, rows } = paper.table;
    if (!headings.every(isLocalized) || !rows.length ||
        (labels && (labels.length !== rows.length || !labels.every(isLocalized))) ||
        rows.some(row=>row.length !== headings.length - (labels ? 1 : 0) ||
          row.some(n=>!Number.isFinite(Number(n))))) fail('Invalid data table in '+paper.id);
  }
  const totals = [3, 4, junior ? 5 : 8];
  if (paper.parts.length !== totals.length) fail('Missing question in '+paper.id);
  paper.parts.forEach((part,i)=>{
    if (!isLocalized(part.question) || !isLocalized(part.model) ||
        part.criteria.some(c=>!isLocalized(c.text) || ![1,2].includes(c.marks)) ||
        part.criteria.reduce((sum,c)=>sum+c.marks,0) !== totals[i]) fail('Invalid marking scheme '+paper.id+' part '+(i+1));
  });
}
console.log(`Source practice covers ${papers.length} papers, ${papers.flatMap(p=>p.parts).length} marked parts, ${essays.length} essays and ${studies.length} senior studies with ${investigations.length} investigations.`);

const simMaps = {};
for (const name of readdirSync('src/data/simulations')) {
  if (!name.endsWith('-base-map.json')) continue;
  const map = readJson(join('src/data/simulations', name));
  simMaps[map.id] = map;
  if (map.width !== 960 || map.height !== 640 || map.viewBox !== '0 0 960 640') fail(`base map ${map.id} must be 960×640`);
  walkLocalized(map, `sim-map.${map.id}`);
}
function loadInteractive(grade) {
  const sims = readdirSync(`src/data/${grade}/simulations`).filter((name) => name.endsWith('.json')).map((name) => readJson(join(`src/data/${grade}/simulations`, name)));
  const diags = readdirSync(`src/data/${grade}/interactive-diagrams`).filter((name) => name.endsWith('.json')).map((name) => readJson(join(`src/data/${grade}/interactive-diagrams`, name)));
  return { sims, diags };
}
const s1Interactive = loadInteractive('s1');
const s2Interactive = loadInteractive('s2');
const s3Interactive = loadInteractive('s3');
const s1Sims = s1Interactive.sims;
const s1Diags = s1Interactive.diags;
const s2Sims = s2Interactive.sims;
const s2Diags = s2Interactive.diags;
const s3Sims = s3Interactive.sims;
const s3Diags = s3Interactive.diags;
if (s1Sims.length < 10) fail(`need 10+ S1 map simulations, got ${s1Sims.length}`);
if (s1Diags.length < 20) fail(`need 20+ S1 interactive diagrams, got ${s1Diags.length}`);
if (s1Sims.length + s1Diags.length < 30) fail(`need >= 30 unique S1 interactive SVGs, got ${s1Sims.length + s1Diags.length}`);
if (s2Sims.length < 11) fail(`need 11+ S2 map simulations, got ${s2Sims.length}`);
if (s2Diags.length < 19) fail(`need 19+ S2 interactive diagrams, got ${s2Diags.length}`);
if (s2Sims.length + s2Diags.length < 30) fail(`need >= 30 unique S2 interactive SVGs, got ${s2Sims.length + s2Diags.length}`);
if (s3Sims.length < 11) fail(`need 11+ S3 map simulations, got ${s3Sims.length}`);
if (s3Diags.length < 19) fail(`need 19+ S3 interactive diagrams, got ${s3Diags.length}`);
if (s3Sims.length + s3Diags.length < 30) fail(`need >= 30 unique S3 interactive SVGs, got ${s3Sims.length + s3Diags.length}`);
if (s1Sims.length + s1Diags.length + s2Sims.length + s2Diags.length + s3Sims.length + s3Diags.length < 90) {
  fail(`need >= 90 unique S1, S2 and S3 interactive SVGs, got ${s1Sims.length + s1Diags.length + s2Sims.length + s2Diags.length + s3Sims.length + s3Diags.length}`);
}
const svgIds = new Set();
const gradeTopics = { s1: topics, s2: s2Topics, s3: s3Topics };
function inFrame(x, y, w, h, label) {
  if (![x, y].every(Number.isFinite) || x < 0 || y < 0 || x > w || y > h) fail(`${label} is outside the ${w}×${h} frame`);
}
for (const [grade, pack] of [['s1', s1Interactive], ['s2', s2Interactive], ['s3', s3Interactive]]) {
  const topicSections = Object.fromEntries(gradeTopics[grade].map((topic) => [topic.id, new Set(topic.sections.map((section) => section.id))]));
  for (const sim of pack.sims) {
    walkLocalized(sim, `${grade}.sim.${sim.id}`);
    if (!sim.id || svgIds.has(sim.id)) fail(`duplicate or missing interactive SVG id ${sim.id}`);
    svgIds.add(sim.id);
    if (sim.grade !== grade || !topicSections[sim.topicId] || !topicSections[sim.topicId].has(sim.section)) fail(`invalid topic/section for simulation ${sim.id}`);
    for (const section of sim.alsoSections ?? []) {
      if (!topicSections[sim.topicId].has(section)) fail(`invalid alsoSection ${section} on ${sim.id}`);
    }
    if (!simMaps[sim.baseMapId]) fail(`simulation ${sim.id} missing base map ${sim.baseMapId}`);
    if (sim.periodId || sim.comicId) fail(`simulation ${sim.id} should not use periodId or comics links`);
    const factionIds = new Set(sim.factions.map((faction) => faction.id));
    const territoryIds = new Set(sim.territories.map((territory) => territory.id));
    for (const territory of sim.territories) {
      if (!factionIds.has(territory.faction)) fail(`simulation ${sim.id} territory ${territory.id} has unknown faction`);
      const nums = [...String(territory.d).matchAll(/-?\d+(?:\.\d+)?/g)].map(Number);
      for (let i = 0; i < nums.length; i += 2) inFrame(nums[i], nums[i + 1], 960, 640, `simulation ${sim.id} territory ${territory.id}`);
      const corners = [];
      for (let i = 0; i < nums.length; i += 2) {
        const pt = [nums[i], nums[i + 1]];
        if (!corners.some((seen) => seen[0] === pt[0] && seen[1] === pt[1])) corners.push(pt);
      }
      const axisAligned = corners.length === 4
        && corners.every((pt, index) => {
          const next = corners[(index + 1) % corners.length];
          return pt[0] === next[0] || pt[1] === next[1];
        });
      if (axisAligned) fail(`simulation ${sim.id} territory ${territory.id} is a 4-corner axis-aligned rectangle`);
      if (territory.label) inFrame(territory.label.x, territory.label.y, 960, 640, `simulation ${sim.id} label ${territory.id}`);
    }
    for (const capital of sim.capitals) {
      inFrame(capital.x, capital.y, 960, 640, `simulation ${sim.id} capital ${capital.id}`);
      if (capital.territoryId && !territoryIds.has(capital.territoryId)) fail(`simulation ${sim.id} capital ${capital.id} unknown territory`);
    }
    if (!sim.phases?.length) fail(`simulation ${sim.id} has no phases`);
    for (const phase of sim.phases) {
      for (const territoryId of territoryIds) {
        if (!phase.ownership?.[territoryId] || !factionIds.has(phase.ownership[territoryId])) fail(`simulation ${sim.id} phase ${phase.id} missing ownership for ${territoryId}`);
      }
      for (const arrow of phase.arrows ?? []) {
        inFrame(arrow.from[0], arrow.from[1], 960, 640, `simulation ${sim.id} arrow ${arrow.id} from`);
        inFrame(arrow.to[0], arrow.to[1], 960, 640, `simulation ${sim.id} arrow ${arrow.id} to`);
      }
    }
  }
  for (const diagram of pack.diags) {
    walkLocalized(diagram, `${grade}.diag.${diagram.id}`);
    if (!diagram.id || svgIds.has(diagram.id)) fail(`duplicate or missing interactive SVG id ${diagram.id}`);
    svgIds.add(diagram.id);
    if (diagram.grade !== grade || diagram.viewBox !== '0 0 960 560' || !topicSections[diagram.topicId] || !topicSections[diagram.topicId].has(diagram.section)) {
      fail(`invalid interactive diagram ${diagram.id}`);
    }
    for (const section of diagram.alsoSections ?? []) {
      if (!topicSections[diagram.topicId].has(section)) fail(`invalid alsoSection ${section} on ${diagram.id}`);
    }
    const nodeIds = new Set(diagram.nodes.map((node) => node.id));
    const edgeIds = new Set(diagram.edges.map((edge) => edge.id));
    for (const node of diagram.nodes) {
      if (node.x < 0 || node.y < 0 || node.x + node.w > 960 || node.y + node.h > 560) fail(`diagram ${diagram.id} node ${node.id} outside frame`);
    }
    for (const edge of diagram.edges) {
      if (!nodeIds.has(edge.from) || !nodeIds.has(edge.to)) fail(`diagram ${diagram.id} edge ${edge.id} references a missing node`);
    }
    if (!diagram.modes?.length) fail(`diagram ${diagram.id} has no modes`);
    for (const mode of diagram.modes) {
      if (!mode.steps?.length) fail(`diagram ${diagram.id} mode ${mode.id} has no steps`);
      for (const step of mode.steps) {
        for (const id of step.highlightNodes ?? []) {
          if (!(step.visibleNodes ?? []).includes(id)) fail(`diagram ${diagram.id} highlights hidden node ${id}`);
        }
        for (const id of step.highlightEdges ?? []) {
          if (!(step.visibleEdges ?? []).includes(id)) fail(`diagram ${diagram.id} highlights hidden edge ${id}`);
        }
        for (const id of [...(step.visibleNodes ?? []), ...(step.highlightNodes ?? [])]) {
          if (!nodeIds.has(id)) fail(`diagram ${diagram.id} step ${step.id} unknown node ${id}`);
        }
        for (const id of [...(step.visibleEdges ?? []), ...(step.highlightEdges ?? [])]) {
          if (!edgeIds.has(id)) fail(`diagram ${diagram.id} step ${step.id} unknown edge ${id}`);
        }
      }
    }
  }
}
console.log(`${s1Sims.length} S1 map simulations and ${s1Diags.length} S1 interactive diagrams`);
console.log(`${s2Sims.length} S2 map simulations and ${s2Diags.length} S2 interactive diagrams`);
console.log(`${s3Sims.length} S3 map simulations and ${s3Diags.length} S3 interactive diagrams`);

if (errors.length) {
  console.error(`check failed with ${errors.length} error(s):`);
  for (const error of errors) console.error(`- ${error}`);
  process.exit(1);
}

console.log(`check: ${curriculum.topics.length} topics; ${topics.length} S1 lessons; ${s2Topics.length} S2 lessons; ${s3Topics.length} S3 lessons; ${glossary.length + s2Glossary.length + s3Glossary.length} glossary terms; ${timeline.length + s2Timeline.length + s3Timeline.length} timeline events; ${figures.length + s2Figures.length + s3Figures.length} figures; ${maps.length + s2Maps.length + s3Maps.length} maps; ${pictures.length + s2Pictures.length + s3Pictures.length} pictures; ${diagrams.length + s2Diagrams.length + s3Diagrams.length} diagrams; ${items.length} questions.`);
