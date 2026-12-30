import type {
  DiagramAnchor,
  DiagramEdge,
  DiagramNode,
  InteractiveDiagramData,
  Locale,
} from './types';

const modules = import.meta.glob(['../data/s1/interactive-diagrams/*.json', '../data/s2/interactive-diagrams/*.json', '../data/s3/interactive-diagrams/*.json'], { eager: true });

export const interactiveDiagrams: InteractiveDiagramData[] = Object.values(modules)
  .map((mod) => ((mod as { default: InteractiveDiagramData }).default ?? mod) as InteractiveDiagramData)
  .sort((a, b) => a.id.localeCompare(b.id));

export const interactiveDiagramsById = new Map(interactiveDiagrams.map((item) => [item.id, item]));
export const interactiveDiagramsByTopic = new Map<string, InteractiveDiagramData[]>();
export const interactiveDiagramsBySection = new Map<string, InteractiveDiagramData[]>();
for (const diagram of interactiveDiagrams) {
  for (const topicId of [diagram.topicId, ...(diagram.alsoTopicIds ?? [])]) {
    const list = interactiveDiagramsByTopic.get(topicId) ?? [];
    list.push(diagram);
    interactiveDiagramsByTopic.set(topicId, list);
  }
  for (const section of [diagram.section, ...(diagram.alsoSections ?? [])]) {
    const key = `${diagram.topicId}:${section}`;
    const list = interactiveDiagramsBySection.get(key) ?? [];
    list.push(diagram);
    interactiveDiagramsBySection.set(key, list);
    for (const topicId of diagram.alsoTopicIds ?? []) {
      const alsoKey = `${topicId}:${section}`;
      const alsoList = interactiveDiagramsBySection.get(alsoKey) ?? [];
      alsoList.push(diagram);
      interactiveDiagramsBySection.set(alsoKey, alsoList);
    }
  }
}

export function getInteractiveDiagram(id: string): InteractiveDiagramData {
  const diagram = interactiveDiagramsById.get(id);
  if (!diagram) throw new Error(`Unknown interactive diagram: ${id}`);
  return diagram;
}

export function nodeAnchor(node: DiagramNode, anchor: DiagramAnchor): [number, number] {
  if (anchor === 'top') return [node.x + node.w / 2, node.y];
  if (anchor === 'bottom') return [node.x + node.w / 2, node.y + node.h];
  if (anchor === 'left') return [node.x, node.y + node.h / 2];
  return [node.x + node.w, node.y + node.h / 2];
}

function inset(point: [number, number], toward: [number, number], amount: number): [number, number] {
  const dx = toward[0] - point[0];
  const dy = toward[1] - point[1];
  const len = Math.hypot(dx, dy) || 1;
  return [point[0] + (dx / len) * amount, point[1] + (dy / len) * amount];
}

export function edgeGeometry(
  edge: DiagramEdge,
  nodes: Map<string, DiagramNode>,
): { d: string; labelX: number; labelY: number; tip: [number, number]; neck: [number, number] } {
  const from = nodes.get(edge.from);
  const to = nodes.get(edge.to);
  if (!from || !to) throw new Error(`Edge ${edge.id} references a missing node`);
  const start = nodeAnchor(from, edge.fromAnchor);
  const end = nodeAnchor(to, edge.toAnchor);
  let points: [number, number][];
  if (edge.route === 'curve') {
    const curve = edge.curve ?? 48;
    const bendLeft = edge.fromAnchor === 'left' || edge.toAnchor === 'left' || (edge.fromAnchor === 'bottom' && edge.toAnchor === 'bottom');
    const mx = (start[0] + end[0]) / 2 + (bendLeft ? -curve : curve);
    const my = (start[1] + end[1]) / 2 + (edge.fromAnchor === 'bottom' && edge.toAnchor === 'bottom' ? curve : 0);
    const samples: [number, number][] = [];
    for (let i = 0; i <= 16; i++) {
      const t = i / 16;
      const mt = 1 - t;
      samples.push([
        mt * mt * start[0] + 2 * mt * t * mx + t * t * end[0],
        mt * mt * start[1] + 2 * mt * t * my + t * t * end[1],
      ]);
    }
    points = samples;
  } else if (edge.route === 'orthogonal') {
    const vertical = edge.fromAnchor === 'top' || edge.fromAnchor === 'bottom';
    if (vertical) {
      const midY = edge.mid ?? (start[1] + end[1]) / 2;
      points = [start, [start[0], midY], [end[0], midY], end];
    } else {
      const midX = edge.mid ?? (start[0] + end[0]) / 2;
      points = [start, [midX, start[1]], [midX, end[1]], end];
    }
  } else {
    points = [start, end];
  }
  const tip = points[points.length - 1];
  const prev = points[points.length - 2] ?? points[0];
  const neck = inset(tip, prev, 11);
  const trimmed = [...points.slice(0, -1), neck];
  const d = `M${trimmed.map((point) => `${point[0].toFixed(1)} ${point[1].toFixed(1)}`).join('L')}`;
  const mid = points[Math.floor(points.length / 2)];
  return { d, labelX: mid[0], labelY: mid[1], tip, neck };
}

export function arrowHeadPath(tip: [number, number], neck: [number, number]): string {
  const dx = tip[0] - neck[0];
  const dy = tip[1] - neck[1];
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len;
  const uy = dy / len;
  const px = -uy;
  const py = ux;
  const headLen = 12.4;
  const headHalf = 5.1;
  const base = [tip[0] - ux * headLen, tip[1] - uy * headLen];
  return `M${tip[0].toFixed(1)} ${tip[1].toFixed(1)}L${(base[0] + px * headHalf).toFixed(1)} ${(base[1] + py * headHalf).toFixed(1)}L${(base[0] - px * headHalf).toFixed(1)} ${(base[1] - py * headHalf).toFixed(1)}Z`;
}

export function edgeLabelOffset(edge: DiagramEdge, locale: Locale) {
  return locale === 'en' && edge.labelOffsetEn ? edge.labelOffsetEn : (edge.labelOffset ?? { x: 0, y: -10 });
}

function estimateCharWidth(ch: string, fontSize: number): number {
  if (/[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]/.test(ch)) return fontSize * 1.0;
  if (ch === ' ') return fontSize * 0.28;
  if (/[·,.():;!?'"’‘“”\-]/.test(ch)) return fontSize * 0.35;
  if (/[A-Z]/.test(ch)) return fontSize * 0.68;
  return fontSize * 0.56;
}

function estimateTextWidth(text: string, fontSize: number, bold = false): number {
  let w = 0;
  for (const ch of text) w += estimateCharWidth(ch, fontSize);
  return bold ? w * 1.06 : w;
}

function isCjkBreakAfter(ch: string): boolean {
  return /[·、，／：；）)]/.test(ch);
}

function splitCjkBalanced(chars: string[], maxLines: number, maxWidth: number, fontSize: number, bold: boolean): string[] {
  const n = chars.length;
  if (maxLines <= 1 || n <= 1) return [chars.join('').trim()].filter(Boolean);
  if (maxLines === 2) {
    let bestSplit = Math.ceil(n / 2);
    let bestScore = Infinity;
    for (let i = 1; i < n; i++) {
      const a = chars.slice(0, i).join('').trim();
      const b = chars.slice(i).join('').trim();
      if (!a || !b) continue;
      const wa = estimateTextWidth(a, fontSize, bold);
      const wb = estimateTextWidth(b, fontSize, bold);
      const overflow = Math.max(0, wa - maxWidth) + Math.max(0, wb - maxWidth);
      const punctBonus = isCjkBreakAfter(chars[i - 1]) ? -fontSize * 1.4 : 0;
      const score = overflow * 12 + Math.abs(wa - wb) + punctBonus;
      if (score < bestScore) {
        bestScore = score;
        bestSplit = i;
      }
    }
    return [chars.slice(0, bestSplit).join('').trim(), chars.slice(bestSplit).join('').trim()].filter(Boolean);
  }
  let best: [number, number] = [Math.ceil(n / 3), Math.ceil((2 * n) / 3)];
  let bestScore = Infinity;
  for (let i = 1; i < n - 1; i++) {
    for (let j = i + 1; j < n; j++) {
      const a = chars.slice(0, i).join('').trim();
      const b = chars.slice(i, j).join('').trim();
      const c = chars.slice(j).join('').trim();
      if (!a || !b || !c) continue;
      const wa = estimateTextWidth(a, fontSize, bold);
      const wb = estimateTextWidth(b, fontSize, bold);
      const wc = estimateTextWidth(c, fontSize, bold);
      const overflow = Math.max(0, wa - maxWidth) + Math.max(0, wb - maxWidth) + Math.max(0, wc - maxWidth);
      const maxW = Math.max(wa, wb, wc);
      const minW = Math.min(wa, wb, wc);
      const punctBonus = (isCjkBreakAfter(chars[i - 1]) ? -fontSize * 1.2 : 0) + (isCjkBreakAfter(chars[j - 1]) ? -fontSize * 1.2 : 0);
      const score = overflow * 12 + (maxW - minW) + punctBonus;
      if (score < bestScore) {
        bestScore = score;
        best = [i, j];
      }
    }
  }
  return [
    chars.slice(0, best[0]).join('').trim(),
    chars.slice(best[0], best[1]).join('').trim(),
    chars.slice(best[1]).join('').trim(),
  ].filter(Boolean);
}

function splitWordsBalanced(words: string[], maxLines: number, maxWidth: number, fontSize: number, bold: boolean): string[] {
  const n = words.length;
  if (maxLines <= 1 || n <= 1) return [words.join(' ')];
  if (maxLines === 2) {
    let bestIdx = 1;
    let bestScore = Infinity;
    for (let i = 1; i < n; i++) {
      const a = words.slice(0, i).join(' ');
      const b = words.slice(i).join(' ');
      const wa = estimateTextWidth(a, fontSize, bold);
      const wb = estimateTextWidth(b, fontSize, bold);
      const overflow = Math.max(0, wa - maxWidth) + Math.max(0, wb - maxWidth);
      const score = overflow * 12 + Math.abs(wa - wb);
      if (score < bestScore) {
        bestScore = score;
        bestIdx = i;
      }
    }
    return [words.slice(0, bestIdx).join(' '), words.slice(bestIdx).join(' ')];
  }
  if (n === 2) return [words[0], words[1]];
  if (n <= 18) {
    let best: [number, number] = [1, 2];
    let bestScore = Infinity;
    for (let i = 1; i < n - 1; i++) {
      for (let j = i + 1; j < n; j++) {
        const a = words.slice(0, i).join(' ');
        const b = words.slice(i, j).join(' ');
        const c = words.slice(j).join(' ');
        const wa = estimateTextWidth(a, fontSize, bold);
        const wb = estimateTextWidth(b, fontSize, bold);
        const wc = estimateTextWidth(c, fontSize, bold);
        const overflow = Math.max(0, wa - maxWidth) + Math.max(0, wb - maxWidth) + Math.max(0, wc - maxWidth);
        const spread = Math.max(wa, wb, wc) - Math.min(wa, wb, wc);
        const score = overflow * 12 + spread;
        if (score < bestScore) {
          bestScore = score;
          best = [i, j];
        }
      }
    }
    return [
      words.slice(0, best[0]).join(' '),
      words.slice(best[0], best[1]).join(' '),
      words.slice(best[1]).join(' '),
    ];
  }
  // Greedy fallback for very long English descriptions.
  const lines: string[] = [];
  let cur = '';
  for (const w of words) {
    const cand = cur ? `${cur} ${w}` : w;
    if (cur && estimateTextWidth(cand, fontSize, bold) > maxWidth && lines.length < maxLines - 1) {
      lines.push(cur);
      cur = w;
    } else {
      cur = cand;
    }
  }
  if (cur) lines.push(cur);
  return lines;
}

export function wrapDiagramText(
  text: string,
  maxWidth: number,
  fontSize: number,
  locale: Locale,
  bold = false,
  maxLines = 2,
): string[] {
  if (estimateTextWidth(text, fontSize, bold) <= maxWidth) return [text];
  if (locale === 'en') {
    const words = text.split(/\s+/).filter(Boolean);
    if (words.length <= 1) return [text];
    const two = splitWordsBalanced(words, 2, maxWidth, fontSize, bold);
    const twoFits = two.every((line) => estimateTextWidth(line, fontSize, bold) <= maxWidth);
    if (twoFits || maxLines <= 2) return two;
    return splitWordsBalanced(words, 3, maxWidth, fontSize, bold);
  }
  const chars = Array.from(text);
  const two = splitCjkBalanced(chars, 2, maxWidth, fontSize, bold);
  const twoFits = two.every((line) => estimateTextWidth(line, fontSize, bold) <= maxWidth);
  if (twoFits || maxLines <= 2) return two;
  return splitCjkBalanced(chars, 3, maxWidth, fontSize, bold);
}

export interface NodeTextLayout {
  labelLines: string[];
  subLines: string[];
  labelYs: number[];
  subYs: number[];
  labelFontSize: number;
  subFontSize: number;
}

export function layoutNodeText(node: DiagramNode, locale: Locale): NodeTextLayout {
  const isEn = locale === 'en';
  const defaultLabelFS = isEn ? 20 : 24;
  const defaultSubFS = isEn ? 15.5 : 17;
  const minLabelFS = isEn ? 18 : 19;
  const minSubFS = 15;
  const maxW = node.w - 16;
  const maxLabelLines = node.h >= 66 ? 2 : 1;
  const maxSubLines = node.h >= 78 ? 3 : 2;
  const padY = 4;

  const evalCandidate = (labelFS: number, subFS: number) => {
    const labelLines = wrapDiagramText(node.label[locale], maxW, labelFS, locale, true, maxLabelLines);
    const subLines = node.sublabel
      ? wrapDiagramText(node.sublabel[locale], maxW, subFS, locale, false, maxSubLines)
      : [];
    const labelMaxW = Math.max(...labelLines.map((l) => estimateTextWidth(l, labelFS, true)));
    const subMaxW = subLines.length ? Math.max(...subLines.map((l) => estimateTextWidth(l, subFS, false))) : 0;
    const hFits = labelMaxW <= maxW && subMaxW <= maxW;

    // Conservative line-box heights so Chromium getBoundingClientRect() never overlaps adjacent lines or clips cards.
    const labelLH = Math.max(labelFS * 1.12, labelFS + 2);
    const subLH = Math.max(subFS * 1.12, subFS + 2);
    const labelBoxHalf = labelFS * 0.65;
    const subBoxHalf = subFS * 0.65;
    let gap = subLines.length ? Math.max(3, labelBoxHalf + subBoxHalf - (labelLH / 2 + subLH / 2) + 2) : 0;
    let totalCenters = labelLines.length * labelLH + gap + subLines.length * subLH;
    let visualTopOffset = labelBoxHalf - labelLH / 2;
    let visualBottomOffset = subLines.length ? subBoxHalf - subLH / 2 : labelBoxHalf - labelLH / 2;
    let visualHeight = totalCenters + visualTopOffset + visualBottomOffset;

    if (visualHeight > node.h - padY * 2 && subLines.length) {
      // Tighten internal spacing while preserving zero bounding-box overlap.
      const tightLabelLH = labelFS * 1.04;
      const tightSubLH = subFS * 1.04;
      const minGap = Math.max(0.5, labelBoxHalf + subBoxHalf - (tightLabelLH / 2 + tightSubLH / 2) + 0.8);
      const tightCenters = labelLines.length * tightLabelLH + minGap + subLines.length * tightSubLH;
      const tightTop = labelBoxHalf - tightLabelLH / 2;
      const tightBottom = subBoxHalf - tightSubLH / 2;
      const tightHeight = tightCenters + tightTop + tightBottom;
      if (tightHeight < visualHeight) {
        return {
          labelLines,
          subLines,
          labelLH: tightLabelLH,
          subLH: tightSubLH,
          gap: minGap,
          totalCenters: tightCenters,
          visualHeight: tightHeight,
          hFits,
          vFits: tightHeight <= node.h - padY * 2,
          overflow: Math.max(0, labelMaxW - maxW) + Math.max(0, subMaxW - maxW) + Math.max(0, tightHeight - (node.h - padY * 2)) * 2,
        };
      }
    }

    return {
      labelLines,
      subLines,
      labelLH,
      subLH,
      gap,
      totalCenters,
      visualHeight,
      hFits,
      vFits: visualHeight <= node.h - padY * 2,
      overflow: Math.max(0, labelMaxW - maxW) + Math.max(0, subMaxW - maxW) + Math.max(0, visualHeight - (node.h - padY * 2)) * 2,
    };
  };

  // Search from largest readable defaults down to strict floors in 0.5px steps.
  const candidates: { labelFS: number; subFS: number }[] = [];
  for (let lfs = defaultLabelFS; lfs >= minLabelFS - 1e-6; lfs -= 0.5) {
    const startSfs = node.sublabel ? defaultSubFS : minSubFS;
    const endSfs = node.sublabel ? minSubFS : minSubFS;
    for (let sfs = startSfs; sfs >= endSfs - 1e-6; sfs -= 0.5) {
      if (node.sublabel && lfs < sfs + 2) continue;
      candidates.push({ labelFS: Number(lfs.toFixed(1)), subFS: Number(sfs.toFixed(1)) });
    }
  }
  candidates.sort((a, b) => (b.labelFS + b.subFS * 1.2) - (a.labelFS + a.subFS * 1.2));

  let chosen = { labelFS: minLabelFS, subFS: minSubFS, layout: evalCandidate(minLabelFS, minSubFS) };
  let foundExact = false;
  for (const cand of candidates) {
    const layout = evalCandidate(cand.labelFS, cand.subFS);
    if (layout.hFits && layout.vFits) {
      chosen = { ...cand, layout };
      foundExact = true;
      break;
    }
  }
  if (!foundExact) {
    // Pick the candidate with least overflow at or above readability floors.
    let bestOverflow = Infinity;
    for (const cand of candidates) {
      const layout = evalCandidate(cand.labelFS, cand.subFS);
      if (layout.overflow < bestOverflow) {
        bestOverflow = layout.overflow;
        chosen = { ...cand, layout };
      }
    }
  }

  const { labelLines, subLines, labelLH, subLH, gap, totalCenters } = chosen.layout;
  const cy = node.y + node.h / 2;
  let cursor = cy - totalCenters / 2;
  const labelYs = labelLines.map(() => {
    const y = cursor + labelLH / 2;
    cursor += labelLH;
    return Number(y.toFixed(1));
  });
  cursor += gap;
  const subYs = subLines.map(() => {
    const y = cursor + subLH / 2;
    cursor += subLH;
    return Number(y.toFixed(1));
  });
  return {
    labelLines,
    subLines,
    labelYs,
    subYs,
    labelFontSize: chosen.labelFS,
    subFontSize: chosen.subFS,
  };
}
