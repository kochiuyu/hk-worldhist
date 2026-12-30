// Automated visual, geometric, and interactive QA for all S1, S2 and S3 SVG simulations.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:net';
import { once } from 'node:events';
import path from 'node:path';
import { preview } from 'astro';
import { chromium } from 'playwright-core';

const executablePath = process.env.CHROMIUM_PATH || ['/usr/bin/google-chrome', '/usr/bin/chromium'].find(existsSync);
const shotsDir = process.env.SIM_SHOTS_DIR || '';
const reportOut = process.env.SIM_REPORT_OUT || (shotsDir ? path.join(shotsDir, 'sim-qa-failures.txt') : '');

const simIds = [
  'stone-age-farming-spread',
  'four-river-valley-civilisations',
  'bronze-age-valley-links',
  'greek-city-states-wars',
  'roman-expansion-split',
  'germanic-invasions-feudal',
  'islamic-caliphate-expansion',
  'medieval-eurasia-contact-routes',
  'early-hk-clans-communities',
  'early-hk-heritage-sites',
  'renaissance-printing-spread',
  'reformation-religious-map',
  'industrial-napoleonic-europe',
  'voyages-tordesillas',
  'atlantic-triangular-trade',
  'colonial-africa-asia',
  'thirteen-colonies-revolution',
  'us-westward-monroe',
  'american-civil-war',
  'hk-territorial-expansion',
  'hk-victoria-entrepot',
  'wwi-alliances-fronts',
  'interwar-aggression-1930s',
  'wwii-europe-pacific',
  'post-1945-settlement',
  'iron-curtain-nato',
  'cold-war-flashpoints',
  'sino-soviet-detente',
  'eastern-bloc-collapse',
  'un-cooperation-network',
  'hk-urban-growth-20c',
  'hk-regional-global-role',
];

function simFile(simId) {
  const s1 = path.join('src/data/s1/simulations', `${simId}.json`);
  const s2 = path.join('src/data/s2/simulations', `${simId}.json`);
  const s3 = path.join('src/data/s3/simulations', `${simId}.json`);
  if (existsSync(s1)) return s1;
  if (existsSync(s2)) return s2;
  if (existsSync(s3)) return s3;
  return '';
}

const locales = [
  ['en', ''],
  ['zh-HK', 'zh-hk/'],
  ['zh-CN', 'zh-cn/'],
];

const viewports = [
  ['desktop', { width: 1280, height: 900 }],
  ['mobile', { width: 390, height: 844 }],
];

// Representative phases to screenshot when SIM_SHOTS_DIR is set (desktop zh-HK).
const keyShots = {};

// Pure-Node polygon geometry helpers for territory self-intersection and overlap checks.
function parsePolygonRings(d) {
  const tokens = d.match(/[MLZmlz]|-?\d+(?:\.\d+)?/g) || [];
  const rings = [];
  let current = [];
  let cmd = '';
  let i = 0;
  while (i < tokens.length) {
    const t = tokens[i];
    if (/^[MLZmlz]$/.test(t)) {
      cmd = t;
      i++;
      if (cmd === 'Z' || cmd === 'z') {
        if (current.length) rings.push(current);
        current = [];
      }
      continue;
    }
    if (cmd === 'M' || cmd === 'L') {
      const x = Number(tokens[i]);
      const y = Number(tokens[i + 1]);
      i += 2;
      if (cmd === 'M' && current.length) {
        rings.push(current);
        current = [];
      }
      current.push([x, y]);
      if (cmd === 'M') cmd = 'L';
    } else {
      i++;
    }
  }
  if (current.length) rings.push(current);
  return rings.map((ring) => {
    const cleaned = [];
    for (const p of ring) {
      const prev = cleaned[cleaned.length - 1];
      if (!prev || Math.hypot(p[0] - prev[0], p[1] - prev[1]) > 1e-5) cleaned.push(p);
    }
    if (cleaned.length > 1) {
      const first = cleaned[0];
      const last = cleaned[cleaned.length - 1];
      if (Math.hypot(first[0] - last[0], first[1] - last[1]) < 1e-5) cleaned.pop();
    }
    return cleaned;
  }).filter((r) => r.length >= 3);
}

function ringArea(ring) {
  let sum = 0;
  for (let i = 0; i < ring.length; i++) {
    const [x1, y1] = ring[i];
    const [x2, y2] = ring[(i + 1) % ring.length];
    sum += x1 * y2 - x2 * y1;
  }
  return Math.abs(sum) / 2;
}

function ringBBox(ring) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const [x, y] of ring) {
    if (x < minX) minX = x;
    if (y < minY) minY = y;
    if (x > maxX) maxX = x;
    if (y > maxY) maxY = y;
  }
  return { minX, minY, maxX, maxY };
}

function cross(ax, ay, bx, by, cx, cy) {
  return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
}

function properSegmentsIntersect(p1, p2, p3, p4) {
  const eps = 1e-4;
  const d1 = cross(p3[0], p3[1], p4[0], p4[1], p1[0], p1[1]);
  const d2 = cross(p3[0], p3[1], p4[0], p4[1], p2[0], p2[1]);
  const d3 = cross(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1]);
  const d4 = cross(p1[0], p1[1], p2[0], p2[1], p4[0], p4[1]);
  return ((d1 > eps && d2 < -eps) || (d1 < -eps && d2 > eps))
    && ((d3 > eps && d4 < -eps) || (d3 < -eps && d4 > eps));
}

function hasSelfIntersection(ring) {
  const n = ring.length;
  for (let i = 0; i < n; i++) {
    const a1 = ring[i];
    const a2 = ring[(i + 1) % n];
    for (let j = i + 2; j < n; j++) {
      if (i === 0 && j === n - 1) continue;
      const b1 = ring[j];
      const b2 = ring[(j + 1) % n];
      if (properSegmentsIntersect(a1, a2, b1, b2)) {
        return { i, j, a1, a2, b1, b2 };
      }
    }
  }
  return null;
}

function pointInRing(x, y, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    const intersect = ((yi > y) !== (yj > y)) && (x < ((xj - xi) * (y - yi)) / (yj - yi) + xi);
    if (intersect) inside = !inside;
  }
  return inside;
}

function pointInMulti(x, y, rings) {
  let inside = false;
  for (const r of rings) if (pointInRing(x, y, r)) inside = !inside;
  return inside;
}

function checkStaticGeometry() {
  const issues = [];
  for (const simId of simIds) {
    const file = simFile(simId);
    if (!file) {
      issues.push(`missing simulation json for ${simId}`);
      continue;
    }
    if (!file) {
      issues.push(`missing simulation json for ${simId}`);
      continue;
    }
    const sim = JSON.parse(readFileSync(file, 'utf8'));
    const parsed = sim.territories.map((t) => {
      const rings = parsePolygonRings(t.d);
      const area = rings.reduce((acc, r) => acc + ringArea(r), 0);
      const bboxes = rings.map(ringBBox);
      const bbox = {
        minX: Math.min(...bboxes.map((b) => b.minX)),
        minY: Math.min(...bboxes.map((b) => b.minY)),
        maxX: Math.max(...bboxes.map((b) => b.maxX)),
        maxY: Math.max(...bboxes.map((b) => b.maxY)),
      };
      for (let ri = 0; ri < rings.length; ri++) {
        const hit = hasSelfIntersection(rings[ri]);
        if (hit) issues.push(`polygon self-intersection ${simId} territory "${t.id}" ring ${ri} edges (${hit.i},${hit.j})`);
      }
      return { id: t.id, rings, area, bbox };
    });

    for (let i = 0; i < parsed.length; i++) {
      for (let j = i + 1; j < parsed.length; j++) {
        const a = parsed[i];
        const b = parsed[j];
        const ix0 = Math.max(a.bbox.minX, b.bbox.minX);
        const iy0 = Math.max(a.bbox.minY, b.bbox.minY);
        const ix1 = Math.min(a.bbox.maxX, b.bbox.maxX);
        const iy1 = Math.min(a.bbox.maxY, b.bbox.maxY);
        if (ix1 <= ix0 || iy1 <= iy0) continue;
        const w = ix1 - ix0;
        const h = iy1 - iy0;
        const nx = Math.min(60, Math.max(16, Math.ceil(w / 4)));
        const ny = Math.min(60, Math.max(16, Math.ceil(h / 4)));
        let insideBoth = 0;
        for (let gy = 0; gy < ny; gy++) {
          const y = iy0 + ((gy + 0.5) / ny) * h;
          for (let gx = 0; gx < nx; gx++) {
            const x = ix0 + ((gx + 0.5) / nx) * w;
            if (pointInMulti(x, y, a.rings) && pointInMulti(x, y, b.rings)) insideBoth++;
          }
        }
        const overlapArea = (insideBoth / (nx * ny)) * (w * h);
        const minArea = Math.min(a.area, b.area);
        if (minArea > 0 && overlapArea / minArea > 0.002) {
          issues.push(`polygon overlap ${simId}: ${a.id} / ${b.id} (${((overlapArea / minArea) * 100).toFixed(2)}% of smaller)`);
        }
      }
    }

    const skipCapitalIds = new Set(['kedah', 'parthia', 'xiakou']);
    const byId = Object.fromEntries(parsed.map((p) => [p.id, p]));
    for (const cap of sim.capitals || []) {
      if (!cap.territoryId || skipCapitalIds.has(cap.id)) continue;
      const t = byId[cap.territoryId];
      if (t && !pointInMulti(cap.x, cap.y, t.rings)) {
        issues.push(`capital outside territory ${simId}: "${cap.id}" (${cap.x},${cap.y}) not in "${cap.territoryId}"`);
      }
    }

    if (simId === 'chibi-feishui-tactical') {
      let gapCount = 0;
      let overlapCount = 0;
      for (let y = 20; y <= 620; y += 10) {
        for (let x = 20; x <= 940; x += 10) {
          let hits = 0;
          for (const t of parsed) {
            if (pointInMulti(x, y, t.rings)) hits++;
          }
          if (hits === 0) gapCount++;
          else if (hits > 1) overlapCount++;
        }
      }
      if (gapCount > 0) issues.push(`polygon coverage gap ${simId}: ${gapCount} uncovered grid point(s)`);
      if (overlapCount > 0) issues.push(`polygon coverage overlap ${simId}: ${overlapCount} multi-covered grid point(s)`);
    }
  }
  return issues;
}

async function auditState(page, simId, phaseIndex) {
  return page.evaluate(({ id, phaseIdx }) => {
    const root = document.querySelector(`[data-map-sim="${id}"]`);
    if (!root) return { issues: [`missing simulation ${id}`] };
    const svg = root.querySelector(':scope svg');
    if (!svg) return { issues: [`missing svg in ${id}`] };
    const svgBox = svg.getBoundingClientRect();
    const issues = [];

    if (id !== 'qin-unification-war') {
      const caption = root.querySelector('figcaption')?.textContent || '';
      if (/戰國疆域|战国疆域|Warring States/i.test(caption)) {
        issues.push(`stale Warring States disclaimer in figcaption for ${id}: "${caption.slice(0, 80)}"`);
      }
    }

    function isRendered(el) {
      if (!el || el.hasAttribute('hidden') || el.classList.contains('is-hidden')) return false;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || Number(st.opacity) === 0) return false;
      let cur = el.parentElement;
      while (cur && cur !== root) {
        if (cur.hasAttribute('hidden') || cur.classList.contains('is-hidden')) return false;
        const pst = getComputedStyle(cur);
        if (pst.display === 'none' || pst.visibility === 'hidden' || Number(pst.opacity) === 0) return false;
        cur = cur.parentElement;
      }
      const txt = (el.textContent || '').trim();
      if (el.tagName.toLowerCase() === 'text' && !txt) return false;
      return true;
    }

    function boxesOverlap(a, b, pad = 0.6) {
      return a.left + pad < b.right && a.right - pad > b.left
        && a.top + pad < b.bottom && a.bottom - pad > b.top;
    }

    function boxInside(inner, outer, tol = 2.0) {
      return inner.left >= outer.left - tol
        && inner.top >= outer.top - tol
        && inner.right <= outer.right + tol
        && inner.bottom <= outer.bottom + tol;
    }

    function labelKind(el) {
      if (el.classList.contains('state-label')) return 'state';
      if (el.closest('.capital')) return 'capital';
      if (el.closest('.passes')) return 'pass';
      if (el.closest('.campaign-arrow')) return 'arrow';
      if (el.closest('.river-labels')) return 'river';
      if (el.closest('.terrain')) return 'terrain';
      if (el.closest('.lake-labels')) return 'lake';
      if (el.closest('.waters')) return 'water';
      if (el.closest('.sim-wall, .sim-divider')) return 'wall';
      if (el.closest('.north')) return 'north';
      if (el.closest('.badge-mark')) return 'badge';
      return 'other';
    }

    // 1. Main map text checks (excluding nested insets).
    const allTexts = [...svg.querySelectorAll('text')].filter((el) => {
      if (el.closest('.sim-inset')) return false;
      if (el.closest('.capital.is-dim')) return false;
      if (el.closest('.campaign-arrow.is-muted')) return false;
      return isRendered(el);
    });

    const textItems = [];
    for (const el of allTexts) {
      const box = el.getBoundingClientRect();
      if (box.width < 1 || box.height < 1) continue;
      const text = el.textContent.trim();
      const kind = labelKind(el);
      textItems.push({ el, box, text, kind });
      if (!boxInside(box, svgBox, 2.5)) {
        issues.push(`clipped text [${kind}] "${text}"`);
      }
    }

    for (let i = 0; i < textItems.length; i++) {
      for (let j = i + 1; j < textItems.length; j++) {
        const a = textItems[i];
        const b = textItems[j];
        if (boxesOverlap(a.box, b.box, 0.8)) {
          issues.push(`text overlap [${a.kind}] "${a.text}" / [${b.kind}] "${b.text}"`);
        }
      }
    }

    // 2. Text vs active unrelated markers (.capital circle, .passes path).
    const markers = [
      ...[...svg.querySelectorAll('.capital:not(.is-dim) circle')].filter((el) => !el.closest('.sim-inset') && isRendered(el))
        .map((el) => ({ el, owner: el.closest('.capital'), kind: 'capital-dot', name: el.closest('.capital')?.getAttribute('data-capital') || '', box: el.getBoundingClientRect() })),
      ...[...svg.querySelectorAll('.passes path')].filter((el) => !el.closest('.sim-inset') && isRendered(el))
        .map((el) => ({ el, owner: el.closest('g'), kind: 'pass-mark', name: el.closest('g')?.querySelector('text')?.textContent?.trim() || '', box: el.getBoundingClientRect() })),
    ];

    for (const m of markers) {
      if (!boxInside(m.box, svgBox, 2.0)) {
        issues.push(`clipped marker [${m.kind}] ${m.name}`);
      }
      for (const t of textItems) {
        if (t.kind === 'badge' || t.kind === 'north') continue;
        if (m.owner && m.owner.contains(t.el)) continue;
        if (boxesOverlap(t.box, m.box, 0.4)) {
          issues.push(`text/marker collision [${t.kind}] "${t.text}" vs ${m.kind}(${m.name})`);
        }
      }
    }

    // 3. North arrow and badge-mark bounds.
    const north = svg.querySelector('.north');
    if (north && isRendered(north)) {
      const nb = north.getBoundingClientRect();
      if (!boxInside(nb, svgBox, 2.0)) {
        issues.push(`clipped north arrow (${nb.left.toFixed(1)},${nb.top.toFixed(1)}..${nb.right.toFixed(1)},${nb.bottom.toFixed(1)} vs svg ${svgBox.left.toFixed(1)},${svgBox.top.toFixed(1)}..${svgBox.right.toFixed(1)},${svgBox.bottom.toFixed(1)})`);
      }
    }
    const badgeRect = svg.querySelector('.badge-mark rect');
    const badgeText = svg.querySelector('.badge-mark text');
    if (badgeRect && badgeText && isRendered(badgeText)) {
      const br = badgeRect.getBoundingClientRect();
      const bt = badgeText.getBoundingClientRect();
      if (!boxInside(bt, br, 1.0)) {
        issues.push(`badge overflow "${badgeText.textContent.trim()}"`);
      }
    }

    // 4. Nested insets: title inside header, inset labels inside inset-map and non-overlapping, key main texts clear of inset frame.
    const insets = [...svg.querySelectorAll('.sim-inset')];
    for (const inset of insets) {
      const insetId = inset.getAttribute('data-inset') || 'inset';
      const header = inset.querySelector('.inset-header');
      const title = inset.querySelector('.inset-title');
      if (header && title) {
        const hb = header.getBoundingClientRect();
        const tb = title.getBoundingClientRect();
        if (!boxInside(tb, hb, 1.5)) issues.push(`inset title overflow [${insetId}] "${title.textContent.trim()}"`);
      }
      const frame = inset.querySelector('.inset-frame');
      if (frame) {
        const fb = frame.getBoundingClientRect();
        if (!boxInside(fb, svgBox, 3.0)) issues.push(`inset frame clipped [${insetId}]`);
        for (const t of textItems) {
          if (t.kind === 'state' || t.kind === 'capital' || t.kind === 'arrow' || t.kind === 'pass') {
            if (boxesOverlap(t.box, fb, 1.0)) {
              issues.push(`main text covered by inset [${insetId}]: [${t.kind}] "${t.text}"`);
            }
          }
        }
      }
      const sub = inset.querySelector('.inset-map');
      if (sub) {
        const subBox = sub.getBoundingClientRect();
        const subLabels = [...sub.querySelectorAll('text')].filter(isRendered).map((el) => ({
          el,
          text: el.textContent.trim(),
          box: el.getBoundingClientRect(),
        }));
        for (const sl of subLabels) {
          if (!boxInside(sl.box, subBox, 2.0)) {
            issues.push(`inset label clipped [${insetId}] "${sl.text}"`);
          }
        }
        for (let i = 0; i < subLabels.length; i++) {
          for (let j = i + 1; j < subLabels.length; j++) {
            if (boxesOverlap(subLabels[i].box, subLabels[j].box, 0.6)) {
              issues.push(`inset text overlap [${insetId}] "${subLabels[i].text}" / "${subLabels[j].text}"`);
            }
          }
        }
      }
    }

    // 5. Connected arrowheads on main map and inset arrows.
    function parseHead(d) {
      const nums = (d || '').match(/-?\d+(?:\.\d+)?/g)?.map(Number) || [];
      if (nums.length < 6) return null;
      const tip = [nums[0], nums[1]];
      const b1 = [nums[2], nums[3]];
      const b2 = [nums[4], nums[5]];
      const base = [(b1[0] + b2[0]) / 2, (b1[1] + b2[1]) / 2];
      const headLen = Math.hypot(tip[0] - base[0], tip[1] - base[1]);
      return { tip, base, headLen };
    }
    const arrows = [...svg.querySelectorAll('.campaign-arrow')];
    for (const ag of arrows) {
      const arrowId = ag.getAttribute('data-arrow') || ag.closest('.sim-inset')?.getAttribute('data-inset') || 'arrow';
      const halo = ag.querySelector('.arrow-halo');
      const head = ag.querySelector('.arrow-head');
      if (!halo || !head) {
        issues.push(`arrow missing halo/head [${arrowId}]`);
        continue;
      }
      const parsedHead = parseHead(head.getAttribute('d'));
      if (!parsedHead || parsedHead.headLen < 0.2) {
        issues.push(`arrow degenerate head [${arrowId}]`);
        continue;
      }
      const total = halo.getTotalLength();
      const endPt = halo.getPointAtLength(total);
      const dist = Math.hypot(endPt.x - parsedHead.base[0], endPt.y - parsedHead.base[1]);
      const dx = (parsedHead.tip[0] - parsedHead.base[0]) / parsedHead.headLen;
      const dy = (parsedHead.tip[1] - parsedHead.base[1]) / parsedHead.headLen;
      const along = (endPt.x - parsedHead.base[0]) * dx + (endPt.y - parsedHead.base[1]) * dy;
      if (dist > parsedHead.headLen * 0.4 + 1.0 || along < -0.5) {
        issues.push(`disconnected arrowhead [${arrowId}] dist=${dist.toFixed(2)} headLen=${parsedHead.headLen.toFixed(2)} along=${along.toFixed(2)}`);
      }
    }

    // 6. Balance bar horizontal overflow.
    const balanceItems = [...root.querySelectorAll('.balance-bar li')];
    for (const li of balanceItems) {
      if (li.scrollWidth > li.clientWidth + 1.5) {
        issues.push(`balance-bar overflow "${li.textContent.trim()}" (${li.scrollWidth} > ${li.clientWidth})`);
      }
    }

    // 7. Qin expansion phase 1 must not say "秦亡".
    if (id === 'qin-expansion-collapse' && phaseIdx === 1) {
      const noteText = root.querySelector('[data-balance-note]')?.textContent || '';
      const phaseText = root.querySelector('.phase-copy')?.textContent || '';
      if (noteText.includes('秦亡') || phaseText.includes('秦亡')) {
        issues.push(`historical bug: qin-expansion-collapse p1 contains "秦亡"`);
      }
    }

    // 8. Scrubber uniqueness (checked once at phase 0).
    if (phaseIdx === 0) {
      const steps = [...root.querySelectorAll('[data-phase-step]')];
      const fullSeen = new Set();
      const lblSeen = new Set();
      for (const btn of steps) {
        const lbl = btn.querySelector('.phase-step-label')?.textContent?.trim() || '';
        const full = btn.textContent.replace(/\s+/g, ' ').trim();
        if (!lbl) issues.push(`empty stepLabel on phase ${btn.dataset.phaseStep}`);
        if (lblSeen.has(lbl)) issues.push(`duplicate stepLabel "${lbl}"`);
        lblSeen.add(lbl);
        if (fullSeen.has(full)) issues.push(`duplicate scrubber button "${full}"`);
        fullSeen.add(full);
      }
    }

    return { issues };
  }, { id: simId, phaseIdx: phaseIndex });
}

async function auditInteractions(page, simId, locale, annexedYears) {
  return page.evaluate(({ id, loc, annexedMap }) => {
    const root = document.querySelector(`[data-map-sim="${id}"]`);
    const issues = [];
    const card = root.querySelector('[data-info-card]');
    const titleEl = root.querySelector('[data-info-title]');
    const bodyEl = root.querySelector('[data-info-body]');
    const closeBtn = root.querySelector('[data-info-close]');

    const checkCard = (kind, itemId) => {
      if (card.hidden) {
        issues.push(`info card stayed hidden on ${kind} ${itemId}`);
        return;
      }
      const title = (titleEl.textContent || '').trim();
      const body = (bodyEl.textContent || '').trim();
      if (!title || !body) issues.push(`empty info card on ${kind} ${itemId}`);
      if (body.includes('都城：。')) issues.push(`broken capital punctuation "都城：。" on ${kind} ${itemId}`);
      if (loc === 'en' && body.includes('。')) issues.push(`Chinese period in en info card on ${kind} ${itemId}: "${body}"`);
    };

    const territories = [...root.querySelectorAll('[data-territory]')];
    for (const t of territories) {
      const tid = t.getAttribute('data-territory');
      t.dispatchEvent(new MouseEvent('click', { bubbles: true }));
      checkCard('territory', tid);
      const body = (bodyEl.textContent || '').trim();
      const ay = annexedMap[tid];
      if (typeof ay === 'number' && ay < 0 && body.includes(String(Math.abs(ay)))) {
        if (loc === 'en' && !body.includes('BCE')) {
          issues.push(`negative annexedYear missing BCE on ${tid}: "${body}"`);
        } else if (loc !== 'en' && !body.includes('前')) {
          issues.push(`negative annexedYear missing 前 on ${tid}: "${body}"`);
        }
      }
    }

    const capitals = [...root.querySelectorAll('[data-capital]:not(.is-dim)')];
    for (const c of capitals) {
      const cid = c.getAttribute('data-capital');
      c.dispatchEvent(new MouseEvent('click', { bubbles: true }));
      checkCard('capital', cid);
    }

    if (closeBtn) closeBtn.click();
    if (!card.hidden) issues.push(`info card did not close`);
    return issues;
  }, { id: simId, loc: locale, annexedMap: annexedYears });
}

const staticIssues = checkStaticGeometry();
const annexedBySim = Object.fromEntries(simIds.map((simId) => {
  const file = simFile(simId);
  const sim = JSON.parse(readFileSync(file, 'utf8'));
  return [simId, Object.fromEntries(sim.territories.map((t) => [t.id, t.annexedYear]))];
}));

const probe = createServer().listen(0, '127.0.0.1');
await once(probe, 'listening');
const { port } = probe.address();
probe.close();
await once(probe, 'close');
const server = await preview({ logLevel: 'silent', server: { host: '127.0.0.1', port } });
const base = `http://127.0.0.1:${server.port}/hk-worldhist/`;
const browser = await chromium.launch({ executablePath, args: ['--no-sandbox'] });

const failures = [...staticIssues];
const pageErrors = [];
const badResponses = [];
if (shotsDir) mkdirSync(shotsDir, { recursive: true });

try {
  for (const [locale, prefix] of locales) {
    for (const [viewportName, viewport] of viewports) {
      const page = await browser.newPage({ viewport });
      page.on('pageerror', (err) => pageErrors.push(`${locale} ${viewportName}: ${err.message}`));
      page.on('console', (msg) => {
        if (msg.type() === 'error') pageErrors.push(`${locale} ${viewportName} console: ${msg.text()}`);
      });
      page.on('response', (res) => {
        if (res.status() >= 400) badResponses.push(`${locale} ${viewportName}: ${res.status()} ${res.url()}`);
      });

      await page.goto(`${base}${prefix}simulations/`, { waitUntil: 'networkidle' });
      // Wait for fonts so text bounding boxes match final rendering.
      await page.evaluate(() => document.fonts.ready);

      for (const simId of simIds) {
        await page.locator(`[data-sim-tab="${simId}"]`).click();
        const root = page.locator(`[data-map-sim="${simId}"]`);
        await root.waitFor({ state: 'visible' });
        await root.scrollIntoViewIfNeeded();
        const steps = await root.locator('[data-phase-step]').count();
        for (let step = 0; step < steps; step++) {
          await root.locator(`[data-phase-step="${step}"]`).click();
          await page.waitForTimeout(30);
          const result = await auditState(page, simId, step);
          if (result.issues.length) {
            failures.push(`${locale} ${viewportName} ${simId} p${step}: ${result.issues.join('; ')}`);
          }
          if (step === 0 || step === steps - 1) {
            const interIssues = await auditInteractions(page, simId, locale, annexedBySim[simId]);
            if (interIssues.length) {
              failures.push(`${locale} ${viewportName} ${simId} p${step} [interact]: ${interIssues.join('; ')}`);
            }
          }
          if (shotsDir && locale === 'zh-HK' && viewportName === 'desktop' && (keyShots[simId] || []).includes(step)) {
            await root.scrollIntoViewIfNeeded();
            await page.waitForTimeout(40);
            await root.screenshot({ path: path.join(shotsDir, `${simId}-p${step}-zh-HK-desktop.png`) });
          }
          if (shotsDir && locale === 'en' && viewportName === 'desktop' && (
            (simId === 'han-xiongnu-silk-road' && step === 2)
            || (simId === 'tang-empire-maritime-routes' && step === 4)
            || (simId === 'chibi-feishui-tactical' && step === 4)
            || (simId === 'qin-unification-war' && step === 0)
            || (simId === 'sui-grand-canal' && step === 4)
            || (simId === 'neolithic-xia-shang-zhou' && step === 0)
            || (simId === 'north-south-migration-jiangnan' && step === 1)
            || (simId === 'sui-founding-conquest-chen' && step === 3)
            || (simId === 'tang-cultural-diplomacy-map' && step === 4)
            || (simId === 'tang-guangzhou-tuen-mun' && step === 4)
          )) {
            await root.scrollIntoViewIfNeeded();
            await page.waitForTimeout(40);
            await root.screenshot({ path: path.join(shotsDir, `${simId}-p${step}-en-desktop.png`) });
          }
          if (shotsDir && locale === 'zh-HK' && viewportName === 'mobile' && (
            (simId === 'qin-unification-war' && step === 0)
            || (simId === 'han-xiongnu-silk-road' && step === 2)
            || (simId === 'tang-empire-maritime-routes' && step === 4)
            || (simId === 'chibi-feishui-tactical' && step === 4)
            || (simId === 'qin-expansion-collapse' && step === 1)
            || (simId === 'neolithic-xia-shang-zhou' && step === 0)
            || (simId === 'north-south-migration-jiangnan' && step === 1)
            || (simId === 'sui-founding-conquest-chen' && step === 3)
            || (simId === 'tang-cultural-diplomacy-map' && step === 4)
            || (simId === 'tang-guangzhou-tuen-mun' && step === 4)
          )) {
            await root.scrollIntoViewIfNeeded();
            await page.waitForTimeout(40);
            await root.screenshot({ path: path.join(shotsDir, `${simId}-p${step}-zh-HK-mobile.png`) });
          }
        }
      }
      await page.close();
    }
  }
} finally {
  await browser.close();
  await server.stop();
}

for (const e of pageErrors) failures.push(`pageerror: ${e}`);
for (const r of badResponses) failures.push(`http error: ${r}`);

if (failures.length) {
  if (reportOut) {
    mkdirSync(path.dirname(reportOut), { recursive: true });
    writeFileSync(reportOut, failures.join('\n') + '\n');
  }
  console.error(`simulation QA failed with ${failures.length} item(s):`);
  for (const failure of failures.slice(0, 60)) console.error(`- ${failure}`);
  if (failures.length > 60) console.error(`... and ${failures.length - 60} more (full list in ${reportOut || 'stdout'})`);
  process.exit(1);
}

console.log(`simulation QA: 0 failures across ${simIds.length} simulations, all phases, 3 locales, desktop and mobile.`);
