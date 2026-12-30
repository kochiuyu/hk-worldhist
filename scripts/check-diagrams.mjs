// Probe institutional diagrams for clipped labels and overlapping boxes.
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:net';
import { once } from 'node:events';
import { preview } from 'astro';
import { chromium } from 'playwright-core';

const executablePath = process.env.CHROMIUM_PATH || ['/usr/bin/google-chrome', '/usr/bin/chromium'].find(existsSync);
const shotsDir = process.env.DIAGRAM_SHOTS_DIR || '';
const diagrams = [
  'palaeolithic-neolithic-life',
  'historical-sources-dating',
  'civilisation-six-pillars',
  'irrigation-surplus-hierarchy',
  'four-river-valley-compare',
  'athens-sparta-compare',
  'roman-republic-empire',
  'roman-legacy-flow',
  'feudal-pyramid-obligations',
  'medieval-manor-system',
  'medieval-church-lifestyles',
  'five-pillars-community',
  'pre-medieval-medieval-contacts',
  'crusades-causes-exchange',
  'house-of-wisdom-translation',
  'islamic-science-contributions',
  'clan-hall-lineage',
  'walled-village-feng-shui',
  'four-heritage-festivals',
  'festivals-heritage-compare',
  'medieval-renaissance-worldview',
  'catholic-protestant-split',
  'scientific-revolution-method',
  'enlightenment-thinkers',
  'industrial-revolution-shift',
  'french-revolution-estates',
  'mughal-ottoman-governance',
  'expansion-motives-enablers',
  'mercantilism-extraction-cycle',
  'qing-tokugawa-meiji-responses',
  'road-to-independence',
  'us-separation-of-powers',
  'sectionalism-emancipation',
  'chinese-labourers-railroad',
  'hk-colonial-governance',
  'hk-entrepot-mechanics',
  'hk-segregation-plague',
  'tung-wah-po-leung-kuk',
  'hk-minorities-contributions',
  'main-causes-wwi',
  'trench-total-war',
  'versailles-league-weakness',
  'depression-totalitarianism',
  'appeasement-road-wwii',
  'wwii-turning-impact',
  'capitalism-communism-divide',
  'cold-war-phases',
  'nuclear-deterrence-arms',
  'gorbachev-soviet-collapse',
  'post-cold-war-world',
  'un-principal-organs',
  'un-humanitarian-agencies',
  'cultural-scientific-cooperation',
  'hk-constitutional-evolution',
  'hk-economic-transformation',
  'hk-housing-welfare-gov',
  'hk-cultural-identity',
  'hk-joint-declaration-handover',
];
const locales = [
  ['en', ''],
  ['zh-HK', 'zh-hk/'],
  ['zh-CN', 'zh-cn/'],
];
const viewports = [
  ['desktop', { width: 1280, height: 800 }],
  ['mobile', { width: 390, height: 844 }],
];

async function report(page, diagramId, viewportName) {
  return page.evaluate(({ id, vp }) => {
    const root = document.querySelector(`[data-interactive-diagram="${id}"]`);
    if (!root) return { missing: true, issues: [`missing diagram ${id}`] };
    const svg = root.querySelector('[data-diagram-svg]');
    const svgBox = svg.getBoundingClientRect();
    const scale = svgBox.width / 960;
    const issues = [];
    const nodes = [...root.querySelectorAll('[data-node]')].filter((node) => !node.classList.contains('is-off'));
    const nodeBoxes = nodes.map((node) => {
      const card = node.querySelector('.node-card').getBoundingClientRect();
      return { id: node.getAttribute('data-node'), box: card };
    });
    for (let i = 0; i < nodeBoxes.length; i++) {
      for (let j = i + 1; j < nodeBoxes.length; j++) {
        const a = nodeBoxes[i];
        const b = nodeBoxes[j];
        const hit = a.box.x + 0.6 < b.box.x + b.box.width && a.box.x + a.box.width > b.box.x + 0.6
          && a.box.y + 0.6 < b.box.y + b.box.height && a.box.y + a.box.height > b.box.y + 0.6;
        if (hit) issues.push(`node overlap ${a.id} / ${b.id}`);
      }
    }
    const minLabelPx = vp === 'mobile' ? 13 : 14;
    const minSubPx = vp === 'mobile' ? 11 : 11.5;
    const texts = [...root.querySelectorAll('.node-label, .node-sublabel, .edge-label')].filter((text) => {
      const group = text.closest('.is-off');
      return !group;
    });
    const textBoxes = texts.map((text) => ({
      text: text.textContent.trim(),
      box: text.getBoundingClientRect(),
      node: text.closest('[data-node]')?.getAttribute('data-node') ?? null,
      cls: text.classList.contains('node-label') ? 'label' : text.classList.contains('node-sublabel') ? 'sub' : 'edge',
      px: parseFloat(getComputedStyle(text).fontSize) * scale,
    }));
    for (const item of textBoxes) {
      if (item.box.width < 1 || item.box.height < 1) issues.push(`empty text ${item.text}`);
      const floor = item.cls === 'label' ? minLabelPx : minSubPx;
      if (item.px < floor - 0.05) {
        issues.push(`small ${item.cls} font ${item.px.toFixed(1)}px < ${floor}px: "${item.text}"`);
      }
      if (item.node) {
        const card = nodeBoxes.find((node) => node.id === item.node)?.box;
        if (card) {
          const clipped = item.box.x < card.x - 1 || item.box.y < card.y - 1
            || item.box.x + item.box.width > card.x + card.width + 1
            || item.box.y + item.box.height > card.y + card.height + 1;
          if (clipped) issues.push(`text clip ${item.node}: ${item.text}`);
        }
      } else if (
        item.box.x < svgBox.x - 2 || item.box.y < svgBox.y - 2
        || item.box.x + item.box.width > svgBox.x + svgBox.width + 2
        || item.box.y + item.box.height > svgBox.y + svgBox.height + 2
      ) {
        issues.push(`edge label outside svg: ${item.text}`);
      }
    }
    for (let i = 0; i < textBoxes.length; i++) {
      for (let j = i + 1; j < textBoxes.length; j++) {
        const a = textBoxes[i];
        const b = textBoxes[j];
        const hit = a.box.x + 0.4 < b.box.x + b.box.width && a.box.x + a.box.width > b.box.x + 0.4
          && a.box.y + 0.4 < b.box.y + b.box.height && a.box.y + a.box.height > b.box.y + 0.4;
        if (hit) issues.push(`text overlap "${a.text}" / "${b.text}"`);
      }
    }
    return { missing: false, issues, nodes: nodeBoxes.length, texts: textBoxes.length };
  }, { id: diagramId, vp: viewportName });
}

const probe = createServer().listen(0, '127.0.0.1');
await once(probe, 'listening');
const { port } = probe.address();
probe.close();
await once(probe, 'close');
const server = await preview({ logLevel: 'silent', server: { host: '127.0.0.1', port } });
const base = `http://127.0.0.1:${server.port}/hk-worldhist/`;
const browser = await chromium.launch({ executablePath, args: ['--no-sandbox'] });
const failures = [];
if (shotsDir) mkdirSync(shotsDir, { recursive: true });

try {
  for (const [locale, prefix] of locales) {
    for (const [viewportName, viewport] of viewports) {
      const page = await browser.newPage({ viewport });
      page.on('pageerror', (err) => failures.push(`${locale} ${viewportName} pageerror: ${err.message}`));
      page.on('console', (msg) => {
        if (msg.type() === 'error') failures.push(`${locale} ${viewportName} console: ${msg.text()}`);
      });
      await page.goto(`${base}${prefix}diagrams/`, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      for (const diagramId of diagrams) {
        await page.locator(`[data-diagram-tab="${diagramId}"]`).click();
        const root = page.locator(`[data-interactive-diagram="${diagramId}"]`);
        await root.scrollIntoViewIfNeeded();
        const modes = await root.locator('[data-diagram-mode]').evaluateAll((buttons) => buttons.map((button) => button.dataset.diagramMode));
        for (const mode of modes) {
          await root.locator(`[data-diagram-mode="${mode}"]`).click();
          const steps = await root.locator('[data-diagram-step]').count();
          for (let step = 0; step < steps; step++) {
            await root.locator(`[data-diagram-step="${step}"]`).click();
            const result = await report(page, diagramId, viewportName);
            if (result.issues.length) {
              failures.push(`${locale} ${viewportName} ${diagramId} ${mode} step ${step}: ${result.issues.join('; ')}`);
            }
            if (shotsDir && (locale === 'zh-HK' || locale === 'en') && viewportName === 'desktop') {
              if (diagramId === 'tang-three-departments' && (step === 2 || step === 3)) {
                await page.waitForTimeout(40);
                await root.screenshot({ path: `${shotsDir}/${diagramId}-s${step}-${locale}-desktop.png` });
              }
            }
          }
        }
        if (shotsDir && (locale === 'zh-HK' || locale === 'en') && viewportName === 'desktop') {
          await root.locator('[data-diagram-mode]').first().click();
          await root.locator('[data-diagram-step="0"]').click();
          await page.waitForTimeout(40);
          await root.screenshot({ path: `${shotsDir}/${diagramId}-${locale}-desktop.png` });
        }
        if (shotsDir && locale === 'zh-HK' && viewportName === 'mobile' && diagramId === 'tang-three-departments') {
          await root.locator('[data-diagram-step="3"]').click();
          await page.waitForTimeout(40);
          await root.screenshot({ path: `${shotsDir}/${diagramId}-zh-HK-mobile.png` });
        }
      }
      await page.close();
    }
  }
} finally {
  await browser.close();
  await server.stop();
}

if (failures.length) {
  if (shotsDir) writeFileSync(`${shotsDir}/diagram-qa-failures.txt`, failures.join('\n') + '\n');
  console.error(`diagram QA failed with ${failures.length} state(s):`);
  for (const failure of failures.slice(0, 40)) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`diagram QA: 0 overlaps, 0 clips, readable font sizes across ${diagrams.length} diagrams, all modes/steps, 3 locales, desktop and mobile.`);
