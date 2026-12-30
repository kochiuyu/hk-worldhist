import type { Locale, SimulationArrow, SimulationPoint } from './types';

export type ArrowCurveInput = Pick<SimulationArrow, 'from' | 'to' | 'controlPoint' | 'waypoints' | 'trimStart' | 'trimEnd'>;

export interface ArrowGeometry {
  stemPath: string;
  haloPath: string;
  headPath: string;
  mid: [number, number];
  tip: [number, number];
  headBaseCenter: [number, number];
  stemEnd: [number, number];
  length: number;
  usableLength: number;
}

function quadPoint(
  from: [number, number],
  control: [number, number],
  to: [number, number],
  t: number,
): [number, number] {
  const mt = 1 - t;
  return [
    mt * mt * from[0] + 2 * mt * t * control[0] + t * t * to[0],
    mt * mt * from[1] + 2 * mt * t * control[1] + t * t * to[1],
  ];
}

function chaikin(points: [number, number][], iterations = 2): [number, number][] {
  let current = points;
  for (let n = 0; n < iterations; n++) {
    if (current.length < 3) return current;
    const next: [number, number][] = [current[0]];
    for (let i = 0; i < current.length - 1; i++) {
      const [x0, y0] = current[i];
      const [x1, y1] = current[i + 1];
      next.push([0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1]);
      next.push([0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1]);
    }
    next.push(current[current.length - 1]);
    current = next;
  }
  return current;
}

function resamplePolyline(points: [number, number][], count = 64): [number, number][] {
  if (points.length < 2) return points;
  const dists = cumulativeLengths(points);
  const total = dists[dists.length - 1];
  if (total < 1e-6) return [points[0], points[points.length - 1]];
  const out: [number, number][] = [];
  for (let i = 0; i <= count; i++) {
    out.push(pointAtArcLength(points, dists, (i / count) * total));
  }
  return out;
}

function cumulativeLengths(points: [number, number][]): number[] {
  const dists = [0];
  for (let i = 1; i < points.length; i++) {
    dists.push(dists[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  }
  return dists;
}

function pointAtArcLength(points: [number, number][], dists: number[], s: number): [number, number] {
  const total = dists[dists.length - 1];
  const clamped = Math.max(0, Math.min(total, s));
  for (let i = 1; i < dists.length; i++) {
    if (dists[i] >= clamped) {
      const span = dists[i] - dists[i - 1];
      const t = span > 1e-6 ? (clamped - dists[i - 1]) / span : 0;
      return [
        points[i - 1][0] + (points[i][0] - points[i - 1][0]) * t,
        points[i - 1][1] + (points[i][1] - points[i - 1][1]) * t,
      ];
    }
  }
  return points[points.length - 1];
}

function sliceByArcLength(points: [number, number][], dists: number[], startS: number, endS: number): [number, number][] {
  if (endS <= startS + 1e-3) {
    const p = pointAtArcLength(points, dists, startS);
    return [p, p];
  }
  const out: [number, number][] = [pointAtArcLength(points, dists, startS)];
  for (let i = 1; i < points.length - 1; i++) {
    if (dists[i] > startS && dists[i] < endS) out.push(points[i]);
  }
  out.push(pointAtArcLength(points, dists, endS));
  return out;
}

export function buildArrowPolyline(arrow: ArrowCurveInput): [number, number][] {
  if (arrow.waypoints && arrow.waypoints.length >= 2) {
    const smoothed = chaikin(arrow.waypoints, 2);
    return resamplePolyline(smoothed, 64);
  }
  const ctrl = arrow.controlPoint ?? [
    (arrow.from[0] + arrow.to[0]) / 2,
    (arrow.from[1] + arrow.to[1]) / 2,
  ];
  const pts: [number, number][] = [];
  for (let i = 0; i <= 64; i++) {
    pts.push(quadPoint(arrow.from, ctrl, arrow.to, i / 64));
  }
  return pts;
}

export function pathFromPoints(points: [number, number][], close = false): string {
  if (!points.length) return '';
  const body = points.map(([x, y], i) => `${i === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`).join('');
  return close ? `${body}Z` : body;
}

export function computeArrowGeometry(arrow: ArrowCurveInput, headScale = 1): ArrowGeometry {
  const poly = buildArrowPolyline(arrow);
  const dists = cumulativeLengths(poly);
  const length = dists[dists.length - 1];
  const startTrim = arrow.trimStart === false ? 0 : Math.min(8.5, length * 0.18);
  const endTrim = arrow.trimEnd === false ? 0 : Math.min(8.5, length * 0.18);
  const usableLength = Math.max(4, length - startTrim - endTrim);
  const tipS = Math.max(startTrim + 2, length - endTrim);
  const headLen = Math.min(14.5, Math.max(8.5, usableLength / 9.5)) * headScale;
  const effectiveHeadLen = Math.min(headLen, usableLength * 0.65);
  const headHalf = effectiveHeadLen * 0.42;

  const tip = pointAtArcLength(poly, dists, tipS);
  const tailSample = pointAtArcLength(poly, dists, Math.max(startTrim, tipS - effectiveHeadLen));
  let dx = tip[0] - tailSample[0];
  let dy = tip[1] - tailSample[1];
  const dLen = Math.hypot(dx, dy) || 1;
  dx /= dLen;
  dy /= dLen;
  const px = -dy;
  const py = dx;

  const headBaseCenter: [number, number] = [tip[0] - dx * effectiveHeadLen, tip[1] - dy * effectiveHeadLen];
  const headPath = `M${tip[0].toFixed(1)} ${tip[1].toFixed(1)}L${(headBaseCenter[0] + px * headHalf).toFixed(1)} ${(headBaseCenter[1] + py * headHalf).toFixed(1)}L${(headBaseCenter[0] - px * headHalf).toFixed(1)} ${(headBaseCenter[1] - py * headHalf).toFixed(1)}Z`;

  // Overlap the stem 15% into the arrowhead base so there is never a visible gap.
  const stemEndS = Math.max(startTrim + 1.5, tipS - effectiveHeadLen * 0.85);
  const stemPts = sliceByArcLength(poly, dists, startTrim, stemEndS);
  const haloPath = pathFromPoints(stemPts);

  const maxHalf = Math.min(2.3, Math.max(1.25, usableLength / 62)) * headScale;
  const minHalf = 0.6 * headScale;
  const stemDists = cumulativeLengths(stemPts);
  const stemTotal = Math.max(1e-6, stemDists[stemDists.length - 1]);
  const left: string[] = [];
  const right: string[] = [];
  for (let i = 0; i < stemPts.length; i++) {
    const prev = stemPts[Math.max(0, i - 1)];
    const next = stemPts[Math.min(stemPts.length - 1, i + 1)];
    const vx = next[0] - prev[0];
    const vy = next[1] - prev[1];
    const vLen = Math.hypot(vx, vy) || 1;
    const t = stemDists[i] / stemTotal;
    const half = minHalf + t * (maxHalf - minHalf);
    const nx = (-vy / vLen) * half;
    const ny = (vx / vLen) * half;
    left.push(`${(stemPts[i][0] + nx).toFixed(1)} ${(stemPts[i][1] + ny).toFixed(1)}`);
    right.push(`${(stemPts[i][0] - nx).toFixed(1)} ${(stemPts[i][1] - ny).toFixed(1)}`);
  }
  const stemPath = stemPts.length >= 2
    ? `M${left[0]}L${left.slice(1).join('L')}L${right.reverse().join('L')}Z`
    : '';

  const mid = pointAtArcLength(poly, dists, length * 0.5);
  return {
    stemPath,
    haloPath,
    headPath,
    mid,
    tip,
    headBaseCenter,
    stemEnd: stemPts[stemPts.length - 1],
    length,
    usableLength,
  };
}

export function arrowMidpoint(arrow: ArrowCurveInput): [number, number] {
  const poly = buildArrowPolyline(arrow);
  const dists = cumulativeLengths(poly);
  return pointAtArcLength(poly, dists, dists[dists.length - 1] * 0.5);
}

export function arrowLabelOffset(
  arrow: { labelOffset?: SimulationPoint; labelOffsetEn?: SimulationPoint },
  locale: Locale | string,
): SimulationPoint {
  return locale === 'en' && arrow.labelOffsetEn
    ? arrow.labelOffsetEn
    : (arrow.labelOffset ?? { x: 0, y: -14 });
}

export function arrowLabelPos(
  arrow: ArrowCurveInput & {
    labelOffset?: SimulationPoint;
    labelOffsetEn?: SimulationPoint;
    labelPos?: SimulationPoint;
    labelPosEn?: SimulationPoint;
  },
  locale: Locale | string,
): SimulationPoint {
  if (locale === 'en' && arrow.labelPosEn) return arrow.labelPosEn;
  if (arrow.labelPos) return arrow.labelPos;
  const off = arrowLabelOffset(arrow, locale);
  if (arrow.waypoints && arrow.waypoints.length >= 2) {
    const mid = arrowMidpoint(arrow);
    return { x: Number((mid[0] + off.x).toFixed(1)), y: Number((mid[1] + off.y).toFixed(1)) };
  }
  return { x: Number((arrow.controlPoint[0] + off.x).toFixed(1)), y: Number((arrow.controlPoint[1] + off.y).toFixed(1)) };
}

export function formatHistoricalYear(year: number, locale: Locale | string): string {
  const abs = Math.abs(year);
  if (locale === 'en') {
    return year < 0 ? `${abs} BCE` : `${abs} CE`;
  }
  return year < 0 ? `公元前 ${abs} 年` : `公元 ${abs} 年`;
}
