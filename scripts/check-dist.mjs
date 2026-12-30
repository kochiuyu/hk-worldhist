import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const BASE = '/hk-worldhist';
const DIST = 'dist';
const errors = [];

function fail(message) {
  errors.push(message);
}

function walk(dir, acc = []) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path, acc);
    else acc.push(path);
  }
  return acc;
}

if (!existsSync(DIST)) {
  console.error('dist/ is missing. Run npm run build first.');
  process.exit(1);
}

const curriculum = JSON.parse(readFileSync('src/data/curriculum.json', 'utf8'));
const figures = [
  ...JSON.parse(readFileSync('src/data/s1/figures.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s2/figures.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s3/figures.json', 'utf8')),
];
const quizzes = {
  sets: [
    ...JSON.parse(readFileSync('src/data/s1/quizzes.json', 'utf8')).sets,
    ...JSON.parse(readFileSync('src/data/s2/quizzes.json', 'utf8')).sets,
    ...JSON.parse(readFileSync('src/data/s3/quizzes.json', 'utf8')).sets,
  ],
};
const pictures = [
  ...JSON.parse(readFileSync('src/data/senior-pictures.json','utf8')),
  ...JSON.parse(readFileSync('src/data/s1/pictures.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s2/pictures.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s3/pictures.json', 'utf8')),
];
const maps = [
  ...JSON.parse(readFileSync('src/data/senior-maps.json','utf8')),
  ...JSON.parse(readFileSync('src/data/s1/maps.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s2/maps.json', 'utf8')),
  ...JSON.parse(readFileSync('src/data/s3/maps.json', 'utf8')),
];
const s1Topics = curriculum.topics.filter((topic) => topic.grade === 's1' && topic.status === 'available');
const s2Topics = curriculum.topics.filter((topic) => topic.grade === 's2' && topic.status === 'available');
const s3Topics = curriculum.topics.filter((topic) => topic.grade === 's3' && topic.status === 'available');

const papers = JSON.parse(readFileSync('src/data/dbq.json', 'utf8'));
const essays = JSON.parse(readFileSync('src/data/essays.json', 'utf8'));
const plans = JSON.parse(readFileSync('src/data/paragraphs.json','utf8'));
const synthesis = JSON.parse(readFileSync('src/data/synthesis.json','utf8'));
const chapterMaps = JSON.parse(readFileSync('src/data/atlas.json','utf8'));
const textbook = JSON.parse(readFileSync('src/data/textbook.json','utf8'));
const senior = JSON.parse(readFileSync('src/data/senior.json', 'utf8'));
const localePrefixes = ['', 'zh-hk/', 'zh-cn/'];
const expected = [];
for (const prefix of localePrefixes) {
  expected.push(`${prefix}`);
  expected.push(prefix+'library/', prefix+'photos/');
  expected.push(prefix+'dbq/', prefix+'senior/', prefix+'essays/');
  for (const essay of [...essays, ...synthesis, ...plans]) expected.push(prefix+'essays/'+essay.id+'/');
  for (const paper of papers) expected.push(prefix+'dbq/'+paper.id+'/');
  for (const lesson of textbook) expected.push(prefix+'senior/'+lesson.id.replace('-', '/')+'/');
  for (const study of senior) expected.push(prefix+'senior/'+study.id+'/');
  for (const grade of ['s1','s2','s3','s4','s5','s6']) expected.push(prefix+grade+'/');
  expected.push(`${prefix}timeline/`);
  expected.push(`${prefix}figures/`);
  expected.push(`${prefix}glossary/`);
  expected.push(`${prefix}simulations/`);
  expected.push(`${prefix}diagrams/`);
  expected.push(`${prefix}revision/`);
  expected.push(`${prefix}revision/missed/`);
  for (const topic of s1Topics) expected.push(`${prefix}s1/${topic.id}/`);
  for (const topic of s2Topics) expected.push(`${prefix}s2/${topic.id}/`);
  for (const topic of s3Topics) expected.push(`${prefix}s3/${topic.id}/`);
  for (const topic of curriculum.topics.filter(t => t.status === 'available')) {
    for (const kind of ['words', 'dates', 'sources', 'order']) {
      expected.push(`${prefix}revision/${kind}-${topic.id}/`);
    }
  }
  for (const figure of figures) expected.push(`${prefix}figures/${figure.id}/`);
  for (const set of quizzes.sets) expected.push(`${prefix}revision/${set.id}/`);
}

for (const route of expected) {
  const file = join(DIST, route, 'index.html');
  if (!existsSync(file)) fail(`missing route ${BASE}/${route}`);
}

for (const topic of curriculum.topics.filter((item) => item.status === 'upcoming')) {
  for (const prefix of localePrefixes) {
    const file = join(DIST, `${prefix}${topic.grade}/${topic.id}/index.html`);
    if (existsSync(file)) fail(`upcoming topic should not have a lesson page: ${BASE}/${prefix}${topic.grade}/${topic.id}/`);
  }
}

const htmlFiles = walk(DIST).filter((path) => path.endsWith('.html'));
const hrefs = [];
const anchors = new Map();
for (const file of htmlFiles) {
  const html = readFileSync(file, 'utf8');
  const ids = new Set();
  for (const [, id] of html.matchAll(/\sid="([^"]+)"/g)) {
    if (ids.has(id)) fail(`${file} duplicate id: ${id}`);
    ids.add(id);
  }
  for (const [, attribute, refs] of html.matchAll(/\s(aria-controls|aria-labelledby|aria-describedby|for)="([^"]+)"/g)) {
    for (const id of refs.trim().split(/\s+/)) {
      if (!ids.has(id)) fail(`${file} ${attribute} points to missing id: ${id}`);
    }
  }
  if ((html.match(/<h1\b/g) ?? []).length !== 1) fail(`${file} must have one main heading`);
  const relative = file.slice(DIST.length + 1).replaceAll('\\', '/');
  const language = relative.startsWith('zh-hk/') ? 'zh-HK' : relative.startsWith('zh-cn/') ? 'zh-CN' : 'en';
  if (!html.includes(`<html lang="${language}"`)) fail(`${file} expected document language ${language}`);
  if (!html.includes('<main') || !html.includes('<header') || !html.includes('<footer') || !html.includes('<nav')) {
    fail(`${file} missing accessible landmarks`);
  }
  if (html.includes('Chiu Yu KO') || html.includes('高肖玉') || html.includes('Prof. Chiu Yu KO')) {
    fail(`${file} contains a personal name that must not appear on the website`);
  }
  for (const [, src] of html.matchAll(/\ssrc="([^"]+)"/g)) {
    if (/\.(jpe?g|png|svg|webp)$/i.test(src.split('?')[0])) {
      const page = `https://example.org${BASE}/${file.slice(DIST.length + 1).replaceAll('\\', '/')}`;
      const url = new URL(src, page);
      if (url.origin === 'https://example.org') {
        const relative = decodeURIComponent(url.pathname.slice(BASE.length + 1));
        const asset = join(DIST, relative);
        if (!existsSync(asset) || !statSync(asset).isFile() || statSync(asset).size === 0) {
          fail(`${file} broken image: ${src}`);
        }
      }
    }
  }
  anchors.set(file, ids);
  for (const match of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    hrefs.push({ file, href: match[1] });
  }
}

const origin = 'https://example.org';
let fragments = 0;
for (const { file, href } of hrefs) {
  const page = `${origin}${BASE}/${file.slice(DIST.length + 1).replaceAll('\\', '/')}`;
  const url = new URL(href, page);
  if (url.origin !== origin) continue;
  if (!url.pathname.startsWith(`${BASE}/`) && url.pathname !== BASE) {
    fail(`${file} has root link outside base: ${href}`);
    continue;
  }
  const relative = decodeURIComponent(url.pathname.slice(BASE.length + 1));
  const target = join(DIST, relative, relative.endsWith('/') || !relative ? 'index.html' : '');
  const asset = join(DIST, relative);
  const resolved = existsSync(target) && statSync(target).isFile() ? target : (existsSync(asset) && statSync(asset).isFile() ? asset : null);
  if (!resolved) {
    fail(`${file} broken internal link: ${href}`);
  } else if (url.hash && anchors.has(resolved)) {
    fragments++;
    if (!anchors.get(resolved).has(decodeURIComponent(url.hash.slice(1)))) fail(`${file} missing anchor: ${href}`);
  }
}

if (!existsSync(join(DIST, '.nojekyll')) && !existsSync('public/.nojekyll')) fail('missing .nojekyll');
for (const chapter of chapterMaps) {
  const asset = join(DIST, chapter.base);
  if (!existsSync(asset) || statSync(asset).size === 0) fail('Missing chapter map '+chapter.base);
}
const photoGallery = JSON.parse(readFileSync('src/data/photos.json', 'utf8'));
for (const picture of [...pictures, ...photoGallery, ...chapterMaps.flatMap(c=>c.photos)]) {
  if (picture.large && !existsSync(join(DIST,picture.large))) fail('Missing detail image '+picture.large);
  const asset = join(DIST, picture.src);
  if (!existsSync(asset) || statSync(asset).size === 0) fail(`dist missing picture ${picture.src}`);
}
for (const map of maps) {
  const asset = join(DIST, 'maps', `${map.base}.svg`);
  if (!existsSync(asset) || statSync(asset).size === 0) fail(`dist missing map ${map.base}.svg`);
}

function loadInteractive(grade) {
  const sims = readdirSync(`src/data/${grade}/simulations`).filter((name) => name.endsWith('.json')).map((name) => JSON.parse(readFileSync(join(`src/data/${grade}/simulations`, name), 'utf8')));
  const diags = readdirSync(`src/data/${grade}/interactive-diagrams`).filter((name) => name.endsWith('.json')).map((name) => JSON.parse(readFileSync(join(`src/data/${grade}/interactive-diagrams`, name), 'utf8')));
  return { sims, diags };
}
const s1Interactive = loadInteractive('s1');
const s2Interactive = loadInteractive('s2');
const s3Interactive = loadInteractive('s3');
if (s1Interactive.sims.length + s1Interactive.diags.length < 30) fail(`need >= 30 unique S1 interactive SVGs, got ${s1Interactive.sims.length + s1Interactive.diags.length}`);
if (s2Interactive.sims.length + s2Interactive.diags.length < 30) fail(`need >= 30 unique S2 interactive SVGs, got ${s2Interactive.sims.length + s2Interactive.diags.length}`);
if (s3Interactive.sims.length + s3Interactive.diags.length < 30) fail(`need >= 30 unique S3 interactive SVGs, got ${s3Interactive.sims.length + s3Interactive.diags.length}`);
if (s1Interactive.sims.length + s1Interactive.diags.length + s2Interactive.sims.length + s2Interactive.diags.length + s3Interactive.sims.length + s3Interactive.diags.length < 90) {
  fail(`need >= 90 unique S1, S2 and S3 interactive SVGs, got ${s1Interactive.sims.length + s1Interactive.diags.length + s2Interactive.sims.length + s2Interactive.diags.length + s3Interactive.sims.length + s3Interactive.diags.length}`);
}
for (const prefix of localePrefixes) {
  const simHub = readFileSync(join(DIST, `${prefix}simulations/index.html`), 'utf8');
  const diagHub = readFileSync(join(DIST, `${prefix}diagrams/index.html`), 'utf8');
  for (const [grade, pack] of [['s1', s1Interactive], ['s2', s2Interactive], ['s3', s3Interactive]]) {
    for (const sim of pack.sims) {
      if (!simHub.includes(`id="sim-${sim.id}"`) || !simHub.includes(`data-map-sim="${sim.id}"`)) fail(`${prefix}simulations/ missing ${sim.id}`);
      const lesson = readFileSync(join(DIST, `${prefix}${grade}/${sim.topicId}/index.html`), 'utf8');
      if (!lesson.includes(`id="sim-${sim.id}"`) || !lesson.includes(`data-map-sim="${sim.id}"`)) fail(`${prefix}${grade}/${sim.topicId}/ missing simulation ${sim.id}`);
    }
    for (const diagram of pack.diags) {
      if (!diagHub.includes(`id="diag-${diagram.id}"`) || !diagHub.includes(`data-interactive-diagram="${diagram.id}"`)) fail(`${prefix}diagrams/ missing ${diagram.id}`);
      const lesson = readFileSync(join(DIST, `${prefix}${grade}/${diagram.topicId}/index.html`), 'utf8');
      if (!lesson.includes(`id="diag-${diagram.id}"`) || !lesson.includes(`data-interactive-diagram="${diagram.id}"`)) fail(`${prefix}${grade}/${diagram.topicId}/ missing diagram ${diagram.id}`);
    }
  }
}

if (errors.length) {
  console.error(`check:dist failed with ${errors.length} error(s):`);
  for (const error of errors) console.error(`- ${error}`);
  process.exit(1);
}

console.log(`check:dist: ${expected.length} locale routes present; ${htmlFiles.length} HTML files scanned; ${fragments} fragment links checked.`);
